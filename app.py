import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Smart Health Risk Predictor",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .low-risk {
        background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .moderate-risk {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .high-risk {
        background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)

# Title and description
st.title("🏥 Smart Health Risk Predictor")
st.markdown("""
    Assess your health risk level based on key lifestyle metrics.
    Get personalized recommendations to improve your health score.
    """)

st.divider()

# Sidebar for inputs
st.sidebar.header("📊 Your Health Information")

# Input sections
col1, col2 = st.sidebar.columns(2)

with col1:
    age = st.number_input("Age (years)", min_value=1, max_value=120, value=30, step=1)
    height = st.number_input("Height (cm)", min_value=50, max_value=250, value=170, step=1)
    exercise_freq = st.slider("Exercise frequency (days/week)", min_value=0, max_value=7, value=3)

with col2:
    weight = st.number_input("Weight (kg)", min_value=20.0, max_value=300.0, value=70.0, step=0.5)
    sleep_hours = st.slider("Sleep (hours/day)", min_value=0.0, max_value=12.0, value=7.0, step=0.5)
    water_intake = st.slider("Water intake (glasses/day)", min_value=0, max_value=15, value=8)

# Calculate BMI
height_m = height / 100
bmi = weight / (height_m ** 2)

def calculate_health_score(age, bmi, exercise_freq, sleep_hours, water_intake):
    """
    Calculate health score out of 100 based on health metrics.
    """
    score = 50  # Base score
    
    # BMI component (max +25)
    if 18.5 <= bmi <= 24.9:
        score += 25
    elif 17 <= bmi < 18.5 or 25 <= bmi <= 29.9:
        score += 15
    elif bmi >= 30 or bmi < 17:
        score += 5
    
    # Exercise component (max +20)
    exercise_contribution = min(20, (exercise_freq / 7) * 25)
    score += exercise_contribution
    
    # Sleep component (max +15)
    if 7 <= sleep_hours <= 9:
        score += 15
    elif 6 <= sleep_hours < 7 or 9 < sleep_hours <= 10:
        score += 10
    elif 5 <= sleep_hours < 6 or 10 < sleep_hours <= 11:
        score += 5
    
    # Water intake component (max +10)
    if water_intake >= 8:
        score += 10
    elif water_intake >= 6:
        score += 7
    elif water_intake >= 4:
        score += 4
    
    # Age adjustment (max -5 for very high age)
    if age > 60:
        score -= min(5, (age - 60) * 0.1)
    
    return min(100, max(0, score))

def classify_risk(health_score):
    """
    Classify health risk based on health score.
    """
    if health_score >= 75:
        return "Low Risk", "✅"
    elif health_score >= 50:
        return "Moderate Risk", "⚠️"
    else:
        return "High Risk", "🔴"

def get_recommendations(bmi, exercise_freq, sleep_hours, water_intake, health_score):
    """
    Generate personalized health recommendations.
    """
    recommendations = []
    
    # BMI recommendations
    if bmi < 18.5:
        recommendations.append("🍎 Consider increasing caloric intake - you may be underweight")
    elif bmi > 29.9:
        recommendations.append("🏃 Focus on balanced diet and regular exercise - you're overweight")
    
    # Exercise recommendations
    if exercise_freq < 3:
        recommendations.append("💪 Aim for at least 150 minutes of moderate exercise per week")
    elif exercise_freq < 5:
        recommendations.append("🚴 Increase exercise to 5+ days per week for optimal health")
    else:
        recommendations.append("⭐ Great job maintaining regular exercise!")
    
    # Sleep recommendations
    if sleep_hours < 6:
        recommendations.append("😴 Try to increase sleep to 7-9 hours per night")
    elif sleep_hours > 10:
        recommendations.append("⏰ Excessive sleep may indicate other health issues - consult a doctor")
    else:
        recommendations.append("✨ Your sleep schedule is healthy!")
    
    # Water intake recommendations
    if water_intake < 8:
        recommendations.append("💧 Increase water intake to at least 8 glasses per day")
    else:
        recommendations.append("💧 Great hydration habits!")
    
    # General recommendations
    if health_score < 50:
        recommendations.append("🏥 Consider consulting a healthcare professional")
    
    return recommendations

# Calculate metrics
health_score = calculate_health_score(age, bmi, exercise_freq, sleep_hours, water_intake)
risk_level, risk_icon = classify_risk(health_score)
recommendations = get_recommendations(bmi, exercise_freq, sleep_hours, water_intake, health_score)

# Display main metrics
st.divider()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("BMI", f"{bmi:.1f}", 
              "Normal" if 18.5 <= bmi <= 24.9 else "⚠️ Needs attention")

with col2:
    st.metric("Health Score", f"{health_score:.0f}/100", 
              f"{health_score - 50:.0f}")

with col3:
    st.metric("Risk Level", risk_icon, risk_level)

with col4:
    st.metric("Exercise Days", f"{exercise_freq}/7", "Weekly")

st.divider()

# Main content
main_col1, main_col2 = st.columns([1.5, 1])

with main_col1:
    st.subheader("📈 Health Score Breakdown")
    
    # Create health metrics dataframe
    metrics_data = {
        'Category': ['BMI Status', 'Exercise', 'Sleep', 'Hydration', 'Age Factor'],
        'Score Contribution': []
    }
    
    # Calculate contributions
    bmi_contrib = 25 if 18.5 <= bmi <= 24.9 else (15 if 17 <= bmi < 18.5 or 25 <= bmi <= 29.9 else 5)
    exercise_contrib = min(20, (exercise_freq / 7) * 25)
    sleep_contrib = 15 if 7 <= sleep_hours <= 9 else (10 if 6 <= sleep_hours < 7 or 9 < sleep_hours <= 10 else 5)
    water_contrib = 10 if water_intake >= 8 else (7 if water_intake >= 6 else 4)
    age_contrib = max(0, 5 - (max(0, age - 60) * 0.1))
    
    metrics_data['Score Contribution'] = [bmi_contrib, exercise_contrib, sleep_contrib, water_contrib, age_contrib]
    
    metrics_df = pd.DataFrame(metrics_data)
    
    # Bar chart
    fig_metrics = px.bar(metrics_df, x='Category', y='Score Contribution', 
                         title='Health Score Components',
                         color='Score Contribution',
                         color_continuous_scale='Viridis',
                         text='Score Contribution')
    fig_metrics.update_traces(textposition='auto')
    fig_metrics.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_metrics, use_container_width=True)

