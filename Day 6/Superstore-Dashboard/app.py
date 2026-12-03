
import pandas as pd
from pathlib import Path

from dash import Dash, html, dcc, Input, Output
import plotly.express as px


# =====================================================
# 1. DATA
# =====================================================

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "Sample - Superstore.csv"

df = pd.read_csv(DATA_PATH, encoding="cp1252")

df["Order Date"] = pd.to_datetime(
    df["Order Date"], errors="coerce"
)

for col in ["Sales", "Profit", "Quantity", "Discount"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Order Date", "Sales", "Profit"])

MIN_DATE = df["Order Date"].min().date().isoformat()
MAX_DATE = df["Order Date"].max().date().isoformat()


# =====================================================
# 2. THEME
# =====================================================

PURPLE = "#A78BFA"
VIOLET = "#8B5CF6"
PINK = "#D8B4FE"
GREEN = "#34D399"
BG = "#100D17"
CARD = "#1C1726"
BORDER = "#382C49"
TEXT = "#F5F0FF"
MUTED = "#A99BBE"

app = Dash(__name__)
app.title = "Superstore | Business Intelligence"


# =====================================================
# 3. REUSABLE COMPONENTS
# =====================================================

def kpi_card(title, component_id, icon_name, accent):

    return html.Div([

        html.Div([
            html.Span(title, className="kpi-label"),
            html.Span(icon_name, className="kpi-icon",
                      style={"color": accent})
        ], className="kpi-top"),

        html.H2("Loading...", id=component_id,
                className="kpi-value"),

        html.P("Based on selected filters",
               className="kpi-description")

    ], className="kpi-card")



def chart_card(title, subtitle, graph_id):

    return html.Div([

        html.Div([
            html.H3(title, className="chart-title"),
            html.P(subtitle, className="chart-subtitle")
        ], className="chart-heading"),

        dcc.Graph(
            id=graph_id,
            config={
                "displayModeBar": True,
                "displaylogo": False,
                "responsive": True
            },
            className="chart-graph",
            style={
                "height": "360px",
                "width": "100%"
            }
        )

    ], className="chart-card")

def style_chart(fig):

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color=TEXT,
            size=12
        ),
        margin=dict(l=25, r=25, t=25, b=35),
        hoverlabel=dict(
            bgcolor="#30243F",
            bordercolor=PURPLE,
            font_color=TEXT
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font_color=MUTED
        )
    )

    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=BORDER
    )

    fig.update_yaxes(
        gridcolor="#332A40",
        zeroline=False
    )

    return fig


# =====================================================
# 4. SIDEBAR
# =====================================================

sidebar = html.Div([

    html.Div([
        html.Div("S", className="brand-logo"),
        html.Div([
            html.H2("SUPERSTORE", className="brand-name"),
            html.P("INTELLIGENCE", className="brand-subtitle")
        ])
    ], className="brand-container"),

    html.Div("WORKSPACE", className="nav-heading"),

    html.A([
        html.Span("◈", className="nav-icon"),
        "Overview"
    ], href="#overview", className="nav-link active"),

    html.A([
        html.Span("▤", className="nav-icon"),
        "Sales Analytics"
    ], href="#sales", className="nav-link"),

    html.A([
        html.Span("⌖", className="nav-icon"),
        "Regional Analysis"
    ], href="#regional", className="nav-link"),

    html.A([
        html.Span("♙", className="nav-icon"),
        "Customer Analysis"
    ], href="#customers", className="nav-link"),

    html.A([
        html.Span("◇", className="nav-icon"),
        "Profit Analysis"
    ], href="#profit", className="nav-link"),

    html.Div(className="sidebar-spacer"),

    html.Div([
        html.Div("●", className="status-dot"),
        html.Span("DATA CONNECTED")
    ], className="connection-status"),

    html.P("SUPERSTORE BI v1.0", className="sidebar-footer")

], className="sidebar")


# =====================================================
# 5. MAIN DASHBOARD
# =====================================================

