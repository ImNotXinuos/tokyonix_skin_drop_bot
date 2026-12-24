"""Weighted skin drop selection. Lower price and rarity increase drop weight."""
from __future__ import annotations
import random
from typing import Any

RARITY_MULTIPLIER = {
    "Common": 1.00,
    "Uncommon": 0.65,
    "Rare": 0.32,
    "Epic": 0.12,
    "Legendary": 0.035,
    "Arcane": 0.008,
    "Nameless": 0.002,
}

def item_weight(item: dict[str, Any]) -> float:
    price = max(1, int(item.get("price_gold", 1)))
    rarity = str(item.get("rarity", "Common"))
    rarity_factor = RARITY_MULTIPLIER.get(rarity, 0.1)
    # Smoothly suppress expensive items; at 50k this factor is ~0.002.
    price_factor = 1.0 / ((1.0 + price / 2500.0) ** 2.2)
    return max(0.0000001, rarity_factor * price_factor)

def choose_skin(items: list[dict[str, Any]], rng: random.Random | None = None) -> dict[str, Any] | None:
    eligible = [x for x in items if 1 <= int(x.get("price_gold", 0)) <= 1000000 and x.get("item_type") in {"weapon_skin", "knife_skin", "glove_skin"}]
    if not eligible:
        return None
    weights = [item_weight(x) for x in eligible]
    return (rng or random).choices(eligible, weights=weights, k=1)[0]
