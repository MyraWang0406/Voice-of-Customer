"""
scrape_bilibili_devices.py

按关键词抓取 B 站「扫地机器人 + 智能硬件」的：
- 每个关键词：搜索前 N 个视频（综合排序）
- 每个视频：热门前 M 条评论

特点：
- 使用本地 cookie（bilibili_cookie.txt）维持登录态。
- 实时写入 JSONL。
- 支持断点续跑（bilibili_devices_processed_keywords.txt）。
- 兼容两种 CSV 字段：
  - 原来的：category, brand_cn, brand_en, product_line, model_name, keywords
  - 可选扩展：model_cn, model_en（如果你加了就用，没有就程序自动拼）
"""

import csv
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Set

import requests
from requests.exceptions import RequestException

# ================== 路径配置 ==================

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

DEVICES_CSV = DATA_DIR / "smart_devices_keywords.csv"
COOKIE_FILE = BASE_DIR / "bilibili_cookie.txt"

BILI_OUT = OUTPUT_DIR / "bilibili_devices_comments.jsonl"
PROCESSED_FILE = OUTPUT_DIR / "bilibili_devices_processed_keywords.txt"

# 只跑这些 category
TARGET_CATEGORIES = {"robot_vacuum", "smart_hardware"}

# ================== 爬取配置 ==================

MAX_VIDEOS_PER_KEYWORD = 30     # 每个关键词最多多少视频
MAX_COMMENTS_PER_VIDEO = 30     # 每个视频最多多少条热门评论

# 评论接口单页上限（/x/v2/reply 的 ps 最大 20，不然就会 ps out of bounds）
BILI_COMMENT_PAGE_SIZE = 20

# 节奏控制
BILI_SLEEP_BETWEEN_PAGES = 1.0
BILI_SLEEP_BETWEEN_VIDEOS = 1.0
BILI_SLEEP_BETWEEN_KEYWORDS = 2.0

# HTTP 重试
HTTP_RETRIES = 3
HTTP_TIMEOUT = 15
HTTP_BACKOFF = 2.0

# 是否忽略进度文件，从头重跑所有关键词
RESET_PROCESSED = True

# 全局请求头（启动时加载 cookie）
BILI_HEADERS: Dict[str, str] = {}


# ================== 工具函数：进度 & CSV ==================


def load_keywords(csv_path: Path) -> List[Dict[str, str]]:
    """
    读取 CSV，返回过滤后的设备行：
    - 只保留 category 在 TARGET_CATEGORIES 里的行
    """
    items: List[Dict[str, str]] = []
    if not csv_path.exists():
        print(f"[WARN] 关键词 CSV 不存在: {csv_path}")
        return items

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            kw = (row.get("keywords") or "").strip()
            cat = (row.get("category") or "").strip()
            if not kw or not cat:
                continue
            if cat not in TARGET_CATEGORIES:
                continue
            items.append(row)

    return items


def load_processed_keywords() -> Set[str]:
    """
    读取已经处理过的 keyword 集合，用于断点续跑。
    """
    if RESET_PROCESSED:
        print("[INFO] RESET_PROCESSED=True，本次忽略进度文件，从头跑所有关键词。")
        return set()

    processed: Set[str] = set()
    if not PROCESSED_FILE.exists():
        return processed

    with PROCESSED_FILE.open(encoding="utf-8") as f:
        for line in f:
            kw = line.strip()
            if kw:
                processed.add(kw)

    if processed:
        print(f"[INFO] 已读取 processed 文件，共 {len(processed)} 个已完成 keyword。")
    return processed


def append_processed_keyword(keyword: str) -> None:
    """把已完成的 keyword 追加写入文件。"""
    with PROCESSED_FILE.open("a", encoding="utf-8") as f:
        f.write(keyword + "\n")


# ================== B 站 Cookie & HTTP ==================


