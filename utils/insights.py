"""
insights.py
-----------
Generates clear, data-driven business insights dynamically from the
currently filtered supermarket sales DataFrame.
"""

import numpy as np
import pandas as pd

from utils.data_loader import get_monthly_summary


def generate_business_insights(df: pd.DataFrame) -> dict:
    """Compute structured answers to the key business questions."""
    if df.empty:
        return {}

    total_rev = float(df["Total Sales"].sum())
    total_profit = float(df["Profit"].sum())
    overall_margin = (total_profit / total_rev * 100) if total_rev > 0 else 0.0

    # --- 1. Category analysis ---
    cat_summary = (
        df.groupby("Product Category", as_index=False)
        .agg(Revenue=("Total Sales", "sum"), Profit=("Profit", "sum"), Units=("Quantity", "sum"))
        .sort_values("Revenue", ascending=False)
    )
    cat_summary["Margin %"] = np.where(
        cat_summary["Revenue"] > 0,
        cat_summary["Profit"] / cat_summary["Revenue"] * 100,
        0.0,
    )
    top_rev_cat = cat_summary.iloc[0]
    top_profit_cat = cat_summary.sort_values("Profit", ascending=False).iloc[0]
    top_margin_cat = cat_summary.sort_values("Margin %", ascending=False).iloc[0]
    low_margin_cat = cat_summary.sort_values("Margin %", ascending=True).iloc[0]

    # --- 2. Region analysis ---
    reg_summary = (
        df.groupby("Region", as_index=False)
        .agg(Revenue=("Total Sales", "sum"), Profit=("Profit", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Revenue", ascending=False)
    )
    best_region = reg_summary.iloc[0]
    weakest_region = reg_summary.iloc[-1]

    # --- 3. Product analysis ---
    prod_summary = df.groupby("Product Name", as_index=False).agg(
        Revenue=("Total Sales", "sum"),
        Units=("Quantity", "sum"),
        Profit=("Profit", "sum"),
    )
    top_prod_rev = prod_summary.sort_values("Revenue", ascending=False).iloc[0]
    top_prod_units = prod_summary.sort_values("Units", ascending=False).iloc[0]

    # --- 4. Monthly seasonality ---
    monthly = get_monthly_summary(df)
    peak_month = monthly.loc[monthly["Total Sales"].idxmax()]
    low_month = monthly.loc[monthly["Total Sales"].idxmin()]
    peak_vs_low_pct = (
        ((peak_month["Total Sales"] - low_month["Total Sales"]) / low_month["Total Sales"]) * 100
        if low_month["Total Sales"] > 0 and len(monthly) > 1
        else 0.0
    )

    # --- 5. Payment & markdown loss analysis ---
    pay_summary = (
        df.groupby("Payment Method", as_index=False)
        .agg(Revenue=("Total Sales", "sum"), Orders=("Order ID", "nunique"))
        .sort_values("Revenue", ascending=False)
    )
    top_payment = pay_summary.iloc[0]
    top_payment_share = (top_payment["Revenue"] / total_rev * 100) if total_rev > 0 else 0.0

    digital_rev = float(
        df.loc[df["Payment Method"].isin(["Credit Card", "Debit Card", "Digital Wallet"]), "Total Sales"].sum()
    )
    digital_share = (digital_rev / total_rev * 100) if total_rev > 0 else 0.0

    loss_items = df.loc[df["Profit"] < 0]
    loss_count = int(len(loss_items))
    loss_amount = float(loss_items["Profit"].sum())

    # Build actionable business improvement opportunities
    opportunities = []
    if len(cat_summary) > 1:
        opportunities.append(
            f"**Expand high-margin categories:** `{top_margin_cat['Product Category']}` earns a "
            f"**{top_margin_cat['Margin %']:.1f}%** profit margin compared to only "
            f"**{low_margin_cat['Margin %']:.1f}%** in `{low_margin_cat['Product Category']}` "
            f"(overall average: {overall_margin:.1f}%). Use cross-merchandising and bundle offers "
            f"to lift basket profitability."
        )
    else:
        opportunities.append(
            f"**Focus on margin optimization:** Selected category `{top_margin_cat['Product Category']}` "
            f"averages a **{top_margin_cat['Margin %']:.1f}%** profit margin. Promote higher-margin SKUs "
            f"within this category to lift overall profitability."
        )

    if len(reg_summary) > 1:
        opportunities.append(
            f"**Grow the {weakest_region['Region']} region:** With **${weakest_region['Revenue']:,.2f}** "
            f"in revenue, `{weakest_region['Region']}` trails `{best_region['Region']}` "
            f"(**${best_region['Revenue']:,.2f}**). Run targeted local promotions and review product "
            f"assortment in `{weakest_region['Region']}`."
        )
    else:
        opportunities.append(
            f"**Scale performance in {best_region['Region']}:** Currently filtering a single region "
            f"(**${best_region['Revenue']:,.2f}** across **{best_region['Orders']:,}** orders). "
            f"Compare against other regions to spot assortment or promotion gaps."
        )

    if loss_count > 0:
        opportunities.append(
            f"**Control markdown leakage:** **{loss_count}** line item(s) recorded negative profit "
            f"totaling **${loss_amount:,.2f}**. Review clearance pricing and reorder levels to reduce "
            f"overstocking and spoilage."
        )

    if len(monthly) > 1:
        opportunities.append(
            f"**Plan for seasonal demand swings:** Sales jump **{peak_vs_low_pct:.1f}%** from "
            f"**{low_month['Month Label']}** (${low_month['Total Sales']:,.2f}) to "
            f"**{peak_month['Month Label']}** (${peak_month['Total Sales']:,.2f}). "
            f"Boost inventory and staffing ahead of peak months, and launch loyalty campaigns during slower months."
        )

    opportunities.append(
        f"**Optimize checkout for cashless shoppers:** Digital and card payments account for "
        f"**{digital_share:.1f}%** of revenue (led by `{top_payment['Payment Method']}` at "
        f"{top_payment_share:.1f}%). Prioritize fast contactless checkout and wallet cashback offers."
    )

    return {
        "top_rev_cat": {
            "name": top_rev_cat["Product Category"],
            "revenue": float(top_rev_cat["Revenue"]),
            "share": float(top_rev_cat["Revenue"] / total_rev * 100) if total_rev > 0 else 0.0,
            "margin": float(top_rev_cat["Margin %"]),
        },
        "top_profit_cat": {
            "name": top_profit_cat["Product Category"],
            "profit": float(top_profit_cat["Profit"]),
            "margin": float(top_profit_cat["Margin %"]),
        },
        "top_margin_cat": {
            "name": top_margin_cat["Product Category"],
            "margin": float(top_margin_cat["Margin %"]),
        },
        "best_region": {
            "name": best_region["Region"],
            "revenue": float(best_region["Revenue"]),
            "profit": float(best_region["Profit"]),
            "orders": int(best_region["Orders"]),
        },
        "weakest_region": {
            "name": weakest_region["Region"],
            "revenue": float(weakest_region["Revenue"]),
            "orders": int(weakest_region["Orders"]),
        },
        "top_prod_rev": {
            "name": top_prod_rev["Product Name"],
            "revenue": float(top_prod_rev["Revenue"]),
            "units": int(top_prod_rev["Units"]),
        },
        "top_prod_units": {
            "name": top_prod_units["Product Name"],
            "units": int(top_prod_units["Units"]),
            "revenue": float(top_prod_units["Revenue"]),
        },
        "peak_month": {
            "label": peak_month["Month Label"],
            "revenue": float(peak_month["Total Sales"]),
            "profit": float(peak_month["Profit"]),
        },
        "low_month": {
            "label": low_month["Month Label"],
            "revenue": float(low_month["Total Sales"]),
        },
        "peak_vs_low_pct": float(peak_vs_low_pct),
        "multiple_months": len(monthly) > 1,
        "loss_count": loss_count,
        "loss_amount": loss_amount,
        "digital_share": float(digital_share),
        "top_payment": top_payment["Payment Method"],
        "opportunities": opportunities,
        "category_table": cat_summary,
    }
