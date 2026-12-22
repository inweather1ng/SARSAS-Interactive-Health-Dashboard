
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
st.set_page_config(page_icon="🐟")
st.html("""
    <style>
        .st-key-colored-box {
            background-color: #00AAff;
            border: 4px solid #aa0000;
            border-radius: 10px;
            padding: 20px;
        }
        /* Optional: Change text color inside the container */
        .st-key-colored-box p {
            color: #1f2937;
        }
    </style>
""")
with st.container(key="colored-box"):
    st.title("Auburn Ravine Dashboard: SARSAS data hub")
st.header("This dashboard visualizes Data for the Auburn Ravine to see trends over time")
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
def pdf_download(site,param):


    if param==""or site=="":
        st.warning("Command not recognized")
    else:

        text=[]

        finaldf=master[master['Site']==site]
        finaldf=finaldf.sort_values("Date")
        pdf=io.BytesIO()
        doc = SimpleDocTemplate(pdf,pagesize=letter,rightMargin=40,leftMargin=10)
        table_data=[["Date", f"{param} Value","Evaluation"]]
        for _,row in finaldf.iterrows():
            date_str = row['Date']
            val=row[param]
            if param=="Dissolved_Oxygen_ppm":
                status="healthy" if val>7 else "suboptimal"
            elif param=="Conductivity":
                status="healthy" if val<300 else "suboptimal"
            elif param=="pH":
                status="healthy" if val>6.5 and val<8.5 else "suboptimal"
            elif param=="Turbidity_NTU":
                status="healthy" if val<10 else "suboptimal"
            else:
                status="healthy" if val>10 and val<20 else "suboptimal"
            table_data.append([date_str,val,status])
        avgval = finaldf[param].mean()
        minvl = finaldf[param].min()
        maxvL = finaldf[param].max()
        table_data.append(["average",round(avgval,2),""])
        table_data.append(["minimum",round(minvl,2),""])
        table_data.append(["maximum",round(maxvL,2),""])
        water_data = Table(table_data,colWidths=[120,100,100])
        water_data.setStyle(TableStyle([
    # Header Styling
    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A365D")), # Dark navy header
    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
    ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
    
    # Alternating row colors for the data rows (Rows 1 to length of data)
    ('BACKGROUND', (0, 1), (-1, -4), colors.HexColor("#F7FAFC")), 
    ('GRID', (0, 0), (-1, -4), 0.5, colors.lightgrey),
    
    # Summary Metrics Row Styling (Bottom 3 rows)
    ('LINEABOVE', (0, -3), (-1, -3), 1.5, colors.HexColor("#1A365D")), # Solid top boundary
    ('FONTNAME', (0, -3), (-1, -1), 'Helvetica-Bold'),
    ('BACKGROUND', (0, -3), (-1, -1), colors.HexColor("#EDF2F7")), # Light grey summary fill
    ('BOTTOMPADDING', (0, -3), (-1, -1), 6),
    ]))


        
            

        fig3,ax3=plt.subplots(figsize=(4,4))
        sns.lineplot(data=finaldf,x="Date",y=param,marker="o")
        ax3.tick_params(axis='x',labelsize=6)
        ax3.set_title(f"{param} over a {len(finaldf[param])} month period for the {site} site")
        img_buffer=io.BytesIO()
        fig3.savefig(img_buffer,format="png",bbox_inches="tight")
        img_buffer.seek(0)
        if param=="DO":
            thresholdstr="""Thresholds:

        Healthy: > 7.0 mg/L (Supports thriving aquatic life and salmonid requirements)

        Moderate Stress: 5.0 to 7.0 mg/L

        Critical / Hypoxia: < 5.0 mg/L (Causes severe stress or fish kills)"""
        elif param=="PH":
            thresholdstr="""Thresholds:

Healthy Basin Standard: 6.5 to 8.5 (Central Valley Regional Water Quality Control Board standard for inland surface waters)

Acidic Warning: < 6.5

Alkaline Warning: > 8.5"""
        elif param=="SPC":
            thresholdstr="""Natural Baseline: 100 to 300 µS/cm (Typical for Sierra foothill-fed valley streams)

Elevated Urban Impact: 300 to 500 µS/cm

Significant Runoff Pollution: > 500 µS/cm"""
        else:
            if param=="Turbidity":
                thresholdstr="""Clear / Base Flow: < 10 NTU

Moderate Runoff / Storm Impact: 10 to 50 NTU

Heavy Erosion / Storm Event: > 50 NTU"""
            else:
                thresholdstr="""Optimal Coldwater Habitat: < 18.0°C (64.4°F)

Elevated Stress Zone: 18.0°C – 21.0°C

High Thermal Stress: > 21.0°C (Significantly reduces oxygen-holding capacity)"""
            


        text.append(Image(img_buffer))
        y=len(finaldf)
        text.append(Paragraph(f"<b>Summary of Values over a {y} Month Period</b>"))
        text.append(Spacer(1,10))
        text.append(water_data)
        text.append(
            Paragraph(f"""Thresholds for {param}:<br/>
 {thresholdstr}""")
        )


        doc.build(text)
        pdf.seek(0)
        b=False
        st.download_button(label="Download report",data=pdf,file_name="Report.pdf")
        if st.button(label="View Preview"):
            b=not b
        if(b):
            st.write(f"Data report for {param} over a {len(finaldf[param])} month period for the {site} site")
            st.pyplot(fig3)
            st.space("small")
            st.markdown(f"Summary of values over a {y} Month Period")
            st.dataframe(table_data)
            st.write(thresholdstr)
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
      latest_month = latest_row["Date"].month_name()
      latest_year = latest_row["Date"].year
      st.header(f"{site} site - {latest_month} {latest_year}")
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
    
    n=False
    if site=='Gold Hill':
        n=True
        
    if site=='Auburn North':
        st.write("Site picture")
        st.image("Auburn North.png")
        
    elif site=='Auburn South':
        st.write("Site picture")
        st.image("2nd site.png")
    elif site=='Stonehouse':
        st.write("Site picture")
        st.image("3rd site.png")
    elif site=="North Ravine":
        st.write("Site picture")
        st.image("4th site.png")
    elif site=="Millertown":
        st.write("Site picture")
        st.image("5th site.png")
    elif site=='Gold Hill':
        st.write("Site picture")
        st.image("6th site.png")
    elif site=="Hemphill":
        st.write("Site picture")
        st.image("7th site.png")
    elif site=="McBean":
        st.write("Site picture")
        st.image("8th site.png")
    elif site=="Lincoln Park Cemetery":
        st.write("Site picture")
        st.image("9th site.png")
    else:
        st.write("no pictures for this site")
    site=master[master['Site']==site]
    site=site.copy()
    site.sort_values('Date')
    fig=px.scatter(
        site,
        x=site['Date'],
        y=site['Temperature_C'],
        labels={"Date":"Date","Temperature_C":"Temperature_C"}
    )
    fig.update_traces(marker=dict(color="#8B4513",opacity=1,size=16,symbol="circle")
                     
                     )
    fig.update_layout(
            yaxis_range=[0,30],
            xaxis=dict(title="month",dtick="M1",tickformat="%b %Y"),
            shapes=[
                dict(xref="paper",yref="y",x0=0,x1=1,y0=0,y1=13,fillcolor="#005500",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=13,y1=14,fillcolor="#00AA00",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=14,y1=16,fillcolor="#00DE00",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=16,y1=18,fillcolor="#00FF00",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=18,y1=21,fillcolor="yellow",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=21,y1=30,fillcolor="red",opacity=0.5,layer="below",line_width=0)

            ]
        )
    chart=st.plotly_chart(fig,use_container_width=True,selection_mode="points",key=f"{site} Water Temperature",on_select="rerun")

    if chart and chart.get('selection',{}).get('points'):
        point=chart['selection']['points'][0]
        if point.get('y')>20:
            temp_healthy="Too warm for Salmon survival"
        
        elif point.get('y')>16:
            temp_healthy="Upper limit for Juveniles"
        else:
            if point.get('y')>14:
                temp_healthy="Helathy for spawning"
            elif point.get('y')<14:
                temp_healthy="Healthy for Salmon egg incubation period"
        st.info(f"Date: {point.get('x')} Water Temperature: {point.get('y')}, {temp_healthy}")
    st.markdown("""**Water Temperature**
    

What it measures: The thermal condition of the water body.

Why it matters: Temperature controls metabolic rates in aquatic life and directly dictates Dissolved Oxygen saturation levels. Elevated temperatures often result from lack of riparian tree canopy or warm urban stormwater runoff.

Thresholds:
<div style="display: flex; flex-direction: column; gap: 8px; margin-top: 8px;">
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(0, 85, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Salmon egg incubation:</strong> &lt; 13.0°C</span>
    </div>
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(0, 170, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Salmon Spawning:</strong> &lt; 14.0°C</span>
    </div>
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(0, 222, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Juvenile Salmon:</strong> &lt; 16.0°C</span>
    </div>
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(0, 255, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Adult Salmon:</strong> &lt; 18.0°C</span>
    </div>
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(255, 255, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Stressful:</strong>18.0 - 21.0°C</span>
    </div>
    <div style="display: flex; align-items: center; gap: 10px;">
        <span style="min-width: 16px; height: 16px; background-color: rgba(255, 8.585, 0, 0.5); border: 1px solid #005500; border-radius: 3px; display: inline-block;"></span>
        <span><strong>Too Warm For Salmon:</strong> &gt; 21.0°C</span>
    </div>
</div>








""",unsafe_allow_html=True)    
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
    yaxis_range=[4,12],
    xaxis=dict(title="month",dtick="M1",tickformat="%b %Y"),
    shapes=[
            dict(xref="paper",yref="y",x0=0,x1=1,y0=4,y1=5,fillcolor="red",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=5,y1=7,fillcolor="yellow",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=7,y1=12,fillcolor="green",opacity=0.5,layer="below",line_width=0)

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
    xaxis=dict(title="month",dtick="M1",tickformat="%b %Y"),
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
    st.space("small")
    fig6=px.scatter(
    site,
    x=site['Date'],
    y=site['pH'],
    labels={"Date":"Date","pH":"pH"}
        )
    fig6.update_traces(marker=dict(color="#8B4513",opacity=1,size=16,symbol="circle")

        )
    fig6.update_layout(
    yaxis_range=[4,10],
    xaxis=dict(title="month",dtick="M1",tickformat="%b %Y"),
    shapes=[
            dict(xref="paper",yref="y",x0=0,x1=1,y0=4,y1=6.5,fillcolor="red",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=6.5,y1=8.5,fillcolor="green",opacity=0.5,layer="below",line_width=0),
            dict(xref="paper",yref="y",x0=0,x1=1,y0=8.5,y1=10,fillcolor="red",opacity=0.5,layer="below",line_width=0)

        ]
        )
    chart=st.plotly_chart(fig6,use_container_width=True,selection_mode="points",key=f"{x} PH",on_select="rerun")

    if chart and chart.get('selection',{}).get('points'):
        point=chart['selection']['points'][0]
        if point.get('y')<6.5:
            ph_healthy="acidic"
        
        elif point.get('y')>8.5:
            ph_healthy="Alkali"
        else:
            ph_healthy="healthy"
        st.info(f"Date: {point.get('x')} PH: {point.get('y')}, {ph_healthy}")
    st.markdown("""**PH:**

What it measures: The logarithmic measure of hydrogen ion concentration, indicating how acidic or basic the water is on a scale of 0 to 14.

Why it matters: Extreme pH levels (too acidic or too basic) can release toxic heavy metals from sediments into the water column and damage fish gills.

Thresholds:

🟩 Healthy Basin Standard: 6.5 to 8.5 (Central Valley Regional Water Quality Control Board standard for inland surface waters)

🟥Acidic Warning: < 6.5

🟥Alkaline Warning: > 8.5







""",unsafe_allow_html=False)
    st.space("small")
        
    fig7=px.scatter(
        site,
        x=site['Date'],
        y=site['Turbidity_NTU'],
        labels={"Date":"Date","Turbidity_NTU":"Turbidity_NTU"}
        )
    fig7.update_traces(marker=dict(color="#8B4513",opacity=1,size=16,symbol="circle")

        )
    lim=max(100,site['Turbidity_NTU'].max())
    fig7.update_layout(
    yaxis_range=[0,lim+20],
    xaxis=dict(title="month",dtick="M1",tickformat="%b %Y"),
        shapes=[
                dict(xref="paper",yref="y",x0=0,x1=1,y0=0,y1=10,fillcolor="green",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=10,y1=50,fillcolor="yellow",opacity=0.5,layer="below",line_width=0),
                dict(xref="paper",yref="y",x0=0,x1=1,y0=50,y1=lim,fillcolor="red",opacity=0.5,layer="below",line_width=0)

            ]
        )
    chart=st.plotly_chart(fig7,use_container_width=True,selection_mode="points",key="{x} Turbidity",on_select="rerun")

    if chart and chart.get('selection',{}).get('points'):
        point=chart['selection']['points'][0]
        if point.get('y')>50:
            turb_healthy="Turbid"
        
        elif point.get('y')>10:
            turb_healthy="medium"
        else:
            turb_healthy="healthy"
        st.info(f"Date: {point.get('x')} Turbidity: {point.get('y')}, {turb_healthy}")
    st.markdown("""**Turbidity**

*What it measures:* Water clarity and the amount of suspended sediments (soil, silt, organic matter, and microscopic organisms) scattering light.

Why it matters: High turbidity blocks sunlight needed by aquatic plants and can clog fish gills or smother benthic macroinvertebrate habitats.

Thresholds:

🟩 Clear / Base Flow: < 10 NTU

🟨 Moderate Runoff / Storm Impact: 10 to 50 NTU

🟥   Heavy Erosion / Storm Event: > 50 NTU






""",unsafe_allow_html=False)
    st.warning("""The elevated turbidity result for October is the result of sampling following a major storm event.""")
    if n:
        st.warning("""Turbidity of 400 ntu following major storm event October 2025. High turbidity is attributed to sediment runoff
which was especially evident at the Gold Hill sampling location. The City of Auburn sites, North Ravine and
Millertown also demonstrated relatively high turbidities. Overall turbidity returned to normal in all subsequent
sampling events.
        """)
    st.space("small")
        


    


    st.subheader("Full Data report")
    x=site.copy()
    x['Date']=x['Date'].dt.month_name()
    st.dataframe(x)
elif selected_tab == "Comparative analysis":
    st.subheader("Comparative Parameter analysis")
    param=st.selectbox(
        label="Select a parameter",
        options={
            "Dissolved_Oxygen_ppm":"Dissolved_Oxygen_ppm",
            "Conductivity":"Conductivity",
            "pH":"pH",
            "Turbidity_NTU":"Turbidity_NTU",
            "Temperature_C":"Temperature_C"
        },
        

    )
    
        
    all_sites = list(master['Site'].unique())
    # default to the 9 creek sites (users can also add Auburn WWTP / Lincoln WWTP from the dropdown)
    default_9 = ["Auburn North","Auburn South","North Ravine"]
    sites = st.multiselect("Choose 2 or more sites to compare", all_sites, default=default_9)

    if len(sites) >= 1:
        filtered = master[master['Site'].isin(sites)].sort_values('Date')
        fig = px.line(
            filtered,
            x='Date',
            y=param,
            color='Site',
            markers=True,
            title=f"{param} Comparison Across {len(sites)} Sites",
        )

        if param == "Dissolved_Oxygen_ppm":
            y_range = [4, 12]
            bands = [(4, 5, "red"), (5, 7, "yellow"), (7, 12, "green")]
        elif param == "pH":
            y_range = [4, 10]
            bands = [(4, 6.5, "red"), (6.5, 8.5, "green"), (8.5, 10, "red")]
        elif param == "Conductivity":
            y_max = max(550, filtered[param].max() + 20)
            y_range = [0, y_max]
            bands = [(0, 300, "green"), (300, 500, "yellow"), (500, y_max, "red")]
        elif param == "Turbidity_NTU":
            y_max = max(100, filtered[param].max() + 20)
            y_range = [0, y_max]
            bands = [(0, 10, "green"), (10, 50, "yellow"), (50, y_max, "red")]
        else:  # Temperature_C
            y_range = [0, 30]
            bands = [(0, 18, "green"), (18, 21, "yellow"), (21, 30, "red")]

        fig.update_layout(
            yaxis_range=y_range,
            xaxis=dict(title="Month", dtick="M1", tickformat="%b %Y"),
            hovermode="x unified",
            shapes=[
                dict(xref="paper", yref="y", x0=0, x1=1, y0=y0, y1=y1,                     fillcolor=c, opacity=0.2, layer="below", line_width=0)
                for y0, y1, c in bands
            ],
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("Select at least 1 site to compare.")
        
    
    
        if param=="DO":
            dodiff = [miners_ravine.iloc[n]['DO']-dry_creek.iloc[n]['DO'] for n in range(len(miners_ravine))]
            for idx,val in enumerate(dodiff):
                if abs(val)>1:
                    txt="lower" if val<1 else "higher"
                    st.info(f"""There is a significant difference in DO from Miners Ravine to dry creek, miners ravine's DO is {abs(round(val,2))} {txt} during
                    {miners_ravine['Date'].iloc[idx].month_name()}""")
                elif abs(val) > 0.5:
                    st.info(f"There is a slight difference in DO values during {miners_ravine['Date'].iloc[idx].month_name}, keep looking out for bigger changes") 
            st.markdown("""**DO**

        What it measures: The amount of gaseous oxygen dissolved in the water, essential for fish and aquatic organisms to breathe.

        Why it matters: As water temperature rises, its capacity to hold oxygen drops. Low DO indicates organic pollution, excessive algae decomposition, or stagnant water.

        Thresholds:

        Healthy: > 7.0 mg/L (Supports thriving aquatic life and salmonid requirements)

        Moderate Stress: 5.0 to 7.0 mg/L

        Critical / Hypoxia: < 5.0 mg/L (Causes severe stress or fish kills)

        """)
        elif param=="pH":
            st.markdown("""**PH: **

What it measures: The logarithmic measure of hydrogen ion concentration, indicating how acidic or basic the water is on a scale of 0 to 14.

Why it matters: Extreme pH levels (too acidic or too basic) can release toxic heavy metals from sediments into the water column and damage fish gills.

Dry Creek Thresholds:

Healthy Basin Standard: 6.5 to 8.5 (Central Valley Regional Water Quality Control Board standard for inland surface waters)

Acidic Warning: < 6.5

Alkaline Warning: > 8.5""")

        elif param=="Conductivity":
            st.markdown("""**Electrical Conductivity or Specific Conductance**
            
        What it measures: The ability of water to pass an electrical current, directly proportional to the concentration of dissolved ions (salts, minerals, and urban runoff pollutants).
        
        Why it matters: High conductivity spikes during dry weather can indicate illicit discharges, failing septic systems, or excessive road salt/fertilizer wash.
        
        Dry Creek Thresholds:
        
        Natural Baseline: 100 to 300 µS/cm (Typical for Sierra foothill-fed valley streams)
        
        Elevated Urban Impact: 300 to 500 µS/cm
        
        Significant Runoff Pollution: > 500 µS/cm""")


        elif param=="Turbidity_NTU":
            st.markdown("""**Turbidity**
        
        *What it measures:* Water clarity and the amount of suspended sediments (soil, silt, organic matter, and microscopic organisms) scattering light.
        
        Why it matters: High turbidity blocks sunlight needed by aquatic plants and can clog fish gills or smother benthic macroinvertebrate habitats.
        
        Dry Creek Thresholds:
        
        Clear / Base Flow: < 10 NTU
        
        Moderate Runoff / Storm Impact: 10 to 50 NTU
        
        Heavy Erosion / Storm Event: > 50 NTU""")
        
        elif param=="Temperature_C":
            st.markdown("""**Water Temperature**
       
       What it measures: The thermal condition of the water body.
       
       Why it matters: Temperature controls metabolic rates in aquatic life and directly dictates Dissolved Oxygen saturation levels. Elevated temperatures often result from lack of riparian tree canopy or warm urban stormwater runoff.
       
       Dry Creek Thresholds:
       
       Optimal Coldwater Habitat: < 18.0°C (64.4°F)
       
       Elevated Stress Zone: 18.0°C – 21.0°C
       
       High Thermal Stress: > 21.0°C (Significantly reduces oxygen-holding capacity)""")
elif selected_tab=="Correlation analysis":
    st.title("Correlation analysis between parameters")
    x=st.multiselect(
        label="Select two parameters to compare",options={"Dissolved_Oxygen_ppm":"Dissolved_Oxygen_ppm","Temperature_C":"Temperature_C",
                                                        "Conductivity":"Conductivity","Turbidity_NTU":"Turbidity_NTU","pH":"pH",
                                                          },max_selections=2,default=["Temperature_C","Dissolved_Oxygen_ppm"]
    )
    if len(x)!=2:
        st.warning("Please select 2 parameters")
    if len(x)==2:
        p1,p2=x            

        fig2,ax2=plt.subplots()
        sns.scatterplot(data=master,x=p1,y=p2,ax=ax2)
        st.pyplot(fig2)
        correlation = master[p1].corr(master[p2])
        

        
        if abs(correlation)>0.7:
            txt="Strong"
        elif abs(correlation)>0.4:
            txt="medium"
        else:
            txt="weak"

        if correlation<0:
            sign="Negative"
        else:
            sign="Positive"

        col1=st.columns(1)
        
        st.metric(value=correlation,label=f"Correlation coefficient(r) between {p1} and {p2}",delta=txt+","+sign,delta_color="normal" if abs(correlation)>0.7 else "inverse")
elif selected_tab=="PDF download":
    params=["Dissolved_Oxygen_ppm","Conductivity","Turbidity_NTU","pH","Temperature_C"]
    sites=master['Site'].unique()
    param=st.selectbox(label="Choose a parameter",options=params,index=0)
    site=st.selectbox(label="Choose a site",options=sites,index=0)
    pdf_download(site,param)
elif selected_tab=="Feedback":
    st.header("Feedback or Question Portal")
    st.write("Enter feedback as to how this dashboard can be improved or questions that are stuck in your head!")
    with st.form(key="Form",clear_on_submit=True):
        message=st.text_area(label="Enter Your message!")
        submit=st.form_submit_button(label="Submit Feedback")
        if submit:
            if not message.strip():
                st.error("Enter is a message")
            else:
                if censor(message)==-1:
                    st.error("Message was flagged")
                else:
                    
                    try:
                        
                        msg = EmailMessage()
                        display="Anonymous community member"
                        msg.set_content(f"From {display}: \n\n {message}")
                        
                        user_email = st.secrets['EMAIL_USER']
                        user_pass=st.secrets['USER_PASS']
                        adress=st.secrets['EMAIL']
                        
                        msg['From']=user_email
                        msg['To']=adress
                        print("set up path")
                        with smtplib.SMTP_SSL('smtp.gmail.com',465) as smtp:
                            smtp.login(user_email,user_pass)
                            
                            smtp.send_message(msg)
                        st.success("Submitted and Registered")
                    except Exception as e:
                        st.error(f"Encountered {e} while sending message")
    


    
    
        
  