with main_col2:
    st.subheader("🎯 Risk Classification")
    
    # Risk gauge chart
    fig_gauge = go.Figure(go.Indicator(
        domain={'x': [0, 1], 'y': [0, 1]},
        value=health_score,
        mode="gauge+number+delta",
        title={'text': "Health Score"},
        delta={'reference': 60},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "darkblue"},
            'steps': [
                {'range': [0, 50], 'color': "#ff6b6b"},
                {'range': [50, 75], 'color': "#ffd93d"},
                {'range': [75, 100], 'color': "#6bcf7f"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
    fig_gauge.update_layout(height=400)
    st.plotly_chart(fig_gauge, use_container_width=True)

st.divider()

# Risk level box
if risk_level == "Low Risk":
    st.markdown(f"""<div class='low-risk'><h2>{risk_icon} {risk_level}</h2>
                <p>Excellent! Your health metrics indicate a low risk profile.</p></div>""", 
                unsafe_allow_html=True)
elif risk_level == "Moderate Risk":
    st.markdown(f"""<div class='moderate-risk'><h2>{risk_icon} {risk_level}</h2>
                <p>Good foundation, but room for improvement in your health habits.</p></div>""", 
                unsafe_allow_html=True)
else:
    st.markdown(f"""<div class='high-risk'><h2>{risk_icon} {risk_level}</h2>
                <p>Action needed! Focus on the recommendations below.</p></div>""", 
                unsafe_allow_html=True)

st.divider()

# Lifestyle comparison chart
st.subheader("📊 Your Lifestyle Metrics")

lifestyle_data = {
    'Metric': ['Exercise', 'Sleep Quality', 'Hydration', 'BMI Status'],
    'Your Value': [
        (exercise_freq / 7) * 100,
        (sleep_hours / 9) * 100 if sleep_hours <= 9 else 100,
        (water_intake / 15) * 100,
        100 if 18.5 <= bmi <= 24.9 else 60
    ]
}

lifestyle_df = pd.DataFrame(lifestyle_data)

fig_radar = go.Figure()

fig_radar.add_trace(go.Scatterpolar(
    r=lifestyle_df['Your Value'],
    theta=lifestyle_df['Metric'],
    fill='toself',
    name='Your Profile'
))

fig_radar.update_layout(
    polar=dict(
        radialaxis=dict(
            visible=True,
            range=[0, 100]
        )
    ),
    height=400,
    title="Lifestyle Metrics Radar"
)

st.plotly_chart(fig_radar, use_container_width=True)

st.divider()

# Recommendations
st.subheader("💡 Personalized Recommendations")

for i, rec in enumerate(recommendations, 1):
    st.write(f"{i}. {rec}")

st.divider()

# Health tips
st.subheader("🌟 General Health Tips")

tips_col1, tips_col2 = st.columns(2)

with tips_col1:
    st.info("""
    **Maintain Healthy Weight**
    - Aim for a BMI between 18.5-24.9
    - Balance diet with regular exercise
    """)
    
    st.info("""
    **Quality Sleep**
    - Aim for 7-9 hours per night
    - Maintain consistent sleep schedule
    """)

with tips_col2:
    st.info("""
    **Regular Exercise**
    - 150 minutes moderate activity/week
    - Include strength training 2x/week
    """)
    
    st.info("""
    **Stay Hydrated**
    - Drink 8+ glasses of water daily
    - More in hot weather or after exercise
    """)

st.divider()

# Summary
st.subheader("📋 Health Summary")

summary_data = {
    'Metric': ['Age', 'Weight', 'Height', 'BMI', 'Health Score', 'Risk Level', 
               'Exercise Frequency', 'Sleep Hours', 'Water Intake'],
    'Value': [f'{age} years', f'{weight} kg', f'{height} cm', f'{bmi:.1f}', 
              f'{health_score:.0f}/100', risk_level, f'{exercise_freq} days/week',
              f'{sleep_hours} hours', f'{water_intake} glasses']
}

summary_df = pd.DataFrame(summary_data)
st.dataframe(summary_df, use_container_width=True, hide_index=True)

# Footer
st.markdown("""
    ---
    **Disclaimer:** This app is for informational purposes only and should not replace professional medical advice. 
    Please consult with a healthcare provider for personalized health guidance.
    """)

st.markdown(f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
