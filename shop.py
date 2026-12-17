"""Shop logic for Slice Rush: ingredient inventory and the pizza shop."""
from pizza import Pizza


class Inventory:
    """Represent the pizza shop's ingredient stock.

    Attributes:
        stock (dict): Ingredient name mapped to how many are left.
        restock_prices (dict): Ingredient name mapped to rush restock price.
    """

    def __init__(self, stock, restock_prices):
        """Initialize the inventory.

        Primary author: Ganela Mayo-Johnson

        Args:
            stock (dict): Starting count for each ingredient.
            restock_prices (dict): Rush restock price for each ingredient.
        """
        self.stock = dict(stock)
        self.restock_prices = dict(restock_prices)

    def use_ingredients(self, names):
        """Use one of each ingredient, but only if all are in stock.

        Primary author: Ganela Mayo-Johnson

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

        Primary author: Obeyd Shifa
        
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

        Primary author: Angelina Nguyen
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

    def get_pizza_order(self):
        """Move to the next customer and start a new pizza.

        Primary author: Angelina Nguyen
        Technique claimed: 3 (f-strings containing expressions).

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

        Primary author: Angelina Nguyen
        Technique claimed: 2 (optional parameters).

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
                print(f"Not enough money - a rush restock costs ${price:.2f}.")
                return False
            self.money = self.inventory.rush_restock(name, self.money)
            self.clock += self.settings.get("restock_minutes", 2)
            self.inventory.use_ingredients([name])
            self.current_pizza.add_topping(name)
            return True

        if choice == "s":
            replacement = input("Which topping instead? ").strip()
            if self.inventory.stock.get(replacement, 0) > 0:
                self.inventory.use_ingredients([replacement])
                self.current_pizza.add_topping(replacement)
                return True
            print(f"We're out of {replacement} too.")
            return False

        print("No topping added.")
        return False

    @staticmethod
    def score_order(order, pizza, minutes_waited):
        """Score a served pizza and decide what the customer pays.

        Primary author: Ganela Mayo-Johnson
        Significant original algorithm. Technique claimed: 7 (set operations).

        Args:
            order (Order): The customer's request (sauce, toppings,
                patience, base_price, pickiness).
            pizza (Pizza): The pizza the player made (sauce, toppings,
                bake_style).
            minutes_waited (int): Minutes from the customer's arrival
                until the pizza was served.

        Returns:
            tuple: (payment, tip, rating_change, feedback) where feedback
                is a list of short messages for the player.
        """
        correct = order.toppings & pizza.toppings
        missing = order.toppings - pizza.toppings
        extra = pizza.toppings - order.toppings
        all_toppings = order.toppings | pizza.toppings

        accuracy = len(correct) / len(all_toppings) if all_toppings else 1.0
        if pizza.sauce != order.sauce:
            accuracy /= 2

        neatness = 1.0 if pizza.bake_style == "careful" else 0.6
        weight = 0.2 * order.pickiness
        quality = accuracy * (1 - weight) + neatness * weight

        minutes_late = max(0, minutes_waited - order.patience)
        quality = round(max(0.0, quality - 0.05 * minutes_late), 2)

        feedback = []
        if missing:
            feedback.append("Missing " + ", ".join(sorted(missing)))
        if extra:
            feedback.append("Did not ask for " + ", ".join(sorted(extra)))
        if pizza.sauce != order.sauce:
            feedback.append("Wrong sauce")
        if neatness < 1.0:
            feedback.append("A bit messy")
        if minutes_late:
            feedback.append(f"Waited {minutes_late} min too long")
        if not feedback:
            feedback.append("Perfect!")

        if quality < 0.3:
            return 0.0, 0.0, -1, feedback + ["Refused to pay"]

        base = order.base_price
        payment = round(base * quality, 2)
        if quality >= 0.9:
            tip, rating_change = round(base * 0.20, 2), 1
        elif quality >= 0.7:
            tip, rating_change = round(base * 0.10, 2), 0
        elif quality >= 0.5:
            tip, rating_change = 0.0, 0
        else:
            tip, rating_change = 0.0, -1
        return payment, tip, rating_change, feedback

    def serve_order(self, bake_style):
        """Bake and serve the current pizza, then update the shift.

        Primary author: Ganela Mayo-Johnson
        Technique claimed: 6 (sequence unpacking).

        Args:
            bake_style (str): "quick" or "careful".

        Returns:
            dict: The result for this order (customer, payment, tip,
                rating change, feedback, minutes waited).

        Raises:
            ValueError: If bake_style is not valid or no order is active.
        """
        bake_minutes = {"quick": self.settings.get("quick_minutes", 3),
                        "careful": self.settings.get("careful_minutes", 6)}
        if bake_style not in bake_minutes:
            raise ValueError("Bake style must be quick or careful.")
        if self.current_order is None or self.current_pizza is None:
            raise ValueError("There is no order to serve.")

        order = self.current_order
        self.current_pizza.bake_style = bake_style
        self.clock = max(self.clock, order.arrival_time) + bake_minutes[bake_style]
        waited = self.clock - order.arrival_time

        payment, tip, change, feedback = self.score_order(
            order, self.current_pizza, waited)
        self.money = round(self.money + payment + tip, 2)
        self.rating = max(0, min(5, self.rating + change))

        result = {"customer": order.customer_name, "payment": payment,
                  "tip": tip, "rating_change": change,
                  "feedback": feedback, "waited": waited}
        self.results.append(result)
        self.current_order = None
        self.current_pizza = None
        return result


if __name__ == "__main__":
    inventory = Inventory({"tomato": 2, "pepperoni": 1, "olive": 0},
                          {"tomato": 1, "pepperoni": 2, "olive": 2})
    print("Starting stock:", inventory.stock)
    print("Use tomato and pepperoni ->", inventory.use_ingredients(["tomato", "pepperoni"]))
    print("Stock now:", inventory.stock)
    print("Use tomato and olive ->", inventory.use_ingredients(["tomato", "olive"]))
    print("Stock unchanged:", inventory.stock)
