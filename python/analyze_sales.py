import matplotlib.pyplot as plt
import pandas as pd
from sqlalchemy import create_engine, URL, text
from getpass import getpass

password = getpass("Enter PostgreSQL password: ")

connection_url = URL.create(
    drivername="postgresql+psycopg",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="sales_analysis"
)

engine = create_engine(connection_url)

# Load PostgreSQL tables into Pandas DataFrames
customers = pd.read_sql("SELECT * FROM customers", engine)
products = pd.read_sql("SELECT * FROM products", engine)
orders = pd.read_sql("SELECT * FROM orders", engine)
order_items = pd.read_sql("SELECT * FROM order_items", engine)

# Display dataset dimensions
print("\nDATASET SHAPES")
print("Customers:", customers.shape)
print("Products:", products.shape)
print("Orders:", orders.shape)
print("Order Items:", order_items.shape)

# Inspect dataset information
for name, df in {
    "Customers": customers,
    "Products": products,
    "Orders": orders,
    "Order Items": order_items
}.items():

    print(f"\n{'=' * 50}")
    print(f"{name.upper()} DATASET")
    print("=" * 50)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nData types:")
    print(df.dtypes)

    print("\nFirst 5 rows:")
    print(df.head())

    # Check missing values
for name, df in {
    "Customers": customers,
    "Products": products,
    "Orders": orders,
    "Order Items": order_items
}.items():

    print(f"\n{name.upper()} - MISSING VALUES")
    print(df.isnull().sum())

    # Investigate missing discount percentages
missing_discount = order_items[
    order_items["discount_pct"].isnull()
]

print("\nMISSING DISCOUNT ANALYSIS")
print("Total missing:", len(missing_discount))

print("\nSample records:")
print(
    missing_discount[
        ["order_item_id", "quantity", "unit_price",
         "discount_pct", "gross_revenue",
         "discount_amount", "net_revenue"]
    ].head(10)
)

print("\nDiscount amount equal to zero:")
print((missing_discount["discount_amount"] == 0).sum())

# Check whether missing discount percentages can be reconstructed
missing_discount = order_items[
    order_items["discount_pct"].isnull()
].copy()

missing_discount["calculated_discount_pct"] = (
    missing_discount["discount_amount"]
    / missing_discount["gross_revenue"]
) * 100

print("\nCALCULATED DISCOUNT PERCENTAGES")
print(
    missing_discount[
        ["order_item_id", "gross_revenue",
         "discount_amount", "calculated_discount_pct"]
    ].head(15).round(2)
)

print("\nCalculated percentage distribution:")
print(
    missing_discount["calculated_discount_pct"]
    .round(2)
    .value_counts()
    .sort_index()
)


# Compare original and reconstructed discount percentages
valid_discounts = order_items[
    order_items["discount_pct"].notnull()
].copy()

print("\nEXISTING DISCOUNT PERCENTAGE DISTRIBUTION")
print(
    valid_discounts["discount_pct"]
    .value_counts()
    .sort_index()
)

print("\nRECONSTRUCTED DISCOUNT PERCENTAGE DISTRIBUTION")
print(
    missing_discount["calculated_discount_pct"]
    .round(2)
    .value_counts()
    .sort_index()
)
# Fill missing discount percentages and round to 2 decimal places
missing_before = order_items["discount_pct"].isnull().sum()

calculated_pct = (
    order_items["discount_amount"]
    / order_items["gross_revenue"]
)

order_items["discount_pct"] = (
    order_items["discount_pct"]
    .fillna(calculated_pct)
    .round(2)
)

print("\nFINAL DISCOUNT CLEANING RESULTS")
print("Missing before:", missing_before)
print("Missing after:", order_items["discount_pct"].isnull().sum())
print("\nFinal discount distribution:")
print(order_items["discount_pct"].value_counts().sort_index())


# Check duplicate records
print("\nDUPLICATE RECORD ANALYSIS")

datasets = {
    "Customers": customers,
    "Products": products,
    "Orders": orders,
    "Order Items": order_items
}

