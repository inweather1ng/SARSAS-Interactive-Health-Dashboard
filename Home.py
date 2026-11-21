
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