app.layout = html.Div([

    sidebar,

    html.Main([

        # HEADER
        html.Header([

            html.Div([
                html.P("BUSINESS INTELLIGENCE / DASHBOARD",
                       className="breadcrumb"),

                html.H1("Executive Overview",
                        className="page-title"),

                html.P(
                    "Monitor sales, profitability and business performance.",
                    className="page-description"
                )
            ]),

            html.Div([
                html.Span("● LIVE DATA", className="live-badge"),
            ])

        ], className="top-header"),

        # FILTERS
        html.Div([

            html.Div([
                html.Label("REGION"),
                dcc.Dropdown(
                    id="region-filter",
                    options=[
                        {"label": "All Regions", "value": "All"}
                    ] + [
                        {"label": x, "value": x}
                        for x in sorted(df["Region"].dropna().unique())
                    ],
                    value="All",
                    clearable=False,
                    className="dark-dropdown"
                )
            ], className="filter-item"),

            html.Div([
                html.Label("CATEGORY"),
                dcc.Dropdown(
                    id="category-filter",
                    options=[
                        {"label": "All Categories", "value": "All"}
                    ] + [
                        {"label": x, "value": x}
                        for x in sorted(df["Category"].dropna().unique())
                    ],
                    value="All",
                    clearable=False,
                    className="dark-dropdown"
                )
            ], className="filter-item"),

            html.Div([
                html.Label("CUSTOMER SEGMENT"),
                dcc.Dropdown(
                    id="segment-filter",
                    options=[
                        {"label": "All Segments", "value": "All"}
                    ] + [
                        {"label": x, "value": x}
                        for x in sorted(df["Segment"].dropna().unique())
                    ],
                    value="All",
                    clearable=False,
                    className="dark-dropdown"
                )
            ], className="filter-item"),

            html.Div([
                html.Label("DATE RANGE"),
                dcc.DatePickerRange(
                    id="date-filter",
                    start_date=MIN_DATE,
                    end_date=MAX_DATE,
                    min_date_allowed=MIN_DATE,
                    max_date_allowed=MAX_DATE,
                    display_format="DD MMM YYYY",
                    className="date-filter"
                )
            ], className="filter-item date-item")

        ], className="filter-panel"),

        # OVERVIEW
        html.Section([

            html.Div([
                html.H2("Performance Overview",
                        className="section-title"),
                html.P("Key business metrics at a glance",
                       className="section-description")
            ]),

            html.Div([

                kpi_card("TOTAL SALES", "sales-value", "$", PURPLE),
                kpi_card("TOTAL PROFIT", "profit-value", "↗", GREEN),
                kpi_card("TOTAL ORDERS", "orders-value", "▤", PINK),
                kpi_card("UNITS SOLD", "quantity-value", "◈", PURPLE),
                kpi_card("AVERAGE ORDER VALUE", "average-value", "₹", PINK)

            ], className="kpi-grid")

        ], id="overview", className="dashboard-section"),

        # SALES
        html.Section([

            html.Div([
                html.H2("Sales Analytics", className="section-title"),
                html.P("Track revenue trends and category performance",
                       className="section-description")
            ]),

            html.Div([

                chart_card(
                    "Monthly Sales Trend",
                    "Revenue performance over time",
                    "monthly-chart"
                ),

                chart_card(
                    "Category Performance",
                    "Sales distribution by product category",
                    "category-chart"
                )

            ], className="charts-grid")

        ], id="sales", className="dashboard-section"),

        # REGIONAL
        html.Section([

            html.Div([
                html.H2("Regional Analysis", className="section-title"),
                html.P("Understand geographical business performance",
                       className="section-description")
            ]),

            html.Div([
                chart_card(
                    "Profit by Region",
                    "Profit contribution across regions",
                    "region-chart"
                ),

                chart_card(
                    "Customer Segments",
                    "Revenue contribution by segment",
                    "segment-chart"
                )

            ], className="charts-grid")

        ], id="regional", className="dashboard-section"),

        # CUSTOMERS / PRODUCTS
        html.Section([

            html.Div([
                html.H2("Product & Customer Insights",
                        className="section-title"),
                html.P("Discover top-performing products and customer patterns",
                       className="section-description")
            ]),

            html.Div([
                chart_card(
                    "Top 10 Sub-Categories",
                    "Highest revenue-generating sub-categories",
                    "subcategory-chart"
                ),

                chart_card(
                    "Discount vs Profit",
                    "Understand the relationship between discounts and profitability",
                    "discount-chart"
                )

            ], className="charts-grid")

        ], id="customers", className="dashboard-section"),

        # PROFIT
        html.Section([

            html.Div([
                html.H2("Profitability Insights",
                        className="section-title"),
                html.P("Identify areas that need business attention",
                       className="section-description")
            ]),

            chart_card(
                "Profit by Sub-Category",
                "Compare profitable and loss-making product groups",
                "profit-chart"
            )

        ], id="profit", className="dashboard-section"),

        html.Footer(
            "SUPERSTORE BUSINESS INTELLIGENCE  •  POWERED BY PYTHON & PLOTLY",
            className="footer"
        )

    ], className="main-content")

], className="app-shell")


# =====================================================
# 6. INTERACTIVE CALLBACK
# =====================================================

@app.callback(

    [
        Output("sales-value", "children"),
        Output("profit-value", "children"),
        Output("orders-value", "children"),
        Output("quantity-value", "children"),
        Output("average-value", "children"),

        Output("monthly-chart", "figure"),
        Output("category-chart", "figure"),
        Output("region-chart", "figure"),
        Output("segment-chart", "figure"),
        Output("subcategory-chart", "figure"),
        Output("discount-chart", "figure"),
        Output("profit-chart", "figure")
    ],

    [
        Input("region-filter", "value"),
        Input("category-filter", "value"),
        Input("segment-filter", "value"),
        Input("date-filter", "start_date"),
        Input("date-filter", "end_date")
    ]

)

