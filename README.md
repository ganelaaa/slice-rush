# Slice Rush

Slice Rush is a text based pizza shop game. You work one dinner shift and serve 7 customers. Each customer orders a sauce and toppings, and you build the pizza by typing commands. How accurate and neat the pizza is, and how long the customer waited, decide what they pay. Earn at least $50 by the end of the shift to win.

## Grader's Guide

**Setup.** Python 3.10 or newer. The game uses only the standard library (`argparse`, `json`, `pathlib`, `re`). Tests need `pytest` (`python -m pip install pytest`).

**Launch.** From the repository root:

```
python main.py
```

Optional: `python main.py --data path/to/data` to load data from another folder.

**Walkthrough of a complete shift.** For each of the 7 customers the game shows the order, patience, price, pickiness, the shift clock, money, and rating. Type commands, then bake:

1. Maya wants tomato sauce with pepperoni, mushroom, olive. Type `add pepperoni`, `add mushroom`, `add olive`, then `bake careful`. She pays $12.00 plus a $2.40 tip.
2. Leo arrives at minute 2, but the clock is already at 6. Type `sauce white sauce`, `add sausage`, `add onion`, `bake quick`. He pays less because quick baking is messy and he waited past his patience.
3. Keep serving. Olive runs out on the 4th olive order; choose `r` to rush restock (costs money and time) or `s` to substitute.
4. You can type `reject` to turn a customer away (no pay, rating drops).
5. After the 7th order, the end screen shows total earnings, final rating, orders ranked best to worst, and whether you won.

**Commands.** `sauce <name>`, `add <topping>`, `remove <topping>`, `bake quick`, `bake careful`, `reject`, `help`.

**Core capabilities and how to see them.**

| Capability | How to observe it |
| --- | --- |
| Loads customers, ingredients, and settings from JSON, with clear errors | Run normally; or rename `data/customers.json` and run to see "Could not start the game: Missing data file" |
| Builds a pizza with typed commands; invalid input re-prompts | Type `dance` or `bake slowly` and the game asks again without crashing |
| Shows payment, tip, rating change, and feedback after baking | Bake any pizza |
| Clock, money, and stock update every order | Shown at the start of each order; olive runs out mid shift |
| End screen after 7 orders | Finish the shift |

**Significant original algorithm.** `PizzaShop.score_order()` in `shop.py` decides what a customer pays.

1. Set operations find correct (`&`), missing and extra (`-`) toppings, and all toppings (`|`).
2. Accuracy = correct / all toppings. Wrong sauce halves accuracy.
3. Neatness is 1.0 for careful and 0.6 for quick. Weight = 0.2 × pickiness.
4. Quality = accuracy × (1 − weight) + neatness × weight.
5. Subtract 0.05 per minute past the customer's patience.
6. Quality below 0.3: customer refuses to pay and rating drops. Otherwise payment = price × quality; tip is 20% at 0.9+, 10% at 0.7+; rating +1 at 0.9+, 0 from 0.5 to 0.9, −1 below 0.5.

Worked example: order is tomato sauce with pepperoni, mushroom, olive; patience 8, price $12, pickiness 2.

| | Pizza A | Pizza B |
| --- | --- | --- |
| Pizza | tomato, pepperoni, mushroom, onion, quick | exact order, careful |
| Waited | 5 min | 10 min |
| Quality | 0.50 × 0.6 + 0.6 × 0.4 = 0.54 | 1.00 − 0.10 late = 0.90 |
| Result | $6.48, no tip, rating 0 | $10.80 + $2.40 tip, rating +1 |

**Attribution record:** [contributions.csv](contributions.csv). **Testing evidence:** see [Testing](#testing).

## Files

| File | Purpose |
| --- | --- |
| `main.py` | Text interface: command parsing, one order turn, end of shift summary, launch |
| `shop.py` | `Inventory` (stock and rush restock) and `PizzaShop` (orders, toppings, scoring, serving) |
| `pizza.py` | `Pizza` and `Order` classes |
| `data_loader.py` | Loads and validates the JSON data files |
| `data/customers.json` | The 7 customers and their orders |
| `data/ingredients.json` | Starting stock and restock prices |
| `data/settings.json` | Number of orders, money goal, starting rating, bake and restock times |
| `test_shop.py` | Automated tests |
| `contributions.csv` | Attribution record |

## Testing

**Setup.** From the repository root run `python -m pytest`. All 7 tests pass.

| Test | What it checks |
| --- | --- |
| `test_use_available_ingredients_lowers_each_count` | Game rule: using in stock ingredients lowers each count by one |
| `test_missing_ingredient_leaves_stock_unchanged` | Game rule: a missing ingredient changes nothing and is reported |
| `test_score_order_fast_and_wrong` | Algorithm, ordinary case: worked example A pays $6.48 |
| `test_score_order_slow_and_right` | Algorithm, ordinary case: worked example B pays $10.80 + $2.40 |
| `test_score_order_refuses_when_quality_too_low` | Algorithm, boundary case: quality under 0.3 pays nothing |
| `test_serve_order_updates_money_clock_and_rating` | Game state: serving updates money, clock, rating, and stock |
| `test_parse_command_rejects_invalid_input` | Invalid commands return None |

**Manual case 1, invalid input recovery.** Run `python main.py`. At Maya's order type `dance`. Expected: "Sorry, I didn't understand that. Type help to see commands." and the prompt returns. Then type `add pepperoni` and the topping is added.

**Manual case 2, complete shift.** Run `python main.py` and serve all 7 customers (for example, `add` each requested topping, then `bake careful`). Expected: after Nia's order the end screen shows total earned, final rating, the ranked orders, and a win or loss message.

**Known limitations.**

- The sauce starts as the customer's requested sauce and does not use stock.
- `choose_topping` asks for substitute or restock with its own prompt; any answer other than `r` or `s` adds nothing.
- Shuaib Syed did not contribute code; his assigned functions were written by Ganela Mayo-Johnson.

## Bibliography

- Python `json` documentation, https://docs.python.org/3/library/json.html. Used to plan the data file format and loading.
- Python `argparse` documentation, https://docs.python.org/3/library/argparse.html. Used for the optional `--data` argument.
- Python `re` documentation, https://docs.python.org/3/library/re.html. Used to write the command pattern in `parse_command`.
