import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, date, timedelta

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Executive Social Media Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS ---
st.markdown("""
<style>
    .main {
        background-color: #0e1117;
    }
    [data-testid="stMetricValue"] {
        font-size: 28px;
        color: #00d4ff;
    }
    .stMetricDelta {
        font-size: 14px;
    }
    .header-style {
        font-size: 24px;
        font-weight: bold;
        color: #f0f2f6;
        padding-bottom: 15px;
        border-bottom: 2px solid #3d4455;
        margin-bottom: 25px;
    }
    .card {
        background-color: #1e2130;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.3);
    }
    .footer {
        position: fixed;
        left: 0;
        bottom: 0;
        width: 100%;
        background-color: #0e1117;
        color: #555e6f;
        text-align: center;
        padding: 10px;
        font-size: 12px;
        z-index: 100;
    }
</style>
""", unsafe_allow_html=True)

# --- LOAD DATA ---
@st.cache_data
def load_data():
    df = pd.read_csv('social_media_data.csv')
    df['date'] = pd.to_datetime(df['date']).dt.date
    return df

try:
    with st.spinner("🚀 Initializing Premium Analytics Engine..."):
        df = load_data()
except FileNotFoundError:
    st.error("Data file not found. Please run data_generator.py first.")
    st.stop()

# --- SIDEBAR ---
st.sidebar.image("https://www.gstatic.com/images/branding/product/2x/analytics_48dp.png", width=50)
st.sidebar.title("Dashboard Controls")

# Date Filter
min_date = df['date'].min()
max_date = df['date'].max()

st.sidebar.subheader("📅 Date Range")
date_range = st.sidebar.date_input(
    "Select Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Source Filter
sources = ["All"] + sorted(df['traffic_source'].unique().tolist())
st.sidebar.subheader("🌐 Traffic Source")
selected_sources = st.sidebar.multiselect("Select Sources", sources, default="All")

# Device Filter
devices = ["All"] + sorted(df['device_category'].unique().tolist())
st.sidebar.subheader("📱 Device Category")
selected_device = st.sidebar.selectbox("Select Device", devices)

# Comparison Mode
st.sidebar.subheader("⚖️ Comparison Mode")
comparison_mode = st.sidebar.checkbox("Compare with Previous Period")

# Reset Button
if st.sidebar.button("🔄 Reset Filters"):
    st.rerun()

# --- FILTER LOGIC ---
mask = pd.Series([True] * len(df))

if len(date_range) == 2:
    start_date, end_date = date_range
    mask &= (df['date'] >= start_date) & (df['date'] <= end_date)
    
    # Logic for Previous Period
    if comparison_mode:
        period_days = (end_date - start_date).days + 1
        prev_start = start_date - timedelta(days=period_days)
        prev_end = start_date - timedelta(days=1)
        prev_mask = (df['date'] >= prev_start) & (df['date'] <= prev_end)
        if "All" not in selected_sources and selected_sources:
            prev_mask &= df['traffic_source'].isin(selected_sources)
        if selected_device != "All":
            prev_mask &= df['device_category'] == selected_device
        st.session_state['prev_df'] = df[prev_mask]
    else:
        st.session_state['prev_df'] = None

if "All" not in selected_sources and selected_sources:
    mask &= df['traffic_source'].isin(selected_sources)

if selected_device != "All":
    mask &= df['device_category'] == selected_device

filtered_df = df[mask]
st.session_state['filtered_df'] = filtered_df
st.session_state['full_df'] = df
st.session_state['comparison_active'] = comparison_mode

# CSV Export (In Sidebar but called after filtered_df is ready)
st.sidebar.subheader("💾 Data Export")
csv_data = filtered_df.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="Download Current View as CSV",
    data=csv_data,
    file_name='filtered_social_media_data.csv',
    mime='text/csv',
)

# --- MAIN LANDING ---
st.title("🚀 Social Media Executive Dashboard")
st.markdown("""
<div class='card'>
    Welcome back, <b>Executive User</b>. Your analytics engine is ready. 
    Select a page from the sidebar to view specific insights or use the overview below for a quick pulse check.
</div>
""", unsafe_allow_html=True)
st.write("")

# Quick KPI Summary on Home
col1, col2, col3, col4 = st.columns(4)

total_users = filtered_df['user_id'].nunique()
total_sessions = filtered_df['session_id'].nunique()
conversions = filtered_df['conversions'].sum()
conv_rate = (conversions / total_sessions) * 100 if total_sessions > 0 else 0

# Calculated Delta if comparison is on
def get_delta(current_val, metric_type='count'):
    if not comparison_mode or st.session_state['prev_df'] is None:
        return None
    
    prev_df = st.session_state['prev_df']
    if metric_type == 'users':
        prev_val = prev_df['user_id'].nunique()
    elif metric_type == 'sessions':
        prev_val = prev_df['session_id'].nunique()
    elif metric_type == 'conversions':
        prev_val = prev_df['conversions'].sum()
    elif metric_type == 'rate':
        prev_sess = prev_df['session_id'].nunique()
        prev_val = (prev_df['conversions'].sum() / prev_sess * 100) if prev_sess > 0 else 0
    else:
        prev_val = 0
        
    if prev_val == 0: return "0%"
    delta = ((current_val - prev_val) / prev_val) * 100
    return f"{delta:+.1f}%"

with col1:
    st.metric("Total Users", f"{total_users:,}", get_delta(total_users, 'users'))
with col2:
    st.metric("Sessions", f"{total_sessions:,}", get_delta(total_sessions, 'sessions'))
with col3:
    st.metric("Conversions", f"{conversions:,}", get_delta(conversions, 'conversions'))
with col4:
    st.metric("Conv. Rate", f"{conv_rate:.2f}%", get_delta(conv_rate, 'rate'))

st.info("💡 **Pro-Tip:** Check the **Traffic Analysis** page for source-specific deep dives or **Conversion** for ROI tracking.")

# Footer
st.markdown("""
<div class="footer">
    Social Media Analytics Dashboard v1.0 | Developed by Antigravity | Built with Streamlit & Plotly
</div>
""", unsafe_allow_html=True)
