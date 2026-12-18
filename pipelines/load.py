"""Load and clean the orders dataset.

Usage:
    python pipelines/load.py            # prints a short summary
"""
from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "orders.csv"

EXPECTED_COLUMNS = [
    "order_id", "order_date", "customer_id", "region", "product",
    "category", "quantity", "unit_price", "status",
]


def load_orders(path: Path = DATA_PATH) -> pd.DataFrame:
    """Read orders.csv, validate columns, fix types and add derived fields."""
    df = pd.read_csv(path, parse_dates=["order_date"])

    missing = set(EXPECTED_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"orders.csv is missing columns: {sorted(missing)}")

    df = df.drop_duplicates(subset="order_id")
    for col in ["region", "product", "category", "status"]:
        df[col] = df[col].astype("category")

    df["revenue"] = df["quantity"] * df["unit_price"]
    df["month"] = df["order_date"].dt.to_period("M")
    return df


def completed_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Only orders that count toward revenue."""
    return df[df["status"] == "completed"]


if __name__ == "__main__":
    orders = load_orders()
    done = completed_orders(orders)
    print(f"Rows loaded:        {len(orders)}")
    print(f"Completed orders:   {len(done)}")
    print(f"Completed revenue:  {done['revenue'].sum():,.2f}")
    print(f"Date range:         {orders['order_date'].min():%Y-%m-%d} to {orders['order_date'].max():%Y-%m-%d}")