for name, df in datasets.items():
    print(f"\n{name}:")
    print("Duplicate rows:", df.duplicated().sum())

    if name == "Order Items":
        print(
            "Duplicate order_item_id:",
            df["order_item_id"].duplicated().sum()
        )

        # Check invalid numerical values
print("\nNUMERICAL DATA QUALITY CHECK")

checks = {
    "Negative quantities": (order_items["quantity"] < 0).sum(),
    "Zero quantities": (order_items["quantity"] == 0).sum(),
    "Negative unit prices": (order_items["unit_price"] < 0).sum(),
    "Negative unit costs": (order_items["unit_cost"] < 0).sum(),
    "Invalid discounts": (
        (order_items["discount_pct"] < 0) |
        (order_items["discount_pct"] > 0.25)
    ).sum(),
    "Negative gross revenue": (order_items["gross_revenue"] < 0).sum(),
    "Negative net revenue": (order_items["net_revenue"] < 0).sum(),
    "Negative total cost": (order_items["total_cost"] < 0).sum(),
    "Negative profit": (order_items["profit"] < 0).sum()
}

for check, count in checks.items():
    print(f"{check}: {count}")

    # Investigate negative-profit records
negative_profit = order_items[
    order_items["profit"] < 0
].copy()

print("\nNEGATIVE PROFIT ANALYSIS")
print("Total negative-profit records:", len(negative_profit))

print("\nSample records:")
print(
    negative_profit[
        ["order_item_id", "quantity", "unit_price",
         "unit_cost", "discount_pct", "net_revenue",
         "total_cost", "profit"]
    ].head(15).to_string(index=False)
)

print("\nNegative profit summary:")
print(negative_profit["profit"].describe().round(2))

# Verify financial calculations
print("\nFINANCIAL CALCULATION VALIDATION")

checks = {
    "Gross revenue mismatch": (
        order_items["gross_revenue"] -
        (order_items["quantity"] * order_items["unit_price"])
    ).abs(),

    "Discount amount mismatch": (
        order_items["discount_amount"] -
        (order_items["gross_revenue"] * order_items["discount_pct"])
    ).abs(),

    "Net revenue mismatch": (
        order_items["net_revenue"] -
        (order_items["gross_revenue"] - order_items["discount_amount"])
    ).abs(),

    "Total cost mismatch": (
        order_items["total_cost"] -
        (order_items["quantity"] * order_items["unit_cost"])
    ).abs(),

    "Profit mismatch": (
        order_items["profit"] -
        (order_items["net_revenue"] - order_items["total_cost"])
    ).abs()
}

for check, differences in checks.items():
    print(f"{check}: {(differences > 0.02).sum()}")


    # Check referential integrity
print("\nREFERENTIAL INTEGRITY CHECK")

print(
    "Order items with invalid order IDs:",
    (~order_items["order_id"].isin(orders["order_id"])).sum()
)

print(
    "Order items with invalid product IDs:",
    (~order_items["product_id"].isin(products["product_id"])).sum()
)

print(
    "Orders with invalid customer IDs:",
    (~orders["customer_id"].isin(customers["customer_id"])).sum()
)

# Review remaining missing values
print("\nREMAINING MISSING DATA REVIEW")

print("Customers without email:", customers["email"].isnull().sum())
print("Orders without payment method:", orders["payment_method"].isnull().sum())

print("\nMissing payment methods by order status:")
print(
    orders[orders["payment_method"].isnull()]
    ["order_status"]
    .value_counts()
)

# Statistical outlier analysis using IQR
print("\nOUTLIER ANALYSIS")

columns = [
    "quantity",
    "unit_price",
    "discount_pct",
    "gross_revenue",
    "net_revenue",
    "total_cost",
    "profit"
]

for column in columns:
    Q1 = order_items[column].quantile(0.25)
    Q3 = order_items[column].quantile(0.75)
    IQR = Q3 - Q1

    lower_limit = Q1 - 1.5 * IQR
    upper_limit = Q3 + 1.5 * IQR

    outliers = (
        (order_items[column] < lower_limit) |
        (order_items[column] > upper_limit)
    ).sum()

    print(f"\n{column}")
    print("Lower limit:", round(lower_limit, 2))
    print("Upper limit:", round(upper_limit, 2))
    print("Outliers:", outliers)

    # High-value outlier investigation
