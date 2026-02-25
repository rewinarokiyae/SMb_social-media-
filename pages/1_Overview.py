import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(layout="wide")

# Custom Styles
st.markdown("""
<style>
    .metric-card {
        background-color: #1a1c24;
        padding: 15px;
        border-radius: 8px;
        border-left: 5px solid #6366f1;
    }
</style>
""", unsafe_allow_html=True)

if 'filtered_df' not in st.session_state:
    st.warning("Please go to the Home page to load data first.")
    st.stop()

df = st.session_state['filtered_df']
full_df = st.session_state['full_df']

st.title("📈 Performance Overview")

# KPI Logic
total_users = df['user_id'].nunique()
total_sessions = df['session_id'].nunique()
conversions = df['conversions'].sum()
engagement_rate = (df[df['session_duration'] > 60].shape[0] / total_sessions * 100) if total_sessions > 0 else 0
conv_rate = (conversions / total_sessions * 100) if total_sessions > 0 else 0
avg_duration = df['session_duration'].mean()

# Delta Logic
def get_delta_val(current, type='users'):
    if not st.session_state.get('comparison_active') or st.session_state.get('prev_df') is None:
        return None
    prev_df = st.session_state['prev_df']
    if type == 'users': prev_val = prev_df['user_id'].nunique()
    elif type == 'sessions': prev_val = prev_df['session_id'].nunique()
    elif type == 'conversions': prev_val = prev_df['conversions'].sum()
    elif type == 'eng_rate': 
        p_sess = prev_df['session_id'].nunique()
        prev_val = (prev_df[prev_df['session_duration'] > 60].shape[0] / p_sess * 100) if p_sess > 0 else 0
    elif type == 'conv_rate':
        p_sess = prev_df['session_id'].nunique()
        prev_val = (prev_df['conversions'].sum() / p_sess * 100) if p_sess > 0 else 0
    elif type == 'duration': prev_val = prev_df['session_duration'].mean()
    else: prev_val = 0
    
    if prev_val == 0: return "0%"
    delta = ((current - prev_val) / prev_val) * 100
    return f"{delta:+.1f}%"

m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric("Users", f"{total_users:,}", get_delta_val(total_users, 'users'))
m2.metric("Sessions", f"{total_sessions:,}", get_delta_val(total_sessions, 'sessions'))
m3.metric("Conversions", f"{conversions:,}", get_delta_val(conversions, 'conversions'))
m4.metric("Engag. Rate", f"{engagement_rate:.1f}%", get_delta_val(engagement_rate, 'eng_rate'))
m5.metric("Conv. Rate", f"{conv_rate:.2f}%", get_delta_val(conv_rate, 'conv_rate'))
m6.metric("Avg Duration", f"{int(avg_duration)}s", get_delta_val(avg_duration, 'duration'))

# Visuals
c1, c2 = st.columns([2, 1])

with c1:
    st.subheader("🗓️ Users & Conversions Trend")
    trend_data = df.groupby('date').agg({'user_id': 'nunique', 'conversions': 'sum'}).reset_index()
    fig = px.line(trend_data, x='date', y=['user_id', 'conversions'], 
                  labels={'value': 'Count', 'variable': 'Metric'},
                  color_discrete_sequence=['#6366f1', '#10b981'],
                  template="plotly_dark")
    fig.update_layout(height=400, margin=dict(l=20, r=20, t=20, b=20))
    st.plotly_chart(fig, use_container_width=True)

with c2:
    st.subheader("🎯 Engagement Gauge")
    fig_gauge = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = engagement_rate,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Rate (%)"},
        gauge = {
            'axis': {'range': [None, 100]},
            'bar': {'color': "#8b5cf6"},
            'steps': [
                {'range': [0, 50], 'color': "#1a1c24"},
                {'range': [50, 80], 'color': "#374151"},
                {'range': [80, 100], 'color': "#4b5563"}]
        }
    ))
    fig_gauge.update_layout(template="plotly_dark", height=400)
    st.plotly_chart(fig_gauge, use_container_width=True)

# Insights
st.divider()
st.subheader("💡 Intelligent Insights")
insight_col = st.container()
with insight_col:
    top_source = df.groupby('traffic_source')['conversions'].sum().idxmax()
    top_device = df.groupby('device_category')['user_id'].nunique().idxmax()
    
    st.write(f"- 🚀 **{top_source}** is your strongest conversion channel in the selected period.")
    st.write(f"- 📱 **{top_device}** represents the largest segment of your audience.")
    if conv_rate > 3.0:
        st.write("- ✅ Overall conversion rate is currently within the high-performance benchmark (>3%).")
    else:
        st.write("- ⚠️ Conversion rate is below the 3% target. Consider optimizing checkout flows for Mobile.")

# Footer
st.markdown("<div style='text-align: center; color: #555e6f; padding: 20px;'>Social Media Analytics Dashboard | Overview Page</div>", unsafe_allow_html=True)
