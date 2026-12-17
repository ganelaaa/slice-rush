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


from main import parse_command
from pizza import Order, Pizza
from shop import PizzaShop

WORKED_ORDER = Order("Maya", "tomato sauce", {"pepperoni", "mushroom", "olive"},
                     patience=8, base_price=12.0, pickiness=2, arrival_time=0)


def test_score_order_fast_and_wrong():
    """Proposal worked example A: quick, one wrong topping, pays $6.48."""
    pizza = Pizza("tomato sauce", {"pepperoni", "mushroom", "onion"}, "quick")
    payment, tip, rating, feedback = PizzaShop.score_order(WORKED_ORDER, pizza, 5)
    assert (payment, tip, rating) == (6.48, 0.0, 0)
    assert "Missing olive" in feedback


def test_score_order_slow_and_right():
    """Proposal worked example B: careful and correct but 2 minutes late."""
    pizza = Pizza("tomato sauce", {"pepperoni", "mushroom", "olive"}, "careful")
    payment, tip, rating, feedback = PizzaShop.score_order(WORKED_ORDER, pizza, 10)
    assert (payment, tip, rating) == (10.8, 2.4, 1)


def test_score_order_refuses_when_quality_too_low():
    """Boundary case: wrong sauce, no correct toppings, very late pays nothing."""
    pizza = Pizza("white sauce", {"onion"}, "quick")
    payment, tip, rating, feedback = PizzaShop.score_order(WORKED_ORDER, pizza, 30)
    assert (payment, tip, rating) == (0.0, 0.0, -1)
    assert "Refused to pay" in feedback


def test_serve_order_updates_money_clock_and_rating():
    """Serving a perfect careful pizza adds pay and tip and moves the clock."""
    from shop import Inventory
    shop = PizzaShop(Inventory({"pepperoni": 1}, {"pepperoni": 2.0}),
                     [Order("Sam", "tomato sauce", {"pepperoni"}, 10, 10.0, 1, 0)],
                     {"starting_rating": 3, "careful_minutes": 6})
    shop.get_pizza_order()
    shop.choose_topping("pepperoni")
    result = shop.serve_order("careful")
    assert (shop.money, shop.clock, shop.rating) == (12.0, 6, 4)
    assert result["feedback"] == ["Perfect!"]
    assert shop.inventory.stock["pepperoni"] == 0


def test_parse_command_rejects_invalid_input():
    """Valid commands are parsed; unknown or incomplete ones return None."""
    assert parse_command("Add Pepperoni") == ("add", "pepperoni")
    assert parse_command("bake careful") == ("bake", "careful")
    assert parse_command("dance") is None
    assert parse_command("bake slowly") is None
