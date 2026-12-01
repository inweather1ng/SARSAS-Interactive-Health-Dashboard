
import matplotlib.dates as mdates
import matplotlib
import pandas as pd
import streamlit.components.v1 as components
import streamlit as st
import matplotlib.pyplot as plt
import io
from reportlab.lib.pagesizes import letter
from reportlab.platypus import Image, SimpleDocTemplate, Spacer, Paragraph, Table,TableStyle
from reportlab.lib import colors
import seaborn as sns
import folium
from streamlit_folium import st_folium
import time
from reportlab.lib.styles import getSampleStyleSheet
import plotly.express as px
import smtplib
from email.message import EmailMessage
from profanity_check import predict,predict_prob
import streamlit.components.v1 as components
st.title("Auburn Ravine Dashboard: SARSAS data hub")
st.header("This dashboard visualizes Data for the auburn ravine to see trends for months")
master=pd.read_csv("data.csv")
master['Date']=pd.to_datetime(master['Date'])
st.markdown(
    """
<style>
/* Adjust the big number value size */
[data-testid="stMetricValue"] {
    font-size: 20px;
}
/* Adjust the label text size above the number */
[data-testid="stMetricLabel"] {
    font-size: 14px; /*  */
}
/* Adjust the delta text size below the number */
[data-testid="stMetricDelta"] {
    font-size:10px;
}
@media (min-width: 769px) {
    .st-key-mobile_nav { display: none; }
}
[data-testid="stToolbarActions"], [data-testid="stMainMenu"] { display: none !important; }
</style>
""",
    unsafe_allow_html=True,
)

def send_alerts(data):
    alert=None
    latest=data.iloc[-1]
    if latest['DO']<7 or latest['SPC']>500 or latest["Turbidity"]>10 or latest["Water Temp"]>25 or latest['PH']<6.5 or latest['PH']>8.5:
        alert=True
def censor(message):
    is_profane=predict([message])[0]
    prob = predict_prob([message])[0]
    if is_profane==1 or prob>0.8:
        return -1
    return message
tab_names=["Overview","Parameter deep dive", "Comparative analysis","Correlation analysis","PDF download","Feedback"]
if "jump_to" in st.session_state:
    st.session_state.nav=st.session_state.pop("jump_to")
selected_tab=st.sidebar.radio("Select Tab",tab_names,key="nav")
with st.container(key="mobile_nav"):
    st.radio("Select Tab",tab_names,horizontal=True,index=tab_names.index(selected_tab),key="m_nav",on_change=lambda: st.session_state.update(nav=st.session_state.m_nav))

if selected_tab == "Overview":
    for site in master['Site'].unique():
      newone=master[master['Site']==site]
      latest_row = newone.iloc[-1]
      latest_temp = latest_row["Temperature_C"]
      latest_cond = latest_row["Conductivity"]
      latest_ph = latest_row["pH"]
      latest_turbidity=latest_row["Turbidity_NTU"]
      latest_do=latest_row['Dissolved_Oxygen_ppm']
      st.header(f"Most recent data for {site} site")
      col1, col2, col3, col4,col5 = st.columns(5)
      with col1:
          do_healthy = (
                "Healthy > 7 (mg/l)"
                if latest_do >= 7
                else (
                    "Tolerable" if latest_do >= 5 and latest_do < 7 else "Stressed"
                )
            )
          color = (
            "normal"
            if latest_do >= 7
            else ("off" if latest_do >= 5 and latest_do < 7 else "inverse")
            )
          st.metric(
            label="Dissolved Oxygen",
            value=f"{latest_do} mg/L",
            delta=do_healthy,
            delta_color=color,
            )

      with col2:
          cond_healthy = (
            "Healthy <300 "
                if latest_cond <= 300
                else (
                    "Moderate(300-500)"
                    if latest_cond > 300 and latest_cond <= 500
                    else "Stressed(>500)"
                )
            )
          color2 = (
                "normal"
                if latest_cond <= 300
                else (
                    "off"
                    if latest_cond > 300 and latest_cond <= 500
                    else "inverse"
                )
            )
          st.metric(
                label="Conductivity",
                value=f"{latest_cond} µS/cm",
                delta=cond_healthy,
                delta_color=color2,
            )
      with col3:
          ph_healthy = (
                "Normal: 6.5-8.5"
                if latest_ph >= 6.5 and latest_ph<=8.5
                else (
                    "Alkali" if latest_ph >= 8.5  else "Acidic"
                )
            )
          color = (
                "normal"
                if latest_ph >= 6.5 and latest_ph<=8.5
                else "inverse"
            )
          st.metric(
                label="PH",
                value=f"{latest_ph}",
                delta=ph_healthy,
                delta_color=color,
            )
      with col4:
          t_healthy = (
                "Clear <10NTU"
                if latest_turbidity <=10
                else (
                    "Cloudy" if latest_turbidity <= 50  else "Opaque"
                )
            )
          color = (
                "normal"
                if latest_turbidity <= 10
                else ("off" if latest_turbidity <= 50  else "inverse")
            )
          st.metric(
                label="Turbidity",
                value=f"{latest_turbidity} NTU",
                delta=t_healthy,
                delta_color=color,
            )
      with col5:
          temp_healthy=(
                "Healthy For Salmon Spawning"
                if latest_temp>=0 and latest_temp<=13.5
                else("Too warm for spawning" if latest_temp<18 else "Unhealthy")
            )
          color=(
                "normal"if latest_temp>=0 and latest_temp<=13.5 else"inverse"
            )
          st.metric(
                label="Water temperature",
                value=f"{latest_temp} degrees celsius",
                delta=temp_healthy,
                delta_color=color
            )
