# 🥬 Agricultural Supply Chain Cost Analyzer

> Enter a product + origin + city → get a full cost waterfall from farm gate to retail shelf, a counterfactual simulation ("what if you eliminated each middleman?"), and a three-channel price comparison.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Dependencies](https://img.shields.io/badge/dependencies-0-brightgreen)
![License](https://img.shields.io/badge/license-MIT-yellow)

**Key finding**: The "evil middleman" takes about 6% of the price gap. The other 94% is structural cost — logistics, rent, packaging, spoilage, and labor. Eliminating brokers saves ~2%. Switching to live-streaming e-commerce for heavy produce (watermelon) costs **36% more** due to express freight.

## Quick start

```bash
git clone https://github.com/wei011/produce-chain.git
cd produce-chain

# Web interface (recommended)
python3 webapp/server.py --port 8080
# → open http://localhost:8080

# CLI
python3 run.py --product 西瓜 --origin "河南(西瓜/蔬菜)" --city 上海
```

## What it computes

### Cost waterfall (6 nodes)

| Node | What it covers |
|------|----------------|
| Farm gate | Origin purchase price |
| Harvest & aggregation | Picking labor, local transport, origin broker fee |
| Sorting & packaging | Grading workers, packaging materials, warehouse rent |
| Long-haul + wholesale market | Truck freight (scaled by distance), market entry fees, spoilage |
| Wholesale margin | Distributor markup |
| Retail terminal | Store rent, staff, utilities, spoilage, retailer margin |

### Counterfactual simulation

For each node: "if you eliminated this, what would the retail price be?"

Results for watermelon (Henan → Beijing):
- Eliminate origin broker: **−2%** (labor costs remain)
- Eliminate wholesale market + distributor: **−7.6%**  
- Switch to live-streaming e-commerce: **+36% more expensive** (express freight ¥1.81/jin)
- Halve city commercial rent: **−11.4%** (biggest lever, but structurally fixed)
- Perfect cold chain (zero spoilage): **−3.5%**

### Three-channel comparison

Traditional retail vs. live-streaming e-commerce vs. community group-buying — which is actually cheapest?

## Data sources

All cost parameters from public sources — no numbers hand-crafted:
- Ministry of Agriculture wholesale price monitoring
- 2026 China Fresh Supply Chain Industry Report (界面新闻)
- Ministry of Transport freight cost statistics
- MOC agricultural product market data (pfsc.agri.cn)

## Coverage

**Products**: 西瓜 (watermelon), 草莓 (strawberry), 苹果 (apple), 西红柿 (tomato)  
**Origins**: 河南, 山东, 云南, 广西, 陕西  
**Cities**: 北京, 上海, 广州, 深圳, 杭州, 南京, 成都, 武汉, 西安, 郑州

```
License: MIT | Dependencies: 0 | Start: python3 webapp/server.py
```
