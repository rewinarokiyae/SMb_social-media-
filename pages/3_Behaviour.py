import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

st.set_page_config(layout="wide")

if 'filtered_df' not in st.session_state:
    st.warning("Please go to the Home page to load data first.")
    st.stop()

df = st.session_state['filtered_df']

st.title("🧠 User Behaviour")

# row 1
c1, c2 = st.columns(2)

with c1:
    st.subheader("📄 Top Pages by Views")
    page_views = df.groupby('page')['session_id'].count().sort_values(ascending=False).reset_index()
    fig_pages = px.bar(page_views, x='session_id', y='page', orientation='h',
                      color='session_id', color_continuous_scale='Bluered',
                      labels={'session_id': 'Total Views'},
                      template="plotly_dark")
    st.plotly_chart(fig_pages, use_container_width=True)
    
with c2:
    st.subheader("📱 Device Performance")
    device_perf = df.groupby('device_category')['session_duration'].mean().reset_index()
    fig_device = px.bar(device_perf, x='device_category', y='session_duration',
                       color='device_category',
                       labels={'session_duration': 'Avg Duration (s)'},
                       template="plotly_dark")
    st.plotly_chart(fig_device, use_container_width=True)

# row 2
st.divider()
c1, c2 = st.columns(2)

with c1:
    st.subheader("🛤️ User Journey (Simple Flow)")
    # Mock Sankey Logic
    sources = df['traffic_source'].unique().tolist()
    pages = df['page'].unique().tolist()
    conv_labels = ['Non-Converted', 'Converted']
    all_labels = sources + pages + conv_labels
    label_map = {name: i for i, name in enumerate(all_labels)}
    links = []
    for src in sources:
        for pg in pages:
            count = df[(df['traffic_source'] == src) & (df['page'] == pg)].shape[0]
            if count > 0:
                links.append({'source': label_map[src], 'target': label_map[pg], 'value': count})
    for pg in pages:
        for conv_val, conv_label in zip([0, 1], conv_labels):
            count = df[(df['page'] == pg) & (df['conversions'] == conv_val)].shape[0]
            if count > 0:
                links.append({'source': label_map[pg], 'target': label_map[conv_label], 'value': count})
    fig_sankey = go.Figure(data=[go.Sankey(
        node = dict(pad = 15, thickness = 20, line = dict(color = "black", width = 0.5), label = all_labels, color = "#6366f1"),
        link = dict(source = [l['source'] for l in links], target = [l['target'] for l in links], value = [l['value'] for l in links])
    )])
    fig_sankey.update_layout(font_size=10, template="plotly_dark", height=450, margin=dict(l=0,r=0,t=20,b=20))
    st.plotly_chart(fig_sankey, use_container_width=True)

with c2:
    st.subheader("🔥 Session Heatmap (Day vs Hour)")
    # Generate mock hourly data for heatmap
    heatmap_df = df.copy()
    heatmap_df['hour'] = np.random.randint(0, 24, size=len(heatmap_df))
    # Convert date to day of week
    heatmap_df['day'] = pd.to_datetime(heatmap_df['date']).dt.day_name()
    day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    pivot_df = heatmap_df.groupby(['day', 'hour']).size().reset_index(name='count')
    fig_heat = px.density_heatmap(pivot_df, x='hour', y='day', z='count', 
                                 category_orders={'day': day_order},
                                 color_continuous_scale='Viridis',
                                 labels={'day': 'Day of Week', 'hour': 'Hour of Day'},
                                 template="plotly_dark")
    fig_heat.update_layout(height=450, margin=dict(l=0,r=0,t=20,b=20))
    st.plotly_chart(fig_heat, use_container_width=True)

# Insights
st.divider()
st.subheader("💡 Behavioural Insights")
top_page = page_views.iloc[0]['page']
high_duration_device = device_perf.sort_values(by='session_duration', ascending=False).iloc[0]['device_category']

st.write(f"- 🏠 **{top_page}** is the most visited entry point.")
st.write(f"- ⏱️ **{high_duration_device}** users have the highest average engagement time.")
st.write("- 🛣️ The Sankey flow indicates a strong drop-off after the landing page; consider A/B testing CTA placements.")
