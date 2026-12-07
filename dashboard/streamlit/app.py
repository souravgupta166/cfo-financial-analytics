from __future__ import annotations

import sys
from pathlib import Path

# Add project root before importing project packages.
ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.streamlit.data_access import (
    is_csv_mode,
    load_monthly,
    load_quarterly,
    load_exceptions,
    load_reconciliation,
    load_history,
    execute_update,
)
from dashboard.streamlit.styles import (
    apply_theme,
    render_kpi,
    render_page_header,
)

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------
st.set_page_config(
    page_title="CFO Financial Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_theme()

NAVY = "#071B35"
BLUE = "#0878C9"
RED = "#C74747"
GREEN = "#16845B"
AMBER = "#D9952B"
MUTED = "#718198"
BUDGET = "#C7D3E2"
FONT = "DM Sans, Segoe UI, Arial, sans-serif"


# ------------------------------------------------------------
# DATA ACCESS
# ------------------------------------------------------------
# Database and CSV access is handled by data_access.py.


# ------------------------------------------------------------
# FORMATTING AND COMPONENTS
# ------------------------------------------------------------
def money(value) -> str:
    if pd.isna(value):
        return "—"
    return f"${float(value) / 1_000_000:,.2f}M"


def usd(value) -> str:
    if pd.isna(value):
        return "—"
    value = float(value)
    return f"(${abs(value):,.0f})" if value < 0 else f"${value:,.0f}"


def pct(value, decimals=1) -> str:
    return "—" if pd.isna(value) else f"{float(value):.{decimals}f}%"


def page_header(title: str, description: str, reporting_month=None):
    render_page_header(title, description)
    if reporting_month is not None:
        st.caption(f"Reporting month · {reporting_month:%B %Y}")


def card_title(title: str, subtitle: str = ""):
    st.markdown(f"**{escape(title)}**")
    if subtitle:
        st.caption(subtitle)


def mom_change(frame: pd.DataFrame, column: str):
    if frame.empty or column not in frame:
        return None
    series = frame.groupby("reporting_month")[column].sum().sort_index()
    if len(series) < 2 or series.iloc[-2] == 0:
        return None
    return (series.iloc[-1] / series.iloc[-2] - 1) * 100


def show_kpi(label, value, caption="", delta=None, tone="neutral"):
    if delta is not None and pd.notna(delta):
        arrow = "▲" if delta >= 0 else "▼"
        note = f"{arrow} {abs(delta):.1f}% · {caption or 'vs prior month'}"
        trend = "positive" if delta >= 0 else "negative"
    else:
        note = caption
        trend = tone
    render_kpi(label, str(value), note, trend)


def style_fig(fig, height=340, legend=True):
    fig.update_layout(
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, size=12, color=MUTED),
        margin=dict(l=8, r=8, t=26, b=8),
        showlegend=legend,
        legend=dict(orientation="h", y=1.12, x=0, font=dict(size=11)),
        hoverlabel=dict(bgcolor="white", font=dict(family=FONT, color=NAVY)),
        bargap=0.28,
    )
    fig.update_xaxes(showgrid=False, linecolor="#E4EAF1", tickcolor="#E4EAF1")
    fig.update_yaxes(gridcolor="#EDF1F6", zeroline=False)
    return fig


def pill(value):
    key = str(value).strip().lower()
    colours = {
        "high": ("#FCECEC", "#B93838"),
        "medium": ("#FFF4E2", "#996315"),
        "low": ("#EAF4FC", "#176AA5"),
        "open": ("#FCECEC", "#B93838"),
        "investigating": ("#FFF4E2", "#996315"),
        "resolved": ("#E8F5EF", "#18744F"),
        "closed": ("#EAF0F6", "#52657C"),
    }
    bg, fg = colours.get(key, ("#EEF2F7", "#52657C"))
    return (
        f'<span style="display:inline-block;padding:4px 9px;border-radius:20px;'
        f'background:{bg};color:{fg};font-size:11px;font-weight:700;">'
        f'{escape(str(value).title())}</span>'
    )


