# app.py — SIMJAMII • Kenya Crisis Foresight Lab (FINAL — FIXED & COMPLETE)
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import random
from datetime import datetime

# ========================= LOAD DATA =========================
with open("kenya_data.py") as f:
    exec(f.read(), globals())

# ========================= CONSTANTS =========================
BAD_VARIABLES = ["Economic Pressure", "Youth Frustration", "Polarization", "External Shock Exposure"]
GOOD_VARIABLES = ["Political Cohesion", "Institutional Trust"]

# Kenyan names (single name format)
KENYAN_NAMES = {
    "Kikuyu": ["Kamau", "Wanjiku", "Mwangi", "Njeri", "Kariuki", "Wairimu", "Maina", "Nyambura", "Njoroge", "Muthoni"],
    "Luo": ["Otieno", "Achieng", "Ochieng", "Anyango", "Okoth", "Adhiambo", "Odhiambo", "Akinyi", "Oduor", "Ouma"],
    "Luhya": ["Wanjala", "Nasimiyu", "Wekesa", "Lumbasi", "Barasa", "Shisia", "Khasandi", "Mukhamba", "Chweya", "Wamalwa"],
    "Kalenjin": ["Kipchoge", "Chebet", "Kiprop", "Chelangat", "Kiptoo", "Jepchirchir", "Kipkirui", "Koskei", "Sang", "Koech"],
    "Kamba": ["Mutuku", "Mwikali", "Mutio", "Musembi", "Nduku", "Kilonzo", "Mbithe", "Mutinda", "Munyao", "Ndinda"],
    "Kisii": ["Mogaka", "Kemunto", "Nyambane", "Bosibori", "Oichoe", "Matoke", "Nyanchoka", "Ombati", "Mokaya", "Getongoraya"],
    "Meru": ["Nkatha", "Mwendia", "Nkirote", "Kirimi", "Muthoni", "Mutuma", "Marete", "Karea", "Kathure", "Mungatia"],
    "Somali": ["Hassan", "Fatuma", "Mohamed", "Amina", "Abdi", "Halima", "Khadija", "Ali", "Omar", "Hussein"]
}

TRIBE_WEIGHTS = [0.22, 0.14, 0.13, 0.12, 0.10, 0.08, 0.07, 0.14]

JOBS = [
    "Boda boda rider", "Mama mboga", "Security guard", "Uber driver", "Teacher", "Nurse",
    "M-Pesa agent", "Shop owner", "Salon owner", "Street vendor", "Civil servant", "NGO worker",
    "Bank teller", "Graphic designer", "Accountant", "Phone repair", "Construction worker", "Hawker"
]

MOOD_TEMPLATES = {
    "happy": ["Things are finally looking up", "My family is eating well", "I see hope", "Small wins add up"],
    "neutral": ["Surviving, not thriving", "Same script every day", "Just focusing on my lane", "Managing somehow"],
    "angry": ["They've betrayed us again", "Enough is enough", "This government doesn't care", "They're stealing our future"],
    "resigned": ["Nothing will change", "We've tried everything", "It's in God's hands now", "I'm just tired"]
}

# Intervention mapping
VARIABLE_TO_INTERVENTIONS = {
    "Economic Pressure": ["Cash transfers to youth", "Fuel subsidy (3 months)", "Food distribution program", "IMF/World Bank loan tranche"],
    "Youth Frustration": ["Cash transfers to youth", "Food distribution program", "Police reform announcement", "Job creation program"],
    "Institutional Trust": ["Police reform announcement", "National dialogue table", "Anti-corruption crackdown"],
    "Political Cohesion": ["National dialogue table", "Cross-party confidence-building", "Election peace pact"],
    "Polarization": ["National dialogue table", "Community reconciliation program", "Media regulation reform"],
    "External Shock Exposure": ["IMF/World Bank loan tranche", "Drought relief fund", "Food distribution program"]
}

INTERVENTIONS = {
    "Cash transfers to youth": {"Youth Frustration": -22, "Economic Pressure": -15},
    "Fuel subsidy (3 months)": {"Economic Pressure": -28},
    "Police reform announcement": {"Institutional Trust": +25, "Youth Frustration": -12},
    "National dialogue table": {"Political Cohesion": +24, "Polarization": -20},
    "IMF/World Bank loan tranche": {"Economic Pressure": -22, "External Shock Exposure": +10},
    "Food distribution program": {"Economic Pressure": -20, "Youth Frustration": -10},
    "Do nothing": {}
}

# ========================= CORE FUNCTIONS =========================
def calculate_stability_score(state: dict) -> float:
    instability = (
        state["Economic Pressure"] +
        state["Youth Frustration"] +
        state["Polarization"] +
        state["External Shock Exposure"] +
        (100 - state["Political Cohesion"]) +
        (100 - state["Institutional Trust"])
    ) / 6
    return round(100 - instability, 1)

