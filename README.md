# Auto-sentiment-copilot-V1

> **CrowdRE 2026 Paper Primary Artifact**  
> This repository is the main artifact entry point for:  
> **"Beyond App Reviews: Mining Crowd Feedback for Smart Connected Product Requirements"**  
> CrowdRE 2026 Workshop @ IEEE RE'26 · Submitted 2026-05-25 · Author: Zhimin Wang, SJTU

---

## What This Repository Is

A cross-platform, cross-domain crowd feedback mining system for smart connected products. It collects, normalizes, and analyzes user-generated feedback from multiple platforms to extract requirement signals — going beyond the app-store-only paradigm that has dominated CrowdRE for its first decade.

**Three product domains covered:**

- 📱 **Smart Phones** — inherited from 锦书 project
- 🚗 **Smart Vehicles** — new-energy (NEV) + traditional premium brands
- 🤖 **Robot Vacuums** — premium all-in-one + value segment
- 🏠 **Smart Home** — in progress

---

## Paper Connection: Code → Paper Section Mapping

| Paper Section | What it does | Where in this repo |
|---------------|-------------|-------------------|
| Stage 1 — Data Collection | Crawlers for Reddit, Bilibili, GSMArena, SMZDM | `crawlers/` |
| Stage 2 — Filtering & Labeling | Noise filter, VADER (EN), Chinese lexicon (CN) | `phones/` NLP modules |
| Stage 3 — Requirement Signals | Topic tagging, complaint flagging, evidence clustering | `backend/` analysis |
| Stage 4 — LLM Interface | Evidence-backed analyst query interface | `backend/main.py` |
| Vehicle subproject | Smart vehicle corpus (Bilibili + Reddit, 9 brands/34 models) | `cars/` + [UsedCarInsightForManus](https://github.com/MyraWang0406/UsedCarInsightForManus) |

---

## Paper Corpus Summary

| Platform | Domain | Language | N | Role in Analysis |
|----------|--------|----------|---|-----------------|
| Reddit | Smartphone | EN | 3,569 | Formal |
| Bilibili | Smartphone | CN | 941 | Formal |
| GSMArena / Notebookcheck | Smartphone | EN | 460 | Formal |
| SMZDM | Smartphone | CN | 14 | Exploratory only |
| Bilibili | Smart vehicle | CN | 16,334 comments | Formal |
| Reddit | Smart vehicle | EN | 1,715 comments | Formal |

---

## Key Design Decisions (from the Paper)

**Platform as a variable, not a source label.**  
Our first pipeline iteration merged all platforms before analysis. Reddit's volume dominated (71.6% of smartphone corpus), suppressing Bilibili's price-value signal and GSMArena's update-cadence vocabulary. Re-stratifying by platform first revealed these differences as structural, not incidental.

**Noise is a platform property, not a data quality issue.**  
Bilibili vehicle comments show ~12.7% off-topic content (under 5 characters, or emoji-only). This is platform culture, not random noise — it must be filtered before topic and requirement-signal analysis.

**Evidence-to-requirement-signal, not sentiment-to-dashboard.**  
The pipeline terminates in traceable requirement candidates, not sentiment scores. Each candidate links back to source platform, topic cluster, evidence count, and inspectable sample text.

---

## 📋 项目概述

本项目整合多个智能产品领域的舆情分析：

- 智能手机 — 继承自锦书项目
- 智能汽车 — 新势力/纯电动 + 传统车企高端品牌
- 扫地机器人 — 高阶一体机 + 高性价比
- 其他智能家居 — 扩展中

---

## 🏗️ 项目结构

```
international car+auto/
├── phones/              # 智能手机模块（继承锦书项目https://global-auto-sentiment.myrawzm0406.online/）
├── cars/                # 智能汽车模块
│   ├── config.py        # 汽车品牌和型号配置
│   ├── crawlers/        # 汽车爬虫脚本
│   └── data/            # 汽车数据
├── robots/              # 扫地机器人模块
│   ├── config.py        # 机器人品牌和型号配置
│   ├── crawlers/        # 机器人爬虫脚本
│   └── data/            # 机器人数据
├── smart_home/          # 其他智能家居模块
│   ├── config.py        # 智能家居产品配置
│   ├── crawlers/        # 智能家居爬虫脚本
│   └── data/            # 智能家居数据
├── backend/             # 统一后端API
│   ├── main.py          # FastAPI 主入口
│   └── index.py         # 统一索引管理
├── frontend/            # 统一前端
│   └── index.html       # 多产品切换界面
└── crawlers/            # 通用爬虫工具
    ├── standalone_crawl_reddit.py
    ├── standalone_crawl_bilibili.py
    └── standalone_crawl_gsmarena.py
```

---

## 🚗 智能汽车配置

### 新势力/纯电动

| 国内品牌 | 国外品牌 | 重点关注型号 |
|---------|---------|------------|
| 零跑汽车 (Leapmotor) | 特斯拉 (Tesla) | Model 3/Y, Cybertruck, 零跑 C11/C01 |
| 哪吒汽车 (Neta) | 宝马 (BMW) | iX, i4, 哪吒 L/S |
| 极氪 (Zeekr) | 奔驰 (Mercedes-Benz) | EQ 系列, 极氪 001/007 |
| 广汽埃安 (AION) | 奥迪 (Audi) | e-tron 系列, AION V/Y/S |
| 极狐 (ARCFOX) | 现代 (Hyundai) / 起亚 (Kia) | IONIQ 系列, 极狐阿尔法S/T |
| 智己 (IM Motors) | 福特 (Ford) | Mustang Mach-E, 智己 L6/LS6 |

### 传统车企高端品牌

| 国内品牌 | 国外品牌 | 重点关注型号 |
|---------|---------|------------|
| 比亚迪 (BYD) | 通用 (GM) | Hummer EV, 比亚迪汉/唐/宋/海豹 |
| 华为系 (AITO 问界/智界) | 丰田 (Toyota) | bZ 系列, 问界 M7/M9, 智界 S7 |
| 长城汽车 (欧拉/魏牌) | 大众 (Volkswagen) | ID. 系列, 欧拉好猫/魏牌蓝山 |
| 吉利系 (几何/睿蓝/极星) | — | 几何 C/E, 极星 Polestar 2/4 |

---

## 🤖 扫地机器人配置

### 高阶一体机

| 国内品牌 | 国外品牌 | 热销/重点关注型号 |
|---------|---------|----------------|
| 石头科技 (Roborock) | iRobot (美国) | Roomba Combo j 系列, 石头 P10 Pro/V20 |
| 追觅 (Dreame) | Ecovacs (科沃斯) | Deebot T/X 系列, 追觅 X40/S30 |
| 云鲸 (Narwal) | — | J4/J3, 云鲸 J4/J3 |

### 高性价比

| 国内品牌 | 国外品牌 | 热销/重点关注型号 |
|---------|---------|----------------|
| 小米 (Xiaomi) / 米家 | 360 (中国) | S 系列, 米家/石头高性价比型号 |
| 添可 (Tineco) | Bissell | 芙万洗地机系列, 添可芙万系列 |

---

## 📱 智能手机（继承）

继承自锦书项目，包含：

- Apple, Xiaomi, Huawei, OPPO, vivo, Samsung 等品牌
- Reddit, Bilibili, GSMArena 平台数据

---

## 🏠 其他智能家居

待扩展，爬取逻辑与手机保持一致。

---

## 🚀 快速开始

### 1. 环境准备

```bash
pip install -r requirements.txt
```

### 2. 运行爬虫

```bash
# 汽车爬虫
cd cars/crawlers
python crawl_cars.py

# 机器人爬虫
cd robots/crawlers
python crawl_robots.py

# 手机爬虫（继承）
cd phones/crawlers
python standalone_crawl_reddit.py
```

### 3. 启动后端

```bash
cd backend
python main.py
```

### 4. 访问前端

打开 `frontend/index.html` 或部署到 Netlify

---

## 📝 开发计划

- [x] 项目结构搭建
- [x] 汽车配置和爬虫
- [x] 机器人配置和爬虫
- [x] 统一后端API
- [x] 统一前端界面
- [ ] 数据整合和展示

---

## Data Notes

Raw comment text is **not fully released** in this repository. What **is** available:

- Crawler scripts (keyword configuration, platform adapters)
- NLP processing logic (sentiment, topic, complaint flagging)
- Aggregate analysis outputs (counts, distributions)
- Sanity check examples (paraphrased, as in paper Tables V–VI)

---

## Related Repositories

| Repository | Role |
|------------|------|
| [Auto-sentiment-copilot-V1](https://github.com/MyraWang0406/Auto-sentiment-copilot-V1) | **This repo** — primary artifact, multi-domain entry |
| [phone-sentiment-copilot-V1.1](https://github.com/MyraWang0406/phone-sentiment-copilot-V1.1) | Smartphone crawler: Bilibili, GSMArena, SMZDM, Reddit |
| [UsedCarInsightForManus](https://github.com/MyraWang0406/UsedCarInsightForManus) | Vehicle NLP pipeline, complaint extraction, requirement candidates |
| [CrowdRE2026-Beyond-App-Reviews-Archive](https://github.com/MyraWang0406/CrowdRE2026-Beyond-App-Reviews-Archive) | Paper PDF, LaTeX source, analysis outputs archive |

---

## Citation

```
Zhimin Wang. "Beyond App Reviews: Mining Crowd Feedback for Smart Connected
Product Requirements: A Platform-Aware Experience Report Toward CrowdRE 2030."
CrowdRE 2026 Workshop @ IEEE RE'26, 2026. (under review)
```