def init_bilibili_headers() -> None:
    """
    从 bilibili_cookie.txt 读取 Cookie，
    初始化全局 BILI_HEADERS。

    会自动去掉多余空白，避免 “Invalid leading whitespace in header value” 这种错误。
    """
    global BILI_HEADERS

    if not COOKIE_FILE.exists():
        print(f"[WARN] 未找到 cookie 文件: {COOKIE_FILE}，后续请求很可能失败（需要登录态）。")
        BILI_HEADERS = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/125.0.0.0 Safari/537.36"
            ),
            "Referer": "https://www.bilibili.com/",
        }
        return

    raw = COOKIE_FILE.read_text(encoding="utf-8")
    # 把所有空白压成一个空格，再 strip
    cookie = " ".join(raw.split()).strip()

    if not cookie:
        print(f"[WARN] cookie 文件为空: {COOKIE_FILE}")
    else:
        print("[INFO] 已加载 bilibili_cookie.txt 并初始化请求头。")

    BILI_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.bilibili.com/",
        "Cookie": cookie,
    }


def http_get(
    url: str,
    *,
    params: Optional[dict] = None,
    retries: int = HTTP_RETRIES,
    timeout: int = HTTP_TIMEOUT,
    backoff: float = HTTP_BACKOFF,
) -> Optional[requests.Response]:
    """
    带重试的 GET 请求，失败返回 None。
    对 429/异常做简单退避。
    """
    last_exc: Optional[Exception] = None

    for attempt in range(1, retries + 1):
        try:
            resp = requests.get(
                url,
                params=params,
                headers=BILI_HEADERS,
                timeout=timeout,
            )

            if resp.status_code == 200:
                return resp

            if resp.status_code == 429:
                wait = backoff * attempt * 2
                print(
                    f"[HTTP] {url} 状态码 429 (Too Many Requests)，"
                    f"{wait:.1f} 秒后重试 {attempt}/{retries}..."
                )
                time.sleep(wait)
                continue

            print(
                f"[HTTP] {url} 状态码 {resp.status_code}，"
                f"尝试 {attempt}/{retries}"
            )

        except RequestException as e:
            last_exc = e
            print(f"[HTTP] {url} 请求异常: {e} (尝试 {attempt}/{retries})")

        time.sleep(backoff * attempt)

    print(f"[HTTP] 放弃请求: {url}")
    if last_exc:
        print(f"[HTTP] 最后一次异常: {last_exc}")
    return None


# ================== B 站搜索 & 评论 ==================


def clean_bilibili_title(title: str) -> str:
    """搜索结果标题里的 <em class="keyword"> 标签简单去掉。"""
    if not title:
        return ""
    return (
        title.replace('<em class="keyword">', "")
        .replace("</em>", "")
        .strip()
    )


def search_bilibili_videos_for_keyword(
    keyword: str,
    max_videos: int = MAX_VIDEOS_PER_KEYWORD,
) -> List[Dict]:
    """
    调用 B 站搜索接口，按综合排序拉取前 max_videos 个视频。
    """
    search_url = "https://api.bilibili.com/x/web-interface/search/type"
    all_results: List[Dict] = []

    page = 1
    page_size = 30

    while len(all_results) < max_videos:
        params = {
            "search_type": "video",
            "keyword": keyword,
            "order": "totalrank",
            "page": page,
            "page_size": page_size,
        }

        resp = http_get(search_url, params=params)
        if resp is None:
            print(f"[Bilibili] 搜索失败 keyword={keyword} page={page}")
            break

        try:
            js = resp.json()
        except json.JSONDecodeError as e:
            print(f"[Bilibili] 解析搜索 JSON 失败 keyword={keyword} page={page}: {e}")
            break

        if js.get("code") != 0:
            print(
                f"[Bilibili] 搜索接口返回错误 keyword={keyword} "
                f"code={js.get('code')} msg={js.get('message')}"
            )
            break

        result_list = js.get("data", {}).get("result", []) or []
        if not result_list:
            print(f"[Bilibili] keyword={keyword} page={page} 无更多结果。")
            break

        print(
            f"[Bilibili] keyword={keyword} page={page} 抓到 {len(result_list)} 个视频，"
            f"累计 {len(all_results) + len(result_list)}/{max_videos}"
        )

        for item in result_list:
            all_results.append(item)
            if len(all_results) >= max_videos:
                break

        if len(result_list) < page_size or len(all_results) >= max_videos:
            break

        page += 1
        time.sleep(BILI_SLEEP_BETWEEN_PAGES)

    return all_results[:max_videos]


