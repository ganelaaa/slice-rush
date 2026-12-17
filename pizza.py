"""Pizza and Order classes for Slice Rush."""
import json
from pathlib import Path

with open(Path(__file__).parent / "data" / "ingredients.json", "r") as file:
    ingredients = json.load(file)

VALID_TOPPINGS = {
    name for name in ingredients["stock"]
    if not name.endswith("sauce")
    }


class Pizza:
    
    """
    Represents a pizza that the player is currently building.

    The player can select a sauce, add or remove toppings, and
    choose between quick and careful baking. The completed pizza
    will be compared against a customer's Order object to
    determine its accuracy and overall quality.

    Attributes:
        sauce (str): The sauce selected by the player.
        toppings (set): A set of toppings currently on the pizza.
        bake_style (str): The selected baking method, either
            "quick" or "careful".

    Methods:
        __init__():
            Initializes a new Pizza object.

        add_topping(name):
            Checks whether a topping is valid and is not already
            on the pizza. Adds the topping if both conditions
            are satisfied. Raises an error otherwise.

        remove_topping(name):
            Removes the specified topping from the pizza.

        __eq__(other):
            Compares two pizzas based on their sauce and toppings.
            Returns True if both match and False otherwise.
            Baking style is not considered in this comparison.

    Additional Notes:
        - Toppings must be stored as a set.
        - Quick baking has a neatness score of 0.6.
        - Careful baking has a neatness score of 1.0.
        - Careful baking takes 3 additional minutes.
        - Ingredient availability and stock deductions are
          handled by the Inventory and PizzaShop classes.
        - Payment and quality calculations are handled by
          PizzaShop.score_order().
    """
    def __init__(self, sauce: str = "tomato sauce",  toppings: set = (), bake_style: str = "careful"):
        if not toppings:
            """If toppings is none, initialize as empty set"""
            toppings = set()
        
        self.sauce = sauce
        self.toppings = set(toppings)
        self.bake_style = bake_style


    def add_topping(self, name: str):
        if name in self.toppings:
            raise ValueError(f'Topping "{name}" is already on the pizza.')
        elif name not in VALID_TOPPINGS:
            raise ValueError(f"Invalid topping: {name}.")
                    
        self.toppings.add(name)        

    def remove_topping(self, name: str):
        self.toppings.discard(name)
        
    def __eq__(self, other):
        """Compare two pizzas by sauce and toppings.

        Primary author: Obeyd Shifa
        Technique claimed: 14 (magic methods).
        """
        if not isinstance(other, Pizza):
            raise TypeError("Not a pizza object.")
        return self.sauce == other.sauce and self.toppings == other.toppings


class Order:
    """
    Represents an individual customer's pizza order.

    Each customer requests a specific sauce and combination of
    toppings. Customers also have different patience and pickiness
    levels, which affect how they evaluate the completed pizza.

    Order objects are created using customer information loaded
    from data/customers.json. Each Order is compared against the
    player's completed Pizza object when the pizza is served.

    Attributes:
        customer_name (str): The name of the customer.

        sauce (str): The sauce requested by the customer.

        toppings (set): A set of toppings requested by the
            customer.

        patience (int): The number of minutes the customer
            is willing to wait before a penalty is applied
            to the pizza's quality score.

        base_price (float): The original price of the pizza
            before adjustments for quality and tips.

        pickiness (int): The customer's pickiness level,
            ranging from 1 to 3. Higher pickiness places
            greater importance on pizza neatness.

        arrival_time (int): The time, in minutes, at which
            the customer arrives during the shift.

    Methods:
        __init__():
            Initializes an Order object with the customer's
            name, requested sauce, toppings, patience,
            base price, pickiness, and arrival time.

    Additional Notes:
        - Requested toppings must be stored as a set.
        - Customer pickiness must range from 1 to 3.
        - The neatness weight is calculated as 0.2 * pickiness.
        - For every minute waited beyond the customer's
          patience, 0.05 is deducted from pizza quality.
        - Arrival time is used with the shop's shift clock
          to determine how long the customer has waited.
        - Payment, tips, rating changes, and feedback are
          calculated by PizzaShop.score_order(), not here.
        - The game should process seven customer orders
          during each shift.
    """
    
    def __init__(self, customer_name: str, sauce: str, toppings: set, patience: int, base_price: float, pickiness: int, arrival_time: int):
        self.customer_name = customer_name
        self.sauce = sauce
        self.toppings = set(toppings)
        self.patience = patience
        self.base_price = base_price
        self.pickiness = pickiness
        self.arrival_time = arrival_time
        
        