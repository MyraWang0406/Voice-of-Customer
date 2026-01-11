#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
扫地机器人 Bilibili 爬虫
基于手机爬虫逻辑，适配机器人品牌和型号
"""

import os
import time
import random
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

CSV_FILENAME = "data_robots_bilibili.csv"
MAX_VIDEOS_PER_MODEL = 30
MAX_COMMENTS_PER_VIDEO = 30

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Referer": "https://www.bilibili.com/",
}

BILIBILI_COOKIE = ""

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

def search_bilibili(keyword: str, page: int = 1):
    """搜索 Bilibili 视频"""
    url = "https://api.bilibili.com/x/web-interface/search/type"
    params = {
        "search_type": "video",
        "keyword": keyword,
        "page": page,
        "pagesize": 20,
    }
    
    headers = HEADERS.copy()
    if BILIBILI_COOKIE:
        headers["Cookie"] = BILIBILI_COOKIE
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {}).get("result", [])
    except Exception as e:
        print(f"❌ 搜索失败 {keyword}: {e}")
        return []

def get_video_comments(bvid: str, page: int = 1):
    """获取视频评论"""
    url = f"https://api.bilibili.com/x/v2/reply"
    params = {
        "type": 1,
        "oid": bvid,
        "pn": page,
        "ps": 20,
    }
    
    headers = HEADERS.copy()
    if BILIBILI_COOKIE:
        headers["Cookie"] = BILIBILI_COOKIE
    
    try:
        response = requests.get(url, headers=headers, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return data.get("data", {}).get("replies", [])
    except Exception as e:
        print(f"❌ 获取评论失败 {bvid}: {e}")
        return []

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
    print("扫地机器人 Bilibili 爬虫")
    print("=" * 60)
    
    if not config or not hasattr(config, 'TARGET_MODELS'):
        print("❌ 错误：无法加载配置，请检查 config.py")
        return
    
    if not BILIBILI_COOKIE:
        print("⚠️ 警告：未设置 BILIBILI_COOKIE，可能无法获取完整数据")
    
    total_videos = 0
    total_comments = 0
    
    # 遍历每个型号
    for model_id, keywords in config.TARGET_MODELS.items():
        print(f"\n🤖 开始爬取型号：{model_id}")
        
        for keyword in keywords:
            print(f"   搜索关键词：{keyword}")
            
            videos = search_bilibili(keyword, page=1)
            print(f"   找到 {len(videos)} 个视频")
            
            for video in videos[:MAX_VIDEOS_PER_MODEL]:
                bvid = video.get("bvid", "")
                title = video.get("title", "")
                
                # 提取品牌
                brand = extract_brand_from_text(title, model_id)
                
                # 保存视频信息
                row = {
                    "platform": "bilibili",
                    "product_type": "robot",
                    "robot_model_id": model_id,
                    "brand": brand,
                    "bvid": bvid,
                    "title": title,
                    "url": f"https://www.bilibili.com/video/{bvid}",
                    "data_type": "post",
                    "is_comment": 0,
                    "raw_text": title,
                    "published_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                }
                append_row_to_csv(row)
                total_videos += 1
                
                # 获取评论
                comments = get_video_comments(bvid, page=1)
                for comment in comments[:MAX_COMMENTS_PER_VIDEO]:
                    comment_text = comment.get("content", {}).get("message", "")
                    brand_comment = extract_brand_from_text(comment_text, model_id)
                    
                    comment_row = {
                        "platform": "bilibili",
                        "product_type": "robot",
                        "robot_model_id": model_id,
                        "brand": brand_comment,
                        "bvid": bvid,
                        "comment_id": comment.get("rpid", ""),
                        "content": comment_text,
                        "data_type": "comment",
                        "is_comment": 1,
                        "raw_text": comment_text,
                        "published_at": datetime.fromtimestamp(comment.get("ctime", 0)).strftime("%Y-%m-%d %H:%M:%S") if comment.get("ctime") else "",
                    }
                    append_row_to_csv(comment_row)
                    total_comments += 1
                
                time.sleep(random.uniform(1, 2))
    
    print("\n" + "=" * 60)
    print(f"✅ 爬取完成！")
    print(f"   总视频数：{total_videos}")
    print(f"   总评论数：{total_comments}")
    print(f"   CSV 文件：{CSV_FILENAME}")
    print("=" * 60)

if __name__ == "__main__":
    main()

