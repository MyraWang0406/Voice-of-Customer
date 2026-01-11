#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
实时显示爬虫进度
"""

import os
import json
import glob
from datetime import datetime
import pandas as pd

def get_file_info(filepath):
    """获取文件信息"""
    if os.path.exists(filepath):
        size_mb = os.path.getsize(filepath) / (1024 * 1024)
        try:
            df = pd.read_csv(filepath)
            rows = len(df)
            # 统计视频和评论
            if "data_type" in df.columns:
                videos = (df["data_type"] == "video").sum()
                comments = (df["data_type"] == "comment").sum()
                return {
                    "exists": True,
                    "rows": rows,
                    "videos": videos,
                    "comments": comments,
                    "size_mb": size_mb
                }
            return {"exists": True, "rows": rows, "size_mb": size_mb}
        except:
            return {"exists": True, "rows": 0, "size_mb": size_mb}
    return {"exists": False, "rows": 0, "size_mb": 0}

def get_progress_info(json_file):
    """获取进度信息"""
    if not os.path.exists(json_file):
        return None
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

def show_progress():
    """显示进度"""
    print("\n" + "="*90)
    print(f"📊 爬虫进度监控 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*90)
    
    # 智能汽车
    print("\n🚗 智能汽车")
    print("-" * 90)
    
    # Bilibili
    bilibili_file = "cars/crawlers/data_cars_bilibili.csv"
    bilibili_info = get_file_info(bilibili_file)
    if bilibili_info["exists"]:
        print(f"  📺 Bilibili: {bilibili_info.get('videos', bilibili_info['rows']):,} 视频 | "
              f"{bilibili_info.get('comments', 0):,} 评论 | "
              f"{bilibili_info['rows']:,} 总记录 | {bilibili_info['size_mb']:.2f} MB")
    else:
        print(f"  📺 Bilibili: 未开始")
    
    # Reddit
    reddit_files = glob.glob("cars/crawlers/data_cars_reddit_*.csv")
    if reddit_files:
        latest_file = max(reddit_files, key=os.path.getmtime)
        reddit_info = get_file_info(latest_file)
        progress = get_progress_info("cars/crawlers/cars_reddit_progress.json")
        
        if reddit_info["exists"]:
            print(f"  💬 Reddit: {reddit_info['rows']:,} 条记录 | {reddit_info['size_mb']:.2f} MB")
            if progress:
                models = progress.get("models", {})
                if models:
                    completed = sum(1 for m in models.values() if m.get("completed", False))
                    total = len(models)
                    pct = (completed / total * 100) if total > 0 else 0
                    print(f"     进度: {completed}/{total} 车型完成 ({pct:.1f}%)")
        else:
            print(f"  💬 Reddit: 文件创建中...")
    else:
        progress = get_progress_info("cars/crawlers/cars_reddit_progress.json")
        if progress:
            print(f"  💬 Reddit: 初始化完成，等待数据...")
        else:
            print(f"  💬 Reddit: 未开始")
    
    # 扫地机器人
    print("\n🤖 扫地机器人")
    print("-" * 90)
    
    bilibili_file = "robots/crawlers/data_robots_bilibili.csv"
    bilibili_info = get_file_info(bilibili_file)
    if bilibili_info["exists"]:
        print(f"  📺 Bilibili: {bilibili_info.get('videos', bilibili_info['rows']):,} 视频 | "
              f"{bilibili_info.get('comments', 0):,} 评论 | "
              f"{bilibili_info['rows']:,} 总记录 | {bilibili_info['size_mb']:.2f} MB")
    else:
        print(f"  📺 Bilibili: 未开始")
    
    reddit_files = glob.glob("robots/crawlers/data_robots_reddit_*.csv")
    if reddit_files:
        latest_file = max(reddit_files, key=os.path.getmtime)
        reddit_info = get_file_info(latest_file)
        if reddit_info["exists"]:
            print(f"  💬 Reddit: {reddit_info['rows']:,} 条记录 | {reddit_info['size_mb']:.2f} MB")
    else:
        print(f"  💬 Reddit: 未开始")
    
    # 智能家居
    print("\n🏠 智能家居")
    print("-" * 90)
    
    bilibili_file = "smart_home/crawlers/data_smart_home_bilibili.csv"
    bilibili_info = get_file_info(bilibili_file)
    if bilibili_info["exists"]:
        print(f"  📺 Bilibili: {bilibili_info.get('videos', bilibili_info['rows']):,} 视频 | "
              f"{bilibili_info.get('comments', 0):,} 评论 | "
              f"{bilibili_info['rows']:,} 总记录 | {bilibili_info['size_mb']:.2f} MB")
    else:
        print(f"  📺 Bilibili: 未开始")
    
    reddit_files = glob.glob("smart_home/crawlers/data_smart_home_reddit_*.csv")
    if reddit_files:
        latest_file = max(reddit_files, key=os.path.getmtime)
        reddit_info = get_file_info(latest_file)
        if reddit_info["exists"]:
            print(f"  💬 Reddit: {reddit_info['rows']:,} 条记录 | {reddit_info['size_mb']:.2f} MB")
    else:
        print(f"  💬 Reddit: 未开始")
    
    print("\n" + "="*90)

if __name__ == "__main__":
    show_progress()
