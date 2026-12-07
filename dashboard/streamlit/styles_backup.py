import streamlit as st


def apply_theme():
    st.markdown(
        """
        <style>
        @import url(
          'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap'
        );

        :root {
            --navy: #071B3A;
            --navy-light: #102C50;
            --blue: #0077C8;
            --red: #E31837;
            --green: #16865C;
            --background: #F3F6FA;
            --surface: #FFFFFF;
            --text: #18283D;
            --muted: #718096;
            --border: #E2E8F0;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background: var(--background);
        }

        [data-testid="stHeader"] {
            background: transparent;
        }

        [data-testid="stSidebar"] {
            background: var(--navy);
            border-right: 1px solid #203957;
        }

        [data-testid="stSidebar"] * {
            color: #E7EDF6;
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: #C2D0E1;
        }

        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2.5rem;
            max-width: 1600px;
        }

        .brand-header {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 8px 0 24px 0;
        }

        .brand-mark {
            background: var(--red);
            color: white;
            width: 39px;
            height: 39px;
            border-radius: 9px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 800;
            font-size: 21px;
        }

        .brand-name {
            color: white;
            font-size: 14px;
            font-weight: 800;
            letter-spacing: 0.7px;
        }

        .brand-subtitle {
            color: #9EB3CC;
            font-size: 9px;
            letter-spacing: 1.1px;
            margin-top: 3px;
        }

        .page-eyebrow {
            color: var(--blue);
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.4px;
            text-transform: uppercase;
        }

        .page-title {
            color: var(--navy);
            font-size: 29px;
            font-weight: 800;
            letter-spacing: -0.8px;
            margin: 3px 0;
        }

        .page-description {
            color: var(--muted);
            font-size: 13px;
        }

        .section-title {
            color: var(--navy);
            font-size: 16px;
            font-weight: 700;
            margin: 14px 0 10px 0;
        }

        .kpi-card {
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 18px;
            min-height: 118px;
            box-shadow: 0 2px 8px rgba(7, 27, 58, 0.035);
        }

        .kpi-label {
            color: var(--muted);
            font-size: 12px;
            font-weight: 600;
        }

        .kpi-value {
            color: var(--navy);
            font-size: 25px;
            font-weight: 800;
            margin: 8px 0;
        }

        .kpi-caption {
            color: var(--muted);
            font-size: 11px;
        }

        .panel {
            background: white;
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 17px;
            box-shadow: 0 2px 8px rgba(7, 27, 58, 0.035);
        }

        .status-pill {
            padding: 5px 9px;
            border-radius: 20px;
            font-size: 10px;
            font-weight: 700;
        }

        .status-high {
            background: #FDE8EC;
            color: #B4233C;
        }

        .status-medium {
            background: #FFF3DB;
            color: #A66A00;
        }

        .status-resolved {
            background: #E4F5ED;
            color: #16865C;
        }

        div[data-testid="stMetric"] {
            background: white;
            padding: 15px;
            border: 1px solid var(--border);
            border-radius: 12px;
        }

        div[data-testid="stMetricLabel"] {
            color: var(--muted);
        }

        div[data-testid="stDataFrame"] {
            border: 1px solid var(--border);
            border-radius: 10px;
        }

        .stButton button {
            border-radius: 8px;
            font-weight: 600;
        }

        footer {
            visibility: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
