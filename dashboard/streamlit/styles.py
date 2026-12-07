import streamlit as st


def apply_theme():
    st.markdown("""
    <style>
    /* ---------- GLOBAL ---------- */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: #F4F7FB;
        color: #172B4D;
    }

    [data-testid="stHeader"] {
        background: rgba(244,247,251,0.95);
    }

    [data-testid="stMainBlockContainer"] {
        padding: 2rem 2.2rem 2rem 2.2rem;
        max-width: 1600px;
    }

    /* ---------- SIDEBAR ---------- */
    [data-testid="stSidebar"] {
        background: #071B35;
        border-right: 1px solid #173452;
    }

    [data-testid="stSidebar"] * {
        color: #E8EFF8;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 13px;
    }

    [data-testid="stSidebar"] hr {
        border-color: #29415D;
        margin: 1.1rem 0;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        padding: 10px 12px;
        border-radius: 9px;
        transition: background 0.2s ease;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background: #153454;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] label p {
        font-weight: 600;
        font-size: 13px;
    }

    .brand-header {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 4px 18px;
    }

    .brand-mark {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        background: linear-gradient(135deg,#0077C8,#00A6D6);
        display: flex;
        align-items: center;
        justify-content: center;
        color: white;
        font-size: 23px;
        font-weight: 800;
        box-shadow: 0 5px 18px rgba(0,119,200,.25);
    }

    .brand-name {
        color: white;
        font-size: 13px;
        font-weight: 800;
        letter-spacing: 1.1px;
    }

    .brand-subtitle {
        color: #91A9C3;
        font-size: 9px;
        letter-spacing: 1.5px;
        margin-top: 3px;
    }

    /* ---------- PAGE HEADERS ---------- */
    .page-eyebrow {
        color: #0077C8;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.8px;
        margin-bottom: 8px;
    }

    .page-title {
        font-size: 30px;
        font-weight: 800;
        letter-spacing: -1px;
        line-height: 1.2;
        color: #102A43;
        margin-bottom: 7px;
    }

    .page-description {
        font-size: 13px;
        color: #718096;
        margin-bottom: 22px;
    }

    .section-title {
        color: #183B5B;
        font-size: 16px;
        font-weight: 700;
        letter-spacing: -.2px;
        margin: 12px 0 15px;
    }

    /* ---------- KPI CARDS ---------- */
    .kpi-card {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 13px;
        padding: 19px 19px 17px;
        min-height: 125px;
        box-shadow: 0 3px 12px rgba(16,42,67,.035);
        transition: transform .2s ease, box-shadow .2s ease;
        position: relative;
        overflow: hidden;
    }

    .kpi-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 9px 22px rgba(16,42,67,.09);
    }

    .kpi-card:before {
        content: "";
        position: absolute;
        top: 0;
        left: 0;
        height: 3px;
        width: 100%;
        background: linear-gradient(90deg,#0077C8,#00A6D6);
    }

    .kpi-label {
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1px;
        color: #8493A5;
        text-transform: uppercase;
        margin-bottom: 12px;
    }

    .kpi-value {
        font-size: 27px;
        line-height: 1.15;
        color: #102A43;
        font-weight: 800;
        letter-spacing: -.8px;
    }

    .kpi-caption {
        color: #8493A5;
        font-size: 11px;
        margin-top: 9px;
    }

    /* ---------- CONTENT PANELS ---------- */
    .panel {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 13px;
        padding: 20px;
        box-shadow: 0 3px 12px rgba(16,42,67,.035);
    }

    /* ---------- DATA TABLES ---------- */
    [data-testid="stDataFrame"] {
        background: white;
        border: 1px solid #E5EAF1;
        border-radius: 12px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] th {
        background: #F0F5FA;
        color: #38536D;
        font-weight: 700;
    }

    /* ---------- INPUTS ---------- */
    [data-testid="stSelectbox"] > div > div,
    [data-testid="stMultiSelect"] > div > div,
    [data-testid="stTextInput"] > div > div,
    [data-testid="stTextArea"] > div > div {
        border-radius: 9px;
        border-color: #DCE4ED;
        background: white;
    }

    [data-testid="stSelectbox"] label,
    [data-testid="stMultiSelect"] label,
    [data-testid="stTextInput"] label,
    [data-testid="stTextArea"] label {
        color: #38536D;
        font-size: 12px;
        font-weight: 700;
    }

    /* ---------- BUTTONS ---------- */
    .stButton button,
    .stFormSubmitButton button {
        border-radius: 8px;
        font-weight: 700;
        border: 1px solid #0077C8;
        transition: all .2s ease;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        border-color: #005A9C;
        color: #005A9C;
        box-shadow: 0 4px 12px rgba(0,119,200,.13);
    }

    /* ---------- ALERTS ---------- */
    [data-testid="stAlert"] {
        border-radius: 10px;
    }

    /* ---------- CHARTS ---------- */
    [data-testid="stPlotlyChart"] {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 13px;
        padding: 8px;
        box-shadow: 0 3px 12px rgba(16,42,67,.035);
    }

    /* ---------- DIVIDERS & FOOTER ---------- */
    hr {
        border-color: #E3EAF2;
    }

    [data-testid="stCaptionContainer"] {
        color: #8493A5;
        font-size: 11px;
    }

    /* ---------- RESPONSIVE ---------- */
    @media (max-width: 900px) {
        [data-testid="stMainBlockContainer"] {
            padding: 1rem;
        }

        .page-title {
            font-size: 24px;
        }

        .kpi-value {
            font-size: 22px;
        }
    }
    </style>
    """, unsafe_allow_html=True)
