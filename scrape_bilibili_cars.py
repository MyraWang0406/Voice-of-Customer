"""
scrape_bilibili_cars.py
使用 B 站 Web API（搜索接口 + 评论接口），
按 smart_cars_keywords.csv 里的关键词抓视频 + 热门评论，实时写入 jsonl，并支持断点续跑。
"""

import csv
import json
import time
import hashlib
import urllib.parse
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import requests
from requests.exceptions import RequestException

# ===== 路径配置 =====

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

CARS_KEYWORDS_CSV = DATA_DIR / "smart_cars_keywords.csv"

COOKIE_FILE = BASE_DIR / "bilibili_cookie.txt"

BILIBILI_OUT = OUTPUT_DIR / "bilibili_cars_comments.jsonl"
PROCESSED_FILE = OUTPUT_DIR / "bilibili_cars_processed_keywords.txt"

# ===== 爬取配置 =====

# 每个 keyword 最多取多少个视频
BILI_LIMIT_VIDEOS = 50
# 每个视频最多取多少条一级评论
BILI_LIMIT_COMMENTS = 30

# 请求节奏（注意别太猛）
BILI_SLEEP_BETWEEN_VIDEOS = 2.0
BILI_SLEEP_BETWEEN_KEYWORDS = 2.0
BILI_SLEEP_BETWEEN_PAGES = 1.0

# HTTP 重试配置
HTTP_RETRIES = 3
HTTP_TIMEOUT = 15
HTTP_BACKOFF = 2.0

# 是否重置进度，从头重跑并覆盖输出文件
RESET_PROCESSED = False

# ===== 全局运行时变量 =====
SESSION = requests.Session()
BILIBILI_COOKIE: Optional[str] = None
BILIBILI_HEADERS: Dict[str, str] = {}
WBI_IMG_KEY: Optional[str] = None
WBI_SUB_KEY: Optional[str] = None

# Wbi 混淆表（固定常量）
MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35,
    27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13,
    37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4,
    22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 52,
]


# ===== 基础工具函数 =====


def load_car_keywords(csv_path: Path) -> List[Dict[str, str]]:
    """读取 smart_cars_keywords.csv，返回每行的 dict。"""
    items: List[Dict[str, str]] = []
    if not csv_path.exists():
        print(f"[WARN] 关键词 CSV 不存在: {csv_path}")
        return items

    with csv_path.open(encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            kw = (row.get("keywords") or "").strip()
            if not kw:
                continue
            items.append(row)
    print(f"[INFO] 读取 {csv_path.name} 共 {len(items)} 行车型关键词")
    return items


def load_processed_keywords() -> Set[str]:
    """读取已经完成的 keyword 集合。"""
    if RESET_PROCESSED:
        print("[INFO] 本次忽略进度文件（RESET_PROCESSED=True），视为首次跑。")
        return set()

    if not PROCESSED_FILE.exists():
        print("[INFO] 未找到已完成进度文件，将从头开始。")
        return set()

    processed: Set[str] = set()
    with PROCESSED_FILE.open(encoding="utf-8") as f:
        for line in f:
            kw = line.strip()
            if kw:
                processed.add(kw)
    print(f"[INFO] 读取 {PROCESSED_FILE.name} 共 {len(processed)} 个已完成 keyword，将跳过它们。")
    return processed


def append_processed_keyword(keyword: str) -> None:
    """记录一个已完成的 keyword。"""
    with PROCESSED_FILE.open("a", encoding="utf-8") as f:
        f.write(keyword + "\n")


def sanitize_cookie_value(raw: str) -> str:
    """
    清洗 cookie 字符串：
    - 去掉前后空白
    - 合并换行
    - 去掉开头的 'cookie:' / 'Cookie:' / 'Cookie=' 等前缀
    - 去掉非法控制字符
    """
    if not raw:
        return ""

    # 合并多行
    v = "".join(raw.splitlines()).strip()

    lower = v.lower()
    if lower.startswith("cookie:"):
        v = v.split(":", 1)[1].strip()
    elif lower.startswith("cookie="):
        v = v.split("=", 1)[1].strip()

    # 只保留 ASCII 可打印字符（空格~波浪线）
    cleaned_chars = []
    for ch in v:
        code = ord(ch)
        if 32 <= code <= 126:
            cleaned_chars.append(ch)
    return "".join(cleaned_chars)


def load_bilibili_cookie() -> str:
    """从 bilibili_cookie.txt 加载并清洗 cookie。"""
    if not COOKIE_FILE.exists():
        raise RuntimeError(
            f"找不到 {COOKIE_FILE.name}。请在项目根目录新建该文件，"
            f"内容为浏览器里复制出来的整行 Cookie 值（不要带 'Cookie:' 前缀）。"
        )
    raw = COOKIE_FILE.read_text(encoding="utf-8")
    cookie = sanitize_cookie_value(raw)
    if not cookie:
        raise RuntimeError("bilibili_cookie.txt 为空，或清洗后为空，请重新粘贴 Cookie。")
    return cookie


def init_bilibili_session() -> None:
    """初始化全局 SESSION / COOKIE / HEADERS。"""
    global BILIBILI_COOKIE, BILIBILI_HEADERS

    BILIBILI_COOKIE = load_bilibili_cookie()
    BILIBILI_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36"
        ),
        "Referer": "https://www.bilibili.com/",
        "Origin": "https://www.bilibili.com",
        "Cookie": BILIBILI_COOKIE,
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
        "Connection": "keep-alive",
    }
    print("[INFO] 已加载 bilibili_cookie.txt 并初始化请求头。")