elif selected_tab=="Parameter deep dive":
    x = st.selectbox(label="Select a site",options=master['Site'].unique(),key="deep_dive_site")
    if st.session_state.pop("scroll_to_top", False):
        components.html("""<script>
            const main = window.parent.document.querySelector('[data-testid="stMain"]');
            if (main) { main.scrollTo(0, 0); }
            window.parent.scrollTo(0, 0);
        </script>""", height=0)
    site=x
    site=master[master['Site']==site]
    site=site.copy()
    site.sort_values('Date')
        
    fig4=px.scatter(
            site,
            x=site['Date'],
            y=site['Dissolved_Oxygen_ppm'],
            labels={"Date":"Date","DO":"Dissolved_Oxygen_ppm"}
        )
    fig4.update_traces(
    marker=dict(color="#8B4513",opacity=1,size=16,symbol="circle")

        )
    fig4.update_layout(
    yaxis_range=[4,11],
    xaxis=dict(tickformat="%m/%d/%Y"),
    shapes=[
            dict(xref="paper",yref="y",x0=0,x1=1,y0=4,y1=5,fillcolor="red",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=5,y1=7,fillcolor="yellow",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=7,y1=11,fillcolor="green",opacity=0.5,layer="below",line_width=0)

        ]
        )
    chart=st.plotly_chart(fig4,use_container_width=True,selection_mode="points",key=f"{x} DO",on_select='rerun')

    if chart and chart.get('selection',{}).get('points'):
        point=chart['selection']['points'][0]
        if point.get('y')<7:
            do_healthy="stressed"
        else:
            do_healthy="healthy"
        st.info(f"Date: {point.get('x')}, Dissolved Oxygen level: {point.get('y')}, {do_healthy}")
    st.markdown("""**Dissolved Oxygen**

What it measures: The amount of gaseous oxygen dissolved in the water, essential for fish and aquatic organisms to breathe.

Why it matters: As water temperature rises, its capacity to hold oxygen drops. Low DO indicates organic pollution, excessive algae decomposition, or stagnant water.

Thresholds:

Healthy: > 7.0 mg/L (Supports thriving aquatic life and salmonid requirements)

Moderate Stress: 5.0 to 7.0 mg/L

Critical / Hypoxia: < 5.0 mg/L (Causes severe stress or fish kills)





""")
        fig5=px.scatter(
            site,
            x=site['Date'],
            y=site['Conductivity'],
            labels={"Date":"Date","Conductivity":"Conductivity"}
        )
    fig5.update_traces(marker=dict(color="#8B4513",opacity=1,size=16,symbol="circle")

        )
    fig5.update_layout(
    yaxis_range=[0,600],
    xaxis=dict(tickformat="%m/%d/%Y"),
    shapes=[
            dict(xref="paper",yref="y",x0=0,x1=1,y0=0,y1=300,fillcolor="green",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=300,y1=500,fillcolor="yellow",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=500,y1=600,fillcolor="red",opacity=0.5,layer="below",line_width=0)

        ]
        )
    chart=st.plotly_chart(fig5,use_container_width=True,selection_mode="points",key=f"{x} SPC",on_select="rerun")

    if chart and chart.get('selection',{}).get('points'):
        point=chart['selection']['points'][0]
        if point.get('y')>300:
            spc_healthy="High"
        else:
            spc_healthy="Healthy"
        st.info(f"Date: {point.get('x')}, Conductivity level: {point.get('y')}, {spc_healthy}")
    st.markdown("""**Electrical Conductivity or Specific Conductance**
    
What it measures: The ability of water to pass an electrical current, directly proportional to the concentration of dissolved ions (salts, minerals, and urban runoff pollutants).

Why it matters: High conductivity spikes during dry weather can indicate illicit discharges, failing septic systems, or excessive road salt/fertilizer wash.

Thresholds:

🟩Natural Baseline: 100 to 300 µS/cm (Typical for Sierra foothill-fed valley streams)

🟨Elevated Urban Impact: 300 to 500 µS/cm

🟥Significant Runoff Pollution: > 500 µS/cm





""",unsafe_allow_html=False)
    
        
  
