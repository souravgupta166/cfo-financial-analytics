from __future__ import annotations
import html
import streamlit as st


def apply_theme() -> None:
    """Apply the premium institutional-banking theme."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root{--navy:#071B35;--navy2:#0D2A4A;--blue:#0878C9;--ink:#172B43;--muted:#718198;--line:#E4EAF1;--canvas:#F4F7FB;--green:#16845B;--red:#C74747}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif;color:var(--ink)}
    .stApp,[data-testid="stAppViewContainer"]{background:var(--canvas)}
    [data-testid="stHeader"]{background:rgba(244,247,251,.94);border-bottom:1px solid var(--line)}
    .block-container{max-width:1540px;padding:2rem 2.6rem 3rem}
    h1,h2,h3,h4{font-family:'Manrope',sans-serif!important;color:var(--navy)!important;letter-spacing:-.035em}
    h1{font-size:2rem!important;font-weight:800!important} h2{font-size:1.35rem!important;font-weight:750!important}
    [data-testid="stCaptionContainer"] p{color:var(--muted);font-size:.82rem}
    section[data-testid="stSidebar"]{background:linear-gradient(180deg,#071B35 0%,#0B2542 100%);border-right:1px solid rgba(255,255,255,.07)}
    section[data-testid="stSidebar"]>div{padding:1.35rem 1.05rem 1.5rem}
    section[data-testid="stSidebar"] *{color:#EAF2FA}
    section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:#B9C9DA}
    section[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.14);margin:1.1rem 0}
    section[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.48rem .65rem;margin:.12rem 0;border-radius:9px}
    section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:rgba(255,255,255,.09)}
    section[data-testid="stSidebar"] [data-testid="stSelectbox"]>div>div{background:#123354;border:1px solid rgba(255,255,255,.18);border-radius:9px}
    .stSelectbox [data-baseweb="select"]>div,.stMultiSelect [data-baseweb="select"]>div,.stDateInput [data-baseweb="input"]>div{border:1px solid var(--line);border-radius:9px;background:white}
    .stButton button{border-radius:9px;border:1px solid #D7E2ED;background:white;color:var(--navy);font-weight:650;padding:.48rem .9rem}
    .stButton button:hover{border-color:var(--blue);color:var(--blue);background:#F5FAFE}
    [data-testid="stForm"]{background:white;border:1px solid var(--line);border-radius:13px;padding:1.15rem}
    .page-eyebrow{color:var(--blue);text-transform:uppercase;letter-spacing:.12em;font-size:.68rem;font-weight:800;margin-bottom:.35rem}
    .page-title{color:var(--navy);font-family:'Manrope',sans-serif;font-size:1.85rem;line-height:1.2;font-weight:800;letter-spacing:-.045em;margin:0}
    .page-subtitle{color:var(--muted);font-size:.9rem;margin-top:.45rem}
    .kpi-card{background:white;border:1px solid var(--line);border-radius:14px;padding:1.05rem 1.15rem 1rem;min-height:132px;box-shadow:0 3px 12px rgba(16,42,67,.035);position:relative;overflow:hidden}
    .kpi-card:before{content:"";position:absolute;left:0;top:0;bottom:0;width:3px;background:var(--blue)}
    .kpi-label{color:#73849A;font-size:.69rem;text-transform:uppercase;letter-spacing:.095em;font-weight:800;margin-bottom:.65rem}
    .kpi-value{color:var(--navy);font-family:'Manrope',sans-serif;font-size:clamp(1.25rem,1.65vw,1.8rem);font-weight:800;letter-spacing:-.045em;line-height:1.15;white-space:nowrap}
    .kpi-foot{margin-top:.7rem;color:var(--muted);font-size:.76rem}
    .kpi-positive{color:var(--green);font-weight:700}.kpi-negative{color:var(--red);font-weight:700}.kpi-neutral{color:var(--muted);font-weight:600}
    .panel{background:white;border:1px solid var(--line);border-radius:14px;padding:1.1rem 1.2rem;box-shadow:0 3px 12px rgba(16,42,67,.03)}
    [data-testid="stDataFrame"],[data-testid="stTable"]{border:1px solid var(--line);border-radius:11px;overflow:hidden;background:white}
    [data-testid="stPlotlyChart"]{background:white;border:1px solid var(--line);border-radius:12px;padding:.35rem .4rem .05rem}
    [data-testid="stMetric"]{background:white;border:1px solid var(--line);border-radius:13px;padding:.9rem 1rem}
    [data-testid="stMetricLabel"]{color:var(--muted);font-size:.72rem;text-transform:uppercase;letter-spacing:.07em;font-weight:750}
    [data-testid="stMetricValue"]{color:var(--navy);font-family:'Manrope',sans-serif;font-weight:800}
    [data-testid="stAlert"]{border-radius:11px}
    [data-testid="stExpander"]{background:white;border:1px solid var(--line);border-radius:11px}
    .stTabs [data-baseweb="tab-list"]{gap:.35rem;border-bottom:1px solid var(--line)}
    .stTabs [data-baseweb="tab"]{padding:.65rem .9rem;color:var(--muted);font-weight:650}
    .stTabs [aria-selected="true"]{color:var(--blue)!important;border-bottom-color:var(--blue)!important}
    .portfolio-note{color:#8A9AAF;font-size:.68rem;line-height:1.5;border-top:1px solid var(--line);padding-top:.8rem;margin-top:1.5rem}
    @media(max-width:900px){.block-container{padding:1.2rem 1rem 2rem}.page-title{font-size:1.5rem}.kpi-card{min-height:118px;padding:.9rem}.kpi-value{font-size:1.25rem}}
    </style>
    """, unsafe_allow_html=True)


def render_kpi(label: str, value: str, footnote: str = "", trend: str = "neutral") -> None:
    """Render a clean KPI card without oversized icon glyphs."""
    trend_class = {"positive":"kpi-positive","negative":"kpi-negative","neutral":"kpi-neutral"}.get(trend,"kpi-neutral")
    st.markdown(f"""
    <div class="kpi-card">
      <div class="kpi-label">{html.escape(label)}</div>
      <div class="kpi-value">{html.escape(value)}</div>
      <div class="kpi-foot"><span class="{trend_class}">{html.escape(footnote)}</span></div>
    </div>
    """, unsafe_allow_html=True)


def render_page_header(title: str, subtitle: str, eyebrow: str = "CFO FINANCIAL ANALYTICS") -> None:
    st.markdown(f"""
    <div class="page-eyebrow">{html.escape(eyebrow)}</div>
    <div class="page-title">{html.escape(title)}</div>
    <div class="page-subtitle">{html.escape(subtitle)}</div>
    """, unsafe_allow_html=True)