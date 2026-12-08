
import random
from pathlib import Path

import numpy as np
import pandas as pd

# Reproducibility: same data every time we run this script
random.seed(42)
np.random.seed(42)

# Save CSV files in the project's dataset folder
PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_DIR / "dataset"
DATASET_DIR.mkdir(exist_ok=True)

# --------------------------------------------------
# 1. CUSTOMER DATA
# --------------------------------------------------

cities = {
    "Mumbai": ("Maharashtra", "West"),
    "Pune": ("Maharashtra", "West"),
    "Nagpur": ("Maharashtra", "West"),
    "Delhi": ("Delhi", "North"),
    "Jaipur": ("Rajasthan", "North"),
    "Lucknow": ("Uttar Pradesh", "North"),
    "Bengaluru": ("Karnataka", "South"),
    "Chennai": ("Tamil Nadu", "South"),
    "Hyderabad": ("Telangana", "South"),
    "Kochi": ("Kerala", "South"),
    "Kolkata": ("West Bengal", "East"),
    "Bhubaneswar": ("Odisha", "East"),
}

first_names = [
    "Aarav", "Aditya", "Arjun", "Rahul", "Rohan",
    "Priya", "Ananya", "Sneha", "Neha", "Kavya",
    "Vikram", "Karan", "Ishita", "Meera", "Aisha",
    "Sanjay", "Varun", "Pooja", "Riya", "Nikhil"
]

last_names = [
    "Sharma", "Patel", "Nadar", "Kumar", "Singh",
    "Mehta", "Reddy", "Iyer", "Gupta", "Joshi",
    "Desai", "Nair", "Das", "Rao", "Verma"
]

customers = []

for i in range(1, 1001):
    first = random.choice(first_names)
    last = random.choice(last_names)
    city = random.choice(list(cities.keys()))
    state, region = cities[city]

    customers.append({
        "customer_id": f"CUST{i:04d}",
        "customer_name": f"{first} {last}",
        "email": f"{first.lower()}.{last.lower()}{i}@example.com",
        "city": city,
        "state": state,
        "region": region,
        "signup_date": pd.Timestamp("2022-01-01")
        + pd.to_timedelta(random.randint(0, 1200), unit="D"),
        "customer_segment": random.choice(
            ["Consumer", "Corporate", "Small Business"]
        )
    })

customers_df = pd.DataFrame(customers)

# --------------------------------------------------
# 2. PRODUCT DATA
# --------------------------------------------------

catalogue = {
    "Electronics": {
        "subcategory": ["Mobiles", "Accessories", "Computers"],
        "price": (500, 80000),
        "cost_margin": (0.55, 0.82)
    },
    "Fashion": {
        "subcategory": ["Clothing", "Footwear", "Accessories"],
        "price": (300, 12000),
        "cost_margin": (0.35, 0.65)
    },
    "Home & Kitchen": {
        "subcategory": ["Furniture", "Appliances", "Kitchenware"],
        "price": (250, 50000),
        "cost_margin": (0.45, 0.75)
    },
    "Beauty": {
        "subcategory": ["Skincare", "Haircare", "Personal Care"],
        "price": (150, 8000),
        "cost_margin": (0.30, 0.60)
    },
    "Sports": {
        "subcategory": ["Fitness", "Outdoor", "Sportswear"],
        "price": (250, 20000),
        "cost_margin": (0.40, 0.70)
    }
}

products = []

for i in range(1, 101):
    category = random.choice(list(catalogue.keys()))
    details = catalogue[category]

    price = round(random.uniform(*details["price"]), 2)
    cost = round(price * random.uniform(*details["cost_margin"]), 2)

    products.append({
        "product_id": f"PROD{i:03d}",
        "product_name": f"{category} Product {i:03d}",
        "category": category,
        "subcategory": random.choice(details["subcategory"]),
        "unit_price": price,
        "unit_cost": cost
    })