print("\nHIGH-VALUE OUTLIER INVESTIGATION")

for column in ["unit_price", "gross_revenue", "profit"]:
    Q1 = order_items[column].quantile(0.25)
    Q3 = order_items[column].quantile(0.75)
    upper_limit = Q3 + 1.5 * (Q3 - Q1)

    high_values = order_items[
        order_items[column] > upper_limit
    ]

    print(f"\n{column}")
    print("High-value records:", len(high_values))

    if column == "unit_price":
        print(high_values["unit_price"].describe())

    else:
        print(high_values[column].describe())


        # Create final analysis dataset
print("\nFINAL ANALYSIS DATASET")

sales = (
    order_items
    .merge(orders, on="order_id", how="left")
    .merge(products, on="product_id", how="left")
    .merge(customers, on="customer_id", how="left")
)

print("Final dataset shape:", sales.shape)
print("\nFinal columns:")
print(sales.columns.tolist())

print("\nFirst 5 rows:")
print(sales.head())

print("\nMissing values:")
print(sales.isnull().sum())

# Validate and clean merged columns
print("\nMERGED DATA VALIDATION")

print(
    "Unit price mismatches:",
    ((sales["unit_price_x"] - sales["unit_price_y"]).abs() > 0.02).sum()
)

print(
    "Unit cost mismatches:",
    ((sales["unit_cost_x"] - sales["unit_cost_y"]).abs() > 0.02).sum()
)

sales = sales.drop(columns=["unit_price_y", "unit_cost_y"])

sales = sales.rename(columns={
    "unit_price_x": "unit_price",
    "unit_cost_x": "unit_cost"
})

print("\nCleaned dataset shape:", sales.shape)
print("Final columns:", sales.columns.tolist())


# Save cleaned dataset
import os

os.makedirs("outputs", exist_ok=True)

sales.to_csv("outputs/cleaned_sales_data.csv", index=False)

print("\nCLEANED DATASET SAVED SUCCESSFULLY")
print("File: outputs/cleaned_sales_data.csv")
print("Rows:", len(sales))
print("Columns:", len(sales.columns))

# STEP 23: KEY BUSINESS KPIs

total_revenue = sales["net_revenue"].sum()
total_profit = sales["profit"].sum()
total_cost = sales["total_cost"].sum()
total_orders = sales["order_id"].nunique()
total_customers = sales["customer_id"].nunique()
total_units = sales["quantity"].sum()

profit_margin = (total_profit / total_revenue) * 100
average_order_value = total_revenue / total_orders

print("\n" + "=" * 50)
print("KEY BUSINESS KPIs")
print("=" * 50)

print(f"Total Revenue: ₹{total_revenue:,.2f}")
print(f"Total Profit: ₹{total_profit:,.2f}")
print(f"Total Cost: ₹{total_cost:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Total Units Sold: {total_units:,}")
print(f"Profit Margin: {profit_margin:.2f}%")
print(f"Average Order Value: ₹{average_order_value:,.2f}")

# STEP 24: MONTHLY SALES TREND

sales["year_month"] = sales["order_date"].dt.to_period("M")

monthly_sales = sales.groupby("year_month").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique")
).reset_index()

monthly_sales["year_month"] = monthly_sales["year_month"].astype(str)

print("\n" + "=" * 50)
print("MONTHLY SALES TREND")
print("=" * 50)

print("\nFirst 12 months:")
print(monthly_sales.head(12).to_string(index=False))

print("\nHighest revenue month:")
print(monthly_sales.loc[monthly_sales["revenue"].idxmax()].to_string())

print("\nHighest profit month:")
print(monthly_sales.loc[monthly_sales["profit"].idxmax()].to_string())


# STEP 25: CATEGORY PERFORMANCE

category_performance = sales.groupby("category").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    units_sold=("quantity", "sum"),
    products=("product_id", "nunique")
).reset_index()

category_performance["profit_margin"] = (
    category_performance["profit"]
    / category_performance["revenue"] * 100
)

category_performance = category_performance.sort_values(
    by="revenue", ascending=False
)

