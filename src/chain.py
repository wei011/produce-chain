# -*- coding: utf-8 -*-
"""
成本链路计算引擎 —— 一颗西瓜从田间到餐桌的每一分钱。

链路分六层：
  L0 产地收购 → L1 采摘集货 → L2 分拣包装
  → L3 长途物流+批发市场 → L4 批发商 → L5 零售终端

每层输出：本层新增成本 + 累计到本层的价格 + 成本细项
"""
from .data import (
    PRODUCTS, DISTANCES, CITIES,
    TRUCK_RATE_BASE, COLD_CHAIN_MULTIPLIER,
    WHOLESALE_MARKET_FEE_PCT, WHOLESALE_MARGIN_PCT,
    RETAIL_MARGIN_PCT, RETAIL_UTILITIES_PCT,
    ECOM_PLATFORM_FEE_PCT, EXPRESS_YUAN_PER_KG, EXPRESS_MIN_YUAN,
)


def calculate(product_key: str, origin: str, city: str) -> dict:
    p = PRODUCTS[product_key]
    c = CITIES[city]
    dist_km = DISTANCES.get(origin, {}).get(city, 1000)

    farm = p["farm_yuan_per_jin"]

    # L1: 采摘与集货
    n1_components = {
        "采摘人工": p["n1_labor"],
        "产地经纪人": p["n1_broker"],
        "短途运输": p["n1_local_transport"],
    }
    n1 = sum(n1_components.values())
    acc1 = farm + n1

    # L2: 分拣包装
    n2_components = {
        "分拣工人": p["n2_sorting"],
        "包装材料": p["n2_packaging"],
        "仓储场地": p["n2_storage"],
    }
    n2 = sum(n2_components.values())
    acc2 = acc1 + n2

    # L3: 长途物流 + 批发市场
    rate = TRUCK_RATE_BASE * (COLD_CHAIN_MULTIPLIER if p["needs_cold_chain"] else 1.0)
    long_haul = rate * dist_km / 1000
    market_fee = acc2 * WHOLESALE_MARKET_FEE_PCT
    spoilage = acc2 * p["spoilage_pct"]
    n3_components = {
        "长途货运": round(long_haul, 4),
        "批发市场费": round(market_fee, 4),
        "在途损耗折旧": round(spoilage, 4),
    }
    n3 = sum(n3_components.values())
    acc3 = acc2 + n3

    # L4: 批发商
    wholesale_margin = acc3 * WHOLESALE_MARGIN_PCT
    n4_components = {"批发商毛利": round(wholesale_margin, 4)}
    n4 = sum(n4_components.values())
    acc4 = acc3 + n4

    # L5: 零售终端
    utilities = acc4 * RETAIL_UTILITIES_PCT
    retail_margin = acc4 * RETAIL_MARGIN_PCT
    n5_components = {
        "店面租金": c["rent"],
        "员工成本": c["staff"],
        "水电与损耗": round(utilities, 4),
        "零售商毛利": round(retail_margin, 4),
    }
    n5 = sum(n5_components.values())
    final = acc4 + n5

    nodes = [
        _node("farm",  "产地收购价",        farm,  farm,  {"产地收购价": farm}),
        _node("n1",    "采摘与集货",         n1,    acc1,  n1_components),
        _node("n2",    "分拣包装",           n2,    acc2,  n2_components),
        _node("n3",    "长途物流+批发市场",  n3,    acc3,  n3_components),
        _node("n4",    "批发商利润",         n4,    acc4,  n4_components),
        _node("n5",    "零售终端",           n5,    final, n5_components),
    ]

    # 谁拿了差价：归因分析
    gap = final - farm
    attribution = {
        "真实物流成本":   long_haul + c["rent"] + c["staff"],
        "损耗与包装":     p["n2_packaging"] + spoilage + utilities,
        "劳动人工":       p["n1_labor"] + p["n2_sorting"] + p["n2_storage"],
        "平台与税费":     market_fee + p["n1_broker"] + p["n1_local_transport"],
        "经营者利润":     wholesale_margin + retail_margin,
    }

    return {
        "product": product_key,
        "origin": origin,
        "city": city,
        "dist_km": dist_km,
        "farm": farm,
        "final": round(final, 2),
        "gap": round(gap, 2),
        "markup_ratio": round(final / farm, 1),
        "nodes": nodes,
        "attribution": {k: round(v, 3) for k, v in attribution.items()},
    }


