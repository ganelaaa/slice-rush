"""Load Slice Rush game data from the data folder."""

import json
from pathlib import Path

REQUIRED_FILES = ("customers.json", "ingredients.json", "settings.json")


def _read_json(path):
    """Read one JSON file and return its contents.

    Primary author: Joel Simmons
    Techniques claimed: 4 (with statements), 12 (json.load).

    Raises FileNotFoundError if the file is missing and ValueError if the
    file is not valid JSON.
    """
    if not path.exists():
        raise FileNotFoundError(f"Missing data file: {path}")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"{path.name} is not valid JSON: {e}") from e


def _check_ingredients(ingredients):
    """Check the "stock" and "restock_prices" sections of ingredients.json.

    Primary author: Joel Simmons

    Stock amounts must be non-negative whole numbers, prices must be
    non-negative numbers, and both sections must list the same ingredients.
    """
    if not isinstance(ingredients, dict):
        raise ValueError("ingredients.json must be an object")
    for section in ("stock", "restock_prices"):
        if not isinstance(ingredients.get(section), dict) or not ingredients[section]:
            raise ValueError(f"ingredients.json needs a non-empty '{section}' section")

    stock = ingredients["stock"]
    prices = ingredients["restock_prices"]

    if set(stock) != set(prices):
        missing_price = sorted(set(stock) - set(prices))
        missing_stock = sorted(set(prices) - set(stock))
        raise ValueError(
            "stock and restock_prices must list the same ingredients "
            f"(no price: {missing_price}, no stock: {missing_stock})"
        )

    for name, amount in stock.items():
        if not isinstance(amount, int) or isinstance(amount, bool) or amount < 0:
            raise ValueError(f"Stock for '{name}' must be a whole number 0 or more")
    for name, price in prices.items():
        if not isinstance(price, (int, float)) or isinstance(price, bool) or price < 0:
            raise ValueError(f"Restock price for '{name}' must be 0 or more")


def _check_customers(customers, ingredients):
    """Make sure each customer has a name, patience, and a valid order."""
    if not isinstance(customers, list) or not customers:
        raise ValueError("customers.json must be a non-empty list")
    for i, customer in enumerate(customers):
        for key in ("name", "order", "patience"):
            if key not in customer:
                raise ValueError(f"Customer #{i + 1} is missing '{key}'")
        if not isinstance(customer["patience"], int) or customer["patience"] <= 0:
            raise ValueError(
                f"Customer '{customer['name']}' needs a positive whole-number patience"
            )
        for item in customer["order"]:
            if item not in ingredients["stock"]:
                raise ValueError(
                    f"Customer '{customer['name']}' orders unknown ingredient '{item}'"
                )


def _check_settings(settings, customers):
    """Make sure there are enough customers for the number of orders."""
    if not isinstance(settings, dict):
        raise ValueError("settings.json must be an object")
    total = settings.get("total_orders", 7)
    if not isinstance(total, int) or total <= 0:
        raise ValueError("'total_orders' must be a positive whole number")
    if len(customers) < total:
        raise ValueError(
            f"Need at least {total} customers but only found {len(customers)}"
        )
    settings["total_orders"] = total


def load_game_data(folder):
    """Load and check customers, ingredients, and settings.

    Primary author: Joel Simmons
    Technique claimed: 8 (comprehensions).

    Args:
        folder (str or Path): folder containing customers.json,
            ingredients.json, and settings.json.

    Returns:
        dict: {"customers": list, "ingredients": dict, "settings": dict}.
            "ingredients" keeps the file's layout:
            {"stock": {...}, "restock_prices": {...}}

    Raises:
        FileNotFoundError: if a data file is missing.
        ValueError: if a file is not valid JSON or has bad data.
    """
    folder = Path(folder)
    data = {
        name.removesuffix(".json"): _read_json(folder / name)
        for name in REQUIRED_FILES
    }
    _check_ingredients(data["ingredients"])
    _check_customers(data["customers"], data["ingredients"])
    _check_settings(data["settings"], data["customers"])
    return data