def update_dashboard(region, category, segment, start_date, end_date):

    data = df.copy()

    if region != "All":
        data = data[data["Region"] == region]

    if category != "All":
        data = data[data["Category"] == category]

    if segment != "All":
        data = data[data["Segment"] == segment]

    if start_date:
        data = data[data["Order Date"] >= pd.to_datetime(start_date)]

    if end_date:
        end_exclusive = pd.to_datetime(end_date) + pd.Timedelta(days=1)
        data = data[data["Order Date"] < end_exclusive]

    # Empty result handling
    if data.empty:

        empty = style_chart(
            px.scatter(title="No data available for selected filters")
        )

        return (
            "$0", "$0", "0", "0", "$0",
            empty, empty, empty, empty,
            empty, empty, empty
        )

    # KPI CALCULATIONS
    sales = data["Sales"].sum()
    profit = data["Profit"].sum()
    orders = data["Order ID"].nunique()
    quantity = data["Quantity"].sum()
    average = sales / orders if orders else 0

    # MONTHLY SALES
    monthly = data.copy()
    monthly["Month"] = monthly["Order Date"].dt.to_period("M").astype(str)

    monthly = monthly.groupby("Month", as_index=False)["Sales"].sum()

    fig_monthly = px.area(
        monthly,
        x="Month",
        y="Sales",
        markers=True,
        color_discrete_sequence=[PURPLE]
    )

    fig_monthly.update_traces(
        line=dict(width=3),
        fillcolor="rgba(167,139,250,0.16)"
    )

    fig_monthly.update_layout(hovermode="x unified")
    fig_monthly = style_chart(fig_monthly)

    # CATEGORY SALES
    category_data = data.groupby(
        "Category", as_index=False
    )["Sales"].sum().sort_values("Sales", ascending=False)

    fig_category = px.bar(
        category_data,
        x="Category",
        y="Sales",
        color="Category",
        color_discrete_sequence=[
            "#8B5CF6", "#A78BFA", "#D8B4FE"
        ]
    )

    fig_category.update_traces(marker_line_width=0)
    fig_category = style_chart(fig_category)

    # REGIONAL PROFIT
    region_data = data.groupby(
        "Region", as_index=False
    )["Profit"].sum().sort_values("Profit")

    fig_region = px.bar(
        region_data,
        x="Profit",
        y="Region",
        orientation="h",
        color="Profit",
        color_continuous_scale=["#F472B6", "#8B5CF6", "#34D399"]
    )

    fig_region.update_layout(coloraxis_showscale=False)
    fig_region = style_chart(fig_region)

    # CUSTOMER SEGMENT
    segment_data = data.groupby(
        "Segment", as_index=False
    )["Sales"].sum()

    fig_segment = px.pie(
        segment_data,
        names="Segment",
        values="Sales",
        hole=0.65,
        color_discrete_sequence=[
            "#8B5CF6", "#A78BFA", "#D8B4FE"
        ]
    )

    fig_segment.update_traces(
        textinfo="label+percent",
        marker=dict(line=dict(color=CARD, width=3))
    )

    fig_segment = style_chart(fig_segment)

    # TOP SUB-CATEGORIES
    sub_data = data.groupby(
        "Sub-Category", as_index=False
    )["Sales"].sum().nlargest(10, "Sales").sort_values("Sales")

    fig_sub = px.bar(
        sub_data,
        x="Sales",
        y="Sub-Category",
        orientation="h",
        color_discrete_sequence=[PURPLE]
    )

    fig_sub = style_chart(fig_sub)

    # DISCOUNT VS PROFIT
    fig_discount = px.scatter(
        data,
        x="Discount",
        y="Profit",
        color="Category",
        hover_data=["Product Name", "Sales"],
        opacity=0.7,
        color_discrete_sequence=[
            "#8B5CF6", "#A78BFA", "#D8B4FE"
        ]
    )

    fig_discount = style_chart(fig_discount)

    # PROFIT BY SUB-CATEGORY
    profit_data = data.groupby(
        "Sub-Category", as_index=False
    )["Profit"].sum().sort_values("Profit")

    fig_profit = px.bar(
        profit_data,
        x="Profit",
        y="Sub-Category",
        orientation="h",
        color="Profit",
        color_continuous_scale=["#F472B6", "#8B5CF6", "#34D399"]
    )

    fig_profit.update_layout(coloraxis_showscale=False)
    fig_profit = style_chart(fig_profit)

    return (
        f"${sales:,.2f}",
        f"${profit:,.2f}",
        f"{orders:,}",
        f"{quantity:,.0f}",
        f"${average:,.2f}",

        fig_monthly,
        fig_category,
        fig_region,
        fig_segment,
        fig_sub,
        fig_discount,
        fig_profit
    )


# =====================================================
# 7. START SERVER
# =====================================================

if __name__ == "__main__":
    app.run(debug=True)
