import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(layout="wide")

if 'filtered_df' not in st.session_state:
    st.warning("Please go to the Home page to load data first.")
    st.stop()

df = st.session_state['filtered_df']

st.title("🚥 Traffic Analysis")

# row 1
c1, c2 = st.columns(2)

with c1:
    st.subheader("📊 Users by Source/Medium")
    source_data = df.groupby('source_medium')['user_id'].nunique().sort_values(ascending=False).reset_index()
    fig_source = px.bar(source_data, x='user_id', y='source_medium', orientation='h',
                       color='user_id', color_continuous_scale='Viridis',
                       labels={'user_id': 'Unique Users', 'source_medium': 'Source/Medium'},
                       template="plotly_dark")
    fig_source.update_layout(height=400)
    st.plotly_chart(fig_source, use_container_width=True)

with c2:
    st.subheader("🍩 New vs Returning Users")
    user_type = df.groupby('new_user')['user_id'].nunique().reset_index()
    user_type['type'] = user_type['new_user'].map({True: 'New User', False: 'Returning'})
    fig_donut = px.pie(user_type, values='user_id', names='type', hole=0.5,
                      color_discrete_sequence=['#4f46e5', '#10b981'],
                      template="plotly_dark")
    st.plotly_chart(fig_donut, use_container_width=True)

# row 2
st.divider()
st.subheader("📈 Sessions Trend by Traffic Source")
trend_source = df.groupby(['date', 'traffic_source'])['session_id'].nunique().reset_index()
fig_line = px.line(trend_source, x='date', y='session_id', color='traffic_source',
                  labels={'session_id': 'Sessions'},
                  template="plotly_dark")
st.plotly_chart(fig_line, use_container_width=True)

# row 3
st.subheader("🌍 Top Countries")
country_data = df.groupby('country')['user_id'].nunique().sort_values(ascending=False).head(10).reset_index()
fig_country = px.bar(country_data, x='user_id', y='country', orientation='h',
                    color='user_id', color_continuous_scale='Magma',
                    template="plotly_dark")
st.plotly_chart(fig_country, use_container_width=True)

# Insights
st.divider()
st.subheader("💡 Traffic Insights")
top_country = country_data.iloc[0]['country']
top_sm = source_data.iloc[0]['source_medium']

st.write(f"- 🏆 **{top_sm}** is the primary driver of traffic in your current selection.")
st.write(f"- 📍 **{top_country}** is your most active geographic market.")
st.write(f"- 🔄 Returning users make up **{ (df[df['new_user']==False].shape[0]/df.shape[0]*100):.1f}%** of total sessions.")
