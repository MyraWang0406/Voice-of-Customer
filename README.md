# 国际智能产品舆情分析平台

## 📋 项目概述

本项目整合多个智能产品领域的舆情分析：
1. **智能手机** - 继承自锦书项目
2. **智能汽车** - 新势力/纯电动 + 传统车企高端品牌
3. **扫地机器人** - 高阶一体机 + 高性价比
4. **其他智能家居** - 扩展中

## 🏗️ 项目结构

```
international car+auto/
├── phones/              # 智能手机模块（继承锦书项目）
├── cars/               # 智能汽车模块
│   ├── config.py      # 汽车品牌和型号配置
│   ├── crawlers/      # 汽车爬虫脚本
│   └── data/          # 汽车数据
├── robots/            # 扫地机器人模块
│   ├── config.py      # 机器人品牌和型号配置
│   ├── crawlers/      # 机器人爬虫脚本
│   └── data/          # 机器人数据
├── smart_home/        # 其他智能家居模块
│   ├── config.py      # 智能家居产品配置
│   ├── crawlers/      # 智能家居爬虫脚本
│   └── data/          # 智能家居数据
├── backend/           # 统一后端API
│   ├── main.py        # FastAPI 主入口
│   └── index.py       # 统一索引管理
├── frontend/          # 统一前端
│   └── index.html     # 多产品切换界面
└── crawlers/          # 通用爬虫工具
    ├── standalone_crawl_reddit.py
    ├── standalone_crawl_bilibili.py
    └── standalone_crawl_gsmarena.py
```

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
| 吉利系 (几何/睿蓝/极星) | - | 几何 C/E, 极星 Polestar 2/4 |

## 🤖 扫地机器人配置

### 高阶一体机

| 国内品牌 | 国外品牌 | 热销/重点关注型号 |
|---------|---------|-----------------|
| 石头科技 (Roborock) | iRobot (美国) | Roomba Combo j 系列, 石头 P10 Pro/V20 |
| 追觅 (Dreame) | Ecovacs (科沃斯) | Deebot T/X 系列, 追觅 X40/S30 |
| 云鲸 (Narwal) | Narwal (云鲸) | J4/J3, 云鲸 J4/J3 |

### 高性价比

| 国内品牌 | 国外品牌 | 热销/重点关注型号 |
|---------|---------|-----------------|
| 小米 (Xiaomi) / 米家 | 360 (中国) | S 系列, 米家/石头高性价比型号 |
| 添可 (Tineco) | Bissell | 芙万洗地机系列, 添可芙万系列 |

## 📱 智能手机（继承）

继承自锦书项目，包含：
- Apple, Xiaomi, Huawei, OPPO, vivo, Samsung 等品牌
- Reddit, Bilibili, GSMArena 平台数据

## 🏠 其他智能家居

待扩展，爬取逻辑与手机保持一致。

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

## 📝 开发计划

- [x] 项目结构搭建
- [ ] 汽车配置和爬虫
- [ ] 机器人配置和爬虫
- [ ] 统一后端API
- [ ] 统一前端界面
- [ ] 数据整合和展示

