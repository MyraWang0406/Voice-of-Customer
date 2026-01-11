#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
运行所有爬虫并显示实时进度
"""

import subprocess
import time
import sys
import os
from threading import Thread

def run_crawler(name, script_path, cwd):
    """运行单个爬虫"""
    print(f"\n🚀 启动 {name}...")
    try:
        process = subprocess.Popen(
            [sys.executable, script_path],
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1
        )
        return process
    except Exception as e:
        print(f"❌ 启动 {name} 失败: {e}")
        return None

def show_progress_loop():
    """循环显示进度"""
    import show_progress
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        show_progress.show_progress()
        time.sleep(3)

if __name__ == "__main__":
    print("="*90)
    print("🚀 启动所有爬虫")
    print("="*90)
    
    # 启动进度监控（在后台线程）
    progress_thread = Thread(target=show_progress_loop, daemon=True)
    progress_thread.start()
    
    # 爬虫列表
    crawlers = [
        ("智能汽车 Reddit", "crawl_cars_reddit.py", "cars/crawlers"),
        ("扫地机器人 Reddit", "crawl_robots_reddit.py", "robots/crawlers"),
        ("智能家居 Reddit", "crawl_smart_home_reddit.py", "smart_home/crawlers"),
    ]
    
    processes = []
    
    # 启动所有爬虫
    for name, script, cwd in crawlers:
        script_path = os.path.join(cwd, script)
        if os.path.exists(script_path):
            proc = run_crawler(name, script, cwd)
            if proc:
                processes.append((name, proc))
        else:
            print(f"⚠️ {name} 脚本不存在: {script_path}")
    
    print(f"\n✅ 已启动 {len(processes)} 个爬虫")
    print("📊 进度监控已启动（每3秒刷新）")
    print("\n按 Ctrl+C 停止所有爬虫\n")
    
    try:
        # 等待所有进程完成
        for name, proc in processes:
            proc.wait()
            print(f"\n✅ {name} 已完成")
    except KeyboardInterrupt:
        print("\n\n🛑 正在停止所有爬虫...")
        for name, proc in processes:
            proc.terminate()
        print("✅ 所有爬虫已停止")

