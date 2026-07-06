# -*- coding: utf-8 -*-
from .data import PRODUCTS, DISTANCES, CITIES
from .chain import calculate, counterfactual, channel_compare


def products():
    return list(PRODUCTS.keys())


def origins():
    return list(DISTANCES.keys())


def cities():
    return list(CITIES.keys())


def analyze(product_key: str, origin: str, city: str) -> dict:
    if product_key not in PRODUCTS:
        raise ValueError(f"不支持的商品: {product_key}")
    if origin not in DISTANCES:
        raise ValueError(f"不支持的产地: {origin}")
    if city not in CITIES:
        raise ValueError(f"不支持的城市: {city}")

    result = calculate(product_key, origin, city)
    cf = counterfactual(result)
    comp = channel_compare(product_key, origin, city)

    return {
        "chain": result,
        "counterfactual": cf,
        "channel_compare": comp,
    }
