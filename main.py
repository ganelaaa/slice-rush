"""Text interface for Slice Rush."""
import argparse
import re

from data_loader import load_game_data
from pizza import Order, VALID_TOPPINGS
from shop import Inventory, PizzaShop

COMMAND_PATTERN = re.compile(r"^\s*(sauce|add|remove|bake|reject|help)\s*(.*?)\s*$",
                             re.IGNORECASE)
HELP_TEXT = """Commands:
  sauce <name>      change the sauce (tomato sauce or white sauce)
  add <topping>     add a topping
  remove <topping>  take a topping off
  bake quick        serve now (faster, messier)
  bake careful      serve neatly (slower, pays more)
  reject            turn the customer away (no pay, rating drops)
  help              show this list"""


def parse_command(text):
    """Turn player input like "add pepperoni" into an action and item.

    Primary author: Ganela Mayo-Johnson
    Technique claimed: 13 (regular expressions).

    Args:
        text (str): What the player typed.

    Returns:
        tuple or None: (action, item) in lowercase, or None if the input
            is not a valid command.
    """
    match = COMMAND_PATTERN.match(text)
    if not match:
        return None
    action, item = match.group(1).lower(), match.group(2).lower()
    needs_item = action in ("sauce", "add", "remove", "bake")
    if needs_item and not item:
        return None
    if action == "bake" and item not in ("quick", "careful"):
        return None
    return action, item


def build_orders(customers):
    """Create Order objects from the customer records in customers.json.

    Primary author: Ganela Mayo-Johnson

    Args:
        customers (list of dict): Customer records loaded from JSON.

    Returns:
        list of Order: One order per customer, in file order.
    """
    orders = []
    for customer in customers:
        sauces = [item for item in customer["order"] if item.endswith("sauce")]
        toppings = {item for item in customer["order"] if not item.endswith("sauce")}
        orders.append(Order(customer["name"], sauces[0] if sauces else "",
                            toppings, customer["patience"],
                            customer["base_price"], customer["pickiness"],
                            customer["arrival_time"]))
    return orders


def run_order_turn(shop):
    """Play one customer's order: show it, read commands, and serve it.

    Primary author: Ganela Mayo-Johnson

    Args:
        shop (PizzaShop): The current shift.

    Returns:
        dict or None: The order result, or None if no orders are left.
    """
    order = shop.get_pizza_order()
    if order is None:
        return None
    print(f"Patience: {order.patience} min | Price: ${order.base_price:.2f} | "
          f"Pickiness: {order.pickiness}/3 | Arrived at minute {order.arrival_time}")
    print(f"Clock: {shop.clock} min | Money: ${shop.money:.2f} | Rating: {shop.rating}/5")

    while True:
        pizza = shop.current_pizza
        toppings = ", ".join(sorted(pizza.toppings)) or "none"
        print(f"Your pizza: {pizza.sauce or 'no sauce'} with {toppings}")
        command = parse_command(input("> "))
        if command is None:
            print("Sorry, I didn't understand that. Type help to see commands.")
            continue
        action, item = command

        if action == "help":
            print(HELP_TEXT)
        elif action == "sauce":
            if item in ("tomato sauce", "white sauce"):
                pizza.sauce = item
            else:
                print("Sauce must be tomato sauce or white sauce.")
        elif action == "add":
            if item not in VALID_TOPPINGS:
                print(f"{item} isn't on the menu. Toppings: "
                      f"{', '.join(sorted(VALID_TOPPINGS))}")
            elif item in pizza.toppings:
                print(f"{item} is already on the pizza.")
            else:
                shop.choose_topping(item)
        elif action == "remove":
            if item in pizza.toppings:
                pizza.remove_topping(item)
                shop.inventory.stock[item] += 1
            else:
                print(f"{item} isn't on the pizza.")
        elif action == "reject":
            shop.rating = max(0, shop.rating - 1)
            for topping in pizza.toppings:
                shop.inventory.stock[topping] += 1
            result = {"customer": order.customer_name, "payment": 0.0, "tip": 0.0,
                      "rating_change": -1, "feedback": ["Order rejected"],
                      "waited": 0}
            shop.results.append(result)
            shop.current_order = shop.current_pizza = None
            print(f"You turned {order.customer_name} away. Rating -1.")
            return result
        elif action == "bake":
            result = shop.serve_order(item)
            print(f"{order.customer_name} paid ${result['payment']:.2f} "
                  f"+ ${result['tip']:.2f} tip | rating {result['rating_change']:+d}")
            print("Feedback:", "; ".join(result["feedback"]))
            return result


def show_shift_summary(shop):
    """Print the end of shift report, including win or loss.

    Primary author: Ganela Mayo-Johnson
    Technique claimed: 9 (key function with sorted()).

    Args:
        shop (PizzaShop): The finished shift.
    """
    goal = shop.settings.get("money_goal", 50)
    print("\n===== End of shift =====")
    print(f"Total earned: ${shop.money:.2f} (goal ${goal:.2f})")
    print(f"Final rating: {shop.rating}/5")
    ranked = sorted(shop.results, key=lambda r: r["payment"] + r["tip"], reverse=True)
    print("Orders, best to worst:")
    for rank, result in enumerate(ranked, start=1):
        print(f"  {rank}. {result['customer']}: "
              f"${result['payment'] + result['tip']:.2f} "
              f"({'; '.join(result['feedback'])})")
    print("You win! Great shift." if shop.money >= goal
          else "You didn't reach the goal this time.")


def parse_args(arg_list=None):
    """Read optional command line arguments.

    Primary author: Ganela Mayo-Johnson
    Technique claimed: 5 (ArgumentParser).

    Args:
        arg_list (list of str, optional): Arguments to parse; uses
            sys.argv when None.

    Returns:
        argparse.Namespace: Has a data attribute with the data folder path.
    """
    parser = argparse.ArgumentParser(description="Play Slice Rush.")
    parser.add_argument("--data", default="data",
                        help="folder with customers, ingredients, settings")
    return parser.parse_args(arg_list)


def main():
    """Load data and run one full shift."""
    args = parse_args()
    try:
        data = load_game_data(args.data)
    except (FileNotFoundError, ValueError) as error:
        print(f"Could not start the game: {error}")
        return
    ingredients = data["ingredients"]
    inventory = Inventory(ingredients["stock"], ingredients["restock_prices"])
    total = data["settings"]["total_orders"]
    shop = PizzaShop(inventory, build_orders(data["customers"])[:total],
                     data["settings"])
    print("Welcome to Slice Rush! Earn "
          f"${shop.settings.get('money_goal', 50)} in {total} orders.")
    print(HELP_TEXT)
    while run_order_turn(shop) is not None:
        pass
    show_shift_summary(shop)


if __name__ == "__main__":
    main()