products_df = pd.DataFrame(products)

# --------------------------------------------------
# 3. ORDER DATA
# --------------------------------------------------

orders = []
order_items = []
line_id = 1

customer_ids = customers_df["customer_id"].tolist()
product_ids = products_df["product_id"].tolist()

for i in range(1, 5001):
    order_id = f"ORD{i:05d}"
    customer_id = random.choice(customer_ids)

    order_date = (
        pd.Timestamp("2023-01-01")
        + pd.to_timedelta(random.randint(0, 1095), unit="D")
    )

    orders.append({
        "order_id": order_id,
        "order_date": order_date,
        "customer_id": customer_id,
        "payment_method": random.choice(
            ["UPI", "Credit Card", "Debit Card", "Cash", "Net Banking"]
        ),
        "shipping_mode": random.choice(
            ["Standard", "Express", "Same Day"]
        ),
        "order_status": random.choices(
            ["Delivered", "Shipped", "Processing", "Cancelled"],
            weights=[75, 12, 8, 5]
        )[0]
    })

    # Each order contains 2 to 4 product lines
    selected_products = random.sample(
        product_ids, random.randint(2, 4)
    )

    for product_id in selected_products:
        product = products_df[
            products_df["product_id"] == product_id
        ].iloc[0]

        quantity = random.randint(1, 5)
        discount_pct = random.choice(
            [0, 0.05, 0.10, 0.15, 0.20, 0.25]
        )

        unit_price = product["unit_price"]
        unit_cost = product["unit_cost"]

        gross_revenue = round(quantity * unit_price, 2)
        discount_amount = round(gross_revenue * discount_pct, 2)
        net_revenue = round(gross_revenue - discount_amount, 2)
        total_cost = round(quantity * unit_cost, 2)
        profit = round(net_revenue - total_cost, 2)

        order_items.append({
            "order_item_id": f"ITEM{line_id:06d}",
            "order_id": order_id,
            "product_id": product_id,
            "quantity": quantity,
            "unit_price": unit_price,
            "unit_cost": unit_cost,
            "discount_pct": discount_pct,
            "gross_revenue": gross_revenue,
            "discount_amount": discount_amount,
            "net_revenue": net_revenue,
            "total_cost": total_cost,
            "profit": profit
        })

        line_id += 1

orders_df = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)

# --------------------------------------------------
# 4. INTRODUCE DATA-QUALITY ISSUES
# --------------------------------------------------

# Missing customer emails
missing_email_rows = customers_df.sample(
    frac=0.02, random_state=42
).index
customers_df.loc[missing_email_rows, "email"] = np.nan

# Missing payment methods
missing_payment_rows = orders_df.sample(
    frac=0.01, random_state=42
).index
orders_df.loc[missing_payment_rows, "payment_method"] = np.nan

# Missing discount values
missing_discount_rows = order_items_df.sample(
    frac=0.01, random_state=42
).index
order_items_df.loc[missing_discount_rows, "discount_pct"] = np.nan

# Add exact duplicate order-item rows
duplicates = order_items_df.sample(
    frac=0.005, random_state=42
)
order_items_df = pd.concat(
    [order_items_df, duplicates],
    ignore_index=True
)

# --------------------------------------------------
# 5. EXPORT CSV FILES
# --------------------------------------------------

customers_df.to_csv(DATASET_DIR / "customers.csv", index=False)
products_df.to_csv(DATASET_DIR / "products.csv", index=False)
orders_df.to_csv(DATASET_DIR / "orders.csv", index=False)
order_items_df.to_csv(DATASET_DIR / "order_items.csv", index=False)

print("\nDATASET GENERATION COMPLETED!")
print("--------------------------------")
print("Customers:", len(customers_df))
print("Products:", len(products_df))
print("Orders:", len(orders_df))
print("Order Items:", len(order_items_df))
print("\nFiles saved in:", DATASET_DIR)
