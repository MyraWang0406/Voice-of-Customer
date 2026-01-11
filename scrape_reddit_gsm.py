"""
scrape_reddit_cars.py

只抓“汽车相关关键词”的 Reddit 数据：
- 使用 Reddit 的 JSON 公共接口（不用 API key）
- 每个关键词：top 50 帖子，每帖最多 30 条评论
- 实时写入 JSONL 文件
- 用 processed_keywords 文件做断点续跑 / 重跑控制
"""

from pathlib import Path
from typing import List, Dict, Optional, Set
import csv
import json
import time

import requests
from requests.exceptions import RequestException

# ==== 路径配置 ====

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# 只跑“汽车”关键词：使用 data/smart_cars_keywords.csv
KEYWORDS_CSV = DATA_DIR / "smart_cars_keywords.csv"

# 旧脚本的数据你已经有了，这里单独放汽车版的输出/进度文件，避免搅在一起
REDDIT_OUT = OUTPUT_DIR / "reddit_cars_comments.jsonl"
PROCESSED_FILE = OUTPUT_DIR / "reddit_cars_processed_keywords.txt"

# ==== Reddit 爬取配置 ====

# 每个型号关键词取 top50 内容 + 每个内容取 top30 评论
REDDIT_LIMIT_POSTS = 50          # 每个关键词最多取多少帖子
REDDIT_LIMIT_COMMENTS = 30       # 每个帖子最多取多少评论

# 节奏控制：如果 429 还多，可以再往上调
REDDIT_SLEEP_BETWEEN_POSTS = 3.0     # 同一 keyword 内，帖子之间的间隔（秒）
REDDIT_SLEEP_BETWEEN_KEYWORDS = 5.0  # keyword 与 keyword 之间的间隔（秒）

# HTTP 重试配置（包括 429）
HTTP_RETRIES = 3
HTTP_TIMEOUT = 15
HTTP_BACKOFF = 5.0

# 是否完全重跑：
#   - False：默认；读取 PROCESSED_FILE，已经跑完的 keyword 直接跳过（断点续跑，不重复写数据）
#   - True：忽略 PROCESSED_FILE，并且覆盖输出文件，相当于从零重跑一遍。
RESET_PROCESSED = False


# ==== 工具函数 ====


def load_keywords(csv_path: Path) -> List[str]:
    """
    从 CSV 中读出关键词列表。
    要求至少有一列名叫 'keyword' 或 'keywords'（不区分大小写）。
    比如：
        keywords
        NIO EL6
        NIO EL7
        BYD Atto 3
        Tesla Model 3
        ...
    """
    items: List[str] = []

    print(f"[PATH] smart_cars_keywords.csv -> {csv_path}")
    if not csv_path.exists():
        print(f"[WARN] CSV 文件不存在: {csv_path}")
        return items

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        headers = [h.lower() for h in (reader.fieldnames or [])]

        if "keyword" in headers:
            key_col = "keyword"
        elif "keywords" in headers:
            key_col = "keywords"
        else:
            print(f"[WARN] CSV 中没有 'keyword' / 'keywords' 列: {csv_path}")
            print("       你可以把那张“中外车型表”整理成一列 keywords，例如：")
            print("       NIO EL6, NIO EL7, BYD Atto 3, Tesla Model 3 ...")
            return items

        for row in reader:
            kw = (row.get(key_col) or "").strip()
            if kw:
                items.append(kw)

    print(f"[INFO] 读取 {csv_path.name} 共 {len(items)} 个关键词。")
    return items


