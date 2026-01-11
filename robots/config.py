# robots/config.py
# 扫地机器人品牌和型号配置

# 1. 品牌定义（用于归类）
BRANDS = {
    # 高阶一体机
    "roborock": "Roborock",
    "irobot": "iRobot",
    "dreame": "Dreame",
    "ecovacs": "Ecovacs",
    "narwal": "Narwal",
    
    # 高性价比
    "xiaomi": "Xiaomi",
    "mi": "米家",
    "360": "360",
    "tineco": "Tineco",
    "bissell": "Bissell",
}

# 2. 目标抓取型号清单
TARGET_MODELS = {
    # === 高阶一体机 ===
    # 石头科技 (Roborock) vs iRobot (美国)
    "roborock_p10_pro": ["石头 P10 Pro", "Roborock P10 Pro", "P10 Pro"],
    "roborock_v20": ["石头 V20", "Roborock V20", "V20"],
    "irobot_roomba_combo_j": ["iRobot Roomba Combo j", "Roomba Combo j", "Combo j", "Roomba Combo j系列"],
    "irobot_roomba_combo_j_series": ["Roomba Combo j系列", "Roomba Combo j series"],
    
    # 追觅 (Dreame) vs Ecovacs (科沃斯)
    "dreame_x40": ["追觅 X40", "Dreame X40", "X40"],
    "dreame_s30": ["追觅 S30", "Dreame S30", "S30"],
    "ecovacs_deebot_t": ["科沃斯 Deebot T", "Ecovacs Deebot T", "Deebot T", "Deebot T系列"],
    "ecovacs_deebot_x": ["科沃斯 Deebot X", "Ecovacs Deebot X", "Deebot X", "Deebot X系列"],
    "ecovacs_deebot_t_series": ["Deebot T系列", "Deebot T series"],
    "ecovacs_deebot_x_series": ["Deebot X系列", "Deebot X series"],
    
    # 云鲸 (Narwal)
    "narwal_j4": ["云鲸 J4", "Narwal J4", "J4"],
    "narwal_j3": ["云鲸 J3", "Narwal J3", "J3"],
    
    # === 高性价比 ===
    # 小米 (Xiaomi) / 米家 vs 360 (中国)
    "xiaomi_s_series": ["小米 S 系列", "Xiaomi S Series", "米家 S", "米家 S系列"],
    "roborock_budget": ["石头高性价比", "Roborock Budget", "石头入门", "石头高性价比型号"],
    "mi_budget": ["米家高性价比", "米家高性价比型号"],
    "360_s_series": ["360 S 系列", "360 S Series"],
    
    # 添可 (Tineco) vs Bissell
    "tineco_fuwan": ["添可芙万", "Tineco 芙万", "芙万洗地机", "添可芙万系列"],
    "tineco_fuwan_series": ["添可芙万系列", "Tineco 芙万系列"],
    "bissell_fuwan": ["Bissell 芙万", "Bissell 洗地机", "Bissell 芙万系列"],
}

# 3. 平台配置
PLATFORMS = {
    "reddit": "Reddit",
    "bilibili": "Bilibili",
    "xiaohongshu": "小红书",
    "douyin": "抖音",
    "taobao": "淘宝",
    "jd": "京东",
}

