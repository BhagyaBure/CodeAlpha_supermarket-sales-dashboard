"""
app.py
------
Supermarket Sales Analytics Dashboard
Interactive business intelligence dashboard built with Python, Pandas, NumPy,
Plotly, and Streamlit.
"""

import streamlit as st
from auth import show_auth_page
from utils.charts import (
    plot_category_sales,
    plot_monthly_profit,
    plot_monthly_sales_trend,
    plot_payment_methods,
    plot_profit_distribution,
    plot_region_sales,
    plot_top_products,
)
from utils.data_loader import calculate_kpis, filter_sales_data, load_sales_data
from utils.insights import generate_business_insights

# ---------------------------------------------------------------------------
# 1. Page configuration
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Supermarket Sales Analytics",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)

def load_css():
    with open("assets/styles.css", "r", encoding="utf-8") as f:
        st.markdown(
            f"<style>{f.read()}</style>",
            unsafe_allow_html=True
        )

load_css()
# ---------------------------------------------------------------------------
# Authentication: Show login/signup before opening the dashboard
# ---------------------------------------------------------------------------

if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False

if not st.session_state["logged_in"]:
    show_auth_page()
    st.stop()
# ---------------------------------------------------------------------------
# 2. Load data (cached with @st.cache_data inside load_sales_data)
# ---------------------------------------------------------------------------
df = load_sales_data()

min_date = df["Order Date"].min().date()
max_date = df["Order Date"].max().date()
all_categories = sorted(df["Product Category"].unique().tolist())
all_regions = sorted(df["Region"].unique().tolist())
all_payments = sorted(df["Payment Method"].unique().tolist())

# ---------------------------------------------------------------------------
# 3. Initialize default filter values in Session State (supports Reset button)
# ---------------------------------------------------------------------------
if "filter_dates" not in st.session_state:
    st.session_state["filter_dates"] = (min_date, max_date)
if "filter_categories" not in st.session_state:
    st.session_state["filter_categories"] = all_categories
if "filter_regions" not in st.session_state:
    st.session_state["filter_regions"] = all_regions
if "filter_payments" not in st.session_state:
    st.session_state["filter_payments"] = all_payments


def reset_filters() -> None:
    """Restore every sidebar filter to its full-dataset default."""
    st.session_state["filter_dates"] = (min_date, max_date)
    st.session_state["filter_categories"] = all_categories
    st.session_state["filter_regions"] = all_regions
    st.session_state["filter_payments"] = all_payments


