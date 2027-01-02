import os
import random
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database.db import get_db

CATEGORIES = {
    "Food": {
        "amount_range": (50, 800),
        "descriptions": [
            "Lunch at a local dhaba",
            "Groceries from D-Mart",
            "Evening snacks and chai",
            "Dinner at a neighborhood restaurant",
            "Breakfast at a street stall",
            "Weekend brunch with family",
        ],
    },
    "Transport": {
        "amount_range": (20, 500),
        "descriptions": [
            "Metro card recharge",
            "Auto-rickshaw fare",
            "Uber ride to office",
            "Bus pass monthly top-up",
            "Fuel for scooter",
            "Parking fee at mall",
        ],
    },
    "Bills": {
        "amount_range": (200, 3000),
        "descriptions": [
            "Electricity bill",
            "Postpaid mobile recharge",
            "Broadband internet bill",
            "Cooking gas cylinder refill",
            "Water bill",
            "DTH cable recharge",
        ],
    },
    "Health": {
        "amount_range": (100, 2000),
        "descriptions": [
            "Pharmacy — vitamins",
            "Doctor consultation fee",
            "Medical insurance premium",
            "Dental checkup",
            "Eye test and spectacles",
            "Blood test lab charges",
        ],
    },
    "Entertainment": {
        "amount_range": (100, 1500),
        "descriptions": [
            "Movie tickets",
            "Streaming subscription",
            "Concert tickets",
            "Gaming console purchase",
            "Amusement park entry",
            "Book fair purchase",
        ],
    },
    "Shopping": {
        "amount_range": (200, 5000),
        "descriptions": [
            "New earphones",
            "Cotton shirts from FabIndia",
            "Saree for a wedding",
            "Kitchen appliances",
            "Footwear from Bata",
            "Home décor items",
        ],
    },
    "Other": {
        "amount_range": (50, 1000),
        "descriptions": [
            "Household groceries",
            "Gift for a friend",
            "Donation to temple",
            "Pet food and supplies",
            "Stationery items",
            "Miscellaneous expenses",
        ],
    },
}

# Roughly proportional weights: Food most common, Health/Entertainment least
CATEGORY_WEIGHTS = [
    ("Food", 30),
    ("Transport", 18),
    ("Shopping", 15),
    ("Bills", 12),
    ("Other", 10),
    ("Entertainment", 8),
    ("Health", 7),
]


def pick_category():
    categories = [c for c, _ in CATEGORY_WEIGHTS]
    weights = [w for _, w in CATEGORY_WEIGHTS]
    return random.choices(categories, weights=weights, k=1)[0]


def main():
    user_id = int(sys.argv[1])
    count = int(sys.argv[2])
    months = int(sys.argv[3])

    conn = get_db()
    user = conn.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        print(f"No user found with id {user_id}.")
        return

    now = datetime.now()
    start_date = now - timedelta(days=30 * months)

    expenses = []
    for _ in range(count):
        category = pick_category()
        cat_info = CATEGORIES[category]
        lo, hi = cat_info["amount_range"]
        amount = round(random.uniform(lo, hi), 2)
        description = random.choice(cat_info["descriptions"])

        days_back = random.randint(0, 30 * months)
        expense_date = (now - timedelta(days=days_back)).strftime("%Y-%m-%d")

        expenses.append(
            (user_id, amount, category, expense_date, description)
        )

    try:
        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
            expenses,
        )
        conn.commit()
    except Exception:
        conn.rollback()
        conn.close()
        raise

    rows = conn.execute(
        "SELECT id, amount, category, date, description FROM expenses WHERE user_id = ? ORDER BY date",
        (user_id,),
    ).fetchall()
    conn.close()

    inserted = len(expenses)
    dates = [e[3] for e in expenses]
    sample = rows[:5]

    print(f"Inserted {inserted} expense(s) for user {user_id}.")
    if dates:
        print(f"Date range: {min(dates)} to {max(dates)}")
    print("\nSample records:")
    for r in sample:
        print(f"  id={r['id']} amount=Rs.{r['amount']} category={r['category']} date={r['date']} description={r['description']}")


if __name__ == "__main__":
    main()
