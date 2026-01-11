#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能汽车 Bilibili 爬虫
基于手机爬虫逻辑，适配汽车品牌和型号
"""

import os
import time
import random
import re
from datetime import datetime
import sys

import requests
import pandas as pd

# 导入配置
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
try:
    import config
except ImportError:
    print("⚠️ 警告：无法导入 config，使用默认配置")
    config = None

# =========================
# 配置
# =========================

CSV_FILENAME = "data_cars_bilibili.csv"
MAX_VIDEOS_PER_MODEL = 30
MAX_COMMENTS_PER_VIDEO = 30

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36",
    "Referer": "https://www.bilibili.com/",
}

# Cookie（需要从浏览器复制，参考手机爬虫的格式）
BILIBILI_COOKIE = (
    "buvid3=E54C5C3E-34CE-6589-F291-1E87D29ADA1C78565infoc; "
    "b_nut=1761991378; "
    "_uuid=B5F9B51E-2B8F-C864-C110D-383B7B54D91878732infoc; "
    "buvid4=1F47CC32-7D41-C0B7-7FAF-150B90752AE384516-025091713-rg7yQ7yLrLbcurM5AIF+4A%3D%3D; "
    "_qimei_h38=2db8b8471eb66be941c165e202000000319911; "
    "buvid_fp=2f6ffa80b2200256653f45a9670b4aeb; "
    "DedeUserID=38638790; "
    "DedeUserID__ckMd5=ecf9c0bc13c38c69; "
    "theme-tip-show=SHOWED; "
    "_qimei_fingerprint=00096d1b8d06a27f7e9b06e3c4bb8d3a; "
    "_qimei_uuid42=19b0112040510042a575672dfccaf976571954ae62; "
    "_qimei_i_3=76fe5d81c35e04d3c591fd380a8222e0a1eaf7f6115b06d0b6de7d0c239a296b676466943989e2b4ae86; "
    "PVID=1; "
    "LIVE_BUVID=AUTO8017619914584152; "
    "CURRENT_QUALITY=0; "
    "rpdid=|(J~R~JJ))YY0J'u~YR~R|mJl; "
    "bp_t_offset_38638790=1142042764762939392; "
    "b_lsid=4491010A8D_19B0260A3C4; "
    "bsource=search_google; "
    "CURRENT_FNVAL=2000; "
    "_qimei_i_1=23ca6d80c1085889c993f9310ed675e6a5bbadf513080284b1da2a582493206c616337963980ebddd7b0d8e0; "
    "bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3NjU1MzA2NDgsImlhdCI6MTc2NTI3MTM4OCwicGx0IjotMX0.O8Bn2HD-OFHvwoDspHvPHw4HZ-ZiEKtYScVdD7dOdtg; "
    "bili_ticket_expires=1765530588; "
    "SESSDATA=0071170d%2C1780823448%2Cf65d6%2Ac2CjCuZ0zmBYDsiq8dt2kgALJbHFkwexnAEStacHcrPE84T5NExTmfAFw-QZN1_B6TCMUSVlJiSHF1VHpWejVjckNQV1hpVjg3Ti16N0huZFZzRlR4aUhOTFhYYmlDQTFlVXF5SzhTc0MtYnpBd3FVMXFYY1RBMGlYc1VpWk5CMi1uOHNRZDl2SlZRIIEC; "
    "bili_jct=7d0a19d44a752b6d8d1388b647661f92; "
    "sid=7e1ynwlo; "
    "home_feed_column=4; "
    "browser_resolution=839-695"
)

if BILIBILI_COOKIE:
    HEADERS["Cookie"] = BILIBILI_COOKIE

# API 地址
SEARCH_API = "https://api.bilibili.com/x/web-interface/search/type"
VIEW_API = "https://api.bilibili.com/x/web-interface/view"
REPLY_API = "https://api.bilibili.com/x/v2/reply/main"

# BV 号正则
BVID_RE = re.compile(r"BV[0-9A-Za-z]{10}")

# =========================
# 进度统计
# =========================

SEEN_VIDEO_URLS = set()
VIDEOS_DONE_PER_MODEL = {}
total_videos = 0
total_comments = 0
current_model_index = 0
total_models = 0

def print_progress():
    """打印当前进度"""
    global current_model_index, total_models, total_videos, total_comments
    if total_models > 0:
        progress_pct = (current_model_index / total_models) * 100
        print(f"\n📊 进度: {current_model_index}/{total_models} 车型 ({progress_pct:.1f}%) | "
              f"视频: {total_videos} | 评论: {total_comments}")

# =========================
# 工具函数
# =========================

def append_row_to_csv(row: dict):
    """追加数据到 CSV"""
    df = pd.DataFrame([row])
    file_exists = os.path.exists(CSV_FILENAME)
    df.to_csv(
        CSV_FILENAME,
        mode="a",
        header=not file_exists,
        index=False,
        encoding="utf-8-sig"
    )

def load_existing_progress():
    """从历史 CSV 恢复进度"""
    global SEEN_VIDEO_URLS, VIDEOS_DONE_PER_MODEL
    
    if not os.path.exists(CSV_FILENAME):
        print(f"📁 未发现历史文件，将从头开始抓取并写入 {CSV_FILENAME}")
        return
    
    try:
        df = pd.read_csv(CSV_FILENAME)
        if "url" in df.columns and "data_type" in df.columns:
            video_df = df[df["data_type"] == "video"].copy()
            SEEN_VIDEO_URLS = set(video_df["url"].dropna().unique())
            
            if "car_model_id" in video_df.columns:
                VIDEOS_DONE_PER_MODEL = (
                    video_df.groupby("car_model_id")["url"]
                    .nunique()
                    .to_dict()
                )
            print(f"   🔁 已有视频 {len(SEEN_VIDEO_URLS)} 条，"
                  f"{len(VIDEOS_DONE_PER_MODEL)} 个车型有历史记录。")
    except Exception as e:
        print(f"⚠️ 读取历史 CSV 失败: {e}")

def get_json(url: str, params: dict = None, sleep_range=(0.3, 0.8)):
    """简易 GET JSON（用于 B 站 API）"""
    for i in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, params=params, timeout=15)
            if resp.status_code == 200:
                time.sleep(random.uniform(*sleep_range))
                return resp.json()
            elif resp.status_code == 412:
                print(f"   ⚠️ API 返回 412 (需要Cookie或验证)，跳过")
                return None
            else:
                print(f"   ⚠️ API 返回 {resp.status_code}")
        except Exception as e:
            print(f"   ⚠️ API 出错: {e}")
        time.sleep(1.0 + i)
    return None

def parse_play_count(text: str) -> int:
    """把 B 站的播放量字符串转成整数"""
    if text is None:
        return 0
    if isinstance(text, (int, float)):
        return int(text)
    text = str(text).strip()
    try:
        if text.endswith("万"):
            return int(float(text[:-1]) * 10000)
        if text.endswith("亿"):
            return int(float(text[:-1]) * 100000000)
        return int("".join(ch for ch in text if ch.isdigit()))
    except Exception:
        return 0

TAG_RE = re.compile(r"<.*?>")

def strip_html_tags(s: str) -> str:
    if not s:
        return ""
    return TAG_RE.sub("", s)

def search_bilibili_videos(search_kw: str, page_no: int):
    """搜索 Bilibili 视频"""
    params = {
        "search_type": "video",
        "keyword": search_kw,
        "page": page_no,
    }
    
    data = get_json(SEARCH_API, params=params)
    if not data or data.get("code") != 0:
        return []
    
    d = data.get("data") or {}
    results_raw = d.get("result") or []
    
    results = []
    for item in results_raw:
        title_html = item.get("title") or ""
        title = strip_html_tags(title_html).strip()
        url = item.get("arcurl") or ""
        bvid = item.get("bvid") or ""
        
        if not url and bvid:
            url = f"https://www.bilibili.com/video/{bvid}"
        
        if not url or not title:
            continue
        
        up_name = (item.get("author") or "").strip()
        play_raw = item.get("play")
        play_str = str(play_raw) if play_raw is not None else ""
        
        pub_ts = item.get("pubtime") or item.get("pubdate")
        if isinstance(pub_ts, (int, float)) and pub_ts > 0:
            try:
                pubtime_str = datetime.fromtimestamp(pub_ts).strftime("%Y-%m-%d %H:%M:%S")
            except Exception:
                pubtime_str = ""
        else:
            pubtime_str = ""
        
        results.append({
            "title": title,
            "url": url,
            "bvid": bvid,
            "up_name": up_name,
            "play_str": play_str,
            "pubtime_str": pubtime_str,
        })
    
    return results

def extract_bvid(url: str):
    """从视频 URL 中抽出 BV 号"""
    if not url:
        return None
    m = BVID_RE.search(url)
    if m:
        return m.group(0)
    return None

def fetch_aid_from_bvid(bvid: str):
    """通过 bvid 调用 view 接口拿 aid"""
    params = {"bvid": bvid}
    data = get_json(VIEW_API, params=params)
    if not data or data.get("code") != 0:
        return None
    try:
        return int(data["data"]["aid"])
    except Exception:
        return None

def fetch_comments_by_api(bvid: str, max_comments: int = 30):
    """调用 B 站评论 API，按"热度"拿前 max_comments 条评论"""
    aid = fetch_aid_from_bvid(bvid)
    if not aid:
        return []
    
    comments = []
    page_no = 1
    page_size = 30
    
    while True:
        if max_comments is not None and len(comments) >= max_comments:
            break
        
        params = {
            "type": 1,
            "oid": aid,
            "mode": 3,
            "ps": page_size,
            "pn": page_no,
        }
        
        data = get_json(REPLY_API, params=params, sleep_range=(0.3, 0.7))
        if not data or data.get("code") != 0:
            break
        
        d = data.get("data") or {}
        replies = d.get("replies") or []
        if not replies:
            break
        
        for rep in replies:
            if max_comments is not None and len(comments) >= max_comments:
                break
            
            content = ((rep.get("content") or {}).get("message") or "").strip()
            if not content:
                continue
            
            member = rep.get("member") or {}
            uname = (member.get("uname") or "").strip()
            like = int(rep.get("like") or 0)
            ctime = int(rep.get("ctime") or 0)
            try:
                comment_time = datetime.fromtimestamp(ctime).isoformat(timespec="seconds")
            except Exception:
                comment_time = ""
            
            comments.append({
                "author": uname,
                "comment_time": comment_time,
                "comment_like": like,
                "content": content,
            })
        
        if len(replies) < page_size:
            break
        
        page_no += 1
    
    return comments

def extract_brand_from_model_id(model_id: str):
    """从 model_id 中提取品牌"""
    if not config or not hasattr(config, 'BRANDS'):
        return "Other"
    
    model_lower = model_id.lower()
    for brand_key, brand_name in config.BRANDS.items():
        if brand_key in model_lower:
            return brand_name
    return "Other"

def main():
    """主函数"""
    global total_videos, total_comments, current_model_index, total_models
    
    print("=" * 60)
    print("智能汽车 Bilibili 爬虫")
    print("=" * 60)
    
    if not config or not hasattr(config, 'TARGET_MODELS'):
        print("❌ 错误：无法加载配置，请检查 config.py")
        return
    
    if not BILIBILI_COOKIE:
        print("⚠️ 警告：未设置 BILIBILI_COOKIE，可能无法获取完整数据")
        print("   请从浏览器 DevTools 复制 Cookie 到脚本中")
        print("   注意：没有Cookie可能遇到412错误，建议先设置Cookie\n")
    
    load_existing_progress()
    
    total_models = len(config.TARGET_MODELS)
    print(f"\n🚀 开始抓取，共 {total_models} 个车型")
    print(f"📁 数据会实时写入: {CSV_FILENAME}\n")
    
    for idx, (model_key, keywords) in enumerate(config.TARGET_MODELS.items(), start=1):
        if not keywords:
            continue
        
        current_model_index = idx
        search_kw = keywords[0]
        videos_this_model = int(VIDEOS_DONE_PER_MODEL.get(model_key, 0))
        
        print(f"\n{'='*60}")
        print(f"车型 {idx}/{total_models}: {model_key} ({search_kw})")
        print(f"{'='*60}")
        print(f"   历史已抓 {videos_this_model} 个视频，本轮上限 {MAX_VIDEOS_PER_MODEL} 个")
        
        if videos_this_model >= MAX_VIDEOS_PER_MODEL:
            print(f"   ⛔ 该车型历史视频数已达上限，跳过")
            print_progress()
            continue
        
        brand_id = extract_brand_from_model_id(model_key)
        page_no = 1
        
        while videos_this_model < MAX_VIDEOS_PER_MODEL:
            videos = search_bilibili_videos(search_kw, page_no)
            if not videos:
                print(f"   ⛔ 第 {page_no} 页无搜索结果，结束该车型")
                break
            
            print(f"   ✅ 第 {page_no} 页共 {len(videos)} 条搜索结果")
            
            for vid in videos:
                if videos_this_model >= MAX_VIDEOS_PER_MODEL:
                    break
                
                url = vid["url"]
                
                if url in SEEN_VIDEO_URLS:
                    continue
                SEEN_VIDEO_URLS.add(url)
                
                title = vid["title"]
                play_count = parse_play_count(vid["play_str"])
                source_id = f"bilibili_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"
                
                base_row = {
                    "platform": "bilibili",
                    "source_id": source_id,
                    "url": url,
                    "car_model_id": model_key,
                    "brand_id": brand_id,
                    "data_type": "video",
                    "raw_text": f"[UP: {vid['up_name'] or '未知'}][播放: {vid['play_str'] or '无'}]"
                                f"[时间: {vid['pubtime_str'] or '无'}] {title}",
                    "cleaned_text": title,
                    "search_kw": search_kw,
                    "up_name": vid["up_name"],
                    "play_str": vid["play_str"],
                    "play_count": play_count,
                    "pubtime_str": vid["pubtime_str"],
                    "created_at": datetime.now().isoformat(timespec="seconds"),
                }
                
                print(f"   🎬 视频: {title[:50]}... | UP: {vid['up_name'] or '未知'} | 播放: {vid['play_str'] or '无'}")
                
                bvid = vid.get("bvid") or extract_bvid(url)
                comment_rows = []
                if bvid:
                    comments = fetch_comments_by_api(bvid, MAX_COMMENTS_PER_VIDEO)
                    for c_idx, c in enumerate(comments):
                        row = {
                            **base_row,
                            "source_id": f"{source_id}_c{c_idx}",
                            "data_type": "comment",
                            "raw_text": f"[评论] {c['content']}",
                            "cleaned_text": c["content"],
                            "comment_author": c["author"],
                            "comment_time": c["comment_time"],
                            "comment_like": c["comment_like"],
                        }
                        comment_rows.append(row)
                
                append_row_to_csv(base_row)
                total_videos += 1
                videos_this_model += 1
                
                for cr in comment_rows:
                    append_row_to_csv(cr)
                    total_comments += 1
                
                print(f"      ✅ 已写入视频 1 条，评论 {len(comment_rows)} 条，"
                      f"本车型累计视频 {videos_this_model} 条")
                
                time.sleep(random.uniform(0.5, 1.0))
            
            page_no += 1
            time.sleep(random.uniform(0.8, 1.5))
        
        print_progress()
    
    print(f"\n{'='*60}")
    print(f"✅ 抓取结束！")
    print(f"   总视频数: {total_videos}")
    print(f"   总评论数: {total_comments}")
    print(f"   CSV 文件: {CSV_FILENAME}")
    print(f"{'='*60}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 手动中止抓取，进度和已抓取数据已经保存。")