print("\n" + "=" * 50)
print("PRODUCT CATEGORY PERFORMANCE")
print("=" * 50)

print(category_performance.round(2).to_string(index=False))

# STEP 26: CUSTOMER AND REGIONAL PERFORMANCE

print("\n" + "=" * 50)
print("CUSTOMER SEGMENT PERFORMANCE")
print("=" * 50)

segment_performance = sales.groupby("customer_segment").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique"),
    customers=("customer_id", "nunique")
).reset_index()

segment_performance["profit_margin"] = (
    segment_performance["profit"]
    / segment_performance["revenue"] * 100
)

print(segment_performance.round(2).to_string(index=False))

print("\n" + "=" * 50)
print("REGIONAL PERFORMANCE")
print("=" * 50)

regional_performance = sales.groupby("region").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    orders=("order_id", "nunique")
).reset_index().sort_values(
    by="revenue", ascending=False
)

print(regional_performance.round(2).to_string(index=False))

# STEP 27: TOP PRODUCTS AND DISCOUNT IMPACT

print("\n" + "=" * 50)
print("TOP 10 PRODUCTS BY PROFIT")
print("=" * 50)

top_products = sales.groupby("product_name").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    units_sold=("quantity", "sum")
).reset_index().sort_values(
    by="profit", ascending=False
).head(10)

print(top_products.round(2).to_string(index=False))

print("\n" + "=" * 50)
print("DISCOUNT IMPACT ANALYSIS")
print("=" * 50)

discount_analysis = sales.groupby("discount_pct").agg(
    revenue=("net_revenue", "sum"),
    profit=("profit", "sum"),
    items=("order_item_id", "count")
).reset_index()

discount_analysis["profit_margin"] = (
    discount_analysis["profit"]
    / discount_analysis["revenue"] * 100
)

print(discount_analysis.round(2).to_string(index=False))

# SAVE ANALYSIS SUMMARIES
top_products.to_csv("outputs/top_products.csv", index=False)
discount_analysis.to_csv("outputs/discount_analysis.csv", index=False)

print("\nAnalysis summary files saved successfully.")


# STEP 28: CREATE BUSINESS ANALYSIS CHARTS

os.makedirs("outputs/charts", exist_ok=True)

# Chart 1: Monthly Revenue and Profit
plt.figure(figsize=(12, 6))
plt.plot(monthly_sales["year_month"], monthly_sales["revenue"], label="Revenue")
plt.plot(monthly_sales["year_month"], monthly_sales["profit"], label="Profit")
plt.title("Monthly Revenue and Profit Trend")
plt.xlabel("Month")
plt.ylabel("Amount (₹)")
plt.xticks(rotation=45)
plt.legend()
plt.tight_layout()
plt.savefig("outputs/charts/monthly_sales_trend.png")
plt.close()

# Chart 2: Revenue by Category
plt.figure(figsize=(9, 5))
plt.bar(category_performance["category"], category_performance["revenue"])
plt.title("Revenue by Product Category")
plt.xlabel("Category")
plt.ylabel("Revenue (₹)")
plt.xticks(rotation=25)
plt.tight_layout()
plt.savefig("outputs/charts/category_revenue.png")
plt.close()

# Chart 3: Profit by Region
plt.figure(figsize=(8, 5))
plt.bar(regional_performance["region"], regional_performance["profit"])
plt.title("Profit by Region")
plt.xlabel("Region")
plt.ylabel("Profit (₹)")
plt.tight_layout()
plt.savefig("outputs/charts/regional_profit.png")
plt.close()

# Chart 4: Profit Margin by Discount
plt.figure(figsize=(8, 5))
plt.plot(
    discount_analysis["discount_pct"] * 100,
    discount_analysis["profit_margin"],
    marker="o"
)
plt.title("Discount Rate vs Profit Margin")
plt.xlabel("Discount (%)")
plt.ylabel("Profit Margin (%)")
plt.tight_layout()
plt.savefig("outputs/charts/discount_profit_margin.png")
plt.close()

print("\nAll 4 charts saved successfully in outputs/charts/")


engine.dispose()