# ---------------------------------------------------------------------------
# 4. Sidebar navigation & interactive filters
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
        <div style="padding: 15px 5px;">
            <h2 style="color:white; margin-bottom:5px;">
                🛒 SuperMarket Pro
            </h2>
            <p style="color:#94A3B8; font-size:13px;">
                Business Intelligence Platform
            </p>
        </div>
    """, unsafe_allow_html=True)
    # Logged-in user details
    current_user = st.session_state.get("user", {})

    st.caption(
        f"Logged in as: {current_user.get('full_name', 'User')}"
    )

    if st.button("Logout", width="stretch"):
        st.session_state["logged_in"] = False
        st.session_state["user"] = None
        st.rerun()

    st.divider()

    page = st.radio(
        "Navigation",
        options=[
            "Executive overview",
            "Products & profit",
            "Business insights",
            "Data explorer",
        ],
        key="nav_page",
        label_visibility="collapsed",
        format_func=lambda label: {
            "Executive overview": ":material/dashboard:  Executive overview",
            "Products & profit": ":material/inventory_2:  Products & profit",
            "Business insights": ":material/lightbulb:  Business insights",
            "Data explorer": ":material/table_view:  Data explorer",
        }[label],
    )

    st.divider()
    st.markdown("#### :material/filter_list: Filters")

    selected_dates = st.date_input(
    "Select sales period",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date,
    key="filter_dates",
    format="YYYY-MM-DD",
    help="Select the starting and ending dates.",
)

    selected_categories = st.multiselect(
        "Product category",
        options=all_categories,
        key="filter_categories",
        placeholder="Choose categories...",
    )

    selected_regions = st.pills(
        "Region",
        options=all_regions,
        selection_mode="multi",
        key="filter_regions",
    )

    selected_payments = st.pills(
        "Payment method",
        options=all_payments,
        selection_mode="multi",
        key="filter_payments",
    )

    st.button(
        "Reset filters",
        icon=":material/restart_alt:",
        on_click=reset_filters,
        width="stretch",
    )

# Handle partial selection while a user clicks the first date in date_input
if isinstance(selected_dates, tuple) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
elif isinstance(selected_dates, tuple) and len(selected_dates) == 1:
    start_date = end_date = selected_dates[0]
else:
    start_date = end_date = selected_dates

# Ensure start_date <= end_date even if selected out of order
if start_date > end_date:
    start_date, end_date = end_date, start_date

# ---------------------------------------------------------------------------
# 5. Apply filters to create the active dataset
# ---------------------------------------------------------------------------
filtered_df = filter_sales_data(
    df,
    start_date=start_date,
    end_date=end_date,
    categories=selected_categories,
    regions=selected_regions,
    payment_methods=selected_payments,
)

with st.sidebar:
    st.caption(
        f"Showing **{len(filtered_df):,}** of **{len(df):,}** line items  \n"
        f"**{filtered_df['Order ID'].nunique():,}** unique orders selected"
    )

# ---------------------------------------------------------------------------
# 6. Main page header
# ---------------------------------------------------------------------------
header_left, header_right = st.columns([3, 1], vertical_alignment="bottom")
with header_left:
    st.title("Supermarket sales analytics")
    st.caption(
        f"Period: **{start_date.strftime('%b %d, %Y')}** – **{end_date.strftime('%b %d, %Y')}**  ·  "
        f"Categories: **{len(selected_categories)}/{len(all_categories)}**  ·  "
        f"Regions: **{len(selected_regions)}/{len(all_regions)}**  ·  "
        f"Payments: **{len(selected_payments)}/{len(all_payments)}**"
    )
with header_right:
    st.badge(
        f"{page}",
        icon=":material/visibility:",
        color="blue",
    )

# Stop gracefully if the filter combination yields no rows
if filtered_df.empty:
    st.warning(
        "No sales records match your current filter selection. "
        "Widen the date range or select more categories, regions, or payment methods, "
        "or click **Reset filters** in the sidebar.",
        title="No matching records",
        icon=":material/search_off:",
    )
    st.stop()

# ---------------------------------------------------------------------------
# 7. Shared KPI calculation helper (renders identically aligned 5-card row)
# ---------------------------------------------------------------------------
kpis = calculate_kpis(filtered_df)
n_skus = int(filtered_df["Product Name"].nunique())
n_months = int(filtered_df["Year-Month"].nunique())
avg_items_per_order = (
    kpis["total_products_sold"] / kpis["total_orders"] if kpis["total_orders"] > 0 else 0.0
)


def render_kpi_row() -> None:
    """Display the five headline KPI cards with monthly sparklines."""
    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.metric(
            "Total revenue",
            f"${kpis['total_revenue']:,.2f}",
            delta=f"{len(filtered_df):,} line items",
            delta_color="off",
            border=True,
            height="stretch",
            chart_data=kpis["spark_revenue"] if len(kpis["spark_revenue"]) > 1 else None,
            chart_type="line",
            help="Sum of Total Sales across all filtered line items.",
        )

    with c2:
        st.metric(
            "Total profit",
            f"${kpis['total_profit']:,.2f}",
            delta=f"{kpis['profit_margin']:.1f}% margin",
            delta_color="off",
            border=True,
            height="stretch",
            chart_data=kpis["spark_profit"] if len(kpis["spark_profit"]) > 1 else None,
            chart_type="line",
            help="Sum of Profit across all filtered line items. Margin = Total Profit ÷ Total Revenue.",
        )

    with c3:
        st.metric(
            "Total orders",
            f"{kpis['total_orders']:,}",
            delta=f"{avg_items_per_order:.1f} units/order",
            delta_color="off",
            border=True,
            height="stretch",
            chart_data=kpis["spark_orders"] if len(kpis["spark_orders"]) > 1 else None,
            chart_type="bar",
            help="Count of unique Order IDs (one order can include multiple products).",
        )

    with c4:
        st.metric(
            "Products sold",
            f"{kpis['total_products_sold']:,}",
            delta=f"{n_skus} unique SKUs",
            delta_color="off",
            border=True,
            height="stretch",
            chart_data=kpis["spark_qty"] if len(kpis["spark_qty"]) > 1 else None,
            chart_type="bar",
            help="Total Quantity of units sold across all filtered orders.",
        )

    with c5:
        st.metric(
            "Avg order value",
            f"${kpis['avg_order_value']:,.2f}",
            delta=f"{n_months} month span",
            delta_color="off",
            border=True,
            height="stretch",
            chart_data=kpis["spark_aov"] if len(kpis["spark_aov"]) > 1 else None,
            chart_type="line",
            help="Average Order Value (AOV) = Total Revenue ÷ Total Unique Orders.",
        )


# ---------------------------------------------------------------------------
# 8. Page views
# ---------------------------------------------------------------------------
if page == "Executive overview":
    render_kpi_row()

    # Row 1: Monthly sales trend + Category-wise sales
    col1, col2 = st.columns(2)
    with col1:
        with st.container(border=True):
            st.subheader("Monthly sales trend")
            st.caption("Total revenue by month with peak highlighted")
            st.plotly_chart(
                plot_monthly_sales_trend(filtered_df),
                width="stretch",
                alt="Monthly sales trend line chart showing revenue over time",
            )

    with col2:
        with st.container(border=True):
            st.subheader("Sales by product category")
            st.caption("Hover over bars to compare profit and margin %")
            st.plotly_chart(
                plot_category_sales(filtered_df),
                width="stretch",
                alt="Bar chart comparing total revenue across product categories",
            )

    # Row 2: Region comparison + Payment method pie chart
    col3, col4 = st.columns(2)
    with col3:
        with st.container(border=True):
            st.subheader("Region-wise sales & profit")
            st.caption("Revenue and net profit comparison by region")
            st.plotly_chart(
                plot_region_sales(filtered_df),
                width="stretch",
                alt="Grouped bar chart comparing revenue and profit across regions",
            )

    with col4:
        with st.container(border=True):
            st.subheader("Revenue by payment method")
            st.caption("Share of total sales across checkout options")
            st.plotly_chart(
                plot_payment_methods(filtered_df),
                width="stretch",
                alt="Donut chart showing revenue share by payment method",
            )

    # Quick executive snapshot strip
    insights = generate_business_insights(filtered_df)
    st.markdown("#### Quick executive highlights")
    h1, h2, h3, h4 = st.columns(4)
    with h1:
        with st.container(border=True):
            st.caption(":material/category: Top revenue category")
            st.markdown(f"**{insights['top_rev_cat']['name']}**")
            st.caption(
                f"${insights['top_rev_cat']['revenue']:,.2f} ({insights['top_rev_cat']['share']:.1f}% share)"
            )
    with h2:
        with st.container(border=True):
            st.caption(":material/map: Leading region")
            st.markdown(f"**{insights['best_region']['name']}**")
            st.caption(
                f"${insights['best_region']['revenue']:,.2f} · {insights['best_region']['orders']:,} orders"
            )
    with h3:
        with st.container(border=True):
            st.caption(":material/star: #1 product by revenue")
            st.markdown(f"**{insights['top_prod_rev']['name']}**")
            st.caption(
                f"${insights['top_prod_rev']['revenue']:,.2f} · {insights['top_prod_rev']['units']:,} units"
            )
    with h4:
        with st.container(border=True):
            st.caption(":material/calendar_month: Peak sales month")
            st.markdown(f"**{insights['peak_month']['label']}**")
            st.caption(
                f"${insights['peak_month']['revenue']:,.2f} · Profit ${insights['peak_month']['profit']:,.2f}"
            )

elif page == "Products & profit":
    render_kpi_row()

    # Top 10 products card with Revenue vs Units toggle
    with st.container(border=True):
        top_left, top_right = st.columns([3, 1], vertical_alignment="center")
        with top_left:
            st.subheader("Top 10 best-selling products")
            st.caption("Ranked by selected metric across the current filters")
        with top_right:
            rank_choice = st.segmented_control(
                "Rank by",
                options=["Revenue", "Units sold"],
                default="Revenue",
                key="top_prod_metric",
                label_visibility="collapsed",
            )
        metric_col = "Total Sales" if rank_choice != "Units sold" else "Quantity"
        st.plotly_chart(
            plot_top_products(filtered_df, metric=metric_col, top_n=10),
            width="stretch",
            alt="Horizontal bar chart showing the top 10 best-selling products",
        )

    # Row: Monthly profit analysis + Profit distribution histogram
    p1, p2 = st.columns(2)
    with p1:
        with st.container(border=True):
            st.subheader("Monthly profit analysis")
            st.caption("Net profit ($) bars paired with profit margin (%) trend")
            st.plotly_chart(
                plot_monthly_profit(filtered_df),
                width="stretch",
                alt="Combo chart showing monthly profit bars and profit margin percentage line",
            )

    with p2:
        with st.container(border=True):
            st.subheader("Profit distribution")
            st.caption("Line-item profit spread highlighting break-even ($0) and mean")
            st.plotly_chart(
                plot_profit_distribution(filtered_df),
                width="stretch",
                alt="Histogram showing the distribution of profit per line item",
            )

    # Category margin breakdown table
    insights = generate_business_insights(filtered_df)
    with st.container(border=True):
        st.subheader("Category profitability breakdown")
        st.caption("Compare revenue volume against actual profit margin")
        cat_table = insights["category_table"].copy()
        st.dataframe(
            cat_table,
            hide_index=True,
            width="stretch",
            alt="Category-level revenue, profit, units sold, and profit margin table",
            column_config={
                "Product Category": st.column_config.TextColumn("Category"),
                "Revenue": st.column_config.NumberColumn("Revenue", format="$%.2f"),
                "Profit": st.column_config.NumberColumn("Profit", format="$%.2f"),
                "Units": st.column_config.NumberColumn("Units sold", format="%d"),
                "Margin %": st.column_config.ProgressColumn(
                    "Profit margin",
                    format="%.1f%%",
                    min_value=0,
                    max_value=40,
                ),
            },
        )

elif page == "Business insights":
    insights = generate_business_insights(filtered_df)

    st.subheader("Key performance answers")
    st.caption("All observations recalculate automatically whenever you change sidebar filters.")

    q1, q2 = st.columns(2)
    with q1:
        with st.container(border=True):
            st.markdown("##### :material/category: Highest-revenue category")
            st.markdown(
                f"**{insights['top_rev_cat']['name']}** leads in sales with "
                f"**${insights['top_rev_cat']['revenue']:,.2f}** "
                f"(**{insights['top_rev_cat']['share']:.1f}%** of total revenue), at a "
                f"**{insights['top_rev_cat']['margin']:.1f}%** profit margin."
            )
            st.caption(
                f"Highest total profit: **{insights['top_profit_cat']['name']}** "
                f"(${insights['top_profit_cat']['profit']:,.2f}) · "
                f"Highest margin: **{insights['top_margin_cat']['name']}** "
                f"({insights['top_margin_cat']['margin']:.1f}%)."
            )

    with q2:
        with st.container(border=True):
            st.markdown("##### :material/map: Best-performing region")
            st.markdown(
                f"**{insights['best_region']['name']}** is the top region with "
                f"**${insights['best_region']['revenue']:,.2f}** in revenue and "
                f"**${insights['best_region']['profit']:,.2f}** in profit across "
                f"**{insights['best_region']['orders']:,}** unique orders."
            )
            if insights["weakest_region"]["name"] != insights["best_region"]["name"]:
                st.caption(
                    f"Lowest region: **{insights['weakest_region']['name']}** "
                    f"(${insights['weakest_region']['revenue']:,.2f} · "
                    f"{insights['weakest_region']['orders']:,} orders) — key growth opportunity."
                )

    q3, q4 = st.columns(2)
    with q3:
        with st.container(border=True):
            st.markdown("##### :material/shopping_bag: Top-selling products")
            st.markdown(
                f"By revenue, **{insights['top_prod_rev']['name']}** ranks #1 with "
                f"**${insights['top_prod_rev']['revenue']:,.2f}** "
                f"(**{insights['top_prod_rev']['units']:,}** units)."
            )
            st.caption(
                f"By unit volume, **{insights['top_prod_units']['name']}** leads with "
                f"**{insights['top_prod_units']['units']:,}** units sold "
                f"(${insights['top_prod_units']['revenue']:,.2f})."
            )

    with q4:
        with st.container(border=True):
            st.markdown("##### :material/trending_up: Peak sales month")
            st.markdown(
                f"**{insights['peak_month']['label']}** achieved the highest revenue at "
                f"**${insights['peak_month']['revenue']:,.2f}** "
                f"(profit: **${insights['peak_month']['profit']:,.2f}**)."
            )
            if insights["multiple_months"]:
                st.caption(
                    f"Slowest month: **{insights['low_month']['label']}** "
                    f"(${insights['low_month']['revenue']:,.2f}) — "
                    f"a **+{insights['peak_vs_low_pct']:.1f}%** peak-to-trough jump."
                )

    # Actionable recommendations
    with st.container(border=True):
        st.subheader("Business improvement opportunities")
        for idx, opp in enumerate(insights["opportunities"], start=1):
            st.markdown(f"**{idx}.** {opp}")

    # Negative / loss-making line items audit
    loss_df = (
        filtered_df.loc[filtered_df["Profit"] < 0]
        .sort_values("Profit", ascending=True)
        .copy()
    )
    with st.container(border=True):
        st.subheader("Markdown & loss-making item audit")
        if loss_df.empty:
            st.success(
                "No line items recorded negative profit in the current filter selection.",
                icon=":material/check_circle:",
            )
        else:
            st.caption(
                f"**{len(loss_df)}** line item(s) lost money totaling "
                f"**${loss_df['Profit'].sum():,.2f}**. Review pricing or inventory levels for these items."
            )
            st.dataframe(
                loss_df[
                    [
                        "Order ID",
                        "Order Date",
                        "Product Name",
                        "Product Category",
                        "Region",
                        "Quantity",
                        "Total Sales",
                        "Profit",
                        "Profit Margin %",
                    ]
                ],
                hide_index=True,
                width="stretch",
                alt="Table of negative-profit sales line items",
                column_config={
                    "Order Date": st.column_config.DateColumn("Order date", format="YYYY-MM-DD"),
                    "Total Sales": st.column_config.NumberColumn("Total sales", format="$%.2f"),
                    "Profit": st.column_config.NumberColumn("Profit", format="$%.2f"),
                    "Profit Margin %": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
                },
            )

elif page == "Data explorer":
    with st.container(border=True):
        s_col, d_col = st.columns([3, 1], vertical_alignment="bottom")
        with s_col:
            search_query = st.text_input(
                "Search orders or products",
                placeholder="Type an Order ID (e.g. ORD-10012) or product name (e.g. Coffee)...",
                key="data_search",
            )
        with d_col:
            display_df = filtered_df.copy()
            if search_query.strip():
                q = search_query.strip().lower()
                display_df = display_df.loc[
                    display_df["Order ID"].str.lower().str.contains(q, na=False)
                    | display_df["Product Name"].str.lower().str.contains(q, na=False)
                ].copy()

            export_cols = [
                "Order ID",
                "Order Date",
                "Product Name",
                "Product Category",
                "Quantity",
                "Unit Price",
                "Total Sales",
                "Profit",
                "Region",
                "Payment Method",
            ]
            csv_bytes = display_df[export_cols].to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download CSV",
                data=csv_bytes,
                file_name="supermarket_sales_filtered.csv",
                mime="text/csv",
                icon=":material/download:",
                width="stretch",
            )

        st.caption(f"Displaying **{len(display_df):,}** matching records.")

        table_cols = export_cols + ["Profit Margin %"]
        st.dataframe(
            display_df[table_cols],
            hide_index=True,
            width="stretch",
            height=460,
            alt="Filtered supermarket sales transactions table",
            column_config={
                "Order Date": st.column_config.DateColumn("Order date", format="YYYY-MM-DD"),
                "Quantity": st.column_config.NumberColumn("Quantity", format="%d"),
                "Unit Price": st.column_config.NumberColumn("Unit price", format="$%.2f"),
                "Total Sales": st.column_config.NumberColumn("Total sales", format="$%.2f"),
                "Profit": st.column_config.NumberColumn("Profit", format="$%.2f"),
                "Profit Margin %": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            },
        )

    with st.container(border=True):
        st.subheader("Metric formulas & data notes")
        st.markdown(
            """
| Metric | Formula | Why it matters |
| :--- | :--- | :--- |
| **Total Revenue** | `df["Total Sales"].sum()` | Measures overall top-line sales value (`Quantity × Unit Price`). |
| **Total Profit** | `df["Profit"].sum()` | Shows net earnings after product cost and markdowns. |
| **Profit Margin %** | `(Total Profit ÷ Total Revenue) × 100` | Reveals pricing efficiency across categories and months. |
| **Total Orders** | `df["Order ID"].nunique()` | Counts unique customer baskets (avoids double-counting multi-item orders). |
| **Total Products Sold** | `df["Quantity"].sum()` | Tracks physical unit movement for inventory planning. |
| **Average Order Value (AOV)** | `Total Revenue ÷ Total Orders` | Tracks average basket spend per transaction. |
            """
        )
