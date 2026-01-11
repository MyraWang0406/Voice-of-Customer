#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能汽车 Reddit 爬虫
基于手机爬虫逻辑，适配汽车品牌和型号
支持爬取帖子和评论
"""

import requests
import pandas as pd
import time
import random
from datetime import datetime
import os
import json
import sys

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

# ⚠️ Reddit 代理设置说明：
# 1. 如果使用本地代理（如 Clash、V2Ray），默认端口通常是 7890
# 2. 如果使用其他代理工具，请修改下面的端口号
# 3. 如果不需要代理，可以设置为 None 或注释掉 PROXIES
PROXIES = {
    "http": "http://127.0.0.1:7890",
    "https": "http://127.0.0.1:7890",
}

# 如果不需要代理，取消下面的注释：
# PROXIES = None

PROGRESS_FILENAME = "cars_reddit_progress.json"
CSV_FILENAME = None

REDDIT_BASE = "https://www.reddit.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/123.0.0.0 Safari/537.36"
}

# Reddit subreddits for cars
TARGET_SUBREDDITS = [
    "TeslaModel3", "TeslaModelY", "TeslaLounge", "teslamotors",
    "electricvehicles", "evs", "BYD", "NIO",
    "Xpeng", "LiAuto", "Zeekr", "Leapmotor",
    "BMW", "Mercedes", "Audi", "Ford",
    "cars", "autos", "whatcarshouldibuy"
]

# =========================
# 工具函数
# =========================

def save_progress(progress: dict):
    """保存进度"""
    try:
        with open(PROGRESS_FILENAME, "w", encoding="utf-8") as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"⚠️ 保存进度失败: {e}")

def init_run():
    """初始化运行"""
    global CSV_FILENAME
    
    progress = {}
    if os.path.exists(PROGRESS_FILENAME):
        try:
            with open(PROGRESS_FILENAME, "r", encoding="utf-8") as f:
                progress = json.load(f)
        except Exception as e:
            print(f"⚠️ 读取进度文件失败，将重新开始: {e}")
            progress = {}
    
    csv_from_progress = progress.get("csv_filename")
    models_state = progress.get("models", {}) or {}
    
    # 判断是否还有模型未完成
    has_incomplete = False
    if models_state:
        for model_key in config.TARGET_MODELS.keys():
            state = models_state.get(model_key)
            if not state or not state.get("completed"):
                has_incomplete = True
                break
    
    if csv_from_progress and os.path.exists(csv_from_progress) and has_incomplete:
        CSV_FILENAME = csv_from_progress
        print(f"🔄 检测到未完成的任务，将继续写入: {CSV_FILENAME}")
        return progress
    
    # 否则开启一个新的任务
    CSV_FILENAME = f"data_cars_reddit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    progress = {
        "csv_filename": CSV_FILENAME,
        "start_time": datetime.now().strftime("%Y%m%d_%H%M%S"),
        "models": {},
        "total_posts": 0,
        "total_comments": 0
    }
    save_progress(progress)
    print(f"🆕 开始新的抓取任务，本次数据将写入: {CSV_FILENAME}")
    return progress

def append_row_to_csv(row: dict):
    """追加数据到 CSV"""
    if CSV_FILENAME is None:
        raise RuntimeError("CSV_FILENAME 尚未初始化，请先调用 init_run()")
    
    df = pd.DataFrame([row])
    file_exists = os.path.exists(CSV_FILENAME)
    df.to_csv(
        CSV_FILENAME,
        mode="a",
        header=not file_exists,
        index=False,
        encoding="utf-8-sig"
    )

def load_seen_ids_from_csv() -> set:
    """从已有 CSV 中读取已抓取的 source_id"""
    seen_ids = set()
    if CSV_FILENAME and os.path.exists(CSV_FILENAME):
        try:
            df_exist = pd.read_csv(CSV_FILENAME, usecols=["source_id"])
            seen_ids = set(df_exist["source_id"].dropna().astype(str).tolist())
            print(f"🔁 已从历史 CSV 加载 {len(seen_ids)} 条 source_id，避免重复。")
        except Exception as e:
            print(f"⚠️ 读取历史 CSV 失败: {e}")
    return seen_ids

def fetch_reddit_posts(subreddit: str, keyword: str = "", limit: int = 25, after: str = None):
    """获取 Reddit 帖子"""
    url = f"{REDDIT_BASE}/r/{subreddit}/search.json"
    params = {
        "q": keyword,
        "restrict_sr": "true",
        "limit": limit,
        "sort": "new",
        "type": "link",
    }
    if after:
        params["after"] = after
    
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params=params,
            proxies=PROXIES,
            timeout=15
        )
        if response.status_code == 200:
            return response.json().get("data", {})
        else:
            print(f"   ⚠️ 请求失败，状态码: {response.status_code}")
            return {}
    except Exception as e:
        print(f"   ❌ 获取 {subreddit} 帖子失败: {e}")
        return {}

def fetch_post_comments(post_permalink: str, limit: int = 50):
    """获取帖子的评论"""
    url = f"{REDDIT_BASE}{post_permalink}.json"
    try:
        response = requests.get(
            url,
            headers=HEADERS,
            proxies=PROXIES,
            timeout=15
        )
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list) and len(data) > 1:
                comments_data = data[1].get("data", {}).get("children", [])
                comments = []
                for item in comments_data:
                    comment_data = item.get("data", {})
                    if comment_data.get("body"):
                        comments.append({
                            "body": comment_data.get("body", ""),
                            "author": comment_data.get("author", ""),
                            "score": comment_data.get("score", 0),
                            "created_utc": comment_data.get("created_utc", 0),
                            "id": comment_data.get("id", ""),
                        })
                return comments[:limit]
        return []
    except Exception as e:
        print(f"      ⚠️ 获取评论失败: {e}")
        return []

def extract_brand_from_text(text: str, model_id: str):
    """从文本中提取品牌"""
    if not config or not hasattr(config, 'BRANDS'):
        return "Other"
    
    text_lower = text.lower()
    for brand_key, brand_name in config.BRANDS.items():
        if brand_key in text_lower or brand_name.lower() in text_lower:
            return brand_name
    return "Other"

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
    print("=" * 60)
    print("智能汽车 Reddit 爬虫（支持帖子和评论）")
    print("=" * 60)
    
    if not config or not hasattr(config, 'TARGET_MODELS'):
        print("❌ 错误：无法加载配置，请检查 config.py")
        return
    
    # 检查代理
    if PROXIES:
        print(f"🌐 代理设置: {PROXIES['http']}")
        print("   如果无法连接，请检查代理是否运行在 7890 端口")
    else:
        print("⚠️ 未设置代理，可能无法访问 Reddit")
    
    progress = init_run()
    models_state = progress.get("models", {})
    seen_ids = load_seen_ids_from_csv()
    
    total_models = len(config.TARGET_MODELS)
    print(f"\n🚀 开始抓取 Reddit，共 {total_models} 个车型...")
    print(f"📁 数据将实时写入: {CSV_FILENAME}\n")
    
    for idx, (model_key, keywords) in enumerate(config.TARGET_MODELS.items(), start=1):
        if not keywords:
            continue
        
        state = models_state.get(model_key, {})
        if state.get("completed"):
            print(f"\n--- 车型: {model_key} 已完成，跳过 ---")
            continue
        
        after_token = state.get("after_token")
        current_page = state.get("current_page", 0)
        search_term = keywords[0]
        
        print(f"\n{'='*60}")
        print(f"车型 {idx}/{total_models}: {model_key} ({search_term})")
        print(f"{'='*60}")
        
        if current_page > 0:
            print(f"   继续从第 {current_page + 1} 页开始")
        
        brand_id = extract_brand_from_model_id(model_key)
        max_pages = 5
        posts_count = 0
        comments_count = 0
        
        while current_page < max_pages:
            try:
                params = {
                    "q": search_term,
                    "limit": 100,
                    "sort": "new",
                    "type": "link",
                    "after": after_token
                }
                
                # 尝试从多个 subreddit 搜索
                found_posts = False
                for subreddit in TARGET_SUBREDDITS[:5]:  # 限制前5个subreddit
                    print(f"   🔍 搜索 r/{subreddit}...")
                    data = fetch_reddit_posts(subreddit, search_term, limit=25, after=after_token)
                    children = data.get("children", [])
                    
                    if not children:
                        continue
                    
                    found_posts = True
                    print(f"   ✅ 找到 {len(children)} 条帖子")
                    
                    for post in children:
                        p = post.get("data", {})
                        title = p.get("title", "") or ""
                        selftext = p.get("selftext", "") or ""
                        full_text = f"{title} {selftext}"
                        
                        # 匹配关键词
                        if not any(kw.lower() in full_text.lower() for kw in keywords):
                            continue
                        
                        post_id = p.get("id")
                        if not post_id:
                            continue
                        
                        source_id = f"reddit_{post_id}"
                        if source_id in seen_ids:
                            continue
                        seen_ids.add(source_id)
                        
                        created_ts = p.get("created_utc")
                        if created_ts:
                            published_str = datetime.fromtimestamp(created_ts).strftime("%Y-%m-%d %H:%M:%S")
                        else:
                            published_str = ""
                        
                        permalink = p.get("permalink", "")
                        
                        # 保存帖子
                        row = {
                            "platform": "reddit",
                            "source_id": source_id,
                            "source_type": "post",
                            "url": f"https://www.reddit.com{permalink}",
                            "brand_id": brand_id,
                            "car_model_id": model_key,
                            "subreddit": subreddit,
                            "title": title,
                            "selftext": selftext,
                            "score": p.get("score", 0),
                            "num_comments": p.get("num_comments", 0),
                            "lang": "en",
                            "published_at": published_str,
                            "raw_text": f"{title}\n{selftext[:500]}",
                            "cleaned_text": title,
                            "data_type": "post",
                            "created_at": datetime.now().isoformat(timespec="seconds"),
                        }
                        append_row_to_csv(row)
                        posts_count += 1
                        progress["total_posts"] += 1
                        
                        print(f"      ✅ 帖子: {title[:50]}... | 评论数: {p.get('num_comments', 0)}")
                        
                        # 获取评论
                        if permalink and p.get("num_comments", 0) > 0:
                            comments = fetch_post_comments(permalink, limit=50)
                            for comment in comments:
                                comment_source_id = f"{source_id}_comment_{comment['id']}"
                                if comment_source_id in seen_ids:
                                    continue
                                seen_ids.add(comment_source_id)
                                
                                comment_created_ts = comment.get("created_utc", 0)
                                if comment_created_ts:
                                    comment_published = datetime.fromtimestamp(comment_created_ts).strftime("%Y-%m-%d %H:%M:%S")
                                else:
                                    comment_published = ""
                                
                                comment_row = {
                                    "platform": "reddit",
                                    "source_id": comment_source_id,
                                    "source_type": "comment",
                                    "url": f"https://www.reddit.com{permalink}",
                                    "brand_id": brand_id,
                                    "car_model_id": model_key,
                                    "subreddit": subreddit,
                                    "title": "",
                                    "selftext": comment["body"],
                                    "score": comment.get("score", 0),
                                    "num_comments": 0,
                                    "lang": "en",
                                    "published_at": comment_published,
                                    "raw_text": comment["body"],
                                    "cleaned_text": comment["body"],
                                    "data_type": "comment",
                                    "comment_author": comment.get("author", ""),
                                    "created_at": datetime.now().isoformat(timespec="seconds"),
                                }
                                append_row_to_csv(comment_row)
                                comments_count += 1
                                progress["total_comments"] += 1
                            
                            if comments:
                                print(f"         💬 已抓取 {len(comments)} 条评论")
                        
                        time.sleep(random.uniform(0.5, 1.0))
                    
                    # 只从第一个找到的subreddit获取after_token
                    after_token = data.get("after")
                    break
                
                if not found_posts:
                    print(f"   ⚠️ 第 {current_page + 1} 页无数据，停止翻页")
                    models_state[model_key] = {
                        "after_token": None,
                        "current_page": current_page,
                        "completed": True,
                    }
                    progress["models"] = models_state
                    save_progress(progress)
                    break
                
                if not after_token:
                    print("   没有更多页面了")
                    models_state[model_key] = {
                        "after_token": None,
                        "current_page": current_page,
                        "completed": True,
                    }
                    progress["models"] = models_state
                    save_progress(progress)
                    break
                
                current_page += 1
                models_state[model_key] = {
                    "after_token": after_token,
                    "current_page": current_page,
                    "completed": False,
                }
                progress["models"] = models_state
                save_progress(progress)
                
                print(f"   📊 本车型进度: {posts_count} 帖子, {comments_count} 评论")
                time.sleep(random.uniform(2, 4))
                
            except Exception as e:
                print(f"❌ 抓取出错: {e}")
                break
        
        models_state[model_key] = {
            "after_token": after_token,
            "current_page": current_page,
            "completed": True,
        }
        progress["models"] = models_state
        save_progress(progress)
        
        print(f"\n   ✅ 车型 {model_key} 完成: {posts_count} 帖子, {comments_count} 评论")
    
    print("\n" + "=" * 60)
    print(f"✅ Reddit 抓取完成！")
    print(f"   总帖子数: {progress['total_posts']}")
    print(f"   总评论数: {progress['total_comments']}")
    print(f"   CSV 文件: {CSV_FILENAME}")
    print("=" * 60)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 手动中止抓取，进度和已抓取数据已经保存。")