def load_processed_keywords() -> Set[str]:
    """读取已经处理过的 keyword 集合。"""
    if RESET_PROCESSED:
        print("[INFO] RESET_PROCESSED=True，本次忽略进度文件，从头跑所有关键词。")
        return set()

    processed: Set[str] = set()
    if PROCESSED_FILE.exists():
        with PROCESSED_FILE.open(encoding="utf-8") as f:
            for line in f:
                kw = line.strip()
                if kw:
                    processed.add(kw)
        print(
            f"[INFO] 读取 {PROCESSED_FILE.name}，"
            f"共有 {len(processed)} 个已完成关键词。"
        )
    else:
        print(f"[INFO] 未找到 {PROCESSED_FILE.name}，视为首次运行。")
    return processed


def append_processed_keyword(keyword: str) -> None:
    """把已完成的 keyword 追加写入进度文件。"""
    with PROCESSED_FILE.open("a", encoding="utf-8") as f:
        f.write(keyword + "\n")


def http_get(
    url: str,
    *,
    params: Optional[dict] = None,
    headers: Optional[dict] = None,
    retries: int = HTTP_RETRIES,
    timeout: int = HTTP_TIMEOUT,
    backoff: float = HTTP_BACKOFF,
) -> Optional[requests.Response]:
    """
    带重试的 GET 请求，失败返回 None。
    对 429（Too Many Requests）做指数退避。
    """
    if headers is None:
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            )
        }

    last_exc: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(
                url, params=params, headers=headers, timeout=timeout
            )

            # 正常
            if resp.status_code == 200:
                return resp

            # 429：限流，稍微等久一点再试
            if resp.status_code == 429:
                wait = backoff * attempt * 2
                print(
                    f"[HTTP] {url} 状态码 429 Too Many Requests，"
                    f"{wait:.1f}s 后重试 {attempt}/{retries} ..."
                )
                time.sleep(wait)
                continue

            # 其他 4xx/5xx：简单重试
            print(
                f"[HTTP] {url} 状态码 {resp.status_code}，"
                f"重试 {attempt}/{retries}"
            )
        except RequestException as e:
            last_exc = e
            print(f"[HTTP] {url} 请求异常: {e} (尝试 {attempt}/{retries})")

        time.sleep(backoff * attempt)

    print(f"[HTTP] 放弃请求: {url}")
    if last_exc:
        print(f"[HTTP] 最后一次异常: {last_exc}")
    return None


# ==== Reddit：公开 JSON 接口，无需 API key ====


def fetch_reddit_comments_for_post(
    post_id: str,
    *,
    keyword: str,
    post_title: str,
    post_body: str,
    post_permalink: str,
    limit_comments: int = REDDIT_LIMIT_COMMENTS,
) -> List[Dict]:
    """
    通过 https://www.reddit.com/comments/{id}.json 获取某个帖子的评论。
    每条记录 = 1 条帖子(标题+正文) + 1 条评论。
    """
    url = f"https://www.reddit.com/comments/{post_id}.json"
    resp = http_get(url, params={"limit": limit_comments, "sort": "top"})
    if resp is None:
        return []

    try:
        data = resp.json()
    except json.JSONDecodeError as e:
        print(f"[Reddit] 解析评论 JSON 失败 post={post_id}: {e}")
        return []

    # 结构通常是 [post_listing, comments_listing]
    if not isinstance(data, list) or len(data) < 2:
        return []

    comments_listing = data[1]
    children = comments_listing.get("data", {}).get("children", [])

    results: List[Dict] = []
    count = 0

    for child in children:
        if child.get("kind") != "t1":  # t1 = comment
            continue
        d = child.get("data", {})
        body = d.get("body")
        if not body:
            continue

        comment_id = d.get("id")
        score = d.get("score")
        permalink = d.get("permalink") or post_permalink

        record = {
            "source": "reddit",
            "keyword": keyword,
            # 帖子信息（正文 + 标题）
            "post_id": post_id,
            "post_title": post_title,
            "post_body": post_body,
            "post_url": (
                f"https://www.reddit.com{permalink}" if permalink else None
            ),
            # 评论信息
            "comment_id": comment_id,
            "comment_body": body,
            "comment_score": score,
        }
        results.append(record)

        count += 1
        if count >= limit_comments:
            break

    return results


