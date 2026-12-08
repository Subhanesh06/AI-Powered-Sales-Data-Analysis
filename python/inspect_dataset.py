
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_DIR / "dataset"

files = [
    "customers.csv",
    "products.csv",
    "orders.csv",
    "order_items.csv"
]

for file in files:
    print("\n" + "=" * 60)
    print(f"FILE: {file}")
    print("=" * 60)

    df = pd.read_csv(DATASET_DIR / file)

    print("\nShape (rows, columns):")
    print(df.shape)

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nData types:")
    print(df.dtypes)