def fetch_bilibili_comments_for_video(
    video: Dict,
    *,
    keyword: str,
    meta: Dict[str, str],
    max_comments: int = MAX_COMMENTS_PER_VIDEO,
) -> List[Dict]:
    """
    获取单个视频的热门评论（前 max_comments 条）。

    meta: 来自 CSV 的元信息（category/brand/...）。
    使用 /x/v2/reply 接口，注意 ps 单页最多 20，
    所以这里按页循环请求，最多凑够 max_comments 条。
    """
    aid = video.get("aid")
    bvid = video.get("bvid")
    if not aid:
        return []

    try:
        oid = int(aid)
    except (TypeError, ValueError):
        return []

    reply_url = "https://api.bilibili.com/x/v2/reply"

    # 视频基础信息
    title_raw = video.get("title") or ""
    title = clean_bilibili_title(title_raw)
    author = video.get("author")
    pubdate = video.get("pubdate")
    play = video.get("play")
    danmaku = video.get("video_review")
    reply_count = video.get("review")

    video_url = f"https://www.bilibili.com/video/{bvid}" if bvid else None

    results: List[Dict] = []
    page = 1

    while len(results) < max_comments:
        remaining = max_comments - len(results)
        ps = min(BILI_COMMENT_PAGE_SIZE, remaining)

        params = {
            "type": 1,
            "oid": oid,
            "sort": 2,  # 热门
            "pn": page,
            "ps": ps,
        }

        resp = http_get(reply_url, params=params)
        if resp is None:
            print(f"[Bilibili] 获取评论失败 aid={aid} bvid={bvid} page={page}")
            break

        try:
            js = resp.json()
        except json.JSONDecodeError as e:
            print(f"[Bilibili] 解析评论 JSON 失败 aid={aid} page={page}: {e}")
            break

        if js.get("code") != 0:
            print(
                f"[Bilibili] 评论接口错误 aid={aid} page={page} "
                f"code={js.get('code')} msg={js.get('message')}"
            )
            break

        data = js.get("data") or {}
        replies = data.get("replies") or []
        if not replies:
            break

        for rep in replies:
            content = (rep.get("content") or {}).get("message") or ""
            if not content:
                continue

            member = rep.get("member") or {}
            mid = member.get("mid")
            uname = member.get("uname")

            results.append(
                {
                    "source": "bilibili",
                    "keyword": keyword,
                    # 设备信息（原始字段 + 扩展字段）
                    "category": meta.get("category"),
                    "brand_cn": meta.get("brand_cn"),
                    "brand_en": meta.get("brand_en"),
                    "product_line": meta.get("product_line"),
                    "model_name": meta.get("model_name"),
                    "model_cn": meta.get("model_cn"),
                    "model_en": meta.get("model_en"),
                    # 视频
                    "aid": aid,
                    "bvid": bvid,
                    "video_title": title,
                    "video_title_raw": title_raw,
                    "video_author": author,
                    "video_pubdate": pubdate,
                    "video_play": play,
                    "video_danmaku": danmaku,
                    "video_reply_count": reply_count,
                    "video_url": video_url,
                    # 评论
                    "comment_id": rep.get("rpid"),
                    "comment_member_mid": mid,
                    "comment_member_uname": uname,
                    "comment_message": content,
                    "comment_like": rep.get("like"),
                    "comment_ctime": rep.get("ctime"),
                }
            )

            if len(results) >= max_comments:
                break

        # 如果这一页返回的评论数 < ps，就说明后面没页了
        if len(replies) < ps:
            break

        page += 1
        time.sleep(BILI_SLEEP_BETWEEN_PAGES)

    return results


