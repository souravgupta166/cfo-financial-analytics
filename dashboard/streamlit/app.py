import sys
from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.common.database import get_database_engine
from dashboard.streamlit.styles import apply_theme


# --------------------------------------------------
# APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="CFO Financial Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_theme()

NAVY = "#012169"
BLUE = "#0A5FB4"
RED = "#E31837"
GREEN = "#16865C"
MUTED = "#5B6B84"
BUDGET = "#C5D0E2"
FONT = "Libre Franklin, Segoe UI, Helvetica, Arial, sans-serif"


# --------------------------------------------------
# DATABASE FUNCTIONS
# --------------------------------------------------

@st.cache_data(ttl=30)
def fetch_data(query):
    engine = get_database_engine()
    try:
        with engine.connect() as connection:
            return pd.read_sql(text(query), connection)
    finally:
        engine.dispose()


def execute_update(query, parameters):
    engine = get_database_engine()
    try:
        with engine.begin() as connection:
            connection.execute(text(query), parameters)
    finally:
        engine.dispose()

    fetch_data.clear()


@st.cache_data(ttl=30)
def load_monthly():
    return fetch_data("""
        SELECT *
        FROM marts.mart_cfo_finance_monthly
        ORDER BY reporting_month
    """)


@st.cache_data(ttl=30)
def load_quarterly():
    return fetch_data("""
        SELECT *
        FROM marts.mart_cfo_finance_quarterly
        ORDER BY quarter_start
    """)


@st.cache_data(ttl=30)
def load_exceptions():
    return fetch_data("""
        SELECT *
        FROM audit.exception_issues
        ORDER BY
            CASE exception_severity
                WHEN 'HIGH' THEN 1
                WHEN 'MEDIUM' THEN 2
                ELSE 3
            END,
            issue_id
    """)


@st.cache_data(ttl=30)
def load_reconciliation():
    return fetch_data("""
        SELECT *
        FROM marts.mart_reconciliation_exceptions
        ORDER BY exception_severity, exception_record_id
    """)


@st.cache_data(ttl=30)
def load_history():
    return fetch_data("""
        SELECT
            history_id,
            issue_id,
            action_type,
            changed_by,
            changed_at,
            old_values,
            new_values,
            change_comment
        FROM audit.exception_status_history
        ORDER BY changed_at DESC
    """)


# --------------------------------------------------
# FORMATTING & UI HELPERS
# --------------------------------------------------

def money(value):
    if pd.isna(value):
        return "—"
    return f"${value / 1_000_000:,.2f}M"


def usd(value):
    """Accounting style: $1,234 and ($1,234) for negatives."""
    if pd.isna(value):
        return "—"
    return f"(${abs(value):,.0f})" if value < 0 else f"${value:,.0f}"


ICONS = {
    "dollar": "<path d='M12 2v20M17 6.5C16 5 14 4.5 12 4.5c-2.5 0-4.5 1.2-4.5 3.2s2 2.8 4.5 3.3 4.5 1.3 4.5 3.3-2 3.2-4.5 3.2c-2 0-4-.6-5-2'/>",
    "trend": "<polyline points='3 17 9 11 13 15 21 7'/><polyline points='15 7 21 7 21 13'/>",
    "bank": "<path d='M3 10l9-6 9 6'/><path d='M5 10v8M10 10v8M14 10v8M19 10v8'/><path d='M3 20h18'/>",
    "pie": "<path d='M21 12A9 9 0 1 1 12 3v9z'/><path d='M15 3.5A9 9 0 0 1 20.5 9H15z'/>",
    "alert": "<circle cx='12' cy='12' r='9'/><path d='M12 7v6M12 16.5h.01'/>",
    "flag": "<path d='M5 21V4M5 4h11l-2 4 2 4H5'/>",
    "check": "<circle cx='12' cy='12' r='9'/><path d='M8 12.5l3 3 5-6'/>",
    "search": "<circle cx='11' cy='11' r='7'/><path d='M21 21l-4.3-4.3'/>",
    "layers": "<path d='M12 3l9 5-9 5-9-5z'/><path d='M3 13l9 5 9-5'/>",
}


