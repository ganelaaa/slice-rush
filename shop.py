"""Shop logic for Slice Rush: ingredient inventory and the pizza shop."""


class Inventory:
    """Represent the pizza shop's ingredient stock.

    Attributes:
        stock (dict): Ingredient name mapped to how many are left.
        restock_prices (dict): Ingredient name mapped to rush restock price.
    """

    def __init__(self, stock, restock_prices):
        """Initialize the inventory.

        Group Member: Ganela Mayo-Johnson

        Args:
            stock (dict): Starting count for each ingredient.
            restock_prices (dict): Rush restock price for each ingredient.
        """
        self.stock = dict(stock)
        self.restock_prices = dict(restock_prices)

    def use_ingredients(self, names):
        """Use one of each ingredient, but only if all are in stock.

        Group Member: Ganela Mayo-Johnson

        Args:
            names (list of str): Ingredients needed for a pizza.

        Returns:
            list of str: Missing ingredients. An empty list means the
                ingredients were used and stock was updated.
        """
        missing = [name for name in names if self.stock.get(name, 0) < 1]
        if missing:
            return missing
        for name in names:
            self.stock[name] -= 1
        return []

    def rush_restock(self, name, money):
        """If the player has enough money, restock the given ingredient.
        
        Args:
            name (str): The ingredient to restock.
            money (float): The player's current amount of money.
        
        Returns: 
            The player's remaining money after restocking, 
            or the original amount of money if they didn't have enough for the restock."""
            
        if name not in self.restock_prices:
            raise ValueError(f"Invalid ingredient: {name}")

        price = self.restock_prices[name]

        if money >= price:
            self.stock[name] += 1
            return money - price

        return money


class PizzaShop:
    """Represent one full shift at the pizza shop.

    Attributes:
        inventory (Inventory): The shop's ingredient stock.
        orders (list): Orders still waiting to be served.
        current_order: The order being made now, or None.
        current_pizza: The pizza being built now, or None.
        money (float): Money earned so far.
        rating (int): The shop's rating.
        clock (int): Minutes into the shift.
        results (list): Finished order results.
    """

    def __init__(self, inventory, orders, settings):
        """Set up a new shift.

        Group Member: Angelina Nguyen
        """
        self.inventory = inventory
        self.orders = orders
        self.settings = settings
        self.current_order = None
        self.current_pizza = None
        self.money = 0.0
        self.rating = settings.get("starting_rating", 5)
        self.clock = 0
        self.results = []
        raise NotImplementedError

    def get_pizza_order(self):
        """Move to the next customer and start a new pizza.

        Group Member: Angelina Nguyen

        Returns:
            Order: The next order, or None if no orders remain.
        """
        if not self.orders:
            return None
        order = self.orders.pop(0)
        print(f"\n{order.customer_name} wants a pizza with "
              f"{order.sauce} and {' , '.join(sorted(order.toppings))}.")
        self.current_order = order
        self.current_pizza = Pizza(sauce=order.sauce)
        return order

    def choose_topping(self, name, substitute_for=None):
        """Add a topping to the current pizza, handling missing stock.

        Group Member: Angelina Nguyen
        
        Args:
            name (str): The topping the player wants to add.
            substitute_for (str, optional): The topping this replaces
                if the player is substracting for an unavailable one.

        Returns:
            bool: True if a topping was added, False otherwise.
        """
        if self.inventory.stock.get(name, 0) > 0:
            self.inventory.use_ingredients([name])
            self.current_pizza.add_topping(name)
            return True

        print(f"\nWe're out of {name}.")
        choice = input("Substitute another topping (s) or rush restock (r)? ").strip().lower()

        if choice == "r":
            price = self.inventory.restock_prices.get(name, 0)
            if self.money < price:
                print(f"Not enough money - a rush restock costs ${price{.")
                return False
            self.money = self.inventory.rush_restock(name, self.money)
            self.clock += self.settings.get("restock_minutes", 2)
            self.inventory.use_ingredients([name])
            self.current_pizza.add_topping(name)
            return True

        if choice == "s":
            replacement = input("Which topping instead? ").strip()
            if self.invenotry.stock.get(replacement, 0) > 0:
                self.inventory.use_ingredients([replacement])
                self.current_pizza.add_topping(replacement)
                return True
            print(f"We're out of {replacement} too.")
            return False

        print("No topping added.")
        return True

if __name__ == "__main__":
    inventory = Inventory({"tomato": 2, "pepperoni": 1, "olive": 0},
                          {"tomato": 1, "pepperoni": 2, "olive": 2})
    print("Starting stock:", inventory.stock)
    print("Use tomato and pepperoni ->", inventory.use_ingredients(["tomato", "pepperoni"]))
    print("Stock now:", inventory.stock)
    print("Use tomato and olive ->", inventory.use_ingredients(["tomato", "olive"]))
    print("Stock unchanged:", inventory.stock)
