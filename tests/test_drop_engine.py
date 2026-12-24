import unittest
from drop_engine import choose_skin, item_weight

class DropEngineTests(unittest.TestCase):
    def test_filters_price_and_type(self):
        items = [
            {"id": 1, "item_type": "weapon_skin", "rarity": "Common", "price_gold": 10},
            {"id": 2, "item_type": "weapon_skin", "rarity": "Arcane", "price_gold": 50001},
            {"id": 3, "item_type": "sticker", "rarity": "Common", "price_gold": 1},
        ]
        self.assertEqual(choose_skin(items, __import__("random").Random(1))["id"], 1)

    def test_expensive_same_rarity_has_lower_weight(self):
        cheap = {"rarity": "Epic", "price_gold": 100}
        expensive = {"rarity": "Epic", "price_gold": 49000}
        self.assertLess(item_weight(expensive), item_weight(cheap))

    def test_rarity_reduces_weight(self):
        common = {"rarity": "Common", "price_gold": 1000}
        arcane = {"rarity": "Arcane", "price_gold": 1000}
        self.assertLess(item_weight(arcane), item_weight(common))

if __name__ == "__main__":
    unittest.main()