def kpi(label, value, caption="", icon="dollar", tone="navy", delta=None, value_tone=""):
    delta_html = ""
    if delta is not None and not pd.isna(delta):
        direction = "up" if delta >= 0 else "down"
        arrow = "▲" if delta >= 0 else "▼"
        delta_html = f'<span class="delta {direction}">{arrow} {abs(delta):.1f}%</span>'

    st.markdown(
        f'<div class="kpi"><div class="kpi-top">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-icon ic-{tone}"><svg viewBox="0 0 24 24">{ICONS[icon]}</svg></div></div>'
        f'<div class="kpi-value {value_tone}">{escape(str(value))}</div>'
        f'<div class="kpi-foot">{delta_html}<span>{escape(caption)}</span></div></div>',
        unsafe_allow_html=True,
    )


def page_header(title, description, chip=""):
    chip_html = f'<div class="chip">{chip}</div>' if chip else ""
    st.markdown(
        f'<div class="page-head"><div><div class="page-title">{escape(title)}</div>'
        f'<div class="page-desc">{escape(description)}</div></div>{chip_html}</div>',
        unsafe_allow_html=True,
    )


def card_title(title, subtitle=""):
    sub = f'<div class="card-sub">{escape(subtitle)}</div>' if subtitle else ""
    st.markdown(f'<div class="card-title">{escape(title)}</div>{sub}', unsafe_allow_html=True)


def pill(value):
    key = str(value).strip().lower()
    label = key.capitalize()
    return f'<span class="pill p-{escape(key)}">{escape(label)}</span>'


def _cell(value, kind):
    if not isinstance(value, (list, dict)) and pd.isna(value):
        return "—"
    if kind == "text":
        return escape(str(value))
    if kind == "id":
        return f'<span class="id">{escape(str(value))}</span>'
    if kind == "usd":
        return usd(value)
    if kind == "signed":
        cls = "neg" if value < 0 else "pos" if value > 0 else ""
        return f'<span class="{cls}">{usd(value)}</span>'
    if kind == "pct":
        return f"{value:.1f}%"
    if kind == "bar":
        width = max(0, min(100, float(value)))
        return f'{value:.1f}%<span class="minibar"><i style="width:{width:.0f}%"></i></span>'
    if kind == "month":
        return f"{value:%b %Y}"
    if kind == "datetime":
        return f"{value:%d %b %Y, %H:%M}"
    if kind == "pill":
        return pill(value)
    return escape(str(value))


def html_table(df, specs, limit=200):
    """specs: list of (column, header, kind). Columns missing from df are skipped."""
    specs = [s for s in specs if s[0] in df.columns]
    if not specs or df.empty:
        st.info("Nothing to show for the current selection.")
        return

    right = {"usd", "signed", "pct", "bar"}
    head = "".join(
        f'<th class="{"r" if k in right else ""}">{escape(h)}</th>' for _, h, k in specs
    )
    rows = []
    for _, row in df.head(limit).iterrows():
        tds = "".join(
            f'<td class="{"r" if k in right else ""}">{_cell(row[c], k)}</td>'
            for c, _, k in specs
        )
        rows.append(f"<tr>{tds}</tr>")

    shown = min(len(df), limit)
    st.markdown(
        f'<div class="tbl-wrap"><table class="tbl"><thead><tr>{head}</tr></thead>'
        f'<tbody>{"".join(rows)}</tbody></table></div>'
        f'<div class="tbl-foot">Showing {shown:,} of {len(df):,} rows</div>',
        unsafe_allow_html=True,
    )


def style_fig(fig, height=340, legend=True):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12.5, color=MUTED),
        margin=dict(l=4, r=4, t=10, b=4),
        showlegend=legend,
        legend=dict(orientation="h", y=1.1, x=0, font=dict(size=12.5)),
        hoverlabel=dict(bgcolor="#fff", font=dict(family=FONT, size=12.5, color="#0F1B33"),
                        bordercolor="#E1E6EE"),
        bargap=0.35,
    )
    fig.update_xaxes(showgrid=False, linecolor="#D5DCE6", ticks="outside", tickcolor="#D5DCE6",
                     tickformat="%b %Y")
    fig.update_yaxes(gridcolor="#EDF0F5", zeroline=False, ticksuffix="")
    return fig


