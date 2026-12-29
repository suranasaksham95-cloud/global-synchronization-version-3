"""Visual styling, red-accent research palette, and Plotly theme for GSR v3.0."""

import streamlit as st

PALETTE = {
    "burgundy": "#6D1725",
    "primary": "#A52835",
    "accent": "#C7474F",
    "rose": "#F5E8E9",
    "bg": "#F7F7F8",
    "surface": "#FFFFFF",
    "text": "#25252A",
    "muted": "#74747C",
    "border": "#E5E5E8",
    # Aliases retained for existing chart callers
    "navy": "#6D1725",
    "slate": "#25252A",
    "amber": "#B45309",
    "coral": "#A52835",
    "emerald": "#2E6F5E",
    "series": [
        "#6D1725",  # Deep Burgundy
        "#A52835",  # Primary Red
        "#3A4E6C",  # Institutional Slate Blue
        "#B45309",  # Warm Amber
        "#2E6F5E",  # Muted Pine
        "#74747C",  # Neutral Grey
    ],
}

MODEL_COLORS = {
    "Baseline": "#25252A",
    "Exposure_Aware": "#6D1725",
    "Synchronisation_Aware": "#A52835",
    "Family_Aware": "#C7474F",
    "Ext_Volatility_Aware": "#3A4E6C",
    "Ext_Persistence_Aware": "#74747C",
    "Ext_Cooccurrence_4Bucket": "#2E6F5E",
}


def apply_app_theme() -> None:
    """Inject sophisticated red-theme institutional research CSS into Streamlit."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        :root {
            color-scheme: light;
        }
        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            color: #25252A;
        }
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: #F7F7F8 !important;
            color: #25252A !important;
        }
        header[data-testid="stHeader"] {
            background-color: rgba(247, 247, 248, 0.92) !important;
            color: #25252A !important;
        }
        header[data-testid="stHeader"] button,
        header[data-testid="stHeader"] svg {
            color: #25252A !important;
            fill: #25252A !important;
        }

        /* Main content typography & high-contrast Markdown elements */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {
            color: #6D1725 !important;
        }
        [data-testid="stMain"] p,
        [data-testid="stMain"] li,
        [data-testid="stMain"] td,
        [data-testid="stMain"] label {
            color: #25252A;
        }
        [data-testid="stMain"] [data-testid="stCaptionContainer"],
        [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
            color: #52525B !important;
        }
        [data-testid="stMain"] a {
            color: #A52835;
        }

        /* Inline code & code blocks in main content (always dark burgundy on soft rose / crisp white) */
        [data-testid="stMain"] code {
            background-color: #F5E8E9 !important;
            color: #6D1725 !important;
            border: 1px solid #E5C8CB !important;
            border-radius: 4px !important;
            padding: 0.08rem 0.36rem !important;
            font-weight: 500;
        }
        [data-testid="stMain"] pre,
        [data-testid="stMain"] [data-testid="stCode"] {
            background-color: #FFFFFF !important;
            color: #25252A !important;
            border: 1px solid #E5E5E8 !important;
            border-radius: 8px !important;
        }
        [data-testid="stMain"] pre code,
        [data-testid="stMain"] [data-testid="stCode"] code,
        [data-testid="stMain"] [data-testid="stCode"] * {
            background-color: transparent !important;
            color: #25252A !important;
            border: none !important;
        }

        /* Sidebar (deep burgundy surface with crisp white/light text & high-contrast code pills) */
        section[data-testid="stSidebar"] {
            background-color: #6D1725 !important;
            border-right: 1px solid #52101B !important;
        }
        section[data-testid="stSidebar"] h1,
        section[data-testid="stSidebar"] h2,
        section[data-testid="stSidebar"] h3,
        section[data-testid="stSidebar"] h4,
        section[data-testid="stSidebar"] p,
        section[data-testid="stSidebar"] li,
        section[data-testid="stSidebar"] strong,
        section[data-testid="stSidebar"] em,
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {
            color: #FDF7F7 !important;
        }
        section[data-testid="stSidebar"] .stRadio label span,
        section[data-testid="stSidebar"] .stRadio label p {
            color: #FDF7F7 !important;
        }
        section[data-testid="stSidebar"] code {
            background-color: rgba(255, 255, 255, 0.16) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.30) !important;
            border-radius: 4px !important;
            padding: 0.08rem 0.35rem !important;
            font-weight: 600 !important;
        }
        section[data-testid="stSidebar"] pre {
            background-color: #4A0E18 !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.25) !important;
        }
        section[data-testid="stSidebar"] pre code {
            background-color: transparent !important;
            border: none !important;
        }
        section[data-testid="stSidebar"] hr {
            border-color: rgba(255, 255, 255, 0.22) !important;
        }
        section[data-testid="stSidebar"] .stRadio label {
            padding: 0.36rem 0.65rem;
            border-radius: 6px;
            transition: background 0.15s ease;
        }
        section[data-testid="stSidebar"] .stRadio label:hover {
            background: rgba(255, 255, 255, 0.12);
        }
        section[data-testid="stSidebar"] .stRadio label:has(input:checked) {
            background: rgba(255, 255, 255, 0.18);
            font-weight: 600;
        }
        section[data-testid="stSidebar"] button {
            background-color: #A52835 !important;
            border: 1px solid #F5E8E9 !important;
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] button p,
        section[data-testid="stSidebar"] button span {
            color: #FFFFFF !important;
        }
        section[data-testid="stSidebar"] button:hover {
            background-color: #C7474F !important;
        }

        /* High-contrast light inputs, selectboxes, radios, sliders & multiselect tags */
        [data-testid="stMain"] div[role="radiogroup"] label,
        [data-testid="stMain"] div[role="radiogroup"] label p,
        [data-testid="stMain"] [data-testid="stSlider"] label,
        [data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMin"],
        [data-testid="stMain"] [data-testid="stSlider"] [data-testid="stTickBarMax"],
        [data-testid="stMain"] [data-testid="stWidgetLabel"] p {
            color: #25252A !important;
        }
        div[data-baseweb="input"] input,
        div[data-baseweb="base-input"] input {
            color: #25252A !important;
            background-color: #FFFFFF !important;
        }
        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div,
        div[data-baseweb="base-input"] {
            background-color: #FFFFFF !important;
            color: #25252A !important;
            border-color: #D4D4D8 !important;
        }
        div[data-baseweb="select"] span,
        div[data-baseweb="select"] input,
        div[data-baseweb="select"] div,
        div[data-baseweb="popover"] li,
        ul[role="listbox"] li {
            color: #25252A !important;
        }
        div[data-baseweb="select"] svg {
            fill: #25252A !important;
            color: #25252A !important;
        }
        span[data-baseweb="tag"] {
            background-color: #F5E8E9 !important;
            color: #6D1725 !important;
            border: 1px solid #C7474F !important;
        }
        span[data-baseweb="tag"] span,
        span[data-baseweb="tag"] svg {
            color: #6D1725 !important;
            fill: #6D1725 !important;
        }
        div[data-baseweb="popover"] > div,
        ul[role="listbox"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E5E5E8 !important;
        }
        ul[role="listbox"] li:hover,
        ul[role="listbox"] li[aria-selected="true"] {
            background-color: #F5E8E9 !important;
            color: #6D1725 !important;
        }

        /* Buttons & Download Buttons */
        [data-testid="stMain"] div.stButton > button,
        [data-testid="stMain"] div.stDownloadButton > button,
        [data-testid="stMain"] button[data-testid="stBaseButton-secondary"] {
            background-color: #FFFFFF !important;
            color: #6D1725 !important;
            border: 1px solid #C7474F !important;
        }
        [data-testid="stMain"] div.stButton > button p,
        [data-testid="stMain"] div.stDownloadButton > button p,
        [data-testid="stMain"] button[data-testid="stBaseButton-secondary"] span {
            color: #6D1725 !important;
            font-weight: 500;
        }
        [data-testid="stMain"] div.stButton > button:hover,
        [data-testid="stMain"] div.stDownloadButton > button:hover,
        [data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover {
            background-color: #F5E8E9 !important;
            border-color: #6D1725 !important;
        }
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"] {
            background-color: #A52835 !important;
            color: #FFFFFF !important;
            border: 1px solid #6D1725 !important;
        }
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"] p,
        [data-testid="stMain"] button[data-testid="stBaseButton-primary"] span {
            color: #FFFFFF !important;
        }

        /* Expanders, Alerts, Metrics & Tabs */
        div[data-testid="stExpander"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E5E5E8 !important;
            border-radius: 8px !important;
        }
        div[data-testid="stExpander"] summary,
        div[data-testid="stExpander"] summary p,
        div[data-testid="stExpander"] summary span {
            color: #6D1725 !important;
            font-weight: 600 !important;
        }
        div[data-testid="stExpander"] summary svg {
            fill: #6D1725 !important;
            color: #6D1725 !important;
        }
        div[data-testid="stMetric"] {
            background-color: #FFFFFF !important;
            border: 1px solid #E5E5E8 !important;
            border-top: 2px solid #A52835 !important;
            border-radius: 8px !important;
            padding: 0.75rem 0.9rem !important;
        }
        div[data-testid="stMetricLabel"] p {
            color: #74747C !important;
        }
        div[data-testid="stMetricValue"] {
            color: #25252A !important;
        }
        div[data-testid="stAlert"] p,
        div[data-testid="stAlert"] li,
        div[data-testid="stAlert"] span {
            color: #25252A !important;
        }
        div[data-testid="stAlert"] code {
            background-color: #FFFFFF !important;
            color: #6D1725 !important;
            border: 1px solid #D9B4B8 !important;
        }
        button[data-baseweb="tab"] {
            color: #52525B !important;
            font-weight: 500 !important;
        }
        button[data-baseweb="tab"][aria-selected="true"] {
            color: #6D1725 !important;
            font-weight: 650 !important;
        }
        [data-testid="stMain"] table th {
            background-color: #F5E8E9 !important;
            color: #6D1725 !important;
        }
        [data-testid="stMain"] table td {
            background-color: #FFFFFF !important;
            color: #25252A !important;
        }

        /* Hero banner & Custom Callout / Warning blocks */
        .gsr-hero {
            background: linear-gradient(125deg, #6D1725 0%, #8E1F30 58%, #A52835 100%);
            color: #FFFFFF;
            padding: 1.45rem 1.8rem;
            border-radius: 12px;
            margin-bottom: 1.25rem;
            box-shadow: 0 4px 16px rgba(109, 23, 37, 0.14);
        }
        [data-testid="stMain"] .gsr-hero h1 {
            margin: 0 0 0.35rem 0;
            font-size: 1.72rem;
            font-weight: 700;
            letter-spacing: -0.02em;
            color: #FFFFFF !important;
        }
        [data-testid="stMain"] .gsr-hero p {
            margin: 0;
            color: #FDF7F7 !important;
            font-size: 0.94rem;
            line-height: 1.48;
        }
        [data-testid="stMain"] .gsr-hero code {
            background-color: rgba(255, 255, 255, 0.16) !important;
            color: #FFFFFF !important;
            border: 1px solid rgba(255, 255, 255, 0.28) !important;
        }
        .gsr-card {
            background: #FFFFFF;
            border: 1px solid #E5E5E8;
            border-top: 3px solid #A52835;
            border-radius: 10px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 1px 3px rgba(37, 37, 42, 0.04);
            height: 100%;
        }
        .gsr-card-label {
            font-size: 0.72rem;
            font-weight: 650;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            color: #74747C;
            margin-bottom: 0.25rem;
        }
        .gsr-card-value {
            font-size: 1.42rem;
            font-weight: 700;
            color: #25252A;
            line-height: 1.2;
        }
        .gsr-card-sub {
            font-size: 0.78rem;
            color: #52525B;
            margin-top: 0.25rem;
        }
        .gsr-callout {
            background: #F5E8E9;
            border-left: 4px solid #A52835;
            padding: 0.85rem 1.1rem;
            border-radius: 0 8px 8px 0;
            color: #25252A;
            font-size: 0.88rem;
            margin: 0.8rem 0 1rem 0;
        }
        [data-testid="stMain"] .gsr-callout code,
        [data-testid="stMain"] .gsr-warning code {
            background-color: #FFFFFF !important;
            color: #6D1725 !important;
            border: 1px solid #D9B4B8 !important;
        }
        .gsr-callout strong {
            color: #6D1725;
        }
        .gsr-warning {
            background: #FFF9F2;
            border-left: 4px solid #B45309;
            padding: 0.85rem 1.1rem;
            border-radius: 0 8px 8px 0;
            color: #5C2D0C;
            font-size: 0.88rem;
            margin: 0.8rem 0 1rem 0;
        }
        .gsr-section-title {
            font-size: 1.08rem;
            font-weight: 650;
            color: #6D1725;
            margin: 1.2rem 0 0.55rem 0;
            padding-bottom: 0.32rem;
            border-bottom: 1.5px solid #E5D4D6;
        }
        .badge-orig {
            display: inline-block;
            background: #6D1725;
            color: #FFFFFF !important;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.12rem 0.45rem;
            border-radius: 4px;
        }
        .badge-new {
            display: inline-block;
            background: #A52835;
            color: #FFFFFF !important;
            font-size: 0.75rem;
            font-weight: 600;
            padding: 0.12rem 0.45rem;
            border-radius: 4px;
        }
        .gsr-v3-footer {
            margin-top: 2.5rem;
            padding-top: 1rem;
            border-top: 1.5px solid #E5D4D6;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 0.5rem;
            font-size: 0.80rem;
            color: #52525B;
        }
        .gsr-v3-footer strong {
            color: #6D1725;
            letter-spacing: 0.03em;
        }
        .gsr-v3-pill {
            display: inline-block;
            background: #F5E8E9;
            color: #6D1725 !important;
            border: 1px solid #C7474F;
            font-size: 0.72rem;
            font-weight: 600;
            padding: 0.15rem 0.55rem;
            border-radius: 999px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(label: str, value: str, sub: str = "") -> None:
    """Render a compact institutional KPI metric card."""
    sub_html = f'<div class="gsr-card-sub">{sub}</div>' if sub else ""
    st.markdown(
        f"""
        <div class="gsr-card">
            <div class="gsr-card-label">{label}</div>
            <div class="gsr-card-value">{value}</div>
            {sub_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_v3_footer() -> None:
    """Persistent GSR Intelligence Version 3.0 footer rendered across every page."""
    st.markdown(
        """
        <div class="gsr-v3-footer">
            <div>
                <strong>GSR INTELLIGENCE | VERSION 3.0</strong><br/>
                EMERGE 2027 – Global Synchronisation Risk Research Prototype
            </div>
            <div>
                <span class="gsr-v3-pill">v3.0 · Verified Research Release</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly(fig, height: int = 380, title: str = ""):
    """Apply consistent crisp typography and spacing to Plotly figures."""
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color=PALETTE["burgundy"], family="Inter, sans-serif"),
            x=0.01,
            y=0.96,
            yanchor="top",
        )
        if title
        else None,
        height=height,
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        font=dict(family="Inter, sans-serif", size=12, color=PALETTE["text"]),
        margin=dict(l=48, r=24, t=74 if title else 36, b=44),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.01,
            xanchor="left",
            x=0.0,
            font=dict(size=11),
        ),
        hovermode="x unified",
    )
    fig.update_xaxes(showgrid=False, linecolor=PALETTE["border"])
    fig.update_yaxes(gridcolor="#F1F1F3", linecolor=PALETTE["border"])
    return fig
