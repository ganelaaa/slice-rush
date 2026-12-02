"""Tests for the Inventory class in shop.py."""
from shop import Inventory


def test_use_available_ingredients_lowers_each_count():
    """Using ingredients that are in stock lowers each count by one."""
    inventory = Inventory({"tomato": 2, "pepperoni": 1}, {"tomato": 1, "pepperoni": 2})
    missing = inventory.use_ingredients(["tomato", "pepperoni"])
    assert missing == []
    assert inventory.stock == {"tomato": 1, "pepperoni": 0}


def test_missing_ingredient_leaves_stock_unchanged():
    """Requesting a missing ingredient changes nothing and reports it."""
    inventory = Inventory({"tomato": 2, "olive": 0}, {"tomato": 1, "olive": 2})
    missing = inventory.use_ingredients(["tomato", "olive"])
    assert missing == ["olive"]
    assert inventory.stock == {"tomato": 2, "olive": 0}
