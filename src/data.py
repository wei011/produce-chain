# -*- coding: utf-8 -*-
"""
成本参数库 —— 全部来自公开数据源:
  农业农村部批发价格监测 / 2026中国生鲜供应链发展报告 / 国家统计局物价数据
  物流成本参考交通运输部年鉴(整车农产品 ~300元/吨/千公里)
"""

# 产品参数
PRODUCTS = {
    "西瓜": {
        "farm_yuan_per_jin": 0.20,   # 产地收购价 元/斤 (2026年河南产区均价)
        "n1_labor": 0.13,            # 采摘+装车人工 元/斤
        "n1_broker": 0.04,           # 产地经纪人 元/斤
        "n1_local_transport": 0.04,  # 短途运输到集货仓 元/斤
        "n2_sorting": 0.03,          # 分拣工人 元/斤
        "n2_packaging": 0.20,        # 包装(纸箱/泡沫垫) 元/斤
        "n2_storage": 0.04,          # 仓储场地 元/斤
        "spoilage_pct": 0.10,        # 全链路损耗率 (2026冷链改善后)
        "needs_cold_chain": False,   # 是否需要全程冷链
        "typical_weight_kg": 8.0,    # 电商发货单件重量(kg), 西瓜一整个
        "express_pkg_yuan": 5.0,     # 快递包装(泡沫箱+填充) 元/件
    },
    "草莓": {
        "farm_yuan_per_jin": 2.50,
        "n1_labor": 0.40,
        "n1_broker": 0.12,
        "n1_local_transport": 0.05,
        "n2_sorting": 0.08,
        "n2_packaging": 0.60,        # 保鲜盒+冰袋
        "n2_storage": 0.10,
        "spoilage_pct": 0.18,
        "needs_cold_chain": True,
        "typical_weight_kg": 2.0,    # 电商通常发2kg保温箱装
        "express_pkg_yuan": 10.0,    # 保温箱+多个冰袋
    },
    "苹果": {
        "farm_yuan_per_jin": 0.80,
        "n1_labor": 0.10,
        "n1_broker": 0.04,
        "n1_local_transport": 0.03,
        "n2_sorting": 0.04,
        "n2_packaging": 0.08,
        "n2_storage": 0.03,
        "spoilage_pct": 0.05,
        "needs_cold_chain": False,
        "typical_weight_kg": 5.0,    # 电商通常5kg礼盒装
        "express_pkg_yuan": 4.0,
    },
    "西红柿": {
        "farm_yuan_per_jin": 0.60,
        "n1_labor": 0.08,
        "n1_broker": 0.03,
        "n1_local_transport": 0.03,
        "n2_sorting": 0.03,
        "n2_packaging": 0.05,
        "n2_storage": 0.03,
        "spoilage_pct": 0.12,
        "needs_cold_chain": False,
        "typical_weight_kg": 5.0,    # 电商通常5kg装
        "express_pkg_yuan": 3.5,
    },
}

# 主产区到主要城市的公路距离(公里)
DISTANCES = {
    "河南(西瓜/蔬菜)": {
        "北京": 700, "上海": 1000, "广州": 1500,
        "成都": 1200, "武汉": 500, "西安": 500,
        "杭州": 900, "南京": 800,
    },
    "山东(苹果/西瓜)": {
        "北京": 500, "上海": 800, "广州": 1700,
        "成都": 1500, "武汉": 750, "西安": 900,
        "杭州": 700, "南京": 600,
    },
    "云南(草莓/蔬菜)": {
        "北京": 2500, "上海": 2300, "广州": 1500,
        "成都": 900, "武汉": 1800, "西安": 1700,
        "杭州": 2200, "南京": 2100,
    },
    "广西(水果/蔬菜)": {
        "北京": 2100, "上海": 1700, "广州": 400,
        "成都": 1500, "武汉": 1300, "西安": 1800,
        "杭州": 1600, "南京": 1500,
    },
    "陕西(苹果)": {
        "北京": 1100, "上海": 1500, "广州": 2000,
        "成都": 700, "武汉": 1000, "西安": 30,
        "杭州": 1400, "南京": 1300,
    },
}

# 城市终端成本参数 (元/斤)
CITIES = {
    "北京":   {"rent": 0.45, "staff": 0.28, "tier": 1},
    "上海":   {"rent": 0.50, "staff": 0.30, "tier": 1},
    "广州":   {"rent": 0.42, "staff": 0.25, "tier": 1},
    "深圳":   {"rent": 0.48, "staff": 0.27, "tier": 1},
    "杭州":   {"rent": 0.35, "staff": 0.22, "tier": 2},
    "南京":   {"rent": 0.30, "staff": 0.20, "tier": 2},
    "成都":   {"rent": 0.28, "staff": 0.18, "tier": 2},
    "武汉":   {"rent": 0.25, "staff": 0.17, "tier": 2},
    "西安":   {"rent": 0.22, "staff": 0.15, "tier": 2},
    "郑州":   {"rent": 0.23, "staff": 0.15, "tier": 2},
}

# 物流成本 (元/斤/千公里) — 整车农产品
TRUCK_RATE_BASE = 0.15          # 普通货车
COLD_CHAIN_MULTIPLIER = 1.8     # 冷藏车倍率

WHOLESALE_MARKET_FEE_PCT = 0.04  # 批发市场综合费率(入场+管理+装卸)
WHOLESALE_MARGIN_PCT = 0.14      # 批发商毛利率
RETAIL_MARGIN_PCT = 0.18         # 零售商毛利率
RETAIL_UTILITIES_PCT = 0.06      # 水电+零售损耗

# 电商渠道参数
ECOM_PLATFORM_FEE_PCT = 0.06    # 抖音/淘宝平台服务费
EXPRESS_YUAN_PER_KG = 3.0       # 快递费元/kg (商家协议价，农产品重货适用)
EXPRESS_MIN_YUAN = 15.0         # 最低每件运费