def counterfactual(result: dict) -> list:
    """反事实模拟：消灭各节点/换渠道，终端价格会降多少？"""
    nodes = result["nodes"]
    final = result["final"]
    p = PRODUCTS[result["product"]]

    scenarios = []

    # 1. 消灭产地经纪人
    broker = nodes[1]["components"]["产地经纪人"]
    scenarios.append({
        "name": "消灭产地经纪人",
        "savings": round(broker, 3),
        "new_price": round(final - broker, 2),
        "pct_drop": round(broker / final * 100, 1),
        "verdict": "收效甚微",
        "note": "农民仍需组织采摘、称重、联系运输，成本并未消失",
    })

    # 2. 消灭批发市场
    mfee = nodes[3]["components"]["批发市场费"]
    margin4 = nodes[4]["cost"]
    saves2 = mfee + margin4
    scenarios.append({
        "name": "消灭批发市场+批发商",
        "savings": round(saves2, 3),
        "new_price": round(final - saves2, 2),
        "pct_drop": round(saves2 / final * 100, 1),
        "verdict": "略有帮助",
        "note": "聚散功能由谁承担？零售商直接对接农户，协调成本反弹",
    })

    # 3. 直播电商直销
    # 省去：批发市场费、批发商、零售租金、零售员工、水电损耗、零售毛利
    saves_ecom = (mfee + margin4
                  + nodes[5]["components"]["店面租金"]
                  + nodes[5]["components"]["员工成本"]
                  + nodes[5]["components"]["水电与损耗"]
                  + nodes[5]["components"]["零售商毛利"])
    # 加上：平台费(6%)、快递费、快递包装
    # 快递费：按件重量计算，最低8元
    weight_jin = p["typical_weight_kg"] * 2
    express_cost = max(EXPRESS_MIN_YUAN, p["typical_weight_kg"] * EXPRESS_YUAN_PER_KG)
    express_per_jin = (express_cost + p["express_pkg_yuan"]) / weight_jin
    platform_fee_per_jin = result["farm"] * ECOM_PLATFORM_FEE_PCT
    adds_ecom = express_per_jin + platform_fee_per_jin
    net_ecom = saves_ecom - adds_ecom
    scenarios.append({
        "name": "直播/电商直销",
        "savings": round(net_ecom, 3),
        "new_price": round(final - net_ecom, 2),
        "pct_drop": round(net_ecom / final * 100, 1),
        "verdict": "重货更贵" if net_ecom < 0 else "略便宜",
        "note": (f"快递+包装 {round(express_per_jin,2)}元/斤 + 平台抽成 "
                 f"{round(platform_fee_per_jin,2)}元/斤，"
                 + ("合计比省下的零售成本还贵" if net_ecom < 0 else "轻货有微弱优势")),
    })

    # 4. 零售租金降低一半
    rent = nodes[5]["components"]["店面租金"]
    scenarios.append({
        "name": "城市商业租金降50%",
        "savings": round(rent * 0.5, 3),
        "new_price": round(final - rent * 0.5, 2),
        "pct_drop": round(rent * 0.5 / final * 100, 1),
        "verdict": "效果最明显",
        "note": "城市地租是终端价格最大的单一成本，但这不在农民和商贩手里",
    })

    # 5. 消灭在途损耗（完美冷链）
    spoilage = nodes[3]["components"]["在途损耗折旧"]
    scenarios.append({
        "name": "消灭在途损耗（完美冷链）",
        "savings": round(spoilage, 3),
        "new_price": round(final - spoilage, 2),
        "pct_drop": round(spoilage / final * 100, 1),
        "verdict": "有限帮助",
        "note": "冷链投资本身也是成本，需要系统性农业基础设施升级",
    })

    return scenarios


def channel_compare(product_key: str, origin: str, city: str) -> dict:
    """三种渠道的终端价格对比：传统/直播电商/社区团购。"""
    base = calculate(product_key, origin, city)
    p = PRODUCTS[product_key]

    # 传统渠道
    trad_price = base["final"]

    # 直播/快递电商（跳过批发+零售，换成平台+快递）
    nodes = base["nodes"]
    weight_jin = p["typical_weight_kg"] * 2
    express_cost = max(EXPRESS_MIN_YUAN, p["typical_weight_kg"] * EXPRESS_YUAN_PER_KG)
    express_per_jin = (express_cost + p["express_pkg_yuan"]) / weight_jin
    platform_fee = base["farm"] * ECOM_PLATFORM_FEE_PCT
    # 基础成本到 L2 结束
    base_to_l2 = base["farm"] + nodes[1]["cost"] + nodes[2]["cost"]
    # 加上长途物流（仍需要）
    long_haul = nodes[3]["components"]["长途货运"]
    ecom_price = base_to_l2 + long_haul + express_per_jin + platform_fee

    # 社区团购（减少零售租金，但有平台抽+最后一公里）
    # 社区团购节省零售租金+部分员工，加上5%平台佣金+0.3元/斤最后一公里
    community_saves = (nodes[5]["components"]["店面租金"] * 0.7
                       + nodes[5]["components"]["员工成本"] * 0.5)
    community_adds = base["final"] * 0.05 + 0.30  # 平台5%+社区配送
    community_price = trad_price - community_saves + community_adds

    return {
        "product": product_key,
        "origin": origin,
        "city": city,
        "channels": [
            {"name": "传统批发零售",
             "price": round(trad_price, 2),
             "note": "多层中间环节，城市高租金集中体现"},
            {"name": "直播/快递电商",
             "price": round(ecom_price, 2),
             "note": f"重货({p['typical_weight_kg']}kg)快递费压垮省下的租金"},
            {"name": "社区团购",
             "price": round(community_price, 2),
             "note": "预购减损耗，轻量配送，性价比最优"},
        ],
    }


def _node(nid, name, cost, acc, components):
    return {
        "id": nid, "name": name,
        "cost": round(cost, 4),
        "accumulated": round(acc, 4),
        "components": {k: round(v, 4) for k, v in components.items()},
    }
