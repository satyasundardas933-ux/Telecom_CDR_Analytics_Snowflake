import streamlit as st
import snowflake.connector
import pandas as pd
import os
from dotenv import load_dotenv
import plotly.express as px
import plotly.graph_objects as go
import streamlit.components.v1 as components

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="Telecom Executive Dashboard",
    layout="wide",
    page_icon="📡"
)

load_dotenv("config/config.env")

st.markdown(
    """
    <style>
    .stApp {
        background: radial-gradient(circle at top right, #162447 0%, #0f172a 30%, #0b1220 100%);
    }
    .block-container {
        padding-top: 1.25rem;
        padding-bottom: 1.25rem;
        max-width: 1300px;
    }
    .hero-wrap {
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 18px;
        padding: 1.2rem 1.4rem;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.88), rgba(15, 23, 42, 0.9));
        box-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
        margin-bottom: 1rem;
    }
    .hero-title {
        margin: 0;
        font-size: 1.9rem;
        color: #f8fafc !important;
        font-weight: 700;
        letter-spacing: 0.2px;
        text-shadow: 0 1px 10px rgba(15, 23, 42, 0.45);
    }
    .hero-subtitle {
        margin: 0.3rem 0 0 0;
        color: #dbeafe !important;
        font-size: 0.95rem;
    }
    .kpi-card {
        border: 1px solid rgba(148, 163, 184, 0.22);
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.85), rgba(15, 23, 42, 0.9));
        border-radius: 14px;
        padding: 0.9rem 1rem;
        min-height: 116px;
        box-shadow: 0 8px 24px rgba(2, 6, 23, 0.35);
    }
    .kpi-label {
        color: #cbd5e1;
        font-size: 0.86rem;
        margin-bottom: 0.2rem;
    }
    .kpi-value {
        color: #f8fafc;
        font-size: 1.6rem;
        font-weight: 700;
        line-height: 1.1;
        margin-bottom: 0.2rem;
    }
    .kpi-footnote {
        color: #94a3b8;
        font-size: 0.78rem;
    }
    .section-title {
        color: #e2e8f0;
        font-weight: 600;
        margin: 0.1rem 0 0.7rem 0;
        font-size: 1.2rem;
    }
    .stSelectbox label {
        color: #e2e8f0;
    }
    [data-testid="stMetric"] {
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 14px;
        padding: 0.6rem 0.8rem;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.82), rgba(15, 23, 42, 0.88));
    }
    [data-testid="stMetricLabel"] p {
        color: #dbeafe !important;
    }
    [data-testid="stMetricValue"] {
        color: #f8fafc !important;
    }
    [data-testid="stMetricDelta"] {
        color: #bae6fd !important;
    }
    .kpi-row-spacer {
        height: 0.9rem;
    }
    .ops-risk-card {
        border: 1px solid rgba(148, 163, 184, 0.25);
        border-radius: 14px;
        padding: 0.85rem 0.9rem;
        margin-top: 0.65rem;
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.82), rgba(15, 23, 42, 0.88));
    }
    .ops-risk-title {
        color: #dbeafe;
        font-size: 0.86rem;
        margin-bottom: 0.3rem;
    }
    .ops-risk-value {
        color: #f8fafc;
        font-weight: 700;
        font-size: 1.3rem;
        line-height: 1.1;
        margin-bottom: 0.5rem;
    }
    .ops-risk-track {
        width: 100%;
        height: 10px;
        border-radius: 999px;
        background: rgba(148, 163, 184, 0.25);
        overflow: hidden;
    }
    .ops-risk-fill {
        height: 100%;
        border-radius: 999px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero-wrap">
        <h1 class="hero-title" style="color:#f8fafc;">📞 Telecom CDR Executive Command Center</h1>
        <p class="hero-subtitle" style="color:#dbeafe;">Production-grade visibility into traffic, revenue, and network health.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

components.html(
    """
    <div id="live-status" style="font-family: Inter, Segoe UI, sans-serif; color: #cbd5e1; font-size: 13px;">
        Refreshing telemetry timestamp...
    </div>
    <script>
      const label = document.getElementById("live-status");
      function tick() {
        const now = new Date();
        label.textContent = "Live telemetry snapshot • " + now.toLocaleString();
      }
      tick();
      setInterval(tick, 1000);
    </script>
    """,
    height=32,
)

totp_passcode = os.getenv("SNOWFLAKE_TOTP_PASSCODE", "").strip()
if not totp_passcode:
    totp_passcode = st.sidebar.text_input("Snowflake TOTP Passcode", type="password").strip()
    if not totp_passcode:
        st.info("Enter your Snowflake TOTP passcode in the sidebar to connect.")
        st.stop()

# -----------------------------
# CONNECTION
# -----------------------------
@st.cache_resource
def get_connection(passcode):
    connection_params = {
        "user": os.getenv("SNOWFLAKE_USER"),
        "password": os.getenv("SNOWFLAKE_PASSWORD"),
        "account": os.getenv("SNOWFLAKE_ACCOUNT"),
        "warehouse": os.getenv("SNOWFLAKE_WAREHOUSE"),
        "database": os.getenv("SNOWFLAKE_DATABASE"),
        "schema": os.getenv("SNOWFLAKE_SCHEMA")
    }

    if passcode:
        connection_params["authenticator"] = "username_password_mfa"
        connection_params["passcode"] = passcode

    return snowflake.connector.connect(
        **connection_params
    )

conn = get_connection(totp_passcode)

def run_query(query, params=None):
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        return cursor.fetch_pandas_all()
    finally:
        cursor.close()


def render_kpi_card(column, title, value, footnote):
    column.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{title}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-footnote">{footnote}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_chart(figure, title):
    figure.update_layout(
        title=title,
        title_x=0.02,
        template="plotly_white",
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e2e8f0"),
        title_font=dict(size=16, color="#f8fafc"),
        margin=dict(l=10, r=10, t=48, b=10),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#e2e8f0")),
    )
    return figure


def fmt_minutes(value):
    return f"{value:,.0f} min"


PALETTE = {
    "primary": "#38bdf8",
    "secondary": "#14b8a6",
    "accent": "#60a5fa",
    "success": "#34d399",
    "warning": "#fbbf24",
    "danger": "#fb7185",
    "muted": "#94a3b8",
}

STATUS_COLORS = {
    "completed": PALETTE["success"],
    "failed": PALETTE["danger"],
}

regions = run_query("SELECT DISTINCT region FROM DIM_TOWER ORDER BY region")
region_list = ["All"] + regions["REGION"].tolist()

st.sidebar.markdown("### 🎛️ Controls")
selected_region = st.sidebar.selectbox("Region", region_list)

region_filter = ""
region_params = ()
if selected_region != "All":
    region_filter = " WHERE T.region = %s "
    region_params = (selected_region,)

st.markdown('<div class="section-title">📊 Key Performance Indicators</div>', unsafe_allow_html=True)

kpi_data = run_query(
    f"""
    SELECT
        COUNT(*) AS total_calls,
        COUNT_IF(F.status='completed') AS completed_calls,
        COUNT_IF(F.status='failed') AS failed_calls,
        COALESCE(SUM(F.call_cost), 0) AS revenue,
        COALESCE(AVG(F.call_cost), 0) AS avg_call_cost,
        COALESCE(AVG(F.call_duration), 0) AS avg_duration_sec,
        COALESCE(SUM(F.call_duration) / 60.0, 0) AS total_minutes,
        COUNT(DISTINCT F.caller_key) AS unique_callers,
        COUNT(DISTINCT F.receiver_key) AS unique_receivers,
        COALESCE(SUM(F.call_cost) / NULLIF(COUNT(DISTINCT F.caller_key), 0), 0) AS arpu,
        COALESCE((COUNT_IF(F.status='completed') * 100.0) / NULLIF(COUNT(*), 0), 0) AS completion_rate,
        COALESCE((COUNT_IF(F.status='failed') * 100.0) / NULLIF(COUNT(*), 0), 0) AS failure_rate
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    """,
    region_params,
)

total_calls = int(kpi_data["TOTAL_CALLS"][0])
completed_calls = int(kpi_data["COMPLETED_CALLS"][0])
failed_calls = int(kpi_data["FAILED_CALLS"][0])
total_revenue = float(kpi_data["REVENUE"][0])
avg_call_cost = float(kpi_data["AVG_CALL_COST"][0])
avg_duration_sec = float(kpi_data["AVG_DURATION_SEC"][0])
total_minutes = float(kpi_data["TOTAL_MINUTES"][0])
unique_callers = int(kpi_data["UNIQUE_CALLERS"][0])
unique_receivers = int(kpi_data["UNIQUE_RECEIVERS"][0])
arpu = float(kpi_data["ARPU"][0])
completion_rate = float(kpi_data["COMPLETION_RATE"][0])
failure_rate = float(kpi_data["FAILURE_RATE"][0])

col1, col2, col3, col4 = st.columns(4)
render_kpi_card(col1, "📞 Total Calls", f"{total_calls:,}", "Across current filter context")
render_kpi_card(col2, "✅ Completed Calls", f"{completed_calls:,}", f"Completion rate: {completion_rate:.2f}%")
render_kpi_card(col3, "❌ Failed Calls", f"{failed_calls:,}", f"Failure rate: {failure_rate:.2f}%")
render_kpi_card(col4, "💰 Total Revenue", f"${total_revenue:,.2f}", "Aggregated billable value")

st.markdown('<div class="kpi-row-spacer"></div>', unsafe_allow_html=True)

col5, col6, col7, col8 = st.columns(4)
render_kpi_card(col5, "👤 ARPU", f"${arpu:,.2f}", "Avg revenue per unique caller")
render_kpi_card(col6, "💳 Avg Call Cost", f"${avg_call_cost:,.2f}", "Per call billing average")
render_kpi_card(col7, "⏱️ Avg Duration", f"{avg_duration_sec:,.0f}s", "Average call duration")
render_kpi_card(col8, "🕒 Total Usage", fmt_minutes(total_minutes), f"Callers: {unique_callers:,} | Receivers: {unique_receivers:,}")

st.markdown("<br>", unsafe_allow_html=True)

st.markdown('<div class="section-title">📈 Traffic Trends</div>', unsafe_allow_html=True)

left_col, right_col = st.columns([2.0, 1.0])

with left_col:
    hourly = run_query(
        f"""
        SELECT TM.hour, COUNT(*) AS total_calls
        FROM FACT_CDR F
        JOIN DIM_TIME TM ON F.time_key = TM.time_key
        JOIN DIM_TOWER T ON F.tower_key = T.tower_key
        {region_filter}
        GROUP BY TM.hour
        ORDER BY TM.hour
        """,
        region_params,
    )

    fig_hour = px.line(
        hourly,
        x="HOUR",
        y="TOTAL_CALLS",
        markers=True,
        color_discrete_sequence=[PALETTE["primary"]],
    )
    fig_hour.update_traces(line=dict(width=3), marker=dict(size=7))
    fig_hour.update_xaxes(title="Hour of Day")
    fig_hour.update_yaxes(title="Call Volume", gridcolor="rgba(148, 163, 184, 0.2)")
    st.plotly_chart(style_chart(fig_hour, "Hourly Call Distribution"), use_container_width=True)

with right_col:
    st.markdown('<div class="section-title">🚦 Ops Snapshot</div>', unsafe_allow_html=True)
    peak = hourly.sort_values("TOTAL_CALLS", ascending=False).iloc[0]
    st.metric("Peak Traffic Hour", f"{int(peak['HOUR']):02d}:00")
    st.metric("Calls in Peak Hour", f"{int(peak['TOTAL_CALLS']):,}")
    st.metric("Unique Callers", f"{unique_callers:,}")
    st.metric("Unique Receivers", f"{unique_receivers:,}")

    if failure_rate <= 2:
        risk_color = "#10b981"
        risk_label = "Low risk"
    elif failure_rate <= 5:
        risk_color = "#fcd34d"
        risk_label = "Moderate risk"
    else:
        risk_color = "#fb7185"
        risk_label = "High risk"

    st.markdown(
        f"""
        <div class="ops-risk-card">
            <div class="ops-risk-title">Failure Risk Gauge</div>
            <div class="ops-risk-value">{failure_rate:.2f}%</div>
            <div class="ops-risk-track">
                <div class="ops-risk-fill" style="width:{min(max(failure_rate, 0), 100):.2f}%; background:{risk_color};"></div>
            </div>
            <div class="kpi-footnote" style="margin-top:0.45rem;">{risk_label} based on failed call share</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

daily_trend = run_query(
    f"""
    SELECT
        TM.date,
        COUNT(*) AS total_calls,
        COALESCE(SUM(F.call_cost), 0) AS revenue,
        COALESCE(AVG(F.call_duration), 0) AS avg_duration
    FROM FACT_CDR F
    JOIN DIM_TIME TM ON F.time_key = TM.time_key
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    GROUP BY TM.date
    ORDER BY TM.date
    """,
    region_params,
)

fig_daily = go.Figure()
fig_daily.add_trace(
    go.Bar(
        x=daily_trend["DATE"],
        y=daily_trend["TOTAL_CALLS"],
        name="Daily Calls",
        marker_color=PALETTE["accent"],
        opacity=0.7,
    )
)
fig_daily.add_trace(
    go.Scatter(
        x=daily_trend["DATE"],
        y=daily_trend["REVENUE"],
        name="Daily Revenue",
        mode="lines+markers",
        line=dict(color=PALETTE["secondary"], width=3),
        yaxis="y2",
    )
)
fig_daily.update_layout(
    yaxis=dict(title="Calls", gridcolor="rgba(148, 163, 184, 0.2)"),
    yaxis2=dict(title="Revenue", overlaying="y", side="right"),
    xaxis=dict(title="Date"),
)
st.plotly_chart(style_chart(fig_daily, "Daily Calls vs Revenue Trend"), use_container_width=True)

region_revenue = run_query(f"""
SELECT T.region, SUM(F.call_cost) AS revenue
FROM FACT_CDR F
JOIN DIM_TOWER T ON F.tower_key = T.tower_key
{region_filter}
GROUP BY T.region
""", region_params)

region_quality = run_query(
    f"""
    SELECT
        T.region,
        COUNT_IF(F.status='completed') AS completed_calls,
        COUNT_IF(F.status='failed') AS failed_calls,
        COALESCE(SUM(F.call_cost), 0) AS revenue
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    GROUP BY T.region
    ORDER BY revenue DESC
    """,
    region_params,
)

fig_region = px.pie(region_revenue,
                    names="REGION",
                    values="REVENUE",
                    hole=0.4,
                    color_discrete_sequence=["#67e8f9", "#5eead4", "#86efac", "#7dd3fc", "#a5f3fc"])

top_callers = run_query(
    f"""
    SELECT F.caller_key, SUM(F.call_cost) AS revenue
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    GROUP BY F.caller_key
    ORDER BY revenue DESC
    LIMIT 5
    """,
    region_params,
)

fig_top = px.bar(
    top_callers,
    x="CALLER_KEY",
    y="REVENUE",
    text_auto=".2s",
    color="REVENUE",
    color_continuous_scale=[[0, "#a5f3fc"], [1, "#14b8a6"]],
)
fig_top.update_xaxes(type="category", title="Caller Key")
fig_top.update_yaxes(title="Revenue", gridcolor="rgba(148, 163, 184, 0.2)")

colC, colD = st.columns(2)
colC.markdown('<div class="section-title">💰 Revenue Mix by Region</div>', unsafe_allow_html=True)
colC.plotly_chart(style_chart(fig_region, "Region Contribution to Revenue"), use_container_width=True)

colD.markdown('<div class="section-title">🏆 Top 5 Revenue Customers</div>', unsafe_allow_html=True)
colD.plotly_chart(style_chart(fig_top, "Highest Revenue Contributors"), use_container_width=True)

st.markdown('<div class="section-title">🌍 Regional Quality Overview</div>', unsafe_allow_html=True)
fig_region_quality = go.Figure()
fig_region_quality.add_trace(
    go.Bar(
        x=region_quality["REGION"],
        y=region_quality["COMPLETED_CALLS"],
        name="Completed",
        marker_color=PALETTE["success"],
    )
)
fig_region_quality.add_trace(
    go.Bar(
        x=region_quality["REGION"],
        y=region_quality["FAILED_CALLS"],
        name="Failed",
        marker_color=PALETTE["danger"],
    )
)
fig_region_quality.update_layout(
    barmode="stack",
    xaxis=dict(title="Region"),
    yaxis=dict(title="Call Count", gridcolor="rgba(148, 163, 184, 0.2)"),
)
st.plotly_chart(style_chart(fig_region_quality, "Completed vs Failed Calls by Region"), use_container_width=True)

quality = run_query(
    f"""
    SELECT F.status, COUNT(*) AS count
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    GROUP BY F.status
    """,
    region_params,
)

fig_quality = px.bar(quality,
                     x="STATUS",
                     y="COUNT",
                     color="STATUS",
                     color_discrete_map=STATUS_COLORS)
fig_quality.update_yaxes(gridcolor="rgba(148, 163, 184, 0.2)")

st.markdown('<div class="section-title">⚠️ Network Quality Distribution</div>', unsafe_allow_html=True)
st.plotly_chart(style_chart(fig_quality, "Call Success vs Failure"), use_container_width=True)

hourly_status = run_query(
    f"""
    SELECT TM.hour, F.status, COUNT(*) AS total_calls
    FROM FACT_CDR F
    JOIN DIM_TIME TM ON F.time_key = TM.time_key
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    GROUP BY TM.hour, F.status
    ORDER BY TM.hour
    """,
    region_params,
)

fig_hourly_status = px.area(
    hourly_status,
    x="HOUR",
    y="TOTAL_CALLS",
    color="STATUS",
    color_discrete_map=STATUS_COLORS,
)
fig_hourly_status.update_xaxes(title="Hour of Day")
fig_hourly_status.update_yaxes(title="Call Count", gridcolor="rgba(148, 163, 184, 0.2)")
st.plotly_chart(style_chart(fig_hourly_status, "Status Trend by Hour"), use_container_width=True)

duration_distribution = run_query(
    f"""
    SELECT F.call_duration, F.status
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    QUALIFY ROW_NUMBER() OVER (ORDER BY RANDOM()) <= 50000
    """,
    region_params,
)

cost_duration_sample = run_query(
    f"""
    SELECT F.call_duration, F.call_cost, F.status
    FROM FACT_CDR F
    JOIN DIM_TOWER T ON F.tower_key = T.tower_key
    {region_filter}
    QUALIFY ROW_NUMBER() OVER (ORDER BY RANDOM()) <= 5000
    """,
    region_params,
)

colE, colF = st.columns(2)
fig_duration = px.histogram(
    duration_distribution,
    x="CALL_DURATION",
    nbins=40,
    color="STATUS",
    color_discrete_map=STATUS_COLORS,
    opacity=0.8,
)
fig_duration.update_xaxes(title="Call Duration (seconds)")
fig_duration.update_yaxes(title="Frequency", gridcolor="rgba(148, 163, 184, 0.2)")
colE.markdown('<div class="section-title">📶 Call Duration Distribution</div>', unsafe_allow_html=True)
colE.plotly_chart(style_chart(fig_duration, "Duration Spread by Status"), use_container_width=True)

fig_scatter = px.scatter(
    cost_duration_sample,
    x="CALL_DURATION",
    y="CALL_COST",
    color="STATUS",
    color_discrete_map=STATUS_COLORS,
    opacity=0.55,
)
fig_scatter.update_xaxes(title="Duration (seconds)")
fig_scatter.update_yaxes(title="Cost", gridcolor="rgba(148, 163, 184, 0.2)")
colF.markdown('<div class="section-title">🔎 Cost vs Duration Behavior</div>', unsafe_allow_html=True)
colF.plotly_chart(style_chart(fig_scatter, "Cost Pattern by Call Status"), use_container_width=True)

st.success("Executive Dashboard Loaded Successfully 🚀")