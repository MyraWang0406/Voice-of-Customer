# cars/config.py
# 智能汽车品牌和型号配置

# 1. 品牌定义（用于归类）
BRANDS = {
    # 新势力/纯电动
    "leapmotor": "Leapmotor",
    "tesla": "Tesla",
    "neta": "Neta",
    "bmw": "BMW",
    "zeekr": "Zeekr",
    "mercedes": "Mercedes-Benz",
    "aion": "AION",
    "audi": "Audi",
    "arcfox": "ARCFOX",
    "hyundai": "Hyundai",
    "kia": "Kia",
    "im_motors": "IM Motors",
    "ford": "Ford",
    
    # 传统车企高端品牌
    "byd": "BYD",
    "gm": "GM",
    "aito": "AITO",
    "zhijie": "智界",
    "toyota": "Toyota",
    "greatwall": "Great Wall",
    "ora": "ORA",
    "wey": "WEY",
    "volkswagen": "Volkswagen",
    "geely": "Geely",
    "geometry": "几何",
    "polestar": "Polestar",
}

# 2. 目标抓取型号清单
TARGET_MODELS = {
    # === 新势力/纯电动 ===
    # 零跑汽车 (Leapmotor) vs 特斯拉 (Tesla)
    "leapmotor_c11": ["零跑 C11", "Leapmotor C11", "C11"],
    "leapmotor_c01": ["零跑 C01", "Leapmotor C01", "C01"],
    "tesla_model_3": ["Tesla Model 3", "Model 3", "特斯拉 Model 3"],
    "tesla_model_y": ["Tesla Model Y", "Model Y", "特斯拉 Model Y"],
    "tesla_cybertruck": ["Tesla Cybertruck", "Cybertruck", "特斯拉 Cybertruck"],
    
    # 哪吒汽车 (Neta) vs 宝马 (BMW)
    "neta_l": ["哪吒 L", "Neta L", "哪吒L"],
    "neta_s": ["哪吒 S", "Neta S", "哪吒S"],
    "bmw_ix": ["BMW iX", "宝马 iX", "iX"],
    "bmw_i4": ["BMW i4", "宝马 i4", "i4"],
    
    # 极氪 (Zeekr) vs 奔驰 (Mercedes-Benz)
    "zeekr_001": ["极氪 001", "Zeekr 001", "001"],
    "zeekr_007": ["极氪 007", "Zeekr 007", "007"],
    "mercedes_eqe": ["Mercedes EQE", "奔驰 EQE", "EQE", "Mercedes-Benz EQE"],
    "mercedes_eqs": ["Mercedes EQS", "奔驰 EQS", "EQS", "Mercedes-Benz EQS"],
    "mercedes_eq_series": ["Mercedes EQ", "奔驰 EQ", "EQ系列", "EQ series"],
    
    # 广汽埃安 (AION) vs 奥迪 (Audi)
    "aion_v": ["AION V", "埃安 V", "AION V Plus"],
    "aion_y": ["AION Y", "埃安 Y", "AION Y Plus"],
    "aion_s": ["AION S", "埃安 S", "AION S Plus"],
    "audi_etron": ["Audi e-tron", "奥迪 e-tron", "e-tron", "e-tron系列", "e-tron series"],
    "audi_q4_etron": ["Audi Q4 e-tron", "奥迪 Q4 e-tron", "Q4 e-tron"],
    "audi_q5_etron": ["Audi Q5 e-tron", "奥迪 Q5 e-tron", "Q5 e-tron"],
    
    # 极狐 (ARCFOX) vs 现代 (Hyundai) / 起亚 (Kia)
    "arcfox_alpha_s": ["极狐阿尔法S", "ARCFOX αS", "Alpha S", "极狐阿尔法 S"],
    "arcfox_alpha_t": ["极狐阿尔法T", "ARCFOX αT", "Alpha T", "极狐阿尔法 T"],
    "hyundai_ioniq5": ["Hyundai IONIQ 5", "现代 IONIQ 5", "IONIQ 5"],
    "hyundai_ioniq6": ["Hyundai IONIQ 6", "现代 IONIQ 6", "IONIQ 6"],
    "hyundai_ioniq_series": ["Hyundai IONIQ", "现代 IONIQ", "IONIQ系列", "IONIQ series"],
    "kia_ev6": ["Kia EV6", "起亚 EV6", "EV6"],
    "kia_ev9": ["Kia EV9", "起亚 EV9", "EV9"],
    
    # 智己 (IM Motors) vs 福特 (Ford)
    "im_l6": ["智己 L6", "IM L6", "L6", "IM Motors L6"],
    "im_ls6": ["智己 LS6", "IM LS6", "LS6", "IM Motors LS6"],
    "ford_mach_e": ["Ford Mustang Mach-E", "福特 Mustang Mach-E", "Mach-E", "Mustang Mach-E"],
    
    # === 传统车企高端品牌 ===
    # 比亚迪 (BYD) vs 通用 (GM)
    "byd_han": ["比亚迪汉", "BYD Han", "Han EV", "汉EV"],
    "byd_tang": ["比亚迪唐", "BYD Tang", "Tang EV", "唐EV"],
    "byd_song": ["比亚迪宋", "BYD Song", "Song EV", "宋EV"],
    "byd_seal": ["比亚迪海豹", "BYD Seal", "Seal", "海豹"],
    "gm_hummer_ev": ["GMC Hummer EV", "通用 Hummer EV", "Hummer EV", "GM Hummer EV"],
    
    # 华为系 (AITO 问界/智界) vs 丰田 (Toyota)
    "aito_m7": ["问界 M7", "AITO M7", "M7"],
    "aito_m9": ["问界 M9", "AITO M9", "M9"],
    "zhijie_s7": ["智界 S7", "智界S7", "S7"],
    "toyota_bz4x": ["Toyota bZ4X", "丰田 bZ4X", "bZ4X"],
    "toyota_bz3": ["Toyota bZ3", "丰田 bZ3", "bZ3"],
    "toyota_bz_series": ["Toyota bZ", "丰田 bZ", "bZ系列", "bZ series"],
    
    # 长城汽车 (欧拉/魏牌) vs 大众 (Volkswagen)
    "ora_good_cat": ["欧拉好猫", "ORA Good Cat", "好猫"],
    "wey_blue_mountain": ["魏牌蓝山", "WEY Blue Mountain", "蓝山"],
    "vw_id4": ["Volkswagen ID.4", "大众 ID.4", "ID.4"],
    "vw_id6": ["Volkswagen ID.6", "大众 ID.6", "ID.6"],
    "vw_id3": ["Volkswagen ID.3", "大众 ID.3", "ID.3"],
    "vw_id_series": ["Volkswagen ID", "大众 ID", "ID系列", "ID series"],
    
    # 吉利系 (几何/睿蓝/极星)
    "geometry_c": ["几何 C", "Geometry C", "几何C"],
    "geometry_e": ["几何 E", "Geometry E", "几何E"],
    "polestar_2": ["Polestar 2", "极星 2", "Polestar2"],
    "polestar_4": ["Polestar 4", "极星 4", "Polestar4"],
}

# 3. 平台配置
PLATFORMS = {
    "reddit": "Reddit",
    "bilibili": "Bilibili",
    "youtube": "YouTube",
    "xiaohongshu": "小红书",
    "douyin": "抖音",
}