def fetch_reddit_for_keyword(keyword: str) -> List[Dict]:
    """
    使用 https://www.reddit.com/search.json 搜索帖子，
    sort=top，取前 REDDIT_LIMIT_POSTS 个帖子，
    然后对每个帖子抓取前 REDDIT_LIMIT_COMMENTS 条评论。
    """
    search_url = "https://www.reddit.com/search.json"
    print(f"[Reddit] 开始搜索 keyword={keyword}")

    resp = http_get(
        search_url,
        params={
            "q": keyword,
            "sort": "top",            # top 内容
            "limit": REDDIT_LIMIT_POSTS,
            "t": "all",
            "restrict_sr": "0",
        },
    )
    if resp is None:
        print(f"[Reddit] 搜索失败 keyword={keyword}，返回 0 条评论")
        return []

    try:
        js = resp.json()
    except json.JSONDecodeError as e:
        print(f"[Reddit] 解析搜索 JSON 失败 keyword={keyword}: {e}")
        return []

    posts = js.get("data", {}).get("children", [])
    print(f"[Reddit] keyword={keyword} 搜索到 {len(posts)} 个帖子候选")

    all_results: List[Dict] = []

    for idx, post in enumerate(posts):
        if post.get("kind") != "t3":  # t3 = 帖子
            continue

        d = post.get("data", {})
        post_id = d.get("id")
        if not post_id:
            continue

        title = d.get("title") or ""
        selftext = d.get("selftext") or ""  # 帖子正文
        permalink = d.get("permalink") or ""

        print(
            f"[Reddit] keyword={keyword} 处理帖子 {idx + 1}/{len(posts)} "
            f"post_id={post_id}"
        )

        comments = fetch_reddit_comments_for_post(
            post_id,
            keyword=keyword,
            post_title=title,
            post_body=selftext,
            post_permalink=permalink,
            limit_comments=REDDIT_LIMIT_COMMENTS,
        )
        all_results.extend(comments)

        # Reddit 限速，帖子之间稍微歇一下
        time.sleep(REDDIT_SLEEP_BETWEEN_POSTS)

    print(
        f"[Reddit] keyword={keyword} 共收集 {len(all_results)} 条评论 "
        f"(最多 {REDDIT_LIMIT_POSTS} 帖 × {REDDIT_LIMIT_COMMENTS} 条/帖)"
    )
    return all_results


# ==== 主流程：只跑“汽车”关键词 ====


def main():
    keywords = load_keywords(KEYWORDS_CSV)
    if not keywords:
        print("[WARN] 没有读到任何关键词，请检查 CSV 文件。")
        return

    processed = load_processed_keywords()

    # RESET_PROCESSED=True 时覆盖输出文件；否则在原文件后追加
    file_mode = "w" if RESET_PROCESSED else "a"

    with REDDIT_OUT.open(file_mode, encoding="utf-8") as f_out:
        for kw in keywords:
            kw = kw.strip()
            if not kw:
                continue

            if kw in processed:
                print(f"[SKIP] 已完成，跳过 keyword: {kw}")
                continue

            print(f"\n=== Keyword: {kw} ===")

            try:
                records = fetch_reddit_for_keyword(kw)
                for rec in records:
                    # 实时写入，每条一行 JSON
                    f_out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f_out.flush()
                print(
                    f"[Reddit] keyword={kw} 写入 {len(records)} 条评论到 {REDDIT_OUT}"
                )
            except Exception as e:
                print(f"[Reddit] keyword={kw} 抓取异常: {e}")

            # 记录已完成的 keyword（只在整个 keyword 跑完后标记，避免脏数据）
            append_processed_keyword(kw)
            processed.add(kw)

            # keyword 之间再歇一会，降低整体请求频率
            time.sleep(REDDIT_SLEEP_BETWEEN_KEYWORDS)


if __name__ == "__main__":
    main()
