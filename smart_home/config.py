# smart_home/config.py
# 其他智能家居产品配置

# 1. 品牌定义（用于归类）
BRANDS = {
    # 智能音箱
    "xiaomi": "Xiaomi",
    "alibaba": "Alibaba",
    "baidu": "Baidu",
    "amazon": "Amazon",
    "google": "Google",
    "apple": "Apple",
    
    # 智能门锁
    "kaadas": "Kaadas",
    "yale": "Yale",
    "schlage": "Schlage",
    
    # 智能照明
    "philips_hue": "Philips Hue",
    "yeelight": "Yeelight",
    "ikea": "IKEA",
}

# 2. 目标抓取产品清单
TARGET_MODELS = {
    # 智能音箱
    "xiaomi_speaker": ["小米音箱", "Xiaomi Speaker", "小爱音箱"],
    "alibaba_tmall": ["天猫精灵", "Tmall Genie", "AliGenie"],
    "baidu_xiaodu": ["小度", "Xiaodu", "Baidu Speaker"],
    "amazon_echo": ["Amazon Echo", "Echo", "Alexa"],
    "google_home": ["Google Home", "Home", "Nest"],
    "apple_homepod": ["Apple HomePod", "HomePod"],
    
    # 智能门锁
    "kaadas_k20": ["Kaadas K20", "凯迪仕 K20"],
    "yale_ymh70": ["Yale YMH70", "耶鲁 YMH70"],
    
    # 智能照明
    "philips_hue": ["Philips Hue", "飞利浦 Hue"],
    "yeelight": ["Yeelight", "米家智能灯"],
}

# 3. 平台配置
PLATFORMS = {
    "reddit": "Reddit",
    "bilibili": "Bilibili",
    "xiaohongshu": "小红书",
    "douyin": "抖音",
}

