
"""
generate_data.py
----------------
Generates a realistic supermarket sales dataset with 1,200 line-item records
spanning January 2023 to December 2026.

Using a fixed random seed (42) makes the dataset reproducible.
"""

from pathlib import Path
import numpy as np
import pandas as pd


# Fixed seed for reproducible results
RANDOM_SEED = 42
TARGET_RECORDS = 1200


# Product catalog
PRODUCT_CATALOG = {
    "Groceries & Staples": {
        "margin_range": (0.08, 0.16),
        "max_qty": 8,
        "weight": 0.24,
        "items": [
            ("Basmati Rice (5 lb)", 8.50),
            ("Whole Wheat Flour (5 lb)", 5.20),
            ("Organic Rolled Oats", 4.80),
            ("Extra Virgin Olive Oil", 12.90),
            ("Pasta Penne (1 lb)", 2.40),
            ("Black Beans (Can)", 1.80),
            ("Brown Sugar (2 lb)", 3.60),
        ],
    },

    "Beverages": {
        "margin_range": (0.14, 0.22),
        "max_qty": 10,
        "weight": 0.19,
        "items": [
            ("Fresh Orange Juice (1L)", 4.50),
            ("Ground Coffee (12 oz)", 9.75),
            ("Green Tea Box (25 bags)", 4.20),
            ("Sparkling Water (6-pack)", 5.40),
            ("Almond Milk (1L)", 3.90),
            ("Cold Brew Concentrate", 7.80),
        ],
    },

    "Dairy & Bakery": {
        "margin_range": (0.10, 0.19),
        "max_qty": 6,
        "weight": 0.17,
        "items": [
            ("Whole Milk (1 gal)", 4.10),
            ("Greek Yogurt (32 oz)", 5.60),
            ("Free-Range Eggs (12 ct)", 4.90),
            ("Cheddar Cheese Block", 6.20),
            ("Sourdough Bread Loaf", 5.00),
            ("Salted Butter (1 lb)", 4.75),
        ],
    },

    "Snacks & Confectionery": {
        "margin_range": (0.16, 0.27),
        "max_qty": 9,
        "weight": 0.16,
        "items": [
            ("Sea Salt Potato Chips", 3.50),
            ("Roasted Mixed Nuts", 7.90),
            ("Dark Chocolate Bar (70%)", 3.80),
            ("Granola Protein Bars", 6.40),
            ("Pretzel Twists Bag", 3.20),
            ("Trail Mix Pouch", 5.50),
        ],
    },

    "Personal Care": {
        "margin_range": (0.24, 0.35),
        "max_qty": 4,
        "weight": 0.12,
        "items": [
            ("Herbal Shampoo (16 oz)", 8.90),
            ("Moisturizing Body Lotion", 9.50),
            ("Fluoride Toothpaste", 4.30),
            ("Gentle Face Wash", 10.20),
            ("Hand Sanitizer (8 oz)", 3.95),
            ("Deodorant Stick", 5.80),
        ],
    },

    "Household Supplies": {
        "margin_range": (0.18, 0.29),
        "max_qty": 5,
        "weight": 0.12,
        "items": [
            ("Liquid Laundry Detergent", 13.50),
            ("Dishwashing Liquid", 4.60),
            ("Paper Towels (6-roll)", 9.20),
            ("All-Purpose Cleaner Spray", 5.30),
            ("Trash Bags (40 ct)", 8.70),
            ("Scented Dish Sponges", 3.40),
        ],
    },
}


# Region distribution
REGIONS = ["West", "South", "North", "East"]
REGION_WEIGHTS = [0.31, 0.27, 0.24, 0.18]


# Payment method distribution
PAYMENT_METHODS = [
    "Credit Card",
    "Digital Wallet",
    "Debit Card",
    "Cash"
]

PAYMENT_WEIGHTS = [0.35, 0.29, 0.21, 0.15]


# Monthly seasonality (January to December)
MONTH_WEIGHTS = np.array([
    0.072,
    0.064,
    0.078,
    0.079,
    0.082,
    0.084,
    0.081,
    0.083,
    0.080,
    0.090,
    0.100,
    0.107,
])

MONTH_WEIGHTS = MONTH_WEIGHTS / MONTH_WEIGHTS.sum()