def table_cell(value, kind):
    if not isinstance(value, (list, dict)) and pd.isna(value):
        return "—"
    if kind == "usd":
        return usd(value)
    if kind == "signed":
        colour = "#B93838" if value < 0 else "#18744F" if value > 0 else MUTED
        return f'<span style="color:{colour};font-weight:650">{usd(value)}</span>'
    if kind == "pct":
        return pct(value)
    if kind == "month":
        return value.strftime("%b %Y") if hasattr(value, "strftime") else escape(str(value))
    if kind == "datetime":
        return value.strftime("%d %b %Y, %H:%M") if hasattr(value, "strftime") else escape(str(value))
    if kind == "pill":
        return pill(value)
    if kind == "id":
        return f'<span style="color:{BLUE};font-weight:700">#{escape(str(value))}</span>'
    return escape(str(value))


def html_table(frame: pd.DataFrame, specs, limit=200):
    specs = [spec for spec in specs if spec[0] in frame.columns]
    if frame.empty or not specs:
        st.info("No records are available for the current selection.")
        return
    headers = "".join(f"<th>{escape(label)}</th>" for _, label, _ in specs)
    rows = []
    for _, record in frame.head(limit).iterrows():
        cells = "".join(
            f"<td>{table_cell(record[column], kind)}</td>"
            for column, _, kind in specs
        )
        rows.append(f"<tr>{cells}</tr>")
    st.markdown(
        """
        <style>
        .cfo-table-wrap{width:100%;overflow-x:auto;border:1px solid #E4EAF1;
          border-radius:11px;background:#fff}
        table.cfo-table{width:100%;border-collapse:collapse;font-size:12px;
          color:#263B53;white-space:nowrap}
        .cfo-table th{background:#F5F8FB;color:#63758C;text-align:left;
          font-size:10px;text-transform:uppercase;letter-spacing:.06em;
          padding:12px 13px;border-bottom:1px solid #E4EAF1}
        .cfo-table td{padding:11px 13px;border-bottom:1px solid #EDF1F5}
        .cfo-table tr:last-child td{border-bottom:0}
        .cfo-table tr:hover td{background:#F8FBFE}
        </style>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="cfo-table-wrap"><table class="cfo-table">'
        f'<thead><tr>{headers}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'
        f'<div style="color:#8796A9;font-size:11px;padding:7px 2px">'
        f'Showing {min(len(frame), limit):,} of {len(frame):,} records</div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------
try:
    monthly = load_monthly()
    quarterly = load_quarterly()
    exceptions = load_exceptions()
    reconciliation = load_reconciliation()
    history = load_history()
except Exception as error:
    st.error(f"Database loading failed: {error}")
    st.info(
        "Check that PostgreSQL is running and that the dbt marts and "
        "exception workflow tables have been created."
    )
    st.stop()

if monthly.empty:
    st.warning("No monthly financial records are available.")
    st.stop()


# ------------------------------------------------------------
# SIDEBAR AND FILTERS
# ------------------------------------------------------------
segments = sorted(monthly["business_segment"].dropna().unique())

with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:11px;padding:5px 0 13px">
          <div style="width:38px;height:38px;border-radius:11px;background:#0878C9;
            display:flex;align-items:center;justify-content:center;
            color:white;font-weight:800;font-size:18px">C</div>
          <div><div style="font-size:15px;font-weight:800;color:#fff">CFO Financial</div>
          <div style="font-size:11px;color:#B9C9DA">Banking intelligence</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.divider()
    st.markdown("**WORKSPACE**")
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
    st.markdown("**BUSINESS SEGMENT**")
    selected_segments = st.multiselect(
        "Business segment",
        segments,
        default=segments,
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**REPORTING ENVIRONMENT**")
    st.caption("Currency · USD")
    st.caption("Data classification · Synthetic")
    st.divider()
    st.caption("Independent portfolio project. Not affiliated with Bank of America.")

filtered = monthly[monthly["business_segment"].isin(selected_segments)].copy()
if filtered.empty:
    st.warning("Select at least one business segment in the sidebar.")
    st.stop()

latest_month = filtered["reporting_month"].max()
latest = filtered[filtered["reporting_month"] == latest_month]


# ------------------------------------------------------------
# 1. EXECUTIVE OVERVIEW
# ------------------------------------------------------------
if page == "Executive Overview":
    page_header(
        "Executive Financial Overview",
        "A consolidated view of financial performance across banking business segments.",
        latest_month,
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

    cols = st.columns(4)
    metrics = [
        ("Total revenue", money(revenue), mom_change(filtered, "revenue_usd")),
        ("Operating profit", money(profit), mom_change(filtered, "operating_profit_usd")),
        ("Deposits", money(deposits), mom_change(filtered, "deposits_usd")),
        ("Assets under management", money(aum), mom_change(filtered, "assets_under_management_usd")),
    ]
    captions = ["vs prior month", f"{margin:.1f}% operating margin", "vs prior month", "vs prior month"]
    for col, (label, value, delta), caption in zip(cols, metrics, captions):
        with col:
            show_kpi(label, value, caption, delta)

    st.write("")
    left, right = st.columns([1.85, 1])
    with left:
        with st.container(border=True):
            card_title("Revenue performance", "Actual revenue compared with budget · USD millions")
            trend = filtered.groupby("reporting_month", as_index=False)[
                ["revenue_usd", "budget_revenue_usd"]
            ].sum()
            fig = go.Figure()
            fig.add_bar(
                x=trend["reporting_month"], y=trend["budget_revenue_usd"] / 1e6,
                name="Budget", marker_color=BUDGET,
                hovertemplate="%{x|%b %Y}<br>Budget $%{y:,.2f}M<extra></extra>",
            )
            fig.add_bar(
                x=trend["reporting_month"], y=trend["revenue_usd"] / 1e6,
                name="Actual", marker_color=NAVY,
                hovertemplate="%{x|%b %Y}<br>Actual $%{y:,.2f}M<extra></extra>",
            )
            fig.update_layout(barmode="group")
            st.plotly_chart(style_fig(fig, 360), use_container_width=True)

    with right:
        with st.container(border=True):
            card_title("Budget position", f"{latest_month:%B %Y}")
            status = "Above budget" if variance > 0 else "Below budget" if variance < 0 else "On budget"
            status_colour = GREEN if variance >= 0 else RED
            st.markdown(
                f'<div style="display:inline-block;background:{"#E8F5EF" if variance >= 0 else "#FCECEC"};'
                f'color:{status_colour};padding:5px 10px;border-radius:20px;'
                f'font-size:11px;font-weight:700">{status}</div>'
                f'<div style="font-family:Manrope,sans-serif;font-size:28px;font-weight:800;'
                f'color:{status_colour};margin:13px 0 2px">{usd(variance)}</div>'
                f'<div style="color:#718198;font-size:12px">{variance_pct:+.2f}% against budget</div>'
                f'<div style="height:8px;background:#EDF1F6;border-radius:10px;margin:18px 0 7px">'
                f'<div style="height:8px;width:{max(0,min(100,attainment)):.1f}%;'
                f'background:{BLUE};border-radius:10px"></div></div>'
                f'<div style="display:flex;justify-content:space-between;color:#718198;font-size:11px">'
                f'<span>Budget attainment</span><b style="color:#172B43">{attainment:.1f}%</b></div>'
                f'<hr style="border:0;border-top:1px solid #E8EDF3;margin:16px 0">'
                f'<div style="display:flex;justify-content:space-between;margin:9px 0;font-size:12px">'
                f'<span style="color:#718198">Actual revenue</span><b>{money(revenue)}</b></div>'
                f'<div style="display:flex;justify-content:space-between;margin:9px 0;font-size:12px">'
                f'<span style="color:#718198">Budget revenue</span><b>{money(budget)}</b></div>'
                f'<div style="display:flex;justify-content:space-between;margin:9px 0;font-size:12px">'
                f'<span style="color:#718198">Segments included</span><b>{len(selected_segments)}</b></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    summary = latest.groupby("business_segment", as_index=False).agg(
        revenue_usd=("revenue_usd", "sum"),
        operating_expense_usd=("operating_expense_usd", "sum"),
        operating_profit_usd=("operating_profit_usd", "sum"),
        budget_revenue_usd=("budget_revenue_usd", "sum"),
    )
    summary["variance_usd"] = summary["revenue_usd"] - summary["budget_revenue_usd"]
    summary["margin_pct"] = (
        summary["operating_profit_usd"] / summary["revenue_usd"].replace(0, pd.NA) * 100
    )
    card_title("Profit and loss by business segment", f"Reporting period · {latest_month:%B %Y}")
    html_table(summary, [
        ("business_segment", "Business segment", "text"),
        ("revenue_usd", "Revenue", "usd"),
        ("operating_expense_usd", "Operating expense", "usd"),
        ("operating_profit_usd", "Operating profit", "usd"),
        ("budget_revenue_usd", "Budget revenue", "usd"),
        ("variance_usd", "Variance", "signed"),
        ("margin_pct", "Margin", "pct"),
    ])


# ------------------------------------------------------------
# 2. FINANCIAL PERFORMANCE
# ------------------------------------------------------------
elif page == "Financial Performance":
    page_header(
        "Financial Performance",
        "Track revenue delivery, operating profitability and budget performance.",
        latest_month,
    )
    trend = filtered.groupby("reporting_month", as_index=False).agg(
        revenue_usd=("revenue_usd", "sum"),
        operating_profit_usd=("operating_profit_usd", "sum"),
        budget_revenue_usd=("budget_revenue_usd", "sum"),
    )
    left, right = st.columns(2)
    with left:
        with st.container(border=True):
            card_title("Revenue against budget", "Monthly actual and budget · USD millions")
            fig = go.Figure()
            fig.add_scatter(
                x=trend["reporting_month"], y=trend["budget_revenue_usd"] / 1e6,
                name="Budget", mode="lines", line=dict(color="#AAB8C9", width=2, dash="dot"),
            )
            fig.add_scatter(
                x=trend["reporting_month"], y=trend["revenue_usd"] / 1e6,
                name="Actual", mode="lines+markers",
                line=dict(color=NAVY, width=3), marker=dict(size=6),
            )
            st.plotly_chart(style_fig(fig, 350), use_container_width=True)
    with right:
        with st.container(border=True):
            card_title("Operating profit trend", "Monthly operating profit · USD millions")
            fig = go.Figure(go.Bar(
                x=trend["reporting_month"], y=trend["operating_profit_usd"] / 1e6,
                marker_color=NAVY,
                hovertemplate="%{x|%b %Y}<br>$%{y:,.2f}M<extra></extra>",
            ))
            st.plotly_chart(style_fig(fig, 350, legend=False), use_container_width=True)

    st.write("")
    segment_profit = filtered.groupby("business_segment", as_index=False).agg(
        revenue_usd=("revenue_usd", "sum"),
        operating_profit_usd=("operating_profit_usd", "sum"),
    )
    segment_profit["profit_margin_pct"] = (
        segment_profit["operating_profit_usd"] / segment_profit["revenue_usd"].replace(0, pd.NA) * 100
    )
    card_title("Profitability by segment", "Cumulative performance across available reporting months")
    html_table(segment_profit, [
        ("business_segment", "Business segment", "text"),
        ("revenue_usd", "Revenue", "usd"),
        ("operating_profit_usd", "Operating profit", "usd"),
        ("profit_margin_pct", "Profit margin", "pct"),
    ])
    st.write("")
    card_title("Quarterly financial performance")
    if not quarterly.empty:
        st.dataframe(
            quarterly[quarterly["business_segment"].isin(selected_segments)],
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No quarterly records are available.")


# ------------------------------------------------------------
# 3. BALANCE SHEET AND AUM
# ------------------------------------------------------------
elif page == "Balance Sheet & AUM":
    page_header(
        "Deposits, Loans and AUM",
        "Monitor key balance-sheet positions and assets under management.",
        latest_month,
    )
    balances = filtered.groupby("reporting_month", as_index=False).agg(
        deposits_usd=("deposits_usd", "sum"),
        loans_usd=("loans_usd", "sum"),
        assets_under_management_usd=("assets_under_management_usd", "sum"),
    )
    latest_balance = balances.sort_values("reporting_month").iloc[-1]
    cols = st.columns(3)
    balance_metrics = [
        ("Deposits", "deposits_usd"),
        ("Loans", "loans_usd"),
        ("Assets under management", "assets_under_management_usd"),
    ]
    for col, (label, column) in zip(cols, balance_metrics):
        with col:
            show_kpi(
                label, money(latest_balance[column]), "vs prior month",
                mom_change(filtered, column),
            )

    st.write("")
    with st.container(border=True):
        card_title("Balance trends", "Monthly balances · USD millions")
        fig = go.Figure()
        for column, label, colour in [
            ("deposits_usd", "Deposits", NAVY),
            ("loans_usd", "Loans", RED),
            ("assets_under_management_usd", "AUM", BLUE),
        ]:
            fig.add_scatter(
                x=balances["reporting_month"], y=balances[column] / 1e6,
                name=label, mode="lines+markers",
                line=dict(color=colour, width=3), marker=dict(size=6),
                hovertemplate=f"{label}<br>%{{x|%b %Y}}: $%{{y:,.2f}}M<extra></extra>",
            )
        st.plotly_chart(style_fig(fig, 410), use_container_width=True)
    st.write("")
    card_title("Monthly balance detail")
    html_table(balances.sort_values("reporting_month", ascending=False), [
        ("reporting_month", "Reporting month", "month"),
        ("deposits_usd", "Deposits", "usd"),
        ("loans_usd", "Loans", "usd"),
        ("assets_under_management_usd", "AUM", "usd"),
    ])


# ------------------------------------------------------------
# 4. RECONCILIATION CENTRE
# ------------------------------------------------------------
elif page == "Reconciliation Centre":
    page_header(
        "Reconciliation Centre",
        "Review general-ledger to financial-reporting exceptions and their quantified impact.",
    )
    if reconciliation.empty:
        st.success("No reconciliation exceptions are currently reported.")
    else:
        count = len(reconciliation)
        impact = reconciliation["total_financial_difference_usd"].sum()
        high = int((reconciliation["exception_severity"] == "HIGH").sum())
        medium = int((reconciliation["exception_severity"] == "MEDIUM").sum())
        cols = st.columns(4)
        with cols[0]:
            show_kpi("Total exceptions", str(count), "Detected records", tone="negative")
        with cols[1]:
            show_kpi("High priority", str(high), "Requires attention", tone="negative")
        with cols[2]:
            show_kpi("Medium priority", str(medium), "Requires review", tone="neutral")
        with cols[3]:
            show_kpi("Quantified difference", money(impact), "Known financial difference")

        st.write("")
        left, right = st.columns([1.25, 1])
        with left:
            with st.container(border=True):
                card_title("Exceptions by type")
                by_type = reconciliation.groupby("exception_type").size().reset_index(name="count")
                fig = go.Figure(go.Bar(
                    x=by_type["count"], y=by_type["exception_type"],
                    orientation="h", marker_color=NAVY,
                    hovertemplate="%{y}: %{x}<extra></extra>",
                ))
                fig.update_xaxes(showgrid=True, gridcolor="#EDF1F6", tickformat="d")
                fig.update_yaxes(showgrid=False)
                st.plotly_chart(style_fig(fig, 320, legend=False), use_container_width=True)
        with right:
            with st.container(border=True):
                card_title("Exceptions by severity")
                by_severity = reconciliation.groupby("exception_severity").size().reset_index(name="count")
                palette = {"HIGH": RED, "MEDIUM": AMBER, "LOW": BLUE}
                fig = go.Figure(go.Pie(
                    labels=by_severity["exception_severity"].str.capitalize(),
                    values=by_severity["count"], hole=.68,
                    marker=dict(colors=[palette.get(v, MUTED) for v in by_severity["exception_severity"]]),
                    textinfo="value",
                ))
                st.plotly_chart(style_fig(fig, 320), use_container_width=True)
        st.write("")
        card_title("Reconciliation exception register")
        html_table(reconciliation, [
            ("exception_record_id", "Record", "id"),
            ("exception_type", "Exception type", "text"),
            ("exception_severity", "Priority", "pill"),
            ("total_financial_difference_usd", "Financial difference", "signed"),
        ])
        with st.expander("Inspect complete reconciliation records"):
            st.dataframe(reconciliation, use_container_width=True, hide_index=True)


# ------------------------------------------------------------
# 5. EXCEPTION MANAGEMENT
# ------------------------------------------------------------
elif page == "Exception Management":
    page_header(
        "Exception Management",
        "Assign ownership, record investigation progress and maintain an auditable issue history.",
    )
    if exceptions.empty:
        st.success("There are no exception issues in the register.")
    else:
        total = len(exceptions)
        open_count = int((exceptions["resolution_status"] == "OPEN").sum())
        investigating_count = int((exceptions["resolution_status"] == "INVESTIGATING").sum())
        resolved_count = int((exceptions["resolution_status"] == "RESOLVED").sum())
        exposure = exceptions["financial_impact_usd"].sum()

        cols = st.columns(5)
        metrics = [
            ("Total issues", str(total), "All recorded issues"),
            ("Open", str(open_count), "Awaiting investigation"),
            ("Investigating", str(investigating_count), "Work in progress"),
            ("Resolved", str(resolved_count), "Marked resolved"),
            ("Quantified exposure", money(exposure), "Known financial impact"),
        ]
        for col, (label, value, note) in zip(cols, metrics):
            with col:
                show_kpi(label, value, note)

        st.write("")
        f1, f2 = st.columns([1.2, 1])
        with f1:
            query = st.text_input("Search issues", placeholder="Search issue ID, type or owner")
        with f2:
            status_options = sorted(exceptions["resolution_status"].dropna().unique())
            selected_status = st.multiselect(
                "Filter by status", status_options, default=status_options,
            )

        visible = exceptions[exceptions["resolution_status"].isin(selected_status)].copy()
        if query.strip():
            searchable = visible[["issue_id", "exception_type", "issue_owner"]].astype(str)
            matches = searchable.apply(
                lambda row: row.str.contains(query.strip(), case=False, regex=False).any(),
                axis=1,
            )
            visible = visible[matches]

        card_title("Exception register", f"{len(visible)} issues match the current filters")
        html_table(visible, [
            ("exception_severity", "Priority", "pill"),
            ("issue_id", "Issue ID", "id"),
            ("exception_type", "Exception type", "text"),
            ("financial_impact_usd", "Financial impact", "usd"),
            ("issue_owner", "Owner", "text"),
            ("resolution_status", "Status", "pill"),
        ])
        with st.expander("View all issue fields"):
            st.dataframe(visible, use_container_width=True, hide_index=True)

        st.write("")
        if is_csv_mode():
            st.info(
                "Public portfolio demonstration: exception records are "
                "read-only and reflect the latest synthetic data snapshot. "
                "Use the local PostgreSQL application for updates."
            )
        else:
            with st.container(border=True):
                card_title(
                    "Update an exception",
                    "Updates are recorded in the exception audit history."
                )

                issue_ids = exceptions["issue_id"].tolist()
                selected_id = st.selectbox("Select issue", issue_ids)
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
                    c1, c2 = st.columns(2)

                    with c1:
                        current_owner = (
                            ""
                            if pd.isna(selected_issue["issue_owner"])
                            else str(selected_issue["issue_owner"])
                        )
                        owner = st.text_input(
                            "Issue owner",
                            value=current_owner,
                        )

                    with c2:
                        statuses = [
                            "OPEN", "INVESTIGATING", "RESOLVED", "CLOSED"
                        ]
                        current_status = str(
                            selected_issue["resolution_status"]
                        )
                        status = st.selectbox(
                            "Resolution status",
                            statuses,
                            index=(
                                statuses.index(current_status)
                                if current_status in statuses else 0
                            ),
                        )

                    current_comment = selected_issue["resolution_comment"]
                    current_comment = (
                        "" if pd.isna(current_comment)
                        else str(current_comment)
                    )

                    comment = st.text_area(
                        "Investigation notes / resolution evidence",
                        value=current_comment,
                        placeholder=(
                            "Record investigation steps, evidence reviewed, "
                            "and approval reference where applicable."
                        ),
                        help=(
                            "For RESOLVED or CLOSED, document the evidence "
                            "and approval supporting the decision."
                        ),
                    )

                    submitted = st.form_submit_button(
                        "Save update",
                        type="primary",
                    )

                    if submitted:
                        if not owner.strip():
                            st.error("Issue owner cannot be empty.")
                        elif not comment.strip():
                            st.error(
                                "Add a comment so the audit record is complete."
                            )
                        elif (
                            status in ("RESOLVED", "CLOSED")
                            and len(comment.strip()) < 30
                        ):
                            st.error(
                                "Add meaningful resolution evidence and "
                                "the relevant approval/reference before "
                                "marking the issue resolved or closed."
                            )
                        else:
                            execute_update(
                                """
                                UPDATE audit.exception_issues
                                SET issue_owner = :owner,
                                    resolution_status = :status,
                                    resolution_comment = :comment,
                                    resolved_at = CASE
                                        WHEN :status IN ('RESOLVED', 'CLOSED')
                                            THEN COALESCE(resolved_at, NOW())
                                        ELSE NULL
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

                            st.success(
                                "Issue updated. The audit history has been refreshed."
                            )
                            st.rerun()

        st.write("")
        card_title("Audit history", "Most recent issue changes")
        if history.empty:
            st.info("No audit history is available.")
        else:
            html_table(history, [
                ("changed_at", "Timestamp", "datetime"),
                ("issue_id", "Issue ID", "id"),
                ("action_type", "Action", "text"),
                ("changed_by", "Changed by", "text"),
                ("change_comment", "Comment", "text"),
            ])


# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------
st.markdown(
    '<div class="portfolio-note">CFO Financial Analytics · Independent banking finance analytics '
    'portfolio project · All operational records are synthetic · Not affiliated with Bank of America.</div>',
    unsafe_allow_html=True,
)