def mom_change(frame, column):
    series = frame.groupby("reporting_month")[column].sum().sort_index()
    if len(series) < 2 or series.iloc[-2] == 0:
        return None
    return (series.iloc[-1] / series.iloc[-2] - 1) * 100


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

try:
    monthly = load_monthly()
    quarterly = load_quarterly()
    exceptions = load_exceptions()
    reconciliation = load_reconciliation()
    history = load_history()

except Exception as error:
    st.error(f"Database loading failed: {error}")
    st.info(
        "Check that PostgreSQL is running and that the dbt marts "
        "and exception workflow tables have been created."
    )
    st.stop()


if monthly.empty:
    st.warning("No monthly financial records are available.")
    st.stop()


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

segments = sorted(monthly["business_segment"].dropna().unique())

with st.sidebar:
    st.markdown("""
        <div class="brand">
            <div class="brand-mark">C</div>
            <div>
                <div class="brand-name">CFO Financial</div>
                <div class="brand-sub">Banking intelligence</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    st.divider()
    st.markdown('<div class="side-label">Menu</div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "Executive Overview",
            "Financial Performance",
            "Balance Sheet & AUM",
            "Reconciliation Centre",
            "Exception Management",
        ],
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown('<div class="side-label">Business segment</div>', unsafe_allow_html=True)

    selected_segments = st.multiselect(
        "Business segment",
        segments,
        default=segments,
        label_visibility="collapsed",
    )

    st.divider()
    st.markdown("""
        <div class="side-label">Reporting environment</div>
        <div class="env-row"><span>Currency</span><span>USD</span></div>
        <div class="env-row"><span>Data</span><span>Synthetic</span></div>
    """, unsafe_allow_html=True)

    st.divider()
    st.caption("Independent portfolio project. Not affiliated with Bank of America.")


# --------------------------------------------------
# GLOBAL FILTERS
# --------------------------------------------------

filtered = monthly[
    monthly["business_segment"].isin(selected_segments)
].copy()

if filtered.empty:
    st.warning("Select at least one business segment in the sidebar.")
    st.stop()

latest_month = filtered["reporting_month"].max()
latest = filtered[filtered["reporting_month"] == latest_month]

month_chip = f"Reporting month <b>{latest_month:%B %Y}</b>"


# --------------------------------------------------
# PAGE 1: EXECUTIVE OVERVIEW
# --------------------------------------------------

if page == "Executive Overview":

    page_header(
        "Executive Financial Overview",
        "Consolidated performance across banking business segments.",
        month_chip,
    )

    revenue = latest["revenue_usd"].sum()
    profit = latest["operating_profit_usd"].sum()
    deposits = latest["deposits_usd"].sum()
    aum = latest["assets_under_management_usd"].sum()
    budget = latest["budget_revenue_usd"].sum()

    variance = revenue - budget
    variance_pct = variance / budget * 100 if budget else 0
    attainment = revenue / budget * 100 if budget else 0
    margin = profit / revenue * 100 if revenue else 0

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi("Total revenue", money(revenue), "vs prior month", "dollar", "navy",
            mom_change(filtered, "revenue_usd"))
    with c2:
        kpi("Operating profit", money(profit), f"{margin:.1f}% margin", "trend", "green",
            mom_change(filtered, "operating_profit_usd"))
    with c3:
        kpi("Deposits", money(deposits), "vs prior month", "bank", "blue",
            mom_change(filtered, "deposits_usd"))
    with c4:
        kpi("Assets under management", money(aum), "vs prior month", "pie", "amber",
            mom_change(filtered, "assets_under_management_usd"))

    st.write("")

    left, right = st.columns([2, 1])

    with left:
        with st.container(border=True):
            card_title("Revenue: actual vs budget", "USD millions, all selected segments")

            trend = (
                filtered.groupby("reporting_month", as_index=False)
                [["revenue_usd", "budget_revenue_usd"]]
                .sum()
            )

            chart = go.Figure()
            chart.add_trace(go.Bar(
                x=trend["reporting_month"], y=trend["budget_revenue_usd"] / 1e6,
                name="Budget", marker_color=BUDGET,
                hovertemplate="%{x|%b %Y}<br>Budget $%{y:,.2f}M<extra></extra>",
            ))
            chart.add_trace(go.Bar(
                x=trend["reporting_month"], y=trend["revenue_usd"] / 1e6,
                name="Actual", marker_color=NAVY,
                hovertemplate="%{x|%b %Y}<br>Actual $%{y:,.2f}M<extra></extra>",
            ))
            chart.update_layout(barmode="group")
            st.plotly_chart(style_fig(chart, 330), use_container_width=True)

    with right:
        with st.container(border=True):
            card_title("Variance to budget", f"{latest_month:%B %Y}")

            if variance < 0:
                status, tone = "Below budget", "high"
            elif variance > 0:
                status, tone = "Above budget", "resolved"
            else:
                status, tone = "On budget", "low"

            sign_cls = "neg" if variance < 0 else "pos"
            sign = "−" if variance < 0 else "+"

            st.markdown(
                f'<span class="pill p-{tone} var-status">{status}</span>'
                f'<div class="var-big {sign_cls}">{sign}{money(abs(variance))}</div>'
                f'<div class="card-sub">{sign}{abs(variance_pct):.2f}% against budget</div>'
                f'<div class="bar-track"><div class="bar-fill" '
                f'style="width:{max(0, min(100, attainment)):.0f}%"></div></div>'
                f'<div class="bar-note"><span>Budget attainment</span><span>{attainment:.1f}%</span></div>'
                f'<div style="height:10px"></div>'
                f'<div class="kv"><span>Actual revenue</span><span>{money(revenue)}</span></div>'
                f'<div class="kv"><span>Budget revenue</span><span>{money(budget)}</span></div>'
                f'<div class="kv"><span>Segments included</span><span>{len(selected_segments)}</span></div>',
                unsafe_allow_html=True,
            )

    st.write("")

    summary = (
        latest.groupby("business_segment", as_index=False)
        .agg(
            revenue_usd=("revenue_usd", "sum"),
            operating_expense_usd=("operating_expense_usd", "sum"),
            operating_profit_usd=("operating_profit_usd", "sum"),
            budget_revenue_usd=("budget_revenue_usd", "sum"),
        )
    )
    summary["variance_usd"] = summary["revenue_usd"] - summary["budget_revenue_usd"]
    summary["margin_pct"] = (
        summary["operating_profit_usd"] / summary["revenue_usd"].replace(0, pd.NA) * 100
    ).astype(float)

    card_title("Profit & loss by segment", f"{latest_month:%B %Y}")
    html_table(summary, [
        ("business_segment", "Segment", "text"),
        ("revenue_usd", "Revenue", "usd"),
        ("operating_expense_usd", "Operating expense", "usd"),
        ("operating_profit_usd", "Operating profit", "usd"),
        ("budget_revenue_usd", "Budget revenue", "usd"),
        ("variance_usd", "Variance", "signed"),
        ("margin_pct", "Margin", "bar"),
    ])


# --------------------------------------------------
# PAGE 2: FINANCIAL PERFORMANCE
# --------------------------------------------------

elif page == "Financial Performance":

    page_header(
        "Financial Performance",
        "Revenue, profitability and budget variance.",
        month_chip,
    )

    monthly_trend = (
        filtered.groupby("reporting_month", as_index=False)
        .agg(
            revenue_usd=("revenue_usd", "sum"),
            operating_profit_usd=("operating_profit_usd", "sum"),
            budget_revenue_usd=("budget_revenue_usd", "sum"),
        )
    )

    c1, c2 = st.columns(2)

    with c1:
        with st.container(border=True):
            card_title("Revenue and budget trend", "USD millions")
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=monthly_trend["reporting_month"], y=monthly_trend["budget_revenue_usd"] / 1e6,
                name="Budget", mode="lines", line=dict(color="#9AA9C2", width=2, dash="dot"),
                hovertemplate="%{x|%b %Y}<br>Budget $%{y:,.2f}M<extra></extra>",
            ))
            fig.add_trace(go.Scatter(
                x=monthly_trend["reporting_month"], y=monthly_trend["revenue_usd"] / 1e6,
                name="Actual", mode="lines+markers",
                line=dict(color=NAVY, width=3), marker=dict(size=7, color=NAVY),
                hovertemplate="%{x|%b %Y}<br>Actual $%{y:,.2f}M<extra></extra>",
            ))
            st.plotly_chart(style_fig(fig, 340), use_container_width=True)

    with c2:
        with st.container(border=True):
            card_title("Monthly operating profit", "USD millions")
            colours = [NAVY if v >= 0 else RED for v in monthly_trend["operating_profit_usd"]]
            fig = go.Figure(go.Bar(
                x=monthly_trend["reporting_month"], y=monthly_trend["operating_profit_usd"] / 1e6,
                marker_color=colours,
                hovertemplate="%{x|%b %Y}<br>$%{y:,.2f}M<extra></extra>",
            ))
            st.plotly_chart(style_fig(fig, 340, legend=False), use_container_width=True)

    st.write("")
    card_title("Segment profitability", "All reporting months in the selected segments")

    segment_profit = (
        filtered.groupby("business_segment", as_index=False)
        .agg(
            revenue_usd=("revenue_usd", "sum"),
            operating_profit_usd=("operating_profit_usd", "sum"),
        )
    )
    segment_profit["profit_margin_pct"] = (
        segment_profit["operating_profit_usd"]
        / segment_profit["revenue_usd"] * 100
    )

    html_table(segment_profit, [
        ("business_segment", "Segment", "text"),
        ("revenue_usd", "Revenue", "usd"),
        ("operating_profit_usd", "Operating profit", "usd"),
        ("profit_margin_pct", "Profit margin", "bar"),
    ])

    st.write("")
    card_title("Quarterly performance")

    st.dataframe(
        quarterly[quarterly["business_segment"].isin(selected_segments)],
        use_container_width=True,
        hide_index=True,
    )


# --------------------------------------------------
# PAGE 3: BALANCE SHEET & AUM
# --------------------------------------------------

elif page == "Balance Sheet & AUM":

    page_header(
        "Deposits, Loans & AUM",
        "Portfolio balances and banking segment exposure.",
        month_chip,
    )

    balances = (
        filtered.groupby("reporting_month", as_index=False)
        .agg(
            deposits_usd=("deposits_usd", "sum"),
            loans_usd=("loans_usd", "sum"),
            assets_under_management_usd=("assets_under_management_usd", "sum"),
        )
    )

    latest_balance = balances.iloc[-1]

    c1, c2, c3 = st.columns(3)

    with c1:
        kpi("Deposits", money(latest_balance["deposits_usd"]), "vs prior month", "bank", "navy",
            mom_change(filtered, "deposits_usd"))
    with c2:
        kpi("Loans", money(latest_balance["loans_usd"]), "vs prior month", "layers", "blue",
            mom_change(filtered, "loans_usd"))
    with c3:
        kpi("Assets under management", money(latest_balance["assets_under_management_usd"]),
            "vs prior month", "pie", "amber",
            mom_change(filtered, "assets_under_management_usd"))

    st.write("")

    with st.container(border=True):
        card_title("Monthly balance trends", "USD millions")
        fig = go.Figure()
        for column, label, colour in [
            ("deposits_usd", "Deposits", NAVY),
            ("loans_usd", "Loans", RED),
            ("assets_under_management_usd", "AUM", BLUE),
        ]:
            fig.add_trace(go.Scatter(
                x=balances["reporting_month"], y=balances[column] / 1e6,
                name=label, mode="lines+markers",
                line=dict(color=colour, width=3), marker=dict(size=6),
                hovertemplate=f"{label}<br>%{{x|%b %Y}}: $%{{y:,.2f}}M<extra></extra>",
            ))
        st.plotly_chart(style_fig(fig, 400), use_container_width=True)

    st.write("")
    card_title("Balances by month")
    html_table(balances.sort_values("reporting_month", ascending=False), [
        ("reporting_month", "Month", "month"),
        ("deposits_usd", "Deposits", "usd"),
        ("loans_usd", "Loans", "usd"),
        ("assets_under_management_usd", "AUM", "usd"),
    ])


# --------------------------------------------------
# PAGE 4: RECONCILIATION CENTRE
# --------------------------------------------------

elif page == "Reconciliation Centre":

    page_header(
        "Reconciliation Centre",
        "General ledger to financial reporting exception analysis.",
    )

    if reconciliation.empty:
        st.info("No reconciliation exceptions are available.")
    else:
        count = len(reconciliation)
        impact = reconciliation["total_financial_difference_usd"].sum()
        high = int((reconciliation["exception_severity"] == "HIGH").sum())
        medium = int((reconciliation["exception_severity"] == "MEDIUM").sum())

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            kpi("Total exceptions", str(count), "Across all reconciliations", "alert", "red",
                value_tone="red")
        with c2:
            kpi("High priority", str(high), "Needs attention first", "flag", "red")
        with c3:
            kpi("Medium priority", str(medium), "Review this cycle", "flag", "amber")
        with c4:
            kpi("Quantified difference", money(impact), "Gross financial impact", "dollar", "navy")

        st.write("")

        left, right = st.columns([3, 2])

        with left:
            with st.container(border=True):
                card_title("Exceptions by type")
                by_type = (
                    reconciliation.groupby("exception_type").size()
                    .reset_index(name="count").sort_values("count")
                )
                fig = go.Figure(go.Bar(
                    x=by_type["count"], y=by_type["exception_type"], orientation="h",
                    marker_color=NAVY, hovertemplate="%{y}: %{x}<extra></extra>",
                ))
                fig = style_fig(fig, 320, legend=False)
                fig.update_xaxes(tickformat="d", showgrid=True, gridcolor="#EDF0F5")
                fig.update_yaxes(showgrid=False)
                st.plotly_chart(fig, use_container_width=True)

        with right:
            with st.container(border=True):
                card_title("Exceptions by priority")
                by_sev = reconciliation.groupby("exception_severity").size().reset_index(name="count")
                palette = {"HIGH": RED, "MEDIUM": "#F2A33A", "LOW": BLUE}
                fig = go.Figure(go.Pie(
                    labels=by_sev["exception_severity"].str.capitalize(),
                    values=by_sev["count"], hole=0.64, sort=False,
                    marker=dict(colors=[palette.get(s, "#9AA9C2") for s in by_sev["exception_severity"]]),
                    textinfo="value", textfont=dict(color="#fff", size=13),
                    hovertemplate="%{label}: %{value}<extra></extra>",
                ))
                st.plotly_chart(style_fig(fig, 320), use_container_width=True)

        st.write("")
        card_title("Reconciliation details")
        html_table(reconciliation, [
            ("exception_record_id", "Record", "id"),
            ("exception_type", "Exception type", "text"),
            ("exception_severity", "Priority", "pill"),
            ("total_financial_difference_usd", "Difference", "signed"),
        ])

        with st.expander("View all columns"):
            st.dataframe(reconciliation, use_container_width=True, hide_index=True)


# --------------------------------------------------
# PAGE 5: EXCEPTION MANAGEMENT
# --------------------------------------------------

elif page == "Exception Management":

    page_header(
        "Exception Management",
        "Investigate, assign, resolve and audit financial exceptions.",
    )

    if exceptions.empty:
        st.success("There are no active exceptions.")
        st.stop()

    total = len(exceptions)
    open_count = int((exceptions["resolution_status"] == "OPEN").sum())
    investigating_count = int((exceptions["resolution_status"] == "INVESTIGATING").sum())
    resolved_count = int((exceptions["resolution_status"] == "RESOLVED").sum())
    exposure = exceptions["financial_impact_usd"].sum()

    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        kpi("Total exceptions", str(total), f"{total} issues", "alert", "red", value_tone="red")
    with c2:
        kpi("Open", str(open_count), "Awaiting owner action", "flag", "red")
    with c3:
        kpi("Investigating", str(investigating_count), "In progress", "search", "amber")
    with c4:
        kpi("Resolved", str(resolved_count), "Evidence validated", "check", "green")
    with c5:
        kpi("Quantified exposure", money(exposure), "Gross impact", "dollar", "navy")

    st.write("")

    status_options = sorted(exceptions["resolution_status"].unique())

    f1, f2 = st.columns([2, 3])
    with f1:
        query = st.text_input(
            "Search",
            placeholder="Search by ID, type or owner",
            label_visibility="collapsed",
        )
    with f2:
        selected_status = st.multiselect(
            "Status",
            status_options,
            default=status_options,
            label_visibility="collapsed",
            placeholder="Filter by status",
        )

    visible = exceptions[exceptions["resolution_status"].isin(selected_status)]

    if query.strip():
        haystack = (
            visible[["issue_id", "exception_type", "issue_owner"]]
            .astype(str).agg(" ".join, axis=1).str.lower()
        )
        visible = visible[haystack.str.contains(query.strip().lower(), regex=False)]

    html_table(visible, [
        ("exception_severity", "Priority", "pill"),
        ("issue_id", "Issue", "id"),
        ("exception_type", "Exception type", "text"),
        ("financial_impact_usd", "Impact", "usd"),
        ("issue_owner", "Owner", "text"),
        ("resolution_status", "Status", "pill"),
    ])

    with st.expander("View all columns"):
        st.dataframe(visible, use_container_width=True, hide_index=True)

    st.divider()

    with st.container(border=True):
        card_title("Update an exception", "Every change is written to the audit history.")

        issue_ids = exceptions["issue_id"].tolist()

        selected_id = st.selectbox("Select exception", issue_ids)

        selected_issue = exceptions[
            exceptions["issue_id"] == selected_id
        ].iloc[0]

        st.markdown(
            f'{pill(selected_issue["exception_severity"])} &nbsp; '
            f'<b>{escape(str(selected_issue["exception_type"]))}</b> &nbsp; '
            f'{pill(selected_issue["resolution_status"])}',
            unsafe_allow_html=True,
        )
        st.write("")

        with st.form("exception_update_form"):

            f1, f2 = st.columns(2)

            with f1:
                owner = st.text_input(
                    "Issue owner",
                    value=str(selected_issue["issue_owner"]),
                )

            with f2:
                status = st.selectbox(
                    "Resolution status",
                    ["OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"],
                    index=[
                        "OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"
                    ].index(selected_issue["resolution_status"]),
                )

            comment = st.text_area(
                "Investigation or resolution comment",
                value=str(selected_issue["resolution_comment"] or ""),
            )

            submitted = st.form_submit_button("Save update", type="primary")

            if submitted:

                if not owner.strip():
                    st.error("Issue owner cannot be empty.")

                elif not comment.strip():
                    st.error("Add a comment so the audit record is complete.")

                elif (
                    status in ["RESOLVED", "CLOSED"]
                    and pd.isna(selected_issue["resolved_at"])
                ):
                    st.error(
                        "Resolution evidence and approval must be validated "
                        "before marking this issue resolved or closed. "
                        "Use INVESTIGATING until that validation is complete."
                    )

                else:
                    execute_update(
                        """
                        UPDATE audit.exception_issues
                        SET
                            issue_owner = :owner,
                            resolution_status = :status,
                            resolution_comment = :comment,
                            resolved_at = CASE
                                WHEN :status IN ('RESOLVED', 'CLOSED')
                                    THEN COALESCE(resolved_at, NOW())
                                ELSE resolved_at
                            END
                        WHERE issue_id = :issue_id
                        """,
                        {
                            "owner": owner.strip(),
                            "status": status,
                            "comment": comment.strip(),
                            "issue_id": selected_id,
                        },
                    )

                    st.success("Exception updated and audit history recorded.")
                    st.rerun()

    st.write("")
    card_title("Audit history")

    if history.empty:
        st.info("No changes have been recorded yet.")
    else:
        html_table(history, [
            ("changed_at", "When", "datetime"),
            ("issue_id", "Issue", "id"),
            ("action_type", "Action", "text"),
            ("changed_by", "Changed by", "text"),
            ("change_comment", "Comment", "text"),
        ])


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    '<div class="foot">CFO Financial Analytics · Independent banking finance analytics '
    'portfolio project · Synthetic operational data · Not affiliated with Bank of America.</div>',
    unsafe_allow_html=True,
)