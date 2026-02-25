import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(layout="wide")

if 'filtered_df' not in st.session_state:
    st.warning("Please go to the Home page to load data first.")
    st.stop()

df = st.session_state['filtered_df']

st.title("💰 Conversion & ROI")

# row 1
c1, c2 = st.columns(2)

with c1:
    st.subheader("🏆 Conversions by Channel")
    conv_data = df.groupby('traffic_source')['conversions'].sum().sort_values(ascending=False).reset_index()
    fig_conv = px.bar(conv_data, x='conversions', y='traffic_source', orientation='h',
                     color='conversions', color_continuous_scale='Greens',
                     template="plotly_dark")
    st.plotly_chart(fig_conv, use_container_width=True)

with c2:
    st.subheader("📉 Conversion Rate Trend")
    conv_trend = df.groupby('date').agg({'conversions': 'sum', 'session_id': 'nunique'}).reset_index()
    conv_trend['rate'] = (conv_trend['conversions'] / conv_trend['session_id'] * 100)
    fig_trend = px.line(conv_trend, x='date', y='rate', 
                       line_shape='spline', render_mode='svg',
                       template="plotly_dark", color_discrete_sequence=['#10b981'])
    st.plotly_chart(fig_trend, use_container_width=True)

# Funnel
st.divider()
st.subheader("🌪️ Conversion Funnel")

total_sessions = df.shape[0]
engaged_sessions = df[df['session_duration'] > 30].shape[0]
converted_sessions = df[df['conversions'] == 1].shape[0]

funnel_data = dict(
    number=[total_sessions, engaged_sessions, converted_sessions],
    stage=["Total Sessions", "Engaged (>30s)", "Conversions"]
)

fig_funnel = px.funnel(funnel_data, x='number', y='stage', color_discrete_sequence=['#6366f1'])
fig_funnel.update_layout(template="plotly_dark")
st.plotly_chart(fig_funnel, use_container_width=True)

# row 3
st.subheader("📱 Conversion Rate by Device")
device_conv = df.groupby('device_category').agg({'conversions': 'sum', 'session_id': 'nunique'}).reset_index()
device_conv['rate'] = (device_conv['conversions'] / device_conv['session_id'] * 100)
fig_device_conv = px.bar(device_conv, x='device_category', y='rate', color='rate',
                        color_continuous_scale='Emrld', template="plotly_dark")
st.plotly_chart(fig_device_conv, use_container_width=True)

# Insights
st.divider()
st.subheader("💡 Conversion Insights")
top_conv_source = conv_data.iloc[0]['traffic_source']
best_device = device_conv.sort_values(by='rate', ascending=False).iloc[0]['device_category']

st.write(f"- 💵 **{top_conv_source}** provides the highest volume of conversions.")
st.write(f"- 📈 **{best_device}** has the most efficient conversion rate.")
st.write(f"- 🔍 Funnel analysis shows a **{ (engaged_sessions/total_sessions*100):.1f}%** engagement-to-session ratio.")
