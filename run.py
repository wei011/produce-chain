#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
农产品供应链成本拆解器 CLI

用法:
  python3 run.py
  python3 run.py --product 西瓜 --origin 河南(西瓜/蔬菜) --city 上海
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.engine import analyze, products, origins, cities

BANNER = """
┌─────────────────────────────────────────────────────────┐
│        农产品供应链成本拆解器  produce-chain            │
│   wei011/produce-chain  |  MIT  |  数据 0 手填           │
└─────────────────────────────────────────────────────────┘
"""


def bar(val, max_val=3.0, width=30, char="█"):
    filled = int(val / max_val * width)
    return char * filled + "░" * (width - filled)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--product", default=None)
    parser.add_argument("--origin",  default=None)
    parser.add_argument("--city",    default=None)
    args = parser.parse_args()

    print(BANNER)

    ps = products()
    os_ = origins()
    cs = cities()

    # 选品
    if args.product and args.product in ps:
        prod = args.product
    else:
        print("可选商品：" + " | ".join(f"[{i+1}]{p}" for i, p in enumerate(ps)))
        try:
            idx = int(input("选择商品编号 [1]: ").strip() or "1") - 1
            prod = ps[idx]
        except Exception:
            prod = ps[0]

    # 选产地
    if args.origin and args.origin in os_:
        orig = args.origin
    else:
        print("\n可选产地：" + " | ".join(f"[{i+1}]{o}" for i, o in enumerate(os_)))
        try:
            idx = int(input("选择产地编号 [1]: ").strip() or "1") - 1
            orig = os_[idx]
        except Exception:
            orig = os_[0]

    # 选目标城市
    if args.city and args.city in cs:
        city = args.city
    else:
        print("\n可选城市：" + " | ".join(f"[{i+1}]{c}" for i, c in enumerate(cs)))
        try:
            idx = int(input("选择城市编号 [1]: ").strip() or "1") - 1
            city = cs[idx]
        except Exception:
            city = cs[0]

    res = analyze(prod, orig, city)
    chain = res["chain"]
    cf = res["counterfactual"]
    comp = res["channel_compare"]

    print(f"\n{'='*60}")
    print(f"  {prod} | {orig} → {city} ({chain['dist_km']} km)")
    print(f"  产地 {chain['farm']:.2f} 元/斤  →  终端 {chain['final']:.2f} 元/斤")
    print(f"  差价倍数: {chain['markup_ratio']}x    总差价: {chain['gap']:.2f} 元/斤")
    print(f"{'='*60}")

    print("\n── 成本瀑布图 ──\n")
    print(f"{'节点':<14} {'新增':>6}  {'累计':>6}  {'占比':>5}  条形图")
    print("-" * 60)
    for nd in chain["nodes"]:
        pct = nd["cost"] / chain["final"] * 100
        print(f"  {nd['name']:<12} {nd['cost']:>6.3f}  {nd['accumulated']:>6.3f}  "
              f"{pct:>4.1f}%  {bar(nd['cost'])}")
        for comp_name, comp_val in nd["components"].items():
            if comp_val > 0.001:
                print(f"    └ {comp_name:<12} {comp_val:>6.3f}")

    print(f"\n── 差价去向：{chain['gap']:.2f} 元/斤 被谁拿走了？ ──\n")
    for k, v in chain["attribution"].items():
        pct = v / chain["gap"] * 100
        print(f"  {k:<14} {v:.3f} 元  ({pct:.1f}%)")

    print(f"\n── 反事实：消灭各环节，能省多少？ ──\n")
    print(f"{'方案':<20}  {'终端价':>6}  {'节省':>6}  {'降幅':>6}  结论")
    print("-" * 65)
    for s in cf:
        print(f"  {s['name']:<18}  {s['new_price']:>6.2f}  "
              f"{s['savings']:>+6.3f}  {s['pct_drop']:>5.1f}%  {s['verdict']}")
        print(f"    ↳ {s['note']}")

    print(f"\n── 渠道对比 ──\n")
    for ch in comp["channels"]:
        marker = "◀ 最便宜" if ch["price"] == min(x["price"] for x in comp["channels"]) else ""
        print(f"  {ch['name']:<16}  {ch['price']:>6.2f} 元/斤  {marker}")
        print(f"    └ {ch['note']}")

    print(f"\n数据来源: 农业农村部批发价格监测 / 2026生鲜供应链报告 / 交通运输部物流数据")
    print("GitHub: wei011/produce-chain  |  MIT  |  零依赖\n")


if __name__ == "__main__":
    main()