def http_get_bilibili(
    url: str,
    *,
    params: Optional[dict] = None,
    retries: int = HTTP_RETRIES,
    timeout: int = HTTP_TIMEOUT,
    backoff: float = HTTP_BACKOFF,
) -> Optional[requests.Response]:
    """带重试的 GET 请求，专门给 B 站用。"""
    last_exc: Optional[Exception] = None
    for attempt in range(1, retries + 1):
        try:
            resp = SESSION.get(
                url,
                params=params,
                headers=BILIBILI_HEADERS,
                timeout=timeout,
            )
            if resp.status_code == 200:
                return resp

            print(
                f"[HTTP] {url} 状态码 {resp.status_code}, "
                f"尝试 {attempt}/{retries}，将在 {backoff * attempt:.1f}s 后重试。"
            )
        except RequestException as e:
            last_exc = e
            print(
                f"[HTTP] 请求异常: {url} -> {e} "
                f"(尝试 {attempt}/{retries}，将在 {backoff * attempt:.1f}s 后重试)"
            )

        time.sleep(backoff * attempt)

    print(f"[HTTP] 放弃请求: {url}")
    if last_exc:
        print(f"[HTTP] 最后一次异常: {last_exc}")
    return None


# ===== Wbi 签名相关 =====


def gen_mixin_key(orig: str) -> str:
    """根据官方的混淆表生成 mixin_key。"""
    return "".join(orig[i] for i in MIXIN_KEY_ENC_TAB)[:32]


def refresh_wbi_keys() -> Tuple[str, str]:
    """
    调 B 站 nav 接口拿 wbi_img 的 img_url/sub_url，从中解析出 img_key 和 sub_key。
    这两个 key 拼起来再经过混淆表得到 mixin_key，用于后续签名。
    """
    nav_url = "https://api.bilibili.com/x/web-interface/nav"
    resp = http_get_bilibili(nav_url)
    if resp is None:
        raise RuntimeError("获取 Wbi key 失败（nav 接口请求失败）")

    js = resp.json()
    data = js.get("data") or {}
    wbi_img = data.get("wbi_img") or {}
    img_url = wbi_img.get("img_url") or ""
    sub_url = wbi_img.get("sub_url") or ""
    if not img_url or not sub_url:
        raise RuntimeError("nav 接口返回的 wbi_img 为空，无法解析 Wbi key。")

    img_key = img_url.rsplit("/", 1)[-1].split(".")[0]
    sub_key = sub_url.rsplit("/", 1)[-1].split(".")[0]
    return img_key, sub_key


