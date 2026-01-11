#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬虫进度监控工具
实时显示各模块的爬取进度
"""

import os
import time
import json
from datetime import datetime
from pathlib import Path
import pandas as pd

def get_file_size(filepath):
    """获取文件大小（MB）"""
    if os.path.exists(filepath):
        return os.path.getsize(filepath) / (1024 * 1024)
    return 0

def count_csv_rows(filepath):
    """统计CSV文件行数"""
    if not os.path.exists(filepath):
        return 0
    try:
        df = pd.read_csv(filepath)
        return len(df)
    except:
        return 0

def get_progress_from_json(filepath):
    """从JSON进度文件读取进度"""
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return None

def format_time(seconds):
    """格式化时间"""
    if seconds < 60:
        return f"{seconds:.0f}秒"
    elif seconds < 3600:
        return f"{seconds//60:.0f}分{seconds%60:.0f}秒"
    else:
        return f"{seconds//3600:.0f}小时{(seconds%3600)//60:.0f}分"

def monitor_progress():
    """监控所有爬虫的进度"""
    print("\n" + "="*80)
    print("🚀 爬虫进度监控")
    print("="*80)
    
    modules = {
        "智能汽车": {
            "bilibili": "cars/crawlers/data_cars_bilibili.csv",
            "reddit": "cars/crawlers/data_cars_reddit_*.csv",
            "progress": "cars/crawlers/cars_reddit_progress.json"
        },
        "扫地机器人": {
            "bilibili": "robots/crawlers/data_robots_bilibili.csv",
            "reddit": "robots/crawlers/data_robots_reddit_*.csv",
            "progress": "robots/crawlers/robots_reddit_progress.json"
        },
        "智能家居": {
            "bilibili": "smart_home/crawlers/data_smart_home_bilibili.csv",
            "reddit": "smart_home/crawlers/data_smart_home_reddit_*.csv",
            "progress": "smart_home/crawlers/smart_home_reddit_progress.json"
        }
    }
    
    import glob
    
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("\n" + "="*80)
        print(f"📊 爬虫进度监控 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)
        
        total_rows = 0
        total_size = 0
        
        for module_name, paths in modules.items():
            print(f"\n📦 {module_name}")
            print("-" * 80)
            
            # Bilibili
            bilibili_file = paths.get("bilibili", "")
            if bilibili_file and os.path.exists(bilibili_file):
                rows = count_csv_rows(bilibili_file)
                size = get_file_size(bilibili_file)
                total_rows += rows
                total_size += size
                print(f"  📺 Bilibili: {rows:,} 条记录 | {size:.2f} MB")
            else:
                print(f"  📺 Bilibili: 未开始或文件不存在")
            
            # Reddit
            reddit_pattern = paths.get("reddit", "")
            reddit_files = glob.glob(reddit_pattern) if "*" in reddit_pattern else [reddit_pattern]
            reddit_files = [f for f in reddit_files if os.path.exists(f)]
            
            if reddit_files:
                reddit_rows = sum(count_csv_rows(f) for f in reddit_files)
                reddit_size = sum(get_file_size(f) for f in reddit_files)
                total_rows += reddit_rows
                total_size += reddit_size
                print(f"  💬 Reddit: {reddit_rows:,} 条记录 | {reddit_size:.2f} MB")
                
                # 显示进度详情
                progress_file = paths.get("progress", "")
                if progress_file:
                    progress = get_progress_from_json(progress_file)
                    if progress:
                        models = progress.get("models", {})
                        completed = sum(1 for m in models.values() if m.get("completed", False))
                        total = len(models) if models else 0
                        if total > 0:
                            pct = (completed / total) * 100
                            print(f"     进度: {completed}/{total} 型号 ({pct:.1f}%)")
            else:
                print(f"  💬 Reddit: 未开始或文件不存在")
        
        print("\n" + "="*80)
        print(f"📈 总计: {total_rows:,} 条记录 | {total_size:.2f} MB")
        print("="*80)
        print("\n按 Ctrl+C 退出监控")
        
        time.sleep(5)  # 每5秒刷新一次

if __name__ == "__main__":
    try:
        monitor_progress()
    except KeyboardInterrupt:
        print("\n\n✅ 监控已停止")
