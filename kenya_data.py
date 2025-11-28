# kenya_data.py

import numpy as np
import random
import networkx as nx

# Define Kenyan counties (limited to 6 for simplicity)
COUNTIES = ["Nairobi", "Mombasa", "Kisumu", "Nakuru", "Kiambu", "Uasingishu"]

# National starting state
national_state = {
    "Economic Pressure": 62,
    "Political Cohesion": 48,
    "Institutional Trust": 38,
    "Youth Frustration": 74,
    "Polarization": 68,
    "External Shock Exposure": 55
}

# County variations (±15 points around national average)
county_variations = {
    "Nairobi": {
        "Economic Pressure": 55,  # Slightly better due to economic hub
        "Political Cohesion": 40,  # More political activity
        "Institutional Trust": 30,  # Lower trust in urban areas
        "Youth Frustration": 85,  # Higher youth unemployment
        "Polarization": 75,  # More diverse population
        "External Shock Exposure": 60  # More exposed to global markets
    },
    "Mombasa": {
        "Economic Pressure": 68,  # Port city, higher inflation
        "Political Cohesion": 52,  # Strong local leadership
        "Institutional Trust": 45,  # Moderate trust
        "Youth Frustration": 70,  # Moderate youth issues
        "Polarization": 65,  # Some ethnic tensions
        "External Shock Exposure": 50  # Coastal vulnerabilities
    },
    "Kisumu": {
        "Economic Pressure": 70,  # Agricultural challenges
        "Political Cohesion": 42,  # Political tensions
        "Institutional Trust": 32,  # Low trust
        "Youth Frustration": 80,  # High youth unemployment
        "Polarization": 78,  # Tribal tensions
        "External Shock Exposure": 58  # Climate vulnerability
    },
    "Nakuru": {
        "Economic Pressure": 58,  # Industrial growth
        "Political Cohesion": 50,  # Moderate cohesion
        "Institutional Trust": 40,  # Moderate trust
        "Youth Frustration": 72,  # Growing youth population
        "Polarization": 62,  # Some regional tensions
        "External Shock Exposure": 52  # Water scarcity issues
    },
    "Kiambu": {
        "Economic Pressure": 55,  # Prosperous county
        "Political Cohesion": 55,  # Strong governance
        "Institutional Trust": 48,  # Higher trust
        "Youth Frustration": 65,  # Lower youth unemployment
        "Polarization": 58,  # Less polarization
        "External Shock Exposure": 48  # Lower exposure
    },
    "Uasingishu": {
        "Economic Pressure": 65,  # Rural economy
        "Political Cohesion": 45,  # Moderate cohesion
        "Institutional Trust": 35,  # Low trust
        "Youth Frustration": 78,  # Youth migration issues
        "Polarization": 70,  # Some tribal tensions
        "External Shock Exposure": 55  # Climate vulnerability
    }
}

# Scenarios dictionary
SCENARIOS = {
    "Finance Bill 2025 passes harshly": {
        "Economic Pressure": -20,
        "Political Cohesion": -15,
        "Institutional Trust": -25,
        "Youth Frustration": -20,
        "Polarization": +15,
        "External Shock Exposure": 0
    },
    "Maize prices +50% (drought)": {
        "Economic Pressure": -25,
        "Political Cohesion": 0,
        "Institutional Trust": -5,
        "Youth Frustration": -25,
        "Polarization": +10,
        "External Shock Exposure": -20
    },
    "#RutoMustGo trends again (Gen Z)": {
        "Economic Pressure": 0,
        "Political Cohesion": -20,
        "Institutional Trust": -20,
        "Youth Frustration": -30,
        "Polarization": +25,
        "External Shock Exposure": 0
    },
    "Trump/USA cuts aid 50%": {
        "Economic Pressure": -15,
        "Political Cohesion": 0,
        "Institutional Trust": 0,
        "Youth Frustration": -10,
        "Polarization": 0,
        "External Shock Exposure": -30
    },
    "New TikTok ban attempted": {
        "Economic Pressure": 0,
        "Political Cohesion": -10,
        "Institutional Trust": -15,
        "Youth Frustration": -25,
        "Polarization": +20,
        "External Shock Exposure": 0
    },
    "IMF releases $500m tranche": {
        "Economic Pressure": +20,
        "Political Cohesion": +10,
        "Institutional Trust": +10,
        "Youth Frustration": +15,
        "Polarization": -10,
        "External Shock Exposure": +15
    },
    "Peaceful elections announced early": {
        "Economic Pressure": +10,
        "Political Cohesion": +25,
        "Institutional Trust": +20,
        "Youth Frustration": +15,
        "Polarization": -20,
        "External Shock Exposure": 0
    }
}

# Narrative viruses
NARRATIVES = [
    {"name": "GMO maize will kill us", "virulence": 1.8},
    {"name": "Government is selling Kenya to China", "virulence": 1.4},
    {"name": "Gen Z revolution loading", "virulence": 2.2}
]

# Kenyan names and Sheng quotes
KENYAN_NAMES = [
    ("Amina", "Wanjiku"), ("Kelvin", "Omondi"), ("Brian", "Otieno"), ("Fatuma", "Hassan"),
    ("Mercy", "Chepchirchir"), ("Victor", "Kipchoge"), ("Shiro", "Mwangi"), ("Hassan", "Ali"),
    ("Grace", "Nyambura"), ("David", "Kariuki"), ("Zainab", "Mukami"), ("Samuel", "Mwaura"),
    ("Lilian", "Kinyanjui"), ("John", "Mutai"), ("Nancy", "Kibet"), ("Peter", "Wanyama"),
    ("Sarah", "Ndung'u"), ("Michael", "Mugo"), ("Joyce", "Kamau"), ("Andrew", "Onyango"),
    ("Faith", "Ochieng"), ("Daniel", "Ngugi"), ("Catherine", "Kamau"), ("Robert", "Maina"),
    ("Emily", "Waithera"), ("Paul", "Kiprop"), ("Tina", "Muthoni"), ("James", "Koech"),
    ("Mary", "Wanjiru"), ("George", "Muchiri"), ("Sandra", "Ogolla"), ("Tony", "Mbugua")
]

SHENG_QUOTES = [
    "Si mnajua hii serikali ni mafia",
    "Gen Z tuko radar kama kawaida",
    "Mambo iko different this time",
    "Tunaeza kuwasha tena any minute",
    "Wasee wamechoka kabisa",
    "Hustle iko tight, trust iko zero",
    "Sisi sijui, tunaweza kumtafuta",
    "Kwanza unafanya uwezo, baadae unafanya uwezo",
    "Ikiwa si wewe, si kila mtu amekuwa mwenye uwezo",
    "Sisi tunatimiza, wengine wanaendelea",
    "Hii ni jambo la Kuku, si la Kaka",
    "Kuna maisha ya nyumbani, kuna maisha ya kwenye jiji",
    "Watu wanaongea kwa sheng, sisi tunachangia",
    "Kuna mtu anayependa kufanya kazi, kuna mtu anayependa kuchangia",
    "Sisi tunaendelea, wengine wanakaa",
    "Hustle ni kitu, lakini trust ni kubwa zaidi",
    "Kwa nini sisi wanaokaribu na kujitahidi?",
    "Wote wana uwezo, wote wana uwezo",
    "Kwa nini wengine wana uwezo, wengine hawana?",
    "Sisi tunatimiza, wengine wanaendelea"
]