def apply_scenario(state: dict, impact: dict, magnitude: float = 1.0):
    new = state.copy()
    for k, v in impact.items():
        if k in BAD_VARIABLES:
            effective_change = -v * magnitude
        else:
            effective_change = v * magnitude
        new[k] = np.clip(new[k] + effective_change * np.random.uniform(0.85, 1.15), 5, 95)
    for k in new:
        new[k] = np.clip(new[k] + np.random.uniform(-2, 2), 5, 95)
    return new

def make_radar_chart(data: dict, title: str, color: str = "#cc0000"):
    cats = list(data.keys())
    vals = list(data.values())
    fig = go.Figure(go.Scatterpolar(
        r=vals + [vals[0]], theta=cats + [cats[0]],
        fill='toself', line_color=color, 
        fillcolor=f'rgba({int(color[1:3],16)},{int(color[3:5],16)},{int(color[5:7],16)},0.15)'
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(range=[0,100], tickfont=dict(size=10))),
        showlegend=False, title=f"{title}<br><sub>Stability: {calculate_stability_score(data):.1f}</sub>",
        height=420, margin=dict(t=80)
    )
    return fig

def generate_summary(baseline_state: dict, current_state: dict, scenario_name: str):
    baseline_score = calculate_stability_score(baseline_state)
    current_score = calculate_stability_score(current_state)
    delta = current_score - baseline_score
    
    changes = {k: current_state[k] - baseline_state[k] for k in baseline_state}
    top_risks = sorted(changes.items(), key=lambda x: abs(x[1]), reverse=True)[:3]
    
    return {
        "baseline_score": baseline_score,
        "current_score": current_score,
        "delta": delta,
        "scenario": scenario_name,
        "top_risks": top_risks,
        "interpretation": generate_interpretation(current_score, delta),
        "recommendations": generate_recommendations(current_state)
    }

def generate_interpretation(score: float, delta: float):
    if score > 70:
        return "Kenya is in a **stable phase**. Institutions enjoy moderate trust, economic pressure is manageable."
    elif score > 50:
        return "Tense but manageable. Grievances exist but not yet at boiling point."
    elif score > 30:
        return "High risk of unrest. Frustration is widespread. Flashpoints likely."
    else:
        return "Critical instability. Major protests or violence highly probable."

def generate_recommendations(state: dict):
    recs = []
    if state["Youth Frustration"] > 75:
        recs.append("• Immediate youth cash transfers or job programs")
    if state["Economic Pressure"] > 70:
        recs.append("• Food/fuel subsidy rollout (even temporary)")
    if state["Institutional Trust"] < 35:
        recs.append("• High-visibility police reform + accountability")
    if state["Polarization"] > 75:
        recs.append("• National dialogue with opposition & civil society")
    if state["Political Cohesion"] < 40:
        recs.append("• Cross-party confidence-building measures")
    return recs or ["• Monitor closely. No immediate crisis drivers."]

def sample_nairobians(state: dict, n: int = 24):
    base = {k: v + county_variations.get("Nairobi", {}).get(k, 0) for k, v in state.items()}
    tribes = list(KENYAN_NAMES.keys())
    residents = []
    
    for i in range(n):
        tribe = np.random.choice(tribes, p=TRIBE_WEIGHTS)
        name = random.choice(KENYAN_NAMES[tribe])
        
        age = random.randint(19, 62)
        job = random.choice(JOBS)
        
        frustration = int(np.clip(np.random.beta(3.5, 2)*80 + (base["Youth Frustration"]-70 if age<35 else base["Economic Pressure"]-60), 20, 100))
        trust = int(np.clip(np.random.beta(2, 4)*70 + (base["Institutional Trust"]-40), 5, 90))
        
        if tribe in ["Kikuyu", "Kalenjin"]:
            trust = min(95, trust + random.randint(8, 20))
        else:
            trust = max(5, trust - random.randint(4, 12))
        
        mood_score = frustration - trust
        if mood_score < 20: mood = "Happy"
        elif mood_score < 50: mood = "Neutral"
        elif mood_score < 85: mood = "Angry"
        else: mood = "Resigned"
        
        protest_prob = int(np.clip(100 / (1 + np.exp(-(mood_score - 30)/12)) + np.random.normal(0, 10), 5, 98))
        
        base_sentiment = random.choice(MOOD_TEMPLATES[mood.lower()])
        if mood in ["Angry", "Resigned"]:
            if "owner" in job.lower(): context = " — rent is due"
            elif "boda" in job.lower(): context = " — hustle is dry"
            elif "teacher" in job.lower(): context = " — salaries delayed"
            else: context = ""
        else:
            context = ""
        sentiment = base_sentiment + context
        
        avatar = f"https://api.dicebear.com/7.x/avataaars/svg?seed={name}{i}{random.randint(1,999)}"
        
        residents.append({
            "Name": name, "Age": age, "Job": job,
            "Mood": mood, "Protest %": f"{protest_prob}%", "Sentiment": sentiment,
            "Avatar": avatar, "Trust": trust, "Frustration": frustration,
            "_Tribe": tribe
        })
    return pd.DataFrame(residents)