# ================== 主流程 ==================


def main():
    init_bilibili_headers()

    processed = load_processed_keywords()
    rows = load_keywords(DEVICES_CSV)

    if not rows:
        print("[WARN] 没有读到任何设备关键词，请检查 CSV 文件和 category 设置。")
        return

    print(
        f"[INFO] 读取 {DEVICES_CSV.name} 共 {len(rows)} 行关键词 "
        f"(category in {sorted(TARGET_CATEGORIES)})"
    )

    # 输出文件模式
    file_mode = "w" if RESET_PROCESSED else "a"

    with BILI_OUT.open(file_mode, encoding="utf-8") as f_out:
        for row in rows:
            keyword = (row.get("keywords") or "").strip()
            if not keyword:
                continue

            category = (row.get("category") or "").strip()
            brand_cn = (row.get("brand_cn") or "").strip()
            brand_en = (row.get("brand_en") or "").strip()
            product_line = (row.get("product_line") or "").strip()
            model_name = (row.get("model_name") or "").strip()

            # 新增可选字段
            model_cn = (row.get("model_cn") or "").strip()
            model_en = (row.get("model_en") or "").strip()

            # 如果没填 model_cn / model_en，就自动拼一个
            if not model_cn:
                if model_name:
                    model_cn = f"{brand_cn} {model_name}".strip()
                else:
                    model_cn = brand_cn or ""

            if not model_en:
                if model_name and product_line:
                    model_en = f"{brand_en} {product_line} {model_name}".strip()
                elif model_name:
                    model_en = f"{brand_en} {model_name}".strip()
                else:
                    model_en = brand_en or ""

            # 组装 meta 传给后面
            meta = {
                "category": category,
                "brand_cn": brand_cn,
                "brand_en": brand_en,
                "product_line": product_line,
                "model_name": model_name,
                "model_cn": model_cn,
                "model_en": model_en,
            }

            if (not RESET_PROCESSED) and keyword in processed:
                print(f"[SKIP] 已完成, 跳过 keyword={keyword}")
                continue

            print(
                f"\n=== Keyword: {keyword} "
                f"({category}, {brand_cn}/{brand_en}, {model_cn}/{model_en}) ==="
            )

            # ---- 搜索视频 ----
            videos = search_bilibili_videos_for_keyword(
                keyword, max_videos=MAX_VIDEOS_PER_KEYWORD
            )

            if not videos:
                print(f"[Bilibili] keyword={keyword} 搜索结果为空，记为已完成。")
                append_processed_keyword(keyword)
                processed.add(keyword)
                time.sleep(BILI_SLEEP_BETWEEN_KEYWORDS)
                continue

            total_comments = 0

            for idx, video in enumerate(videos, start=1):
                bvid = video.get("bvid")
                title = clean_bilibili_title(video.get("title") or "")

                print(
                    f"[Bilibili] keyword={keyword} 处理视频 {idx}/{len(videos)} "
                    f"bvid={bvid} title='{title[:40]}'"
                )

                comments = fetch_bilibili_comments_for_video(
                    video,
                    keyword=keyword,
                    meta=meta,
                    max_comments=MAX_COMMENTS_PER_VIDEO,
                )

                for item in comments:
                    f_out.write(json.dumps(item, ensure_ascii=False) + "\n")

                f_out.flush()
                total_comments += len(comments)

                time.sleep(BILI_SLEEP_BETWEEN_VIDEOS)

            print(
                f"[Bilibili] keyword={keyword} 共写入 {total_comments} 条评论 "
                f"(最多 {len(videos)} 视频 × {MAX_COMMENTS_PER_VIDEO} 条/视频)"
            )

            append_processed_keyword(keyword)
            processed.add(keyword)

            time.sleep(BILI_SLEEP_BETWEEN_KEYWORDS)


if __name__ == "__main__":
    main()
