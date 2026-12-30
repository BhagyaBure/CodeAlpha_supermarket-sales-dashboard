"""
data_loader.py
--------------
Handles loading, cleaning, filtering, and KPI calculations for the
supermarket sales dataset using Pandas and NumPy.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "supermarket_sales.csv"


@st.cache_data(ttl="1h", max_entries=5)
def load_sales_data(csv_path: str = str(DATA_PATH)) -> pd.DataFrame:
    """Load the sales CSV, clean types, and add derived analytical columns."""
    df = pd.read_csv(csv_path)

    # Convert Order Date string into a proper datetime column
    df["Order Date"] = pd.to_datetime(df["Order Date"], errors="coerce")

    # Drop any incomplete rows if they ever appear in updated CSV files
    df = df.dropna(subset=["Order ID", "Order Date", "Total Sales", "Profit"]).copy()

    # Derived time columns for monthly trend charts
    df["Year-Month"] = df["Order Date"].dt.strftime("%Y-%m")
    df["Month Label"] = df["Order Date"].dt.strftime("%b %Y")

    # Row-level profit margin (%) — safely handle zero-sales edge cases
    df["Profit Margin %"] = np.where(
        df["Total Sales"] != 0,
        (df["Profit"] / df["Total Sales"]) * 100,
        0.0,
    )

    return df.sort_values("Order Date").reset_index(drop=True)


def filter_sales_data(
    df: pd.DataFrame,
    start_date,
    end_date,
    categories: list[str],
    regions: list[str],
    payment_methods: list[str],
) -> pd.DataFrame:
    """Apply all sidebar filters and return a filtered copy of the DataFrame."""
    date_mask = (df["Order Date"].dt.date >= start_date) & (
        df["Order Date"].dt.date <= end_date
    )
    category_mask = df["Product Category"].isin(categories)
    region_mask = df["Region"].isin(regions)
    payment_mask = df["Payment Method"].isin(payment_methods)

    return df.loc[date_mask & category_mask & region_mask & payment_mask].copy()


def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate sales metrics by Year-Month sorted chronologically."""
    if df.empty:
        return pd.DataFrame(
            columns=[
                "Year-Month",
                "Month Label",
                "Total Sales",
                "Profit",
                "Orders",
                "Quantity",
                "AOV",
                "Profit Margin %",
            ]
        )

    monthly = (
        df.groupby(["Year-Month", "Month Label"], as_index=False)
        .agg(
            **{
                "Total Sales": ("Total Sales", "sum"),
                "Profit": ("Profit", "sum"),
                "Orders": ("Order ID", "nunique"),
                "Quantity": ("Quantity", "sum"),
            }
        )
        .sort_values("Year-Month")
        .reset_index(drop=True)
    )

    monthly["AOV"] = np.where(
        monthly["Orders"] > 0, monthly["Total Sales"] / monthly["Orders"], 0.0
    )
    monthly["Profit Margin %"] = np.where(
        monthly["Total Sales"] > 0,
        (monthly["Profit"] / monthly["Total Sales"]) * 100,
        0.0,
    )
    return monthly


def calculate_kpis(df: pd.DataFrame) -> dict:
    """Calculate the five headline KPIs plus profit margin and sparkline series."""
    if df.empty:
        return {
            "total_revenue": 0.0,
            "total_profit": 0.0,
            "total_orders": 0,
            "total_products_sold": 0,
            "avg_order_value": 0.0,
            "profit_margin": 0.0,
            "spark_revenue": [],
            "spark_profit": [],
            "spark_orders": [],
            "spark_qty": [],
            "spark_aov": [],
        }

    total_revenue = float(df["Total Sales"].sum())
    total_profit = float(df["Profit"].sum())
    # Use nunique() because one supermarket order can contain multiple line items
    total_orders = int(df["Order ID"].nunique())
    total_products_sold = int(df["Quantity"].sum())
    avg_order_value = total_revenue / total_orders if total_orders > 0 else 0.0
    profit_margin = (total_profit / total_revenue) * 100 if total_revenue > 0 else 0.0

    monthly = get_monthly_summary(df)

    return {
        "total_revenue": total_revenue,
        "total_profit": total_profit,
        "total_orders": total_orders,
        "total_products_sold": total_products_sold,
        "avg_order_value": avg_order_value,
        "profit_margin": profit_margin,
        "spark_revenue": monthly["Total Sales"].round(2).tolist(),
        "spark_profit": monthly["Profit"].round(2).tolist(),
        "spark_orders": monthly["Orders"].tolist(),
        "spark_qty": monthly["Quantity"].tolist(),
        "spark_aov": monthly["AOV"].round(2).tolist(),
    }