# ========================= APP =========================
st.set_page_config(page_title="SimJamii • Kenya Crisis Foresight Lab", layout="wide", page_icon="Kenya")
st.title("SimJamii • Kenya Crisis Foresight Lab")
st.markdown("**Synthetic population engine • 8.4 million simulated citizens • Real-time crisis foresight**")

# Session State
if 'current' not in st.session_state:
    st.session_state.current = national_state.copy()
if 'baseline' not in st.session_state:
    st.session_state.baseline = national_state.copy()
if 'last_scenario' not in st.session_state:
    st.session_state.last_scenario = None
if 'last_scenario_effects' not in st.session_state:
    st.session_state.last_scenario_effects = None

# Styling
st.markdown("""
<style>
    .stTabs [data-baseweb="tab-list"] { gap: 5px; }
    .stTabs [data-baseweb="tab"] { background-color: #f0f2f6; border-radius: 5px 5px 0 0; padding: 12px 20px; }
    .stTabs [aria-selected="true"] { background-color: #006600 !important; color: white !important; }
    .stTabs [data-baseweb="tab-highlight"] { background-color: #cc0000 !important; }
    .summary-card { background: linear-gradient(135deg, #006600 0%, #cc0000 100%); color: white; padding: 25px; border-radius: 15px; margin-bottom: 20px; }
    .risk-badge { background: #ffe6e6; border-left: 5px solid #cc0000; padding: 10px; margin: 8px 0; border-radius: 5px; }
    .metric-box { background: #f8f9fa; padding: 15px; border-radius: 8px; border: 1px solid #dee2e6; text-align: center; }
</style>
""", unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Scenario Analysis", "Citizens Pulse", "Intervention Lab"])

# ========================= TAB 1: Scenario Analysis =========================
with tab1:
    st.header("Scenario Analysis")
    
    col1, col2 = st.columns([2,1])
    with col1:
        scenario = st.selectbox("Choose a crisis event", ["Select scenario..."] + list(SCENARIOS.keys()))
    with col2:
        mag = st.slider("Shock Magnitude", 0.5, 3.0, 1.5, 0.1)
    
    if scenario != "Select scenario...":
        if st.button(f"Run: {scenario}", type="primary"):
            effects = SCENARIOS[scenario]
            st.session_state.current = apply_scenario(st.session_state.current, effects, mag)
            st.session_state.last_scenario = scenario
            st.session_state.last_scenario_effects = effects
            st.rerun()
    
    if st.session_state.last_scenario and st.session_state.current != st.session_state.baseline:
        st.divider()
        summary = generate_summary(st.session_state.baseline, st.session_state.current, st.session_state.last_scenario)
        
        st.markdown(f"""
        <div class="summary-card">
            <h3>Scenario Impact Summary</h3>
            <h2>Stability Score: {summary['baseline_score']:.1f} → <strong>{summary['current_score']:.1f}</strong></h2>
            <h3 style="color:{'#ffaaaa' if summary['delta'] < 0 else '#aaffaa'}">{summary['delta']:+.1f} points</h3>
            <p><strong>Scenario:</strong> {summary['scenario']}</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.info(summary['interpretation'])
        
        st.subheader("Top 3 Risk Factors")
        for var, change in summary['top_risks']:
            st.markdown(f'<div class="risk-badge"><strong>{var}:</strong> {change:+.1f} points</div>', unsafe_allow_html=True)
        
        st.subheader("Recommended Immediate Interventions")
        for rec in summary['recommendations']:
            st.write(rec)
        
        colA, colB = st.columns(2)
        with colA:
            st.plotly_chart(make_radar_chart(st.session_state.baseline, "Baseline", "#006600"), use_container_width=True)
        with colB:
            st.plotly_chart(make_radar_chart(st.session_state.current, "After Scenario", "#cc0000"), use_container_width=True)

# ========================= TAB 2: Citizens Pulse =========================
with tab2:
    st.header("Citizens Pulse")
    
    if st.session_state.current == st.session_state.baseline:
        st.info("Run a scenario first to see how real Kenyans react.")
    else:
        with st.spinner("Sampling 24 diverse Nairobi residents..."):
            people = sample_nairobians(st.session_state.current)
        
        age_filter = st.multiselect("Age Group", options=["18-30", "31-45", "46+"], default=["18-30", "31-45", "46+"], key="age_filter")
        mood_filter = st.multiselect("Mood", options=["Happy","Neutral","Angry","Resigned"], default=["Happy","Neutral","Angry","Resigned"], key="mood_filter")
        
        age_mask = pd.Series(False, index=people.index)
        if "18-30" in age_filter: age_mask |= people["Age"].between(18, 30)
        if "31-45" in age_filter: age_mask |= people["Age"].between(31, 45)
        if "46+" in age_filter: age_mask |= people["Age"] >= 46
        
        filtered = people[age_mask & people["Mood"].isin(mood_filter)]
        st.caption(f"Showing {len(filtered)} of 24 personas")
        
        cols = st.columns(4)
        for idx, (_, p) in enumerate(filtered.iterrows()):
            with cols[idx % 4]:
                mood_color = {"Happy":"#28a745","Neutral":"#6c757d","Angry":"#dc3545","Resigned":"#6f42c1"}[p["Mood"]]
                st.markdown(f"""
                <div style="background:white;border:2px solid {mood_color};border-radius:12px;padding:15px;margin:10px 0;box-shadow:0 4px 8px rgba(0,0,0,0.1);">
                    <img src="{p['Avatar']}" width="70" style="border-radius:50%;display:block;margin:0 auto 10px;">
                    <b style="color:#006600;font-size:1.1em;">{p['Name']}</b><br>
                    <small style="color:#666;">{p['Age']} • {p['Job']}</small><br>
                    <span style="color:{mood_color};font-weight:bold;">● {p['Mood']}</span><br>
                    <div style="background:#f8f9fa;padding:5px;border-radius:5px;margin:5px 0;">
                        <small>Protest Likelihood:</small><br><b style="font-size:1.2em;color:#cc0000;">{p['Protest %']}</b>
                    </div>
                    <i style="color:#444;font-size:0.9em;">“{p['Sentiment']}”</i>
                </div>
                """, unsafe_allow_html=True)

# ========================= TAB 3: Intervention Lab =========================
with tab3:
    st.header("Intervention Lab")
    
    if st.session_state.current == st.session_state.baseline:
        st.info("Run a scenario first to test interventions against it.")
    elif not st.session_state.last_scenario_effects:
        st.warning("No scenario data found. Please run a scenario again.")
    else:
        st.subheader(f"Testing Interventions Against: **{st.session_state.last_scenario}**")
        
        effects = st.session_state.last_scenario_effects
        affected_vars = [f"**{k}** ({v:+.1f})" for k, v in effects.items() if abs(v) > 5]
        st.caption(f"Most impacted: {', '.join(affected_vars)}")
        
        st.subheader("Recommended Interventions")
        recommended = []
        for var, impact in effects.items():
            if abs(impact) > 5:
                for intervention in VARIABLE_TO_INTERVENTIONS.get(var, []):
                    if intervention in INTERVENTIONS and intervention not in recommended:
                        recommended.append(intervention)
        
        if recommended:
            cols = st.columns(3)
            for i, intervention in enumerate(recommended[:6]):
                with cols[i % 3]:
                    if st.button(intervention, key=f"apply_{intervention}", use_container_width=True):
                        intervention_effects = INTERVENTIONS.get(intervention, {})
                        st.session_state.current = apply_scenario(st.session_state.current, intervention_effects, 1.0)
                        st.success(f"Applied: {intervention}")
                        st.rerun()
        else:
            st.info("No specific interventions recommended for this scenario.")
        
        st.divider()
        baseline_score = calculate_stability_score(st.session_state.baseline)
        scenario_score = calculate_stability_score(st.session_state.current)
        
        col_score1, col_score2 = st.columns(2)
        with col_score1:
            st.markdown('<div class="metric-box"><h3>Baseline</h3><h2 style="color:#006600;">{:.1f}</h2></div>'.format(baseline_score), unsafe_allow_html=True)
        with col_score2:
            st.markdown('<div class="metric-box"><h3>Current (Post-Scenario)</h3><h2 style="color:#cc0000;">{:.1f}</h2></div>'.format(scenario_score), unsafe_allow_html=True)
        
        st.plotly_chart(make_radar_chart(st.session_state.current, "Current State", "#6c757d"), use_container_width=True)

# Reset
with st.sidebar:
    st.markdown("---")
    if st.button("Reset All", type="primary"):
        st.session_state.current = national_state.copy()
        st.session_state.baseline = national_state.copy()
        st.session_state.last_scenario = None
        st.session_state.last_scenario_effects = None
        st.rerun()
    
    st.markdown("---")
    st.caption("SimJamii v2.1")
    st.caption("Synthetic data for demonstration only")