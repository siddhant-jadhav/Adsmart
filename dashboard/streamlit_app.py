"""
AdSmart Analytics Dashboard

Streamlit-based analytics dashboard that connects directly to the SQLite
database to display real-time platform metrics, charts, and performance data.

Run: streamlit run dashboard/streamlit_app.py --server.port 8501
"""

import sys
import os

# Add project root to path for DB access
_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, _project_root)

# Force the DB path to be absolute (so it works regardless of CWD)
_db_path = os.path.join(_project_root, "adsmart.db")
os.environ["DATABASE_URL"] = f"sqlite:///{_db_path}"

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime

# ── Page Configuration ───────────────────────────────────────────────────────

st.set_page_config(
    page_title="AdSmart — Ads Manager",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Design System (Google Ads-inspired) ──────────────────────────────────────
# Primary:      #1a73e8  (Google Blue)
# Blue-light:   #e8f0fe
# Text-primary: #202124
# Text-secondary: #5f6368
# Border:       #dadce0
# Surface:      #ffffff
# Background:   #f8f9fa
# Green:        #137333  (positive delta)
# Red:          #c5221f  (negative delta)

GOOGLE_BLUE    = "#1a73e8"
BLUE_LIGHT     = "#e8f0fe"
TEXT_PRIMARY   = "#202124"
TEXT_SECONDARY = "#5f6368"
BORDER         = "#dadce0"
SURFACE        = "#ffffff"
BG             = "#f8f9fa"
GREEN          = "#137333"
RED            = "#c5221f"

CHART_PALETTE = [
    "#1a73e8",  # blue
    "#34a853",  # green
    "#fbbc04",  # yellow
    "#ea4335",  # red
    "#9c27b0",  # purple
    "#00bcd4",  # cyan
    "#ff7043",  # deep orange
]

PLOTLY_LAYOUT = dict(
    plot_bgcolor=SURFACE,
    paper_bgcolor=SURFACE,
    font=dict(family="Google Sans, Roboto, Arial, sans-serif", color=TEXT_PRIMARY, size=13),
    legend=dict(
        bgcolor=SURFACE,
        bordercolor=BORDER,
        borderwidth=1,
        font=dict(size=12, color=TEXT_PRIMARY),
    ),
    xaxis=dict(
        gridcolor=BORDER,
        linecolor=BORDER,
        tickfont=dict(color=TEXT_SECONDARY, size=12),
        title_font=dict(color=TEXT_SECONDARY, size=12),
    ),
    yaxis=dict(
        gridcolor=BORDER,
        linecolor=BORDER,
        tickfont=dict(color=TEXT_SECONDARY, size=12),
        title_font=dict(color=TEXT_SECONDARY, size=12),
    ),
    margin=dict(l=8, r=8, t=32, b=8),
    hoverlabel=dict(
        bgcolor=SURFACE,
        bordercolor=BORDER,
        font=dict(family="Google Sans, Roboto, Arial, sans-serif", color=TEXT_PRIMARY),
    ),
)

# ── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Google+Sans:wght@400;500;700&family=Roboto:wght@300;400;500&display=swap');

    /* ── Reset & Base ── */
    html, body, [class*="css"], .stApp {{
        font-family: 'Google Sans', Roboto, Arial, sans-serif !important;
        background-color: {BG} !important;
        color: {TEXT_PRIMARY} !important;
    }}

    /* ── Remove Streamlit chrome ── */
    #MainMenu, footer, header {{ visibility: hidden; }}

    /* ── Main content padding ── */
    .main .block-container {{
        padding: 0 2rem 2rem 2rem !important;
        max-width: 100% !important;
    }}

    /* ── Top navigation bar ── */
    .ads-topbar {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: {SURFACE};
        border-bottom: 1px solid {BORDER};
        padding: 0 2rem;
        height: 64px;
        position: sticky;
        top: 0;
        z-index: 100;
        margin-bottom: 0;
    }}

    .ads-topbar-brand {{
        display: flex;
        align-items: center;
        gap: 10px;
    }}

    .ads-topbar-logo {{
        width: 28px;
        height: 28px;
        background: {GOOGLE_BLUE};
        border-radius: 4px;
        display: flex;
        align-items: center;
        justify-content: center;
    }}

    .ads-topbar-name {{
        font-size: 1.15rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        letter-spacing: -0.2px;
    }}

    .ads-topbar-name span {{
        color: {GOOGLE_BLUE};
    }}

    .ads-topbar-meta {{
        font-size: 0.8rem;
        color: {TEXT_SECONDARY};
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background: {SURFACE} !important;
        border-right: 1px solid {BORDER} !important;
        min-width: 220px !important;
        max-width: 220px !important;
    }}

    [data-testid="stSidebar"] > div:first-child {{
        padding-top: 0 !important;
    }}

    .sidebar-logo-section {{
        padding: 20px 16px 12px;
        border-bottom: 1px solid {BORDER};
        margin-bottom: 8px;
    }}

    .sidebar-logo-text {{
        font-size: 1.1rem;
        font-weight: 700;
        color: {TEXT_PRIMARY};
        letter-spacing: -0.2px;
    }}

    .sidebar-logo-text span {{
        color: {GOOGLE_BLUE};
    }}

    .sidebar-logo-sub {{
        font-size: 0.75rem;
        color: {TEXT_SECONDARY};
        margin-top: 2px;
    }}

    .sidebar-nav-label {{
        font-size: 0.7rem;
        font-weight: 500;
        color: {TEXT_SECONDARY};
        text-transform: uppercase;
        letter-spacing: 1.2px;
        padding: 8px 16px 4px;
    }}

    /* ── Radio nav pills ── */
    [data-testid="stSidebar"] .stRadio > div {{
        gap: 2px !important;
        padding: 0 8px;
    }}

    [data-testid="stSidebar"] .stRadio label {{
        padding: 9px 12px !important;
        border-radius: 6px !important;
        font-size: 0.875rem !important;
        font-weight: 500 !important;
        color: {TEXT_SECONDARY} !important;
        cursor: pointer;
        transition: background 0.15s, color 0.15s;
        width: 100%;
        display: block !important;
    }}

    [data-testid="stSidebar"] .stRadio label:hover {{
        background: {BG} !important;
        color: {GOOGLE_BLUE} !important;
    }}

    [data-testid="stSidebar"] .stRadio [aria-checked="true"] + div label,
    [data-testid="stSidebar"] .stRadio input:checked + div label {{
        background: {BLUE_LIGHT} !important;
        color: {GOOGLE_BLUE} !important;
    }}

    /* ── Sidebar divider ── */
    [data-testid="stSidebar"] hr {{
        border-color: {BORDER} !important;
        margin: 12px 16px !important;
    }}

    /* ── Sidebar refresh button ── */
    [data-testid="stSidebar"] .stButton button {{
        background: {SURFACE} !important;
        color: {GOOGLE_BLUE} !important;
        border: 1px solid {GOOGLE_BLUE} !important;
        border-radius: 6px !important;
        font-size: 0.85rem !important;
        font-weight: 500 !important;
        padding: 6px 16px !important;
        transition: background 0.15s !important;
    }}

    [data-testid="stSidebar"] .stButton button:hover {{
        background: {BLUE_LIGHT} !important;
    }}

    /* ── Page header ── */
    .page-header {{
        padding: 28px 0 18px;
        border-bottom: 1px solid {BORDER};
        margin-bottom: 24px;
    }}

    .page-header h1 {{
        font-size: 1.5rem;
        font-weight: 500;
        color: {TEXT_PRIMARY};
        margin: 0;
        line-height: 1.3;
    }}

    .page-header p {{
        font-size: 0.875rem;
        color: {TEXT_SECONDARY};
        margin: 4px 0 0;
    }}

    /* ── KPI summary bar ── */
    .kpi-bar {{
        display: flex;
        gap: 1px;
        background: {BORDER};
        border: 1px solid {BORDER};
        border-radius: 8px;
        overflow: hidden;
        margin-bottom: 24px;
    }}

    .kpi-cell {{
        flex: 1;
        background: {SURFACE};
        padding: 20px 20px 18px;
        display: flex;
        flex-direction: column;
        gap: 4px;
    }}

    .kpi-cell:first-child {{ border-radius: 8px 0 0 8px; }}
    .kpi-cell:last-child  {{ border-radius: 0 8px 8px 0; }}

    .kpi-cell-label {{
        font-size: 0.78rem;
        font-weight: 500;
        color: {TEXT_SECONDARY};
        text-transform: uppercase;
        letter-spacing: 0.8px;
    }}

    .kpi-cell-value {{
        font-size: 1.85rem;
        font-weight: 400;
        color: {TEXT_PRIMARY};
        line-height: 1.1;
    }}

    .kpi-cell-delta {{
        font-size: 0.78rem;
        color: {GREEN};
        font-weight: 500;
    }}

    /* ── Card ── */
    .card {{
        background: {SURFACE};
        border: 1px solid {BORDER};
        border-radius: 8px;
        padding: 20px 24px 16px;
        margin-bottom: 16px;
    }}

    .card-title {{
        font-size: 0.95rem;
        font-weight: 500;
        color: {TEXT_PRIMARY};
        margin-bottom: 16px;
        padding-bottom: 12px;
        border-bottom: 1px solid {BORDER};
    }}

    /* ── Section label ── */
    .section-label {{
        font-size: 0.95rem;
        font-weight: 500;
        color: {TEXT_PRIMARY};
        margin: 24px 0 12px;
        padding-bottom: 10px;
        border-bottom: 1px solid {BORDER};
    }}

    /* ── Dataframe overrides ── */
    [data-testid="stDataFrame"] {{
        border: 1px solid {BORDER} !important;
        border-radius: 8px !important;
        overflow: hidden;
    }}

    [data-testid="stDataFrame"] table {{
        font-size: 0.85rem !important;
    }}

    [data-testid="stDataFrame"] th {{
        background: {BG} !important;
        color: {TEXT_SECONDARY} !important;
        font-weight: 500 !important;
        font-size: 0.78rem !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        border-bottom: 1px solid {BORDER} !important;
    }}

    /* ── Selectbox / input ── */
    .stSelectbox > div > div {{
        border-color: {BORDER} !important;
        border-radius: 6px !important;
        font-size: 0.875rem !important;
        color: {TEXT_PRIMARY} !important;
        background: {SURFACE} !important;
    }}

    /* ── Info/warning boxes ── */
    .stAlert {{
        border-radius: 6px !important;
        font-size: 0.875rem !important;
    }}

    /* ── Metric overrides ── */
    [data-testid="stMetricValue"] {{
        font-size: 1.5rem !important;
        color: {TEXT_PRIMARY} !important;
    }}

    [data-testid="stMetricLabel"] {{
        font-size: 0.8rem !important;
        color: {TEXT_SECONDARY} !important;
    }}

    /* ── Plotly chart containers ── */
    .stPlotlyChart {{
        border-radius: 0 !important;
    }}

    /* ── Status badge ── */
    .badge {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 12px;
        font-size: 0.72rem;
        font-weight: 500;
        letter-spacing: 0.3px;
    }}
    .badge-blue {{ background: {BLUE_LIGHT}; color: {GOOGLE_BLUE}; }}
    .badge-green {{ background: #e6f4ea; color: {GREEN}; }}
    .badge-gray {{ background: #f1f3f4; color: {TEXT_SECONDARY}; }}

    /* ── Summary strip above table ── */
    .table-summary-strip {{
        background: {BG};
        border: 1px solid {BORDER};
        border-bottom: none;
        border-radius: 8px 8px 0 0;
        padding: 10px 16px;
        font-size: 0.82rem;
        color: {TEXT_SECONDARY};
    }}

    /* ── Sidebar version footer ── */
    .sidebar-footer {{
        padding: 12px 16px;
        border-top: 1px solid {BORDER};
        font-size: 0.72rem;
        color: {TEXT_SECONDARY};
        line-height: 1.6;
    }}
</style>
""", unsafe_allow_html=True)


# ── Data Loading ─────────────────────────────────────────────────────────────

@st.cache_data(ttl=30)
def load_data():
    """Load data directly from the database."""
    try:
        from app.database import SessionLocal
        from app.models.user import User
        from app.models.advertisement import Advertisement
        from app.models.campaign import Campaign
        from app.models.impression import Impression
        from app.models.click import Click
        from sqlalchemy import func

        db = SessionLocal()

        try:
            total_users = db.query(func.count(User.id)).scalar() or 0
            total_ads = db.query(func.count(Advertisement.id)).scalar() or 0
            total_campaigns = db.query(func.count(Campaign.id)).scalar() or 0
            total_impressions = db.query(func.count(Impression.id)).scalar() or 0
            total_clicks = db.query(func.count(Click.id)).scalar() or 0
            overall_ctr = round((total_clicks / total_impressions) * 100, 2) if total_impressions > 0 else 0.0

            ads = db.query(Advertisement).all()
            ad_performance = []
            for ad in ads:
                imp_count = db.query(func.count(Impression.id)).filter(Impression.ad_id == ad.id).scalar() or 0
                click_count = db.query(func.count(Click.id)).filter(Click.ad_id == ad.id).scalar() or 0
                ctr = round((click_count / imp_count) * 100, 2) if imp_count > 0 else 0.0
                ad_performance.append({
                    "Ad ID": ad.id,
                    "Ad Name": ad.title,
                    "Category": ad.category.capitalize(),
                    "Budget": ad.budget,
                    "Impressions": imp_count,
                    "Clicks": click_count,
                    "CTR (%)": ctr,
                    "Spent": round(click_count * ad.cost_per_click, 2),
                })

            impressions = db.query(Impression).all()
            imp_data = []
            for imp in impressions:
                imp_data.append({
                    "date": imp.timestamp.date() if imp.timestamp else datetime.utcnow().date(),
                    "user_id": imp.user_id,
                    "ad_id": imp.ad_id,
                })

            cat_data = [{"category": ad.category.capitalize()} for ad in ads]

            users = db.query(User).all()
            user_data = []
            for u in users:
                user_data.append({
                    "Name": u.name,
                    "Age": u.age or 25,
                    "Gender": (u.gender or "unknown").capitalize(),
                    "Location": u.location or "Unknown",
                    "Interests": u.interests or "",
                    "Role": u.role.capitalize(),
                })

            recent_clicks = db.query(Click).order_by(Click.timestamp.desc()).limit(20).all()
            click_data = []
            for c in recent_clicks:
                ad = db.query(Advertisement).filter(Advertisement.id == c.ad_id).first()
                user = db.query(User).filter(User.id == c.user_id).first()
                click_data.append({
                    "User": user.name if user else f"User {c.user_id}",
                    "Ad": ad.title if ad else f"Ad {c.ad_id}",
                    "Category": ad.category.capitalize() if ad else "—",
                    "Time": c.timestamp.strftime("%Y-%m-%d %H:%M") if c.timestamp else "N/A",
                })

            return {
                "total_users": total_users,
                "total_ads": total_ads,
                "total_campaigns": total_campaigns,
                "total_impressions": total_impressions,
                "total_clicks": total_clicks,
                "overall_ctr": overall_ctr,
                "ad_performance": pd.DataFrame(ad_performance),
                "impressions_timeline": pd.DataFrame(imp_data),
                "category_distribution": pd.DataFrame(cat_data),
                "user_demographics": pd.DataFrame(user_data),
                "recent_clicks": pd.DataFrame(click_data),
            }
        finally:
            db.close()

    except Exception as e:
        st.error(f"Database connection failed: {e}")
        st.info("Make sure to run the seed data script first: python data/seed_data.py")
        return None


# ── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(f"""
    <div class="sidebar-logo-section">
        <div class="sidebar-logo-text">Ad<span>Smart</span></div>
        <div class="sidebar-logo-sub">Ads Manager</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sidebar-nav-label">Navigation</div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["Overview", "Campaigns & Ads", "Audience", "Activity Log"],
        label_visibility="collapsed",
    )

    st.divider()

    if st.button("Refresh data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown(f"""
    <div class="sidebar-footer">
        AdSmart v1.0.0<br>
        Last updated: {datetime.now().strftime('%H:%M:%S')}
    </div>
    """, unsafe_allow_html=True)


# ── Load Data ────────────────────────────────────────────────────────────────

data = load_data()

if data is None:
    st.stop()


# ── Helper: chart layout ─────────────────────────────────────────────────────

def apply_layout(fig, height=360, xaxis_title="", yaxis_title="", **kwargs):
    layout = dict(PLOTLY_LAYOUT)
    layout["height"] = height
    layout["xaxis"] = dict(PLOTLY_LAYOUT["xaxis"], title=xaxis_title)
    layout["yaxis"] = dict(PLOTLY_LAYOUT["yaxis"], title=yaxis_title)
    layout.update(kwargs)
    fig.update_layout(**layout)
    return fig


# ── Overview Page ────────────────────────────────────────────────────────────

if page == "Overview":

    st.markdown(f"""
    <div class="page-header">
        <h1>Overview</h1>
        <p>Campaign performance summary &mdash; All time</p>
    </div>
    """, unsafe_allow_html=True)

    # KPI bar
    st.markdown(f"""
    <div class="kpi-bar">
        <div class="kpi-cell">
            <div class="kpi-cell-label">Impressions</div>
            <div class="kpi-cell-value">{data['total_impressions']:,}</div>
            <div class="kpi-cell-delta">All campaigns</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-cell-label">Clicks</div>
            <div class="kpi-cell-value">{data['total_clicks']:,}</div>
            <div class="kpi-cell-delta">Across all ads</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-cell-label">CTR</div>
            <div class="kpi-cell-value">{data['overall_ctr']}%</div>
            <div class="kpi-cell-delta">Click-through rate</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-cell-label">Active Ads</div>
            <div class="kpi-cell-value">{data['total_ads']}</div>
            <div class="kpi-cell-delta">Running now</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-cell-label">Campaigns</div>
            <div class="kpi-cell-value">{data['total_campaigns']}</div>
            <div class="kpi-cell-delta">Total campaigns</div>
        </div>
        <div class="kpi-cell">
            <div class="kpi-cell-label">Audience</div>
            <div class="kpi-cell-value">{data['total_users']:,}</div>
            <div class="kpi-cell-delta">Registered users</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Impressions timeline + category breakdown
    col_left, col_right = st.columns([3, 2], gap="medium")

    with col_left:
        st.markdown('<div class="card-title">Impressions over time</div>', unsafe_allow_html=True)
        if not data["impressions_timeline"].empty:
            imp_timeline = (
                data["impressions_timeline"]
                .groupby("date")
                .size()
                .reset_index(name="Impressions")
            )
            imp_timeline["date"] = pd.to_datetime(imp_timeline["date"])
            imp_timeline = imp_timeline.sort_values("date")

            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=imp_timeline["date"],
                y=imp_timeline["Impressions"],
                mode="lines",
                fill="tozeroy",
                line=dict(color=GOOGLE_BLUE, width=2),
                fillcolor="rgba(26, 115, 232, 0.07)",
                hovertemplate="%{x|%b %d}<br>Impressions: %{y}<extra></extra>",
            ))
            apply_layout(fig, height=320, yaxis_title="Impressions")
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, use_container_width=True, key="impressions_chart")
        else:
            st.info("No impression data available yet.")

    with col_right:
        st.markdown('<div class="card-title">Category breakdown</div>', unsafe_allow_html=True)
        if not data["category_distribution"].empty:
            cat_counts = (
                data["category_distribution"]["category"]
                .value_counts()
                .reset_index()
            )
            cat_counts.columns = ["Category", "Count"]

            fig = px.pie(
                cat_counts,
                values="Count",
                names="Category",
                color_discrete_sequence=CHART_PALETTE,
                hole=0.55,
            )
            fig.update_traces(
                textposition="outside",
                textinfo="label+percent",
                textfont=dict(size=12, color=TEXT_PRIMARY),
                hovertemplate="%{label}: %{value} ads<extra></extra>",
            )
            apply_layout(fig, height=320)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key="category_chart")

    # Top performing ads table
    st.markdown('<div class="section-label">Top performing ads</div>', unsafe_allow_html=True)
    if not data["ad_performance"].empty:
        top_ads = (
            data["ad_performance"]
            .sort_values("CTR (%)", ascending=False)
            .head(8)
            .reset_index(drop=True)
        )

        fig = go.Figure(go.Bar(
            x=top_ads["CTR (%)"],
            y=top_ads["Ad Name"],
            orientation="h",
            marker=dict(
                color=top_ads["CTR (%)"],
                colorscale=[[0, BLUE_LIGHT], [1, GOOGLE_BLUE]],
                showscale=False,
            ),
            text=[f"{v}%" for v in top_ads["CTR (%)"]],
            textposition="outside",
            textfont=dict(size=12, color=TEXT_PRIMARY),
            hovertemplate="%{y}<br>CTR: %{x}%<extra></extra>",
        ))
        apply_layout(fig, height=360, xaxis_title="CTR (%)")
        fig.update_layout(yaxis=dict(
            **PLOTLY_LAYOUT["yaxis"],
            autorange="reversed",
        ))
        fig.update_xaxes(showgrid=True)
        st.plotly_chart(fig, use_container_width=True, key="top_ads_chart")


# ── Campaigns & Ads Page ─────────────────────────────────────────────────────

elif page == "Campaigns & Ads":

    st.markdown(f"""
    <div class="page-header">
        <h1>Campaigns &amp; Ads</h1>
        <p>Detailed performance metrics for all advertisements and campaigns</p>
    </div>
    """, unsafe_allow_html=True)

    if not data["ad_performance"].empty:
        filter_col1, filter_col2, filter_col3 = st.columns([2, 2, 4], gap="medium")

        with filter_col1:
            categories = ["All categories"] + sorted(
                data["ad_performance"]["Category"].unique().tolist()
            )
            selected_category = st.selectbox("Category", categories)

        with filter_col2:
            sort_options = {
                "CTR": "CTR (%)",
                "Impressions": "Impressions",
                "Clicks": "Clicks",
                "Budget": "Budget",
                "Spent": "Spent",
            }
            sort_label = st.selectbox("Sort by", list(sort_options.keys()))
            sort_by = sort_options[sort_label]

        filtered_df = data["ad_performance"].copy()
        if selected_category != "All categories":
            filtered_df = filtered_df[filtered_df["Category"] == selected_category]

        filtered_df = filtered_df.sort_values(sort_by, ascending=False).reset_index(drop=True)

        st.markdown(
            f'<div class="table-summary-strip">{len(filtered_df)} ads &nbsp;|&nbsp; '
            f'Avg CTR: <strong>{filtered_df["CTR (%)"].mean():.2f}%</strong> &nbsp;|&nbsp; '
            f'Total Impressions: <strong>{filtered_df["Impressions"].sum():,}</strong></div>',
            unsafe_allow_html=True,
        )

        st.dataframe(
            filtered_df,
            hide_index=True,
            use_container_width=True,
            column_config={
                "Budget": st.column_config.NumberColumn(
                    "Budget", format="$%.2f"
                ),
                "Spent": st.column_config.NumberColumn(
                    "Spent", format="$%.2f"
                ),
                "CTR (%)": st.column_config.ProgressColumn(
                    "CTR", min_value=0, max_value=100, format="%.1f%%"
                ),
                "Impressions": st.column_config.NumberColumn(
                    "Impressions", format="%d"
                ),
                "Clicks": st.column_config.NumberColumn(
                    "Clicks", format="%d"
                ),
            },
        )

        # Budget vs Spent
        st.markdown('<div class="section-label">Budget utilization</div>', unsafe_allow_html=True)

        fig = go.Figure()
        fig.add_trace(go.Bar(
            name="Budget",
            x=filtered_df["Ad Name"],
            y=filtered_df["Budget"],
            marker_color=GOOGLE_BLUE,
            marker_opacity=0.85,
            hovertemplate="%{x}<br>Budget: $%{y:,.0f}<extra></extra>",
        ))
        fig.add_trace(go.Bar(
            name="Spent",
            x=filtered_df["Ad Name"],
            y=filtered_df["Spent"],
            marker_color="#34a853",
            marker_opacity=0.85,
            hovertemplate="%{x}<br>Spent: $%{y:,.2f}<extra></extra>",
        ))
        apply_layout(fig, height=380, yaxis_title="Amount (USD)")
        fig.update_layout(
            barmode="group",
            xaxis_tickangle=-30,
            bargap=0.25,
        )
        st.plotly_chart(fig, use_container_width=True, key="budget_chart")

    else:
        st.info("No ad data available.")


# ── Audience Page ─────────────────────────────────────────────────────────────

elif page == "Audience":

    st.markdown(f"""
    <div class="page-header">
        <h1>Audience</h1>
        <p>Demographics, segments, and user distribution</p>
    </div>
    """, unsafe_allow_html=True)

    if not data["user_demographics"].empty:
        users_df = data["user_demographics"]

        # Role summary
        role_counts = users_df["Role"].value_counts()
        r_col1, r_col2, r_col3 = st.columns(3, gap="medium")

        for col, role, label in zip(
            [r_col1, r_col2, r_col3],
            ["User", "Advertiser", "Admin"],
            ["Users", "Advertisers", "Admins"],
        ):
            with col:
                count = int(role_counts.get(role, 0))
                st.markdown(f"""
                <div class="card">
                    <div class="kpi-cell-label">{label}</div>
                    <div class="kpi-cell-value" style="font-size:2rem;">{count}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown('<div class="section-label">Demographics</div>', unsafe_allow_html=True)

        demo_col1, demo_col2 = st.columns(2, gap="medium")

        with demo_col1:
            st.markdown("**Age distribution**")
            fig = px.histogram(
                users_df,
                x="Age",
                nbins=8,
                color_discrete_sequence=[GOOGLE_BLUE],
            )
            fig.update_traces(
                marker_line_color=SURFACE,
                marker_line_width=1.5,
                hovertemplate="Age %{x}<br>Count: %{y}<extra></extra>",
            )
            apply_layout(fig, height=280, xaxis_title="Age", yaxis_title="Users")
            fig.update_xaxes(showgrid=False)
            st.plotly_chart(fig, use_container_width=True, key="age_chart")

        with demo_col2:
            st.markdown("**Gender breakdown**")
            gender_counts = users_df["Gender"].value_counts().reset_index()
            gender_counts.columns = ["Gender", "Count"]

            fig = px.pie(
                gender_counts,
                values="Count",
                names="Gender",
                color_discrete_sequence=CHART_PALETTE,
                hole=0.55,
            )
            fig.update_traces(
                textposition="outside",
                textinfo="label+percent",
                textfont=dict(size=12, color=TEXT_PRIMARY),
                hovertemplate="%{label}: %{value}<extra></extra>",
            )
            apply_layout(fig, height=280)
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, use_container_width=True, key="gender_chart")

        # User table
        st.markdown('<div class="section-label">User directory</div>', unsafe_allow_html=True)
        st.dataframe(
            users_df[["Name", "Age", "Gender", "Location", "Role"]],
            hide_index=True,
            use_container_width=True,
        )


# ── Activity Log Page ─────────────────────────────────────────────────────────

elif page == "Activity Log":

    st.markdown(f"""
    <div class="page-header">
        <h1>Activity Log</h1>
        <p>Recent click events and impression patterns</p>
    </div>
    """, unsafe_allow_html=True)

    if not data["recent_clicks"].empty:
        st.markdown(
            f'<div class="table-summary-strip">Showing last {len(data["recent_clicks"])} click events</div>',
            unsafe_allow_html=True,
        )
        st.dataframe(data["recent_clicks"], hide_index=True, use_container_width=True)
    else:
        st.info("No click activity recorded yet.")

    st.markdown('<div class="section-label">Impressions by day of week</div>', unsafe_allow_html=True)

    if not data["impressions_timeline"].empty:
        imp_df = data["impressions_timeline"].copy()
        imp_df["date"] = pd.to_datetime(imp_df["date"])
        imp_df["day_of_week"] = imp_df["date"].dt.day_name()
        daily_counts = imp_df.groupby("day_of_week").size().reset_index(name="Impressions")

        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        daily_counts["day_of_week"] = pd.Categorical(
            daily_counts["day_of_week"], categories=day_order, ordered=True
        )
        daily_counts = daily_counts.sort_values("day_of_week")

        fig = go.Figure(go.Bar(
            x=daily_counts["day_of_week"],
            y=daily_counts["Impressions"],
            marker=dict(
                color=daily_counts["Impressions"],
                colorscale=[[0, BLUE_LIGHT], [1, GOOGLE_BLUE]],
                showscale=False,
            ),
            hovertemplate="%{x}<br>Impressions: %{y}<extra></extra>",
        ))
        apply_layout(fig, height=300, yaxis_title="Impressions")
        fig.update_xaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True, key="heatmap_chart")

        # Impressions per ad
        st.markdown('<div class="section-label">Impressions per ad</div>', unsafe_allow_html=True)

        if not data["ad_performance"].empty:
            ad_imp = data["ad_performance"].sort_values("Impressions", ascending=False)
            fig2 = go.Figure(go.Bar(
                x=ad_imp["Ad Name"],
                y=ad_imp["Impressions"],
                marker_color=GOOGLE_BLUE,
                marker_opacity=0.8,
                hovertemplate="%{x}<br>Impressions: %{y}<extra></extra>",
            ))
            apply_layout(fig2, height=320, yaxis_title="Impressions")
            fig2.update_layout(xaxis_tickangle=-30)
            fig2.update_xaxes(showgrid=False)
            st.plotly_chart(fig2, use_container_width=True, key="per_ad_chart")
