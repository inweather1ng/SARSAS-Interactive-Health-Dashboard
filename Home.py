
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

      
        
  
