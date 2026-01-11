#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扫地机器人 Reddit 爬虫
基于手机爬虫逻辑，适配机器人品牌和型号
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

PROXIES = {
    "http": "http://127.0.0.1:7890",
    "https": "http://127.0.0.1:7890",
}

PROGRESS_FILENAME = "robots_reddit_progress.json"
CSV_FILENAME = None

REDDIT_BASE = "https://www.reddit.com"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}

# Reddit subreddits for robots
TARGET_SUBREDDITS = [
    "Roomba", "robots", "homeautomation",
    "smarthome", "homeassistant"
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
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    CSV_FILENAME = f"data_robots_reddit_{timestamp}.csv"
    
    progress = {
        "csv_filename": CSV_FILENAME,
        "start_time": timestamp,
        "models": {},
        "total_posts": 0
    }
    
    save_progress(progress)
    print(f"✅ 初始化完成，CSV 文件：{CSV_FILENAME}")
    return progress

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

def fetch_reddit_posts(subreddit: str, keyword: str = "", limit: int = 25, after: str = None):
    """获取 Reddit 帖子"""
    url = f"{REDDIT_BASE}/r/{subreddit}/search.json"
    params = {
        "q": keyword,
        "restrict_sr": "true",
        "limit": limit,
        "sort": "hot"
    }
    if after:
        params["after"] = after
    
    try:
        response = requests.get(url, headers=HEADERS, params=params, proxies=PROXIES, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {})
    except Exception as e:
        print(f"❌ 获取 {subreddit} 帖子失败: {e}")
        return {}

def extract_brand_from_text(text: str, model_id: str):
    """从文本中提取品牌"""
    if not config or not hasattr(config, 'BRANDS'):
        return ""
    
    text_lower = text.lower()
    for brand_key, brand_name in config.BRANDS.items():
        if brand_key in text_lower or brand_name.lower() in text_lower:
            return brand_name
    return ""

def main():
    """主函数"""
    print("=" * 60)
    print("扫地机器人 Reddit 爬虫")
    print("=" * 60)
    
    if not config or not hasattr(config, 'TARGET_MODELS'):
        print("❌ 错误：无法加载配置，请检查 config.py")
        return
    
    progress = init_run()
    seen_ids = set()
    
    # 遍历每个型号
    for model_id, keywords in config.TARGET_MODELS.items():
        print(f"\n🤖 开始爬取型号：{model_id}")
        
        for keyword in keywords[:2]:  # 每个型号最多用前2个关键词
            print(f"   搜索关键词：{keyword}")
            
            # 遍历 subreddits
            for subreddit in TARGET_SUBREDDITS:
                print(f"   搜索 subreddit: r/{subreddit}")
                
                data = fetch_reddit_posts(subreddit, keyword, limit=25)
                posts = data.get("children", [])
                
                for post_data in posts:
                    post = post_data.get("data", {})
                    post_id = post.get("id", "")
                    
                    if post_id in seen_ids:
                        continue
                    seen_ids.add(post_id)
                    
                    # 提取品牌
                    title = post.get("title", "")
                    selftext = post.get("selftext", "")
                    brand = extract_brand_from_text(title + " " + selftext, model_id)
                    
                    row = {
                        "platform": "reddit",
                        "product_type": "robot",
                        "robot_model_id": model_id,
                        "brand": brand,
                        "subreddit": subreddit,
                        "post_id": post_id,
                        "title": title,
                        "selftext": selftext,
                        "url": f"https://reddit.com{post.get('permalink', '')}",
                        "score": post.get("score", 0),
                        "num_comments": post.get("num_comments", 0),
                        "created_utc": post.get("created_utc", 0),
                        "published_at": datetime.fromtimestamp(post.get("created_utc", 0)).strftime("%Y-%m-%d %H:%M:%S") if post.get("created_utc") else "",
                        "data_type": "post",
                        "is_comment": 0,
                        "raw_text": selftext or title,
                    }
                    
                    append_row_to_csv(row)
                    progress["total_posts"] += 1
                
                time.sleep(random.uniform(2, 4))
        
        progress["models"][model_id] = {"completed": True}
        save_progress(progress)
    
    print("\n" + "=" * 60)
    print(f"✅ 爬取完成！")
    print(f"   总帖子数：{progress['total_posts']}")
    print(f"   CSV 文件：{CSV_FILENAME}")
    print("=" * 60)

if __name__ == "__main__":
    main()