def wbi_sign_params(params: Dict[str, object]) -> Dict[str, object]:
    """
    给传入的 params 添加 wts / w_rid 字段，返回新的 dict。
    如果 WBI key 没拿到，就原样返回（会有风控风险）。
    """
    global WBI_IMG_KEY, WBI_SUB_KEY

    if not WBI_IMG_KEY or not WBI_SUB_KEY:
        # 尝试一次刷新
        try:
            WBI_IMG_KEY, WBI_SUB_KEY = refresh_wbi_keys()
            print("[INFO] 已获取 Wbi key，将对后续请求做签名。")
        except Exception as e:
            print(f"[WARN] 获取 Wbi key 失败，将暂时不做 Wbi 签名（可能被 403）：{e}")
            return params

    mixin_key = gen_mixin_key(WBI_IMG_KEY + WBI_SUB_KEY)

    # 复制一份，避免修改调用方
    new_params: Dict[str, object] = dict(params)
    new_params["wts"] = int(time.time())

    # 过滤 value 里的某些特殊字符，再按 key 排序
    def _filter_val(v: object) -> str:
        s = str(v)
        # 官方建议去掉 "!'()*"
        return "".join(ch for ch in s if ch not in "!'()*")

    items = sorted((k, _filter_val(v)) for k, v in new_params.items())
    query = urllib.parse.urlencode(items, quote_via=urllib.parse.quote, safe="~")
    wbi_str = query + mixin_key
    w_rid = hashlib.md5(wbi_str.encode("utf-8")).hexdigest()
    new_params["w_rid"] = w_rid
    return new_params


# ===== B 站搜索 + 评论抓取 =====


def search_bilibili_videos_for_keyword(keyword: str, limit_videos: int) -> List[Dict]:
    """
    使用分类搜索接口，按 keyword 搜索视频。
    返回包含若干视频信息的列表，每个元素是原始 JSON 中的一个视频 dict。
    """
    url = "https://api.bilibili.com/x/web-interface/wbi/search/type"

    page = 1
    all_videos: List[Dict] = []
    seen_bvid: Set[str] = set()

    while len(all_videos) < limit_videos:
        raw_params = {
            "search_type": "video",
            "keyword": keyword,
            "page": page,
            "page_size": 20,  # 接口固定最多 20
            "order": "totalrank",  # 综合排序
        }
        params = wbi_sign_params(raw_params)

        resp = http_get_bilibili(url, params=params)
        if resp is None:
            break

        try:
            js = resp.json()
        except json.JSONDecodeError as e:
            print(f"[Bilibili] 解析搜索结果 JSON 失败 keyword={keyword}, page={page}: {e}")
            break

        if js.get("code") != 0:
            print(
                f"[Bilibili] 搜索接口返回错误 code={js.get('code')} "
                f"msg={js.get('message')} keyword={keyword}, page={page}"
            )
            break

        data = js.get("data") or {}
        videos = data.get("result") or []
        if not videos:
            break

        for v in videos:
            bvid = v.get("bvid") or ""
            if not bvid or bvid in seen_bvid:
                continue
            seen_bvid.add(bvid)
            all_videos.append(v)
            if len(all_videos) >= limit_videos:
                break

        print(
            f"[Bilibili] keyword={keyword} page={page} 抓到 {len(videos)} 个视频，"
            f"累计 {len(all_videos)}/{limit_videos}"
        )

        page += 1
        time.sleep(BILI_SLEEP_BETWEEN_PAGES)

    return all_videos


def fetch_bilibili_comments_for_video(
    video: Dict,
    meta: Dict[str, str],
    limit_comments: int,
) -> List[Dict]:
    """
    调评论接口，获取某个视频的前 limit_comments 条一级评论。
    meta 里放的是车型信息和 keyword，会 merge 到最终记录里。
    """
    # 评论接口：oid=aid, type=1
    oid = video.get("aid")
    if not oid:
        return []

    try:
        oid_int = int(oid)
    except (TypeError, ValueError):
        return []

    url = "https://api.bilibili.com/x/v2/reply/wbi/main"

    raw_params = {
        "type": 1,
        "oid": oid_int,
        "ps": min(limit_comments, 30),  # 每次最多 30
        "pn": 1,
        "mode": 3,  # 按热度
        "plat": 1,
    }
    params = wbi_sign_params(raw_params)

    resp = http_get_bilibili(url, params=params)
    if resp is None:
        return []

    try:
        js = resp.json()
    except json.JSONDecodeError as e:
        print(f"[Bilibili] 解析评论 JSON 失败 oid={oid_int}: {e}")
        return []

    if js.get("code") != 0:
        print(
            f"[Bilibili] 评论接口返回错误 code={js.get('code')} "
            f"msg={js.get('message')} oid={oid_int}"
        )
        return []

    data = js.get("data") or {}
    replies = data.get("replies") or []
    if not replies:
        return []

    results: List[Dict] = []
    count = 0

    for r in replies:
        content = (r.get("content") or {}).get("message") or ""
        if not content:
            continue

        member = r.get("member") or {}
        uname = member.get("uname")
        mid = member.get("mid")

        info = {
            "source": "bilibili",
            "platform": "bilibili",
            "keyword": meta.get("keyword"),
            "category": meta.get("category"),
            "brand_cn": meta.get("brand_cn"),
            "brand_en": meta.get("brand_en"),
            "model_cn": meta.get("model_cn"),
            "model_en": meta.get("model_en"),
            # 视频信息
            "video_aid": oid_int,
            "video_bvid": video.get("bvid"),
            "video_title": video.get("title"),
            "video_desc": video.get("description"),
            "video_pubdate": video.get("pubdate"),
            "video_url": f"https://www.bilibili.com/video/{video.get('bvid')}",
            "video_author": video.get("author"),
            # 评论信息
            "comment_id": r.get("rpid"),
            "comment_time": r.get("ctime"),
            "comment_like": r.get("like"),
            "comment_reply_count": r.get("rcount"),
            "comment_member_mid": mid,
            "comment_member_name": uname,
            "comment_message": content,
        }
        results.append(info)
        count += 1
        if count >= limit_comments:
            break

    return results


# ===== 主流程 =====


def main() -> None:
    init_bilibili_session()

    keywords_rows = load_car_keywords(CARS_KEYWORDS_CSV)
    if not keywords_rows:
        print("[WARN] 没有读到任何车型关键词，请先准备 smart_cars_keywords.csv。")
        return

    processed = load_processed_keywords()

    # 输出文件模式：重跑则覆盖，否则追加
    file_mode = "w" if RESET_PROCESSED else "a"
    with BILIBILI_OUT.open(file_mode, encoding="utf-8") as fout:
        for row in keywords_rows:
            keyword = (row.get("keywords") or "").strip()
            if not keyword:
                continue

            category = (row.get("category") or "").strip()
            brand_cn = (row.get("brand_cn") or "").strip()
            brand_en = (row.get("brand_en") or "").strip()
            model_cn = (row.get("model_cn") or "").strip()
            model_en = (row.get("model_en") or "").strip()

            if (not RESET_PROCESSED) and keyword in processed:
                print(f"[SKIP] 已完成，跳过 keyword={keyword}")
                continue

            print(
                f"\n=== Keyword: {keyword} "
                f"({category}, {brand_cn}/{brand_en}, {model_cn}/{model_en}) ==="
            )

            meta = {
                "keyword": keyword,
                "category": category,
                "brand_cn": brand_cn,
                "brand_en": brand_en,
                "model_cn": model_cn,
                "model_en": model_en,
            }

            # 1) 搜索视频
            print(f"[Bilibili] 开始搜索 keyword={keyword}")
            videos = search_bilibili_videos_for_keyword(keyword, BILI_LIMIT_VIDEOS)
            print(
                f"[Bilibili] 搜索结束 keyword={keyword}, 得到 {len(videos)} 个视频"
            )

            total_comments_this_keyword = 0

            # 2) 遍历视频抓评论
            for idx, video in enumerate(videos, start=1):
                bvid = video.get("bvid")
                title = video.get("title")
                print(
                    f"[Bilibili] keyword={keyword} 处理视频 {idx}/{len(videos)} "
                    f"bvid={bvid} title={title!r}"
                )

                comments = fetch_bilibili_comments_for_video(
                    video, meta=meta, limit_comments=BILI_LIMIT_COMMENTS
                )

                for item in comments:
                    fout.write(json.dumps(item, ensure_ascii=False) + "\n")
                fout.flush()

                total_comments_this_keyword += len(comments)
                print(
                    f"[Bilibili] keyword={keyword} 当前视频写入 {len(comments)} 条评论，"
                    f"累计 {total_comments_this_keyword} 条"
                )

                time.sleep(BILI_SLEEP_BETWEEN_VIDEOS)

            print(
                f"[Bilibili] keyword={keyword} 共写入 {total_comments_this_keyword} 条评论 "
                f"到 {BILIBILI_OUT}"
            )

            append_processed_keyword(keyword)
            processed.add(keyword)

            time.sleep(BILI_SLEEP_BETWEEN_KEYWORDS)


if __name__ == "__main__":
    main()
