"""
scrape_reddit_cars.py

按“新能源汽车 / 出海车型”关键词抓 Reddit：
- 数据源：data/smart_cars_keywords.csv
  列：category, brand_cn, brand_en, model_cn, model_en, keywords
- 每个 keywords：
    - search.json 取 top 50 帖子
    - 每帖取最多 30 条评论
- 实时写入 output/reddit_cars_comments.jsonl
- 用 output/reddit_cars_processed_keywords.txt 做断点续跑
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

KEYWORDS_CSV = DATA_DIR / "smart_cars_keywords.csv"

REDDIT_OUT = OUTPUT_DIR / "reddit_cars_comments.jsonl"
PROCESSED_FILE = OUTPUT_DIR / "reddit_cars_processed_keywords.txt"

# ==== Reddit 爬取配置 ====

REDDIT_LIMIT_POSTS = 50          # 每个关键词最多多少帖子
REDDIT_LIMIT_COMMENTS = 30       # 每个帖子最多多少评论

REDDIT_SLEEP_BETWEEN_POSTS = 3.0     # 同一关键词内，帖子之间 sleep
REDDIT_SLEEP_BETWEEN_KEYWORDS = 5.0  # 关键词之间 sleep

HTTP_RETRIES = 3
HTTP_TIMEOUT = 15
HTTP_BACKOFF = 5.0

# False = 断点续跑；True = 全量重跑（覆盖输出 + 忽略进度）
RESET_PROCESSED = False


# ==== 工具函数 ====


def load_car_rows(csv_path: Path) -> List[Dict[str, str]]:
    """
    读取 smart_cars_keywords.csv，要求有：
    category, brand_cn, brand_en, model_cn, model_en, keywords
    """
    rows: List[Dict[str, str]] = []

    print(f"[PATH] smart_cars_keywords.csv -> {csv_path}")
    if not csv_path.exists():
        print(f"[WARN] CSV 文件不存在: {csv_path}")
        return rows

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required = [
            "category",
            "brand_cn",
            "brand_en",
            "model_cn",
            "model_en",
            "keywords",
        ]
        lower_map = {name.lower(): name for name in reader.fieldnames or []}
        for col in required:
            if col not in lower_map and col not in (reader.fieldnames or []):
                print(
                    f"[WARN] CSV 缺少列: {col}，当前列: {reader.fieldnames}"
                )
                return rows

        for row in reader:
            kw = (row.get("keywords") or "").strip()
            if not kw:
                continue
            # 只留我们关心的字段，防止后面 KeyError
            rows.append(
                {
                    "category": (row.get("category") or "").strip(),
                    "brand_cn": (row.get("brand_cn") or "").strip(),
                    "brand_en": (row.get("brand_en") or "").strip(),
                    "model_cn": (row.get("model_cn") or "").strip(),
                    "model_en": (row.get("model_en") or "").strip(),
                    "keywords": kw,
                }
            )

    print(f"[INFO] 读取 {csv_path.name} 共 {len(rows)} 行车型关键词。")
    return rows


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
            f"[INFO] 读取 {PROCESSED_FILE.name}，已有 {len(processed)} 个完成关键词。"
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

            if resp.status_code == 200:
                return resp

            if resp.status_code == 429:
                wait = backoff * attempt * 2
                print(
                    f"[HTTP] {url} 状态码 429 Too Many Requests，"
                    f"{wait:.1f}s 后重试 {attempt}/{retries} ..."
                )
                time.sleep(wait)
                continue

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


# ==== Reddit 接口 ====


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
            # Reddit 元信息
            "source": "reddit",
            "keyword": keyword,
            "post_id": post_id,
            "post_title": post_title,
            "post_body": post_body,
            "post_url": (
                f"https://www.reddit.com{permalink}" if permalink else None
            ),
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
    每帖取前 REDDIT_LIMIT_COMMENTS 条评论。
    """
    search_url = "https://www.reddit.com/search.json"
    print(f"[Reddit] 开始搜索 keyword={keyword}")

    resp = http_get(
        search_url,
        params={
            "q": keyword,
            "sort": "top",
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
        if post.get("kind") != "t3":
            continue

        d = post.get("data", {})
        post_id = d.get("id")
        if not post_id:
            continue

        title = d.get("title") or ""
        selftext = d.get("selftext") or ""
        permalink = d.get("permalink") or ""

        print(
            f"[Reddit] keyword={keyword} 处理帖子 {idx + 1}/{len(posts)} "
            f"post_id={post_id}"
        )

        comments = fetch_reddit_comments_for_post(
            post_id=post_id,
            keyword=keyword,
            post_title=title,
            post_body=selftext,
            post_permalink=permalink,
            limit_comments=REDDIT_LIMIT_COMMENTS,
        )
        all_results.extend(comments)

        time.sleep(REDDIT_SLEEP_BETWEEN_POSTS)

    print(
        f"[Reddit] keyword={keyword} 共收集 {len(all_results)} 条评论 "
        f"(最多 {REDDIT_LIMIT_POSTS} 帖 × {REDDIT_LIMIT_COMMENTS} 条/帖)"
    )
    return all_results


# ==== 主流程 ====


def main():
    car_rows = load_car_rows(KEYWORDS_CSV)
    if not car_rows:
        print("[WARN] 没有读到任何关键词，请检查 CSV 文件。")
        return

    processed = load_processed_keywords()

    file_mode = "w" if RESET_PROCESSED else "a"

    with REDDIT_OUT.open(file_mode, encoding="utf-8") as f_out:
        for row in car_rows:
            keyword = row["keywords"]
            category = row["category"]
            brand_cn = row["brand_cn"]
            brand_en = row["brand_en"]
            model_cn = row["model_cn"]
            model_en = row["model_en"]

            if keyword in processed:
                print(f"[SKIP] 已完成，跳过 keyword: {keyword}")
                continue

            print(
                f"\n=== Keyword: {keyword} "
                f"({category}, {brand_cn}/{brand_en}, {model_cn}/{model_en}) ==="
            )

            try:
                records = fetch_reddit_for_keyword(keyword)
                for rec in records:
                    # 把车型信息也写进每条记录，后面分析方便
                    rec.update(
                        {
                            "category": category,
                            "brand_cn": brand_cn,
                            "brand_en": brand_en,
                            "model_cn": model_cn,
                            "model_en": model_en,
                        }
                    )
                    f_out.write(json.dumps(rec, ensure_ascii=False) + "\n")
                f_out.flush()
                print(
                    f"[Reddit] keyword={keyword} 写入 {len(records)} 条评论到 {REDDIT_OUT}"
                )
            except Exception as e:
                print(f"[Reddit] keyword={keyword} 抓取异常: {e}")

            append_processed_keyword(keyword)
            processed.add(keyword)

            time.sleep(REDDIT_SLEEP_BETWEEN_KEYWORDS)


if __name__ == "__main__":
    main()
