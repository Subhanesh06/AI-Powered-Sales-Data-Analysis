
import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATASET_DIR = PROJECT_DIR / "dataset"

password = getpass.getpass("Enter your PostgreSQL password: ")

connection_url = URL.create(
    drivername="postgresql+psycopg",
    username="postgres",
    password=password,
    host="localhost",
    port=5432,
    database="sales_analysis"
)

engine = create_engine(connection_url)

tables = {
    "customers": "customers.csv",
    "products": "products.csv",
    "orders": "orders.csv",
    "order_items": "order_items.csv"
}

try:
    with engine.connect() as connection:
        print("PostgreSQL connection successful!")

    for table_name, file_name in tables.items():
        file_path = DATASET_DIR / file_name

        print(f"\nLoading {file_name}...")

        df = pd.read_csv(file_path)

        # Convert date columns into proper date values
        if table_name == "customers":
            df["signup_date"] = pd.to_datetime(df["signup_date"])

        elif table_name == "orders":
            df["order_date"] = pd.to_datetime(df["order_date"])

        df.to_sql(
            name=table_name,
            con=engine,
            if_exists="replace",
            index=False,
            method="multi",
            chunksize=1000
        )

        print(f"Successfully loaded {len(df)} records into {table_name}.")

    print("\nALL FOUR TABLES LOADED SUCCESSFULLY!")

except Exception as error:
    print("\nDATA LOADING FAILED!")
    print(error)

finally:
    engine.dispose()
