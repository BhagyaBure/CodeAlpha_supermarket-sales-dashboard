"""
charts.py
---------
Reusable Plotly Express and Graph Objects chart builders for the
Supermarket Sales Analytics Dashboard.
"""

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from utils.data_loader import get_monthly_summary

# Consistent professional color palette
PRIMARY_BLUE = "#1D4ED8"
EMERALD_GREEN = "#059669"
VIOLET_ACCENT = "#7C3AED"
AMBER_ACCENT = "#D97706"
SKY_BLUE = "#0284C7"
CORAL_RED = "#DC2626"
SLATE_GRAY = "#64748B"

CATEGORY_COLORS = [
    PRIMARY_BLUE,
    EMERALD_GREEN,
    VIOLET_ACCENT,
    AMBER_ACCENT,
    SKY_BLUE,
    CORAL_RED,
]


def _apply_clean_layout(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent spacing, legend placement, and transparent background."""
    fig.update_layout(
        height=height,
        margin=dict(l=16, r=16, t=28, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            title_text="",
        ),
        hoverlabel=dict(namelength=-1),
    )
    return fig


def plot_monthly_sales_trend(df: pd.DataFrame) -> go.Figure:
    """Line chart showing monthly total revenue trend."""
    monthly = get_monthly_summary(df)

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=monthly["Month Label"],
            y=monthly["Total Sales"],
            mode="lines+markers",
            name="Total sales",
            line=dict(color=PRIMARY_BLUE, width=3),
            marker=dict(size=8, color=PRIMARY_BLUE),
            fill="tozeroy",
            fillcolor="rgba(29, 78, 216, 0.08)",
            customdata=monthly[["Orders", "Quantity"]].to_numpy(),
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Revenue: $%{y:,.2f}<br>"
                "Orders: %{customdata[0]:,}<br>"
                "Units sold: %{customdata[1]:,}"
                "<extra></extra>"
            ),
        )
    )

    # Highlight peak sales month when more than one month is visible
    if len(monthly) > 1:
        peak_row = monthly.loc[monthly["Total Sales"].idxmax()]
        fig.add_annotation(
            x=peak_row["Month Label"],
            y=peak_row["Total Sales"],
            text=f"Peak: ${peak_row['Total Sales']:,.0f}",
            showarrow=True,
            arrowhead=2,
            ax=0,
            ay=-34,
            font=dict(size=12, color=PRIMARY_BLUE),
        )

    fig.update_xaxes(title_text="", showgrid=False)
    fig.update_yaxes(title_text="Revenue ($)", tickprefix="$", showgrid=True)
    return _apply_clean_layout(fig, height=350)


def plot_category_sales(df: pd.DataFrame) -> go.Figure:
    """Bar chart comparing revenue across product categories."""
    cat_df = (
        df.groupby("Product Category", as_index=False)
        .agg(
            Revenue=("Total Sales", "sum"),
            Profit=("Profit", "sum"),
            Quantity=("Quantity", "sum"),
        )
        .sort_values("Revenue", ascending=False)
    )
    cat_df["Margin %"] = np.where(
        cat_df["Revenue"] > 0, (cat_df["Profit"] / cat_df["Revenue"]) * 100, 0.0
    )

    fig = px.bar(
        cat_df,
        x="Product Category",
        y="Revenue",
        color="Product Category",
        color_discrete_sequence=CATEGORY_COLORS,
        text_auto="$.2s",
        custom_data=["Profit", "Margin %", "Quantity"],
    )
    fig.update_traces(
        textposition="outside",
        hovertemplate=(
            "<b>%{x}</b><br>"
            "Revenue: $%{y:,.2f}<br>"
            "Profit: $%{customdata[0]:,.2f}<br>"
            "Profit margin: %{customdata[1]:.1f}%<br>"
            "Units sold: %{customdata[2]:,}"
            "<extra></extra>"
        ),
    )
    fig.update_layout(showlegend=False)
    fig.update_xaxes(title_text="", tickangle=-15)
    fig.update_yaxes(title_text="Revenue ($)", tickprefix="$")
    return _apply_clean_layout(fig, height=350)


def plot_region_sales(df: pd.DataFrame) -> go.Figure:
    """Grouped bar chart comparing revenue and profit by region."""
    reg_df = (
        df.groupby("Region", as_index=False)
        .agg(
            Revenue=("Total Sales", "sum"),
            Profit=("Profit", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Revenue", ascending=False)
    )

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=reg_df["Region"],
            y=reg_df["Revenue"],
            name="Revenue",
            marker_color=PRIMARY_BLUE,
            text=reg_df["Revenue"].map(lambda v: f"${v:,.0f}"),
            textposition="outside",
            customdata=reg_df["Orders"],
            hovertemplate=(
                "<b>%{x} Region</b><br>"
                "Revenue: $%{y:,.2f}<br>"
                "Orders: %{customdata:,}"
                "<extra></extra>"
            ),
        )
    )
    fig.add_trace(
        go.Bar(
            x=reg_df["Region"],
            y=reg_df["Profit"],
            name="Profit",
            marker_color=EMERALD_GREEN,
            text=reg_df["Profit"].map(lambda v: f"${v:,.0f}"),
            textposition="outside",
            hovertemplate=(
                "<b>%{x} Region</b><br>"
                "Profit: $%{y:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_layout(barmode="group")
    fig.update_xaxes(title_text="")
    fig.update_yaxes(title_text="Amount ($)", tickprefix="$")
    return _apply_clean_layout(fig, height=350)


def plot_payment_methods(df: pd.DataFrame) -> go.Figure:
    """Donut chart showing revenue share by payment method."""
    pay_df = (
        df.groupby("Payment Method", as_index=False)
        .agg(
            Revenue=("Total Sales", "sum"),
            Orders=("Order ID", "nunique"),
        )
        .sort_values("Revenue", ascending=False)
    )

    fig = px.pie(
        pay_df,
        names="Payment Method",
        values="Revenue",
        hole=0.48,
        color_discrete_sequence=[PRIMARY_BLUE, VIOLET_ACCENT, SKY_BLUE, AMBER_ACCENT],
        custom_data=["Orders"],
    )
    fig.update_traces(
        textposition="inside",
        textinfo="percent+label",
        hovertemplate=(
            "<b>%{label}</b><br>"
            "Revenue: $%{value:,.2f}<br>"
            "Share: %{percent}<br>"
            "Orders: %{customdata[0]:,}"
            "<extra></extra>"
        ),
    )
    fig.update_layout(showlegend=True)
    return _apply_clean_layout(fig, height=350)


def plot_profit_distribution(df: pd.DataFrame) -> go.Figure:
    """Histogram showing distribution of line-item profit, highlighting losses."""
    mean_profit = float(df["Profit"].mean())

    fig = px.histogram(
        df,
        x="Profit",
        nbins=32,
        color_discrete_sequence=[SKY_BLUE],
        opacity=0.88,
    )
    fig.update_traces(
        hovertemplate="Profit range: $%{x}<br>Line items: %{y}<extra></extra>"
    )

    # Break-even reference line ($0)
    fig.add_vline(
        x=0,
        line_dash="dash",
        line_color=CORAL_RED,
        annotation_text="Break-even ($0)",
        annotation_position="top left",
        annotation_font_color=CORAL_RED,
    )

    # Average profit reference line
    fig.add_vline(
        x=mean_profit,
        line_dash="dot",
        line_color=EMERALD_GREEN,
        annotation_text=f"Avg: ${mean_profit:,.2f}",
        annotation_position="top right",
        annotation_font_color=EMERALD_GREEN,
    )

    fig.update_xaxes(title_text="Profit per line item ($)", tickprefix="$")
    fig.update_yaxes(title_text="Number of line items")
    return _apply_clean_layout(fig, height=350)


def plot_top_products(
    df: pd.DataFrame, metric: str = "Total Sales", top_n: int = 10
) -> go.Figure:
    """Horizontal bar chart showing the top N best-selling products."""
    prod_df = (
        df.groupby(["Product Name", "Product Category"], as_index=False)
        .agg(
            **{
                "Total Sales": ("Total Sales", "sum"),
                "Quantity": ("Quantity", "sum"),
                "Profit": ("Profit", "sum"),
            }
        )
        .sort_values(metric, ascending=False)
        .head(top_n)
        .sort_values(metric, ascending=True)  # smallest at bottom so #1 is at top
    )

    is_revenue = metric == "Total Sales"
    text_labels = (
        prod_df[metric].map(lambda v: f"${v:,.0f}")
        if is_revenue
        else prod_df[metric].map(lambda v: f"{int(v):,} units")
    )

    fig = go.Figure(
        go.Bar(
            x=prod_df[metric],
            y=prod_df["Product Name"],
            orientation="h",
            marker_color=PRIMARY_BLUE if is_revenue else EMERALD_GREEN,
            text=text_labels,
            textposition="outside",
            customdata=prod_df[["Product Category", "Total Sales", "Quantity", "Profit"]].to_numpy(),
            hovertemplate=(
                "<b>%{y}</b><br>"
                "Category: %{customdata[0]}<br>"
                "Revenue: $%{customdata[1]:,.2f}<br>"
                "Units sold: %{customdata[2]:,}<br>"
                "Profit: $%{customdata[3]:,.2f}"
                "<extra></extra>"
            ),
        )
    )

    fig.update_xaxes(
        title_text="Revenue ($)" if is_revenue else "Units sold",
        tickprefix="$" if is_revenue else "",
    )
    fig.update_yaxes(title_text="")
    return _apply_clean_layout(fig, height=400)


def plot_monthly_profit(df: pd.DataFrame) -> go.Figure:
    """Combo chart showing monthly profit ($) as bars and profit margin (%) as a line."""
    monthly = get_monthly_summary(df)

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=monthly["Month Label"],
            y=monthly["Profit"],
            name="Monthly profit ($)",
            marker_color=EMERALD_GREEN,
            opacity=0.88,
            hovertemplate="<b>%{x}</b><br>Profit: $%{y:,.2f}<extra></extra>",
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=monthly["Month Label"],
            y=monthly["Profit Margin %"],
            name="Profit margin (%)",
            mode="lines+markers",
            line=dict(color=AMBER_ACCENT, width=2.5),
            marker=dict(size=7, color=AMBER_ACCENT),
            hovertemplate="<b>%{x}</b><br>Margin: %{y:.1f}%<extra></extra>",
        ),
        secondary_y=True,
    )

    fig.update_xaxes(title_text="", showgrid=False)
    fig.update_yaxes(title_text="Profit ($)", tickprefix="$", secondary_y=False)
    fig.update_yaxes(
        title_text="Profit margin (%)",
        ticksuffix="%",
        showgrid=False,
        secondary_y=True,
    )
    return _apply_clean_layout(fig, height=350)