# Generate dates across four years
def generate_order_dates(
    rng: np.random.Generator,
    num_orders: int
) -> pd.DatetimeIndex:

    """Generate sales dates from 2023 to 2026."""

    years = [2023, 2024, 2025, 2026]

    chosen_years = rng.choice(
        years,
        size=num_orders
    )

    chosen_months = rng.choice(
        np.arange(1, 13),
        size=num_orders,
        p=MONTH_WEIGHTS
    )

    dates = []

    for year, month in zip(chosen_years, chosen_months):

        # Find the number of days in the selected month
        days_in_month = pd.Period(
            year=int(year),
            month=int(month),
            freq="M"
        ).days_in_month

        # Select a random day
        day = int(
            rng.integers(1, days_in_month + 1)
        )

        dates.append(
            pd.Timestamp(
                year=int(year),
                month=int(month),
                day=day
            )
        )

    return pd.DatetimeIndex(dates).sort_values()


# Build supermarket dataset
def build_dataset() -> pd.DataFrame:

    """Build the supermarket sales DataFrame."""

    rng = np.random.default_rng(RANDOM_SEED)

    categories = list(PRODUCT_CATALOG.keys())

    category_weights = [
        PRODUCT_CATALOG[c]["weight"]
        for c in categories
    ]

    rows = []
    order_number = 10001

    # Generate 1,200 line-item records
    while len(rows) < TARGET_RECORDS:

        remaining = TARGET_RECORDS - len(rows)

        # Basket size distribution
        basket_size = int(
            rng.choice(
                [1, 2, 3],
                p=[0.72, 0.21, 0.07]
            )
        )

        basket_size = min(basket_size, remaining)

        order_id = f"ORD-{order_number}"
        order_number += 1

        region = str(
            rng.choice(
                REGIONS,
                p=REGION_WEIGHTS
            )
        )

        payment_method = str(
            rng.choice(
                PAYMENT_METHODS,
                p=PAYMENT_WEIGHTS
            )
        )

        used_products = set()

        for _ in range(basket_size):

            category = str(
                rng.choice(
                    categories,
                    p=category_weights
                )
            )

            cat_info = PRODUCT_CATALOG[category]

            items = cat_info["items"]

            product_name, base_price = items[
                int(rng.integers(0, len(items)))
            ]

            attempts = 0

            while (
                product_name in used_products
                and attempts < 10
            ):

                product_name, base_price = items[
                    int(rng.integers(0, len(items)))
                ]

                attempts += 1

            used_products.add(product_name)

            # Price variation
            unit_price = round(
                base_price * float(
                    rng.uniform(0.97, 1.03)
                ),
                2
            )

            # Product quantity
            max_q = cat_info["max_qty"]

            quantity = int(
                rng.integers(1, max_q + 1)
            )

            total_sales = round(
                quantity * unit_price,
                2
            )

            # Profit margin
            low_m, high_m = cat_info["margin_range"]

            margin = float(
                rng.uniform(low_m, high_m)
            )

            # Clearance items
            if rng.random() < 0.04:

                margin = float(
                    rng.uniform(-0.08, 0.03)
                )

            profit = round(
                total_sales * margin,
                2
            )

            rows.append({
                "Order ID": order_id,
                "Order Date": None,
                "Product Name": product_name,
                "Product Category": category,
                "Quantity": quantity,
                "Unit Price": unit_price,
                "Total Sales": total_sales,
                "Profit": profit,
                "Region": region,
                "Payment Method": payment_method,
            })

    df = pd.DataFrame(rows)

    # Assign one date to every unique order
    unique_orders = df["Order ID"].unique()

    order_dates = generate_order_dates(
        rng,
        len(unique_orders)
    )

    date_map = dict(
        zip(unique_orders, order_dates)
    )

    df["Order Date"] = (
        df["Order ID"]
        .map(date_map)
        .dt.strftime("%Y-%m-%d")
    )

    return df


# Save dataset
def main():

    output_dir = Path(__file__).parent / "data"

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    output_path = (
        output_dir / "supermarket_sales.csv"
    )

    df = build_dataset()

    df.to_csv(
        output_path,
        index=False
    )

    print("\nDATASET GENERATED SUCCESSFULLY")
    print("-" * 40)

    print(f"Dataset saved to: {output_path}")

    print(f"Total line items: {len(df):,}")

    print(
        f"Unique orders: {df['Order ID'].nunique():,}"
    )

    print(
        f"Date range: {df['Order Date'].min()} "
        f"to {df['Order Date'].max()}"
    )

    print(
        f"Total Revenue: ${df['Total Sales'].sum():,.2f}"
    )

    print(
        f"Total Profit: ${df['Profit'].sum():,.2f}"
    )

    print("\nRecords by year:")

    df["Order Date"] = pd.to_datetime(
        df["Order Date"]
    )

    print(
        df["Order Date"]
        .dt.year
        .value_counts()
        .sort_index()
    )


if __name__ == "__main__":
    main()
