#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
智能汽车评测网站爬虫
爬取汽车评测网站的内容和评论（类似GSM Arena）
支持多个汽车评测网站
"""

import os
import time
import random
import urllib.parse
from datetime import datetime
import sys

import requests
from bs4 import BeautifulSoup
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

CSV_FILENAME = "data_cars_reviews.csv"

MAX_REVIEWS_PER_MODEL = 5        # 每个车型最多抓几个评测
MAX_COMMENTS_PER_REVIEW = 50     # 每个评测最多抓多少条评论

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) "
                  "Chrome/124.0 Safari/537.36"
}

# 汽车评测网站
REVIEW_SITES = {
    "autoblog": {
        "base": "https://www.autoblog.com",
        "search": "https://www.autoblog.com/search/?q={q}",
    },
    "cnet": {
        "base": "https://www.cnet.com",
        "search": "https://www.cnet.com/search/?q={q}",
    },
    "edmunds": {
        "base": "https://www.edmunds.com",
        "search": "https://www.edmunds.com/car-reviews/?q={q}",
    },
}

# 断点续跑
SEEN_REVIEW_URLS = set()
SEEN_COMMENT_KEYS = set()

def load_existing_progress():
    """从历史 CSV 恢复进度"""
    global SEEN_REVIEW_URLS, SEEN_COMMENT_KEYS
    
    if not os.path.exists(CSV_FILENAME):
        print(f"📁 未发现历史文件，将从头开始抓取并写入 {CSV_FILENAME}")
        return
    
    try:
        df = pd.read_csv(CSV_FILENAME)
        if "url" in df.columns:
            SEEN_REVIEW_URLS = set(df["url"].dropna().unique())
        if "source_id" in df.columns and "raw_text" in df.columns:
            for _, row in df.iterrows():
                if row.get("data_type") == "comment":
                    key = (row["url"], str(row.get("raw_text", ""))[:80])
                    SEEN_COMMENT_KEYS.add(key)
        print(f"   🔁 已有评测 {len(SEEN_REVIEW_URLS)} 条")
    except Exception as e:
        print(f"⚠️ 读取历史 CSV 失败: {e}")

def append_row_to_csv(row: dict):
    """实时将一条记录追加写入 CSV"""
    df = pd.DataFrame([row])
    file_exists = os.path.exists(CSV_FILENAME)
    df.to_csv(
        CSV_FILENAME,
        mode="a",
        index=False,
        encoding="utf-8-sig",
        header=not file_exists,
    )

def get_soup(url: str, sleep_range=(0.5, 1.2)):
    """带 headers + 简单重试的 GET，然后返回 BeautifulSoup"""
    for i in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            if resp.status_code == 200:
                time.sleep(random.uniform(*sleep_range))
                return BeautifulSoup(resp.text, "html.parser")
            else:
                print(f"   ⚠️ 请求失败，状态码: {resp.status_code}")
        except Exception as e:
            print(f"   ⚠️ 请求出错: {e}")
        time.sleep(1.0 + i)
    return None

def search_reviews(site_name: str, site_config: dict, search_kw: str, max_results: int = 5):
    """搜索评测文章"""
    q = urllib.parse.quote_plus(search_kw)
    search_url = site_config["search"].format(q=q)
    
    print(f"   🔍 {site_name} 搜索: {search_url}")
    soup = get_soup(search_url)
    if not soup:
        return []
    
    # 尝试找到评测链接（不同网站结构不同，需要适配）
    links = []
    for a in soup.select("a"):
        href = a.get("href") or ""
        text = (a.get_text() or "").strip()
        
        if not href or not text:
            continue
        
        # 查找包含 review 或评测相关的链接
        href_lower = href.lower()
        if any(keyword in href_lower for keyword in ["review", "test", "评测", "试驾"]):
            if not href.startswith("http"):
                href = site_config["base"].rstrip("/") + "/" + href.lstrip("/")
            links.append((text, href))
    
    # 去重
    uniq = []
    seen = set()
    for title, href in links:
        if href in seen:
            continue
        uniq.append((title, href))
        seen.add(href)
        if len(uniq) >= max_results:
            break
    
    print(f"   ✅ {site_name} 找到 {len(uniq)} 个评测候选")
    return uniq

def crawl_review_article(site_name: str, title: str, url: str, car_model_id: str, search_kw: str):
    """抓取单篇评测文章正文 + 评论"""
    print(f"      📰 {site_name} 评测: {title[:50]}... -> {url}")
    
    if url in SEEN_REVIEW_URLS:
        print(f"         ⏭ 评测已抓过，跳过")
        return 0
    
    soup = get_soup(url)
    if not soup:
        print("         ⚠️ 请求失败，跳过")
        return 0
    
    # 提取正文
    article = (
        soup.select_one("article")
        or soup.select_one("div.article-content")
        or soup.select_one("div.content")
        or soup.select_one("div.text")
        or soup.select_one("div#content")
    )
    
    text = ""
    if article:
        paras = [(p.get_text() or "").strip() for p in article.select("p")]
        text = "\n".join([p for p in paras if p])
    
    if not text.strip():
        print("         ⚠️ 正文为空，跳过")
        return 0
    
    # 保存评测正文
    source_id = f"review_{int(time.time() * 1000)}_{random.randint(1000, 9999)}"
    row = {
        "platform": site_name,
        "source_id": source_id,
        "data_type": "review_article",
        "car_model_id": car_model_id,
        "search_kw": search_kw,
        "title": title,
        "url": url,
        "author": "",
        "time_str": "",
        "raw_text": text,
        "cleaned_text": text[:500],  # 只保留前500字符作为摘要
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    append_row_to_csv(row)
    SEEN_REVIEW_URLS.add(url)
    print(f"         ✅ 评测正文已写入（约 {len(text)} 字）")
    
    # 提取评论
    comments_count = 0
    comments_container = (
        soup.select_one("div.comments")
        or soup.select_one("div#comments")
        or soup.select_one("section.comments")
        or soup.select_one("div.comment-section")
    )
    
    if comments_container:
        comment_items = (
            comments_container.select(".comment")
            or comments_container.select("li.comment")
            or comments_container.find_all("div", class_=lambda x: x and "comment" in x.lower())
        )
        
        print(f"         💬 找到 {len(comment_items)} 个评论条目")
        
        for c in comment_items[:MAX_COMMENTS_PER_REVIEW]:
            content_ele = (
                c.select_one(".comment-text")
                or c.select_one(".comment_text")
                or c.select_one(".text")
                or c.select_one("p")
            )
            content = (content_ele.get_text() or "").strip() if content_ele else ""
            
            if not content:
                continue
            
            key = (url, content[:80])
            if key in SEEN_COMMENT_KEYS:
                continue
            SEEN_COMMENT_KEYS.add(key)
            
            author_ele = (
                c.select_one(".author")
                or c.select_one(".user")
                or c.select_one(".name")
            )
            author = (author_ele.get_text() or "").strip() if author_ele else ""
            
            time_ele = (
                c.select_one(".date")
                or c.select_one(".time")
                or c.select_one(".timestamp")
            )
            time_str = (time_ele.get_text() or "").strip() if time_ele else ""
            
            comment_row = {
                "platform": site_name,
                "source_id": f"{source_id}_comment_{comments_count}",
                "data_type": "review_comment",
                "car_model_id": car_model_id,
                "search_kw": search_kw,
                "title": title,
                "url": url,
                "author": author,
                "time_str": time_str,
                "raw_text": content,
                "cleaned_text": content,
                "created_at": datetime.now().isoformat(timespec="seconds"),
            }
            append_row_to_csv(comment_row)
            comments_count += 1
        
        if comments_count > 0:
            print(f"         ✅ 评论已写入 {comments_count} 条")
    else:
        print("         ℹ️ 未找到评论容器")
    
    return comments_count

def main():
    """主函数"""
    print("=" * 60)
    print("智能汽车评测网站爬虫")
    print("=" * 60)
    
    if not config or not hasattr(config, 'TARGET_MODELS'):
        print("❌ 错误：无法加载配置，请检查 config.py")
        return
    
    load_existing_progress()
    
    total_models = len(config.TARGET_MODELS)
    print(f"\n🚀 开始抓取，共 {total_models} 个车型")
    print(f"📁 数据会实时写入: {CSV_FILENAME}\n")
    
    total_reviews = 0
    total_comments = 0
    
    for idx, (model_key, keywords) in enumerate(config.TARGET_MODELS.items(), start=1):
        if not keywords:
            continue
        
        search_kw = keywords[0]  # 使用第一个关键词
        print(f"\n{'='*60}")
        print(f"车型 {idx}/{total_models}: {model_key} ({search_kw})")
        print(f"{'='*60}")
        
        reviews_count = 0
        comments_count = 0
        
        # 遍历各个评测网站
        for site_name, site_config in REVIEW_SITES.items():
            reviews = search_reviews(site_name, site_config, search_kw, MAX_REVIEWS_PER_MODEL)
            
            for title, url in reviews:
                if reviews_count >= MAX_REVIEWS_PER_MODEL:
                    break
                
                comments = crawl_review_article(site_name, title, url, model_key, search_kw)
                if comments >= 0:  # 如果成功抓取
                    reviews_count += 1
                    comments_count += comments
                    total_reviews += 1
                    total_comments += comments
                
                time.sleep(random.uniform(1, 2))
        
        print(f"   📊 本车型: {reviews_count} 评测, {comments_count} 评论")
    
    print(f"\n{'='*60}")
    print(f"✅ 抓取结束！")
    print(f"   总评测数: {total_reviews}")
    print(f"   总评论数: {total_comments}")
    print(f"   CSV 文件: {CSV_FILENAME}")
    print(f"{'='*60}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n🛑 手动中止抓取，进度和已抓取数据已经保存。")
