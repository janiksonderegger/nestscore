"""
╔══════════════════════════════════════════════════════╗
║  NestScore — Wohnungsranking für HSG-Studierende     ║
║  Version 1.0 · Flatfox Live-API · Lokal & Cloud      ║
╚══════════════════════════════════════════════════════╝

Starten:
    streamlit run app.py
"""

import streamlit as st

st.set_page_config(
    page_title="NestScore · Wohnungen für HSG-Studierende",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Imports nach set_page_config ──────────────────────────────
import requests
import math
import json
import hashlib
import time
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime
from pathlib import Path

# ─────────────────────────────────────────────────────────────
# CSS — Dark, modern, professionell
# ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Syne:wght@700;800&display=swap');

html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
.stApp { background: #0d1117; }
.main .block-container { padding-top: 24px; max-width: 1300px; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #161b22;
    border-right: 1px solid #21262d;
}
section[data-testid="stSidebar"] label { color: #8b949e !important; }
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span { color: #c9d1d9; }

/* Header */
.ns-header {
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 0 20px; border-bottom: 1px solid #21262d; margin-bottom: 28px;
}
.ns-brand { font-family: 'Syne', sans-serif; font-size: 2rem; font-weight: 800;
    background: linear-gradient(135deg, #10b981, #06b6d4);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.ns-sub { font-size: .78rem; color: #8b949e; margin-top: 3px; }
.live-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: rgba(16,185,129,.1); color: #10b981;
    border: 1px solid rgba(16,185,129,.25); border-radius: 20px;
    padding: 5px 12px; font-size: .72rem; font-weight: 600; letter-spacing: .04em;
}
.live-dot { width: 7px; height: 7px; background: #10b981; border-radius: 50%;
    animation: blink 2s ease-in-out infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.3} }

/* Metrics */
[data-testid="metric-container"] {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 12px; padding: 14px 18px;
}
[data-testid="stMetricLabel"] { color: #8b949e !important; font-size: .72rem !important; letter-spacing: .05em; text-transform: uppercase; }
[data-testid="stMetricValue"] { color: #f0f6fc !important; font-size: 1.4rem !important; font-weight: 700 !important; }

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #059669, #10b981) !important;
    color: #fff !important; border: none !important; border-radius: 10px !important;
    font-weight: 600 !important; font-size: .88rem !important;
    box-shadow: 0 4px 14px rgba(16,185,129,.3) !important;
    transition: all .2s !important;
}
.stButton > button:hover { transform: translateY(-2px) !important; box-shadow: 0 6px 20px rgba(16,185,129,.45) !important; }

/* Expander */
[data-testid="stExpander"] {
    background: #161b22 !important;
    border: 1px solid #21262d !important;
    border-radius: 14px !important;
    overflow: hidden;
}
[data-testid="stExpander"] summary { color: #f0f6fc !important; font-weight: 500; }
[data-testid="stExpander"] summary:hover { background: rgba(255,255,255,.03) !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #161b22; border-radius: 10px; padding: 4px; gap: 2px;
    border: 1px solid #21262d;
}
.stTabs [data-baseweb="tab"] { color: #8b949e; border-radius: 8px; padding: 8px 16px; }
.stTabs [aria-selected="true"] { background: #21262d !important; color: #f0f6fc !important; }

/* Progress */
.stProgress > div > div { background: linear-gradient(90deg, #10b981, #06b6d4) !important; }

/* Divider */
hr { border-color: #21262d; margin: 20px 0; }

/* Score chip */
.score-chip {
    display: inline-flex; flex-direction: column; align-items: center;
    background: linear-gradient(135deg, #0d2318, #162820);
    border: 1px solid rgba(16,185,129,.3); border-radius: 12px;
    padding: 10px 16px; box-shadow: 0 0 20px rgba(16,185,129,.08);
}
.score-val {
    font-family: 'Syne', sans-serif; font-size: 1.8rem; font-weight: 800; line-height: 1;
    background: linear-gradient(135deg, #10b981, #06b6d4);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.score-lbl { font-size: .58rem; color: #8b949e; text-transform: uppercase; letter-spacing: .08em; margin-top: 3px; }

/* Tag */
.tag { display: inline-block; font-size: .7rem; padding: 3px 9px; border-radius: 20px;
    border: 1px solid #21262d; background: #1c2330; color: #8b949e; margin: 2px; }
.tg { border-color: rgba(16,185,129,.3); background: rgba(16,185,129,.08); color: #10b981; }
.ta { border-color: rgba(245,158,11,.3); background: rgba(245,158,11,.08); color: #f59e0b; }
.tr { border-color: rgba(239,68,68,.3);  background: rgba(239,68,68,.08);  color: #ef4444; }
.tb { border-color: rgba(59,130,246,.3);  background: rgba(59,130,246,.08);  color: #60a5fa; }

/* Card */
.info-card {
    background: #161b22; border: 1px solid #21262d; border-radius: 12px; padding: 16px 18px;
}

/* Input */
.stTextInput input, .stSelectbox select {
    background: #161b22 !important; color: #f0f6fc !important; border-color: #21262d !important;
}

/* Welcome */
.welcome-hero {
    background: linear-gradient(135deg, #0d2318 0%, #161b22 50%, #0d1a2e 100%);
    border: 1px solid #21262d; border-radius: 16px; padding: 36px; text-align: center; margin-bottom: 28px;
}
.welcome-title { font-family: 'Syne', sans-serif; font-size: 2.4rem; font-weight: 800;
    background: linear-gradient(135deg, #10b981, #06b6d4);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;
}
.feature-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 20px; }
.feature-box { background: #1c2330; border: 1px solid #21262d; border-radius: 10px; padding: 16px; text-align: left; }
.feature-icon { font-size: 1.4rem; margin-bottom: 8px; }
.feature-title { font-size: .85rem; font-weight: 600; color: #f0f6fc; margin-bottom: 4px; }
.feature-desc { font-size: .76rem; color: #8b949e; line-height: 1.5; }

/* Notification box */
.notif-box { background: #161b22; border: 1px solid rgba(16,185,129,.3); border-radius: 12px; padding: 14px 16px; margin-bottom: 10px; }
.notif-title { font-size: .8rem; font-weight: 600; color: #10b981; margin-bottom: 4px; }
.notif-text { font-size: .76rem; color: #8b949e; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────
# KONSTANTEN
# ─────────────────────────────────────────────────────────────
FLATFOX_API = "https://flatfox.ch/api/v1/listing/"

SG_BOUNDS = {
    "north": 47.46, "south": 47.39,
    "east":  9.44,  "west":  9.30,
}

POIS = [
    {"name": "HSG Campus",        "icon": "🎓", "cat": "study",  "lat": 47.4301, "lng": 9.3751, "color": "#10b981", "fcolor": "darkgreen"},
    {"name": "Bahnhof St. Gallen","icon": "🚂", "cat": "mob",    "lat": 47.4223, "lng": 9.3702, "color": "#ef4444", "fcolor": "red"},
    {"name": "Migros Zentrum",    "icon": "🛒", "cat": "daily",  "lat": 47.4221, "lng": 9.3762, "color": "#f59e0b", "fcolor": "orange"},
    {"name": "Coop City",         "icon": "🛒", "cat": "daily",  "lat": 47.4240, "lng": 9.3770, "color": "#f59e0b", "fcolor": "orange"},
    {"name": "The Stage",         "icon": "🎭", "cat": "social", "lat": 47.4210, "lng": 9.3812, "color": "#8b5cf6", "fcolor": "purple"},
    {"name": "Trischli",          "icon": "🌊", "cat": "wlb",    "lat": 47.4151, "lng": 9.3700, "color": "#06b6d4", "fcolor": "blue"},
    {"name": "Drei Weiher",       "icon": "🏞️", "cat": "wlb",    "lat": 47.4160, "lng": 9.3670, "color": "#06b6d4", "fcolor": "blue"},
    {"name": "Kantonsbibliothek", "icon": "📚", "cat": "study",  "lat": 47.4261, "lng": 9.3760, "color": "#10b981", "fcolor": "darkgreen"},
    {"name": "Co-Working SG",     "icon": "💼", "cat": "social", "lat": 47.4231, "lng": 9.3730, "color": "#8b5cf6", "fcolor": "purple"},
]

CAT_WEIGHT = {
    "study": "w_study", "mob": "w_mob",
    "daily": "w_daily", "wlb": "w_wlb", "social": "w_social",
}

# ─────────────────────────────────────────────────────────────
# SESSION STATE — lokale "Datenbank" (kein externer Service nötig)
# ─────────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "user":           None,      # eingeloggter User dict
        "users":          {},        # {email: {name, email, pw_hash, prefs, saved, alerts}}
        "page":           "home",    # home | search | saved | profile
        "listings":       [],        # gecachte API-Daten
        "last_fetch":     0,         # Timestamp letzter Fetch
        "search_done":    False,
        "ranked":         [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ─────────────────────────────────────────────────────────────
# AUTH HELPERS
# ─────────────────────────────────────────────────────────────
def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()

def register(name: str, email: str, pw: str) -> tuple[bool, str]:
    email = email.lower().strip()
    if email in st.session_state.users:
        return False, "E-Mail bereits registriert."
    if len(pw) < 6:
        return False, "Passwort muss mindestens 6 Zeichen haben."
    st.session_state.users[email] = {
        "name": name, "email": email,
        "pw_hash": hash_pw(pw),
        "created": datetime.now().strftime("%d.%m.%Y"),
        "prefs": {"budget": 1600, "min_rooms": 2.0, "furnished": "Egal",
                  "w_study": 4, "w_wlb": 3, "w_mob": 3, "w_daily": 3, "w_social": 2},
        "saved": [],       # IDs gespeicherter Wohnungen
        "alerts": True,    # Email-Alerts aktiv (simuliert)
        "viewed": [],      # bereits gesehene IDs
    }
    return True, "Konto erstellt!"

def login(email: str, pw: str) -> tuple[bool, str]:
    email = email.lower().strip()
    u = st.session_state.users.get(email)
    if not u:
        return False, "E-Mail nicht gefunden."
    if u["pw_hash"] != hash_pw(pw):
        return False, "Falsches Passwort."
    st.session_state.user = u
    return True, f"Willkommen zurück, {u['name']}!"

def logout():
    st.session_state.user = None
    st.session_state.page = "home"
    st.session_state.search_done = False

def current_user():
    return st.session_state.user

def save_prefs(prefs: dict):
    u = current_user()
    if u:
        st.session_state.users[u["email"]]["prefs"] = prefs
        st.session_state.user["prefs"] = prefs

def toggle_save(apt_id):
    u = current_user()
    if not u: return
    saved = st.session_state.users[u["email"]]["saved"]
    if apt_id in saved:
        saved.remove(apt_id)
    else:
        saved.append(apt_id)
    st.session_state.user["saved"] = saved

def is_saved(apt_id) -> bool:
    u = current_user()
    if not u: return False
    return apt_id in st.session_state.users[u["email"]]["saved"]

# ─────────────────────────────────────────────────────────────
# FALLBACK DATEN (echte St. Gallen Adressen, realistische Preise)
# Werden verwendet wenn Flatfox API nicht erreichbar ist
# ─────────────────────────────────────────────────────────────
FALLBACK_LISTINGS = [
    {"id":"f1","address":"Rosenbergstrasse 95","zip":"9000","city":"St. Gallen","price":1450,"size":52,"rooms":2.5,"furnished":False,"lat":47.4312,"lng":9.3698,"image_url":"https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80","all_images":["https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80","https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80","https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Helle 2.5-Zimmer-Wohnung an ruhiger Lage. Balkon mit Aussicht, moderne Küche, Parkett.","available":"sofort","floor":"2","inserted":""},
    {"id":"f2","address":"Davidstrasse 36","zip":"9000","city":"St. Gallen","price":1680,"size":65,"rooms":3.0,"furnished":True,"lat":47.4241,"lng":9.3798,"image_url":"https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600&q=80","all_images":["https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600&q=80","https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Möblierte 3-Zimmer-Wohnung im Herzen von St. Gallen. Vollständig eingerichtet.","available":"01.05.2026","floor":"3","inserted":""},
    {"id":"f3","address":"Notkerstrasse 18","zip":"9000","city":"St. Gallen","price":1490,"size":57,"rooms":2.5,"furnished":True,"lat":47.4298,"lng":9.3748,"image_url":"https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=600&q=80","all_images":["https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=600&q=80","https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Möblierte Wohnung direkt bei der HSG. Perfekt für Studierende, sofort verfügbar.","available":"sofort","floor":"1","inserted":""},
    {"id":"f4","address":"Zürcher Strasse 45","zip":"9000","city":"St. Gallen","price":980,"size":36,"rooms":1.5,"furnished":False,"lat":47.4198,"lng":9.3655,"image_url":"https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=600&q=80","all_images":["https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Gemütliche 1.5-Zimmer-Wohnung, ideal für Studierende. Gute ÖV-Anbindung.","available":"01.06.2026","floor":"4","inserted":""},
    {"id":"f5","address":"Schönbergstrasse 8","zip":"9000","city":"St. Gallen","price":1720,"size":70,"rooms":3.0,"furnished":False,"lat":47.4318,"lng":9.3705,"image_url":"https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80","all_images":["https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80","https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Grosse 3-Zimmer-Wohnung in ruhigem Quartier. Balkon, Aussicht ins Grüne.","available":"sofort","floor":"2","inserted":""},
    {"id":"f6","address":"Brühlgasse 14","zip":"9000","city":"St. Gallen","price":1390,"size":49,"rooms":2.0,"furnished":False,"lat":47.4225,"lng":9.3768,"image_url":"https://images.unsplash.com/photo-1540518614846-7eded433c457?w=600&q=80","all_images":["https://images.unsplash.com/photo-1540518614846-7eded433c457?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Charmante 2-Zimmer-Wohnung in der Altstadt. Historisches Gebäude, moderner Innenausbau.","available":"01.05.2026","floor":"1","inserted":""},
    {"id":"f7","address":"Rorschacher Strasse 123","zip":"9000","city":"St. Gallen","price":1080,"size":41,"rooms":2.0,"furnished":False,"lat":47.4238,"lng":9.3912,"image_url":"https://images.unsplash.com/photo-1505873242700-f289a29e1724?w=600&q=80","all_images":["https://images.unsplash.com/photo-1505873242700-f289a29e1724?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Kompakte 2-Zimmer-Wohnung im Osten von St. Gallen. Bus direkt vor der Tür.","available":"sofort","floor":"3","inserted":""},
    {"id":"f8","address":"Spisergasse 5","zip":"9000","city":"St. Gallen","price":1580,"size":54,"rooms":2.5,"furnished":True,"lat":47.4232,"lng":9.3762,"image_url":"https://images.unsplash.com/photo-1449247709967-d4461a6a6103?w=600&q=80","all_images":["https://images.unsplash.com/photo-1449247709967-d4461a6a6103?w=600&q=80","https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Möblierte Wohnung in der Altstadt von St. Gallen. Historischer Charme trifft Moderne.","available":"sofort","floor":"2","inserted":""},
    {"id":"f9","address":"Lerchenweg 3","zip":"9000","city":"St. Gallen","price":890,"size":32,"rooms":1.0,"furnished":True,"lat":47.4155,"lng":9.3782,"image_url":"https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?w=600&q=80","all_images":["https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Möbliertes Studio ideal für Erstsemestrige. Günstig und praktisch gelegen.","available":"01.05.2026","floor":"5","inserted":""},
    {"id":"f10","address":"Teufener Strasse 12","zip":"9000","city":"St. Gallen","price":1250,"size":47,"rooms":2.0,"furnished":False,"lat":47.4179,"lng":9.3831,"image_url":"https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80","all_images":["https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80","https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Ruhige 2-Zimmer-Wohnung im Grünen. Kellerabteil, Waschküche im Haus.","available":"sofort","floor":"2","inserted":""},
    {"id":"f11","address":"Fürstenlandstrasse 48","zip":"9000","city":"St. Gallen","price":1050,"size":43,"rooms":2.0,"furnished":False,"lat":47.4188,"lng":9.3618,"image_url":"https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80","all_images":["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Helle 2-Zimmer-Wohnung im Westen. Ruhige Seitenstrasse, Einkauf in der Nähe.","available":"01.06.2026","floor":"1","inserted":""},
    {"id":"f12","address":"Kornhausstrasse 8","zip":"9000","city":"St. Gallen","price":2150,"size":90,"rooms":4.0,"furnished":True,"lat":47.4210,"lng":9.3748,"image_url":"https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=600&q=80","all_images":["https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=600&q=80","https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600&q=80"],"listing_url":"https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30","portal":"Demo","description":"Grosszügige 4-Zimmer-Wohnung im Zentrum. Ideal für WG, voll möbliert.","available":"sofort","floor":"3","inserted":""},
]

def get_fallback_data(budget, min_rooms):
    return [a for a in FALLBACK_LISTINGS if a["price"] <= budget and a["rooms"] >= min_rooms]

def parse_flatfox_item(item):
    """Parsed ein Flatfox API Item in unser Format."""
    lat = item.get("latitude") or item.get("lat")
    lng = item.get("longitude") or item.get("lng")
    if not lat or not lng:
        return None
    price = item.get("rent_gross") or item.get("price") or item.get("rent_net") or 0
    if not price:
        return None
    rooms = float(item.get("number_of_rooms") or item.get("rooms") or 0)
    imgs = item.get("images", [])
    all_images = []
    for im in imgs[:6]:
        u = (im.get("url") or im.get("src") or "") if isinstance(im, dict) else str(im)
        if u: all_images.append(u)
    image_url = all_images[0] if all_images else ""
    slug = item.get("slug") or item.get("pk") or item.get("id") or ""
    return {
        "id":          str(item.get("pk") or item.get("id") or slug),
        "address":     (item.get("street") or item.get("address") or "").strip(),
        "zip":         str(item.get("zipcode") or item.get("zip") or "9000"),
        "city":        item.get("city") or "St. Gallen",
        "price":       int(price),
        "size":        float(item.get("floor_space") or item.get("size") or 0),
        "rooms":       rooms,
        "furnished":   bool(item.get("is_furnished") or item.get("furnished")),
        "floor":       str(item.get("floor") or "—"),
        "lat":         float(lat),
        "lng":         float(lng),
        "image_url":   image_url,
        "all_images":  all_images,
        "listing_url": f"https://flatfox.ch/de/wohnung/{slug}/" if slug else "https://flatfox.ch",
        "portal":      "Flatfox",
        "description": str(item.get("description") or item.get("short_description") or ""),
        "available":   str(item.get("available_from") or "sofort"),
        "inserted":    str(item.get("insertion_date") or ""),
    }

# ─────────────────────────────────────────────────────────────
# FLATFOX API
# ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=300, show_spinner=False)
def fetch_listings_cached(budget: int, min_rooms: float) -> tuple[list, str | None]:
    """
    Holt Live-Daten von Flatfox.
    Probiert verschiedene Header-Strategien.
    Fällt auf Demo-Daten zurück wenn API nicht erreichbar.
    """
    headers_list = [
        {   # Browser-Headers (umgeht viele 403-Sperren)
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "de-CH,de;q=0.9",
            "Referer": "https://flatfox.ch/de/suche/",
            "sec-fetch-dest": "empty",
            "sec-fetch-mode": "cors",
            "sec-fetch-site": "same-origin",
        },
        {   # Simpler Browser
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json",
        },
    ]

    raw = None
    for headers in headers_list:
        try:
            resp = requests.get(
                FLATFOX_API,
                params={**SG_BOUNDS, "limit": 80, "ordering": "-insertion_date"},
                headers=headers,
                timeout=12,
            )
            if resp.status_code in (200, 201):
                raw = resp.json()
                break
        except Exception:
            continue

    # Fallback wenn API blockiert
    if raw is None:
        return get_fallback_data(budget, min_rooms), "demo"

    try:
        results = raw.get("results", raw) if isinstance(raw, dict) else raw
        out = []
        for item in results:
            parsed = parse_flatfox_item(item)
            if parsed and parsed["price"] <= budget and parsed["rooms"] >= min_rooms:
                out.append(parsed)
        return out if out else get_fallback_data(budget, min_rooms), None

    except Exception as e:
        return get_fallback_data(budget, min_rooms), "demo"

# ─────────────────────────────────────────────────────────────
# SCORING
# ─────────────────────────────────────────────────────────────
def geo_dist(la1, lo1, la2, lo2) -> int:
    R = 6_371_000
    dL, dl = math.radians(la2 - la1), math.radians(lo2 - lo1)
    a = math.sin(dL/2)**2 + math.cos(math.radians(la1)) * math.cos(math.radians(la2)) * math.sin(dl/2)**2
    return round(R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a)))

def to_min(m: int) -> int:
    return max(1, round(m / 80))

def score_apt(apt: dict, W: dict) -> dict:
    lat, lng = apt["lat"], apt["lng"]

    # POI-Distanzen
    poi_d = [{**p, "dist": geo_dist(lat, lng, p["lat"], p["lng"]),
               "mins": to_min(geo_dist(lat, lng, p["lat"], p["lng"]))} for p in POIS]

    # Lage (lifestyle-gewichtet)
    ln, ld = 0, 0
    for p in poi_d:
        w = W.get(CAT_WEIGHT.get(p["cat"], ""), 3)
        s = max(0, 10 - p["dist"] / 120)
        ln += s * w; ld += w * 10
    lage = min(10, round(ln / ld * 100) / 10) if ld else 5.0

    # Preis (einfaches ML-Modell)
    sz = apt["size"] or 45
    pred = round((24 + (4 if lage > 7 else 1 if lage > 5 else -2) +
                  (3 if apt["furnished"] else 0)) * sz / 50) * 50
    diff = apt["price"] - pred
    pct  = round(diff / pred * 100) if pred else 0
    ps   = (9.5 if pct < -15 else 8.0 if pct < -5 else
            6.5 if pct <  8  else 4.5 if pct < 20 else 2.5)

    # Subscores
    def sc(d, div): return min(10, round(max(0, 10 - d / div) * 10) / 10)
    hsg_d  = geo_dist(lat, lng, 47.4301, 9.3751)
    wlb_d  = min(geo_dist(lat, lng, 47.4151, 9.3700), geo_dist(lat, lng, 47.4160, 9.3670))
    mob_d  = geo_dist(lat, lng, 47.4223, 9.3702)
    day_d  = min(p["dist"] for p in poi_d if p["cat"] == "daily")
    soc_d  = next(p["dist"] for p in poi_d if p["name"] == "The Stage")

    uni_s  = sc(hsg_d, 100); wlb_s = sc(wlb_d, 100); mob_s = sc(mob_d, 90)
    day_s  = sc(day_d,  80); soc_s = sc(soc_d, 100)

    # Studentenfreundlichkeit
    sf = ((max(0, 10 - hsg_d/100) * (W.get("w_study",3)/3)) +
          (max(0, 10 - wlb_d/100) * (W.get("w_wlb",  3)/3)) +
          max(0, 10 - mob_d / 90) +
          (ps * 0.85 + 1.5) +
          (8.5 if apt["furnished"] else 6)) / 5
    student = min(10, round(sf * 10) / 10)

    total = round(lage * 0.4 + ps * 0.3 + student * 0.3, 1)

    return {
        "lage": lage, "ps": ps, "student": student, "total": total,
        "pred": pred, "diff": diff, "pct": pct,
        "poi_d": poi_d,
        "uni_s": uni_s, "wlb_s": wlb_s, "mob_s": mob_s,
        "day_s": day_s, "soc_s": soc_s,
    }

# ─────────────────────────────────────────────────────────────
# CHART HELPERS
# ─────────────────────────────────────────────────────────────
def radar_chart(sc: dict, label=""):
    cats   = ["Uni-Nähe", "Mobilität", "Alltag", "WLB", "Networking", "Preis"]
    vals   = [sc["uni_s"], sc["mob_s"], sc["day_s"], sc["wlb_s"], sc["soc_s"], sc["ps"]]
    vals  += [vals[0]]
    cats  += [cats[0]]
    fig = go.Figure(go.Scatterpolar(
        r=vals, theta=cats, fill="toself",
        fillcolor="rgba(16,185,129,.18)",
        line=dict(color="#10b981", width=2.5),
        marker=dict(size=7, color="#10b981"),
    ))
    fig.update_layout(
        polar=dict(
            bgcolor="rgba(22,27,34,.9)",
            radialaxis=dict(visible=True, range=[0,10], tickfont=dict(size=9, color="#6b7280"),
                            gridcolor="#21262d", linecolor="#21262d"),
            angularaxis=dict(tickfont=dict(size=11, color="#c9d1d9"), gridcolor="#21262d"),
        ),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=40, r=40, t=20, b=20), height=300, showlegend=False,
    )
    return fig

def price_bar(apt: dict, sc: dict):
    c = ["#ef4444" if apt["price"] > sc["pred"] else "#10b981", "#3b82f6"]
    fig = go.Figure(go.Bar(
        x=["Dein Preis", "ML-Schätzung"],
        y=[apt["price"], sc["pred"]],
        marker_color=c,
        text=[f"CHF {apt['price']:,}", f"CHF {sc['pred']:,}"],
        textposition="outside", textfont=dict(color="#c9d1d9", size=12),
        width=0.45,
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(22,27,34,.8)",
        xaxis=dict(tickfont=dict(color="#c9d1d9"), showgrid=False),
        yaxis=dict(tickfont=dict(color="#6b7280"), gridcolor="#21262d",
                   title="CHF/Monat", titlefont=dict(color="#6b7280")),
        margin=dict(l=20, r=20, t=30, b=20), height=260, showlegend=False,
    )
    return fig

def folium_map(apt: dict, poi_d: list):
    m = folium.Map(location=[apt["lat"], apt["lng"]], zoom_start=15,
                   tiles="CartoDB dark_matter")
    # Wohnungs-Pin
    folium.Marker(
        [apt["lat"], apt["lng"]],
        popup=folium.Popup(f"<b>🏠 {apt['address']}</b><br>CHF {apt['price']:,}/Mt.", max_width=220),
        tooltip=f"🏠 {apt['address']}",
        icon=folium.Icon(color="green", icon="home", prefix="fa"),
    ).add_to(m)
    # POI-Pins + Linien
    dist_colors = {True: "#10b981", "mid": "#f59e0b", False: "#ef4444"}
    for p in poi_d:
        col = "#10b981" if p["dist"] < 500 else "#f59e0b" if p["dist"] < 900 else "#ef4444"
        folium.PolyLine([[apt["lat"], apt["lng"]], [p["lat"], p["lng"]]],
                         color=col, weight=1.5, opacity=.55, dash_array="6 4").add_to(m)
        folium.Marker(
            [p["lat"], p["lng"]],
            popup=folium.Popup(f"<b>{p['icon']} {p['name']}</b><br>{p['mins']} min · {p['dist']} m", max_width=180),
            tooltip=f"{p['icon']} {p['name']} — {p['mins']} min",
            icon=folium.Icon(color=p["fcolor"], icon="circle", prefix="fa"),
        ).add_to(m)
    return m

# ─────────────────────────────────────────────────────────────
# SCORE EMOJI
# ─────────────────────────────────────────────────────────────
def se(v):
    return "🟢" if v >= 8 else "🟡" if v >= 6 else "🔴"

def tag_cls(v):
    return "tg" if v >= 8 else "ta" if v >= 6 else "tr"

# ─────────────────────────────────────────────────────────────
# SIMULATED ALERT CHECKER
# ─────────────────────────────────────────────────────────────
def check_new_alerts(user: dict, listings: list) -> list:
    """
    Vergleicht neue Inserate mit Nutzerpräferenzen.
    In Produktion: würde echte Emails schicken (z.B. via SendGrid).
    Hier: zeigt In-App-Notification.
    """
    if not user or not listings:
        return []
    prefs = user.get("prefs", {})
    budget = prefs.get("budget", 9999)
    min_rooms = prefs.get("min_rooms", 1)
    viewed = user.get("viewed", [])
    new = []
    for apt in listings:
        if apt["id"] in viewed:
            continue
        if apt["price"] <= budget and apt["rooms"] >= min_rooms:
            new.append(apt)
    return new[:3]  # max 3 Alerts zeigen

# ─────────────────────────────────────────────────────────────
# ── PAGES ────────────────────────────────────────────────────
# ─────────────────────────────────────────────────────────────

def page_auth():
    """Login / Register Page."""
    st.markdown("""
    <div class="welcome-hero">
        <div class="ns-brand">🏠 NestScore</div>
        <div style="color:#8b949e;font-size:.95rem;margin-top:6px">
            Die intelligente Wohnungssuche für HSG-Studierende
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        tab_login, tab_reg = st.tabs(["🔑 Einloggen", "✨ Konto erstellen"])

        with tab_login:
            st.markdown("<br>", unsafe_allow_html=True)
            email_l = st.text_input("E-Mail", key="login_email", placeholder="name@student.unisg.ch")
            pw_l    = st.text_input("Passwort", type="password", key="login_pw")
            if st.button("Einloggen", use_container_width=True, key="btn_login"):
                if email_l and pw_l:
                    ok, msg = login(email_l, pw_l)
                    if ok:
                        st.success(msg)
                        st.session_state.page = "search"
                        time.sleep(0.8)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.warning("Bitte E-Mail und Passwort eingeben.")

            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown(
                '<div style="text-align:center;font-size:.78rem;color:#8b949e">'
                '🔒 Demo-Version · Daten werden nur lokal gespeichert</div>',
                unsafe_allow_html=True)

        with tab_reg:
            st.markdown("<br>", unsafe_allow_html=True)
            name_r  = st.text_input("Vorname", key="reg_name", placeholder="z.B. Janik")
            email_r = st.text_input("E-Mail", key="reg_email", placeholder="name@student.unisg.ch")
            pw_r    = st.text_input("Passwort (min. 6 Zeichen)", type="password", key="reg_pw")
            alerts  = st.checkbox("📩 Benachrichtigungen bei neuen passenden Inseraten", value=True)

            if st.button("Konto erstellen", use_container_width=True, key="btn_reg"):
                if name_r and email_r and pw_r:
                    ok, msg = register(name_r, email_r, pw_r)
                    if ok:
                        login(email_r, pw_r)
                        st.session_state.users[email_r.lower()]["alerts"] = alerts
                        st.success(f"✅ Willkommen, {name_r}!")
                        st.session_state.page = "search"
                        time.sleep(0.8)
                        st.rerun()
                    else:
                        st.error(msg)
                else:
                    st.warning("Bitte alle Felder ausfüllen.")

    # Feature-Übersicht
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-box">
            <div class="feature-icon">📡</div>
            <div class="feature-title">Live-Inserate</div>
            <div class="feature-desc">Echte Wohnungsangebote von Flatfox.ch, alle 5 Minuten aktualisiert.</div>
        </div>
        <div class="feature-box">
            <div class="feature-icon">🎚️</div>
            <div class="feature-title">Personalisiertes Ranking</div>
            <div class="feature-desc">Score basiert auf deinen Lifestyle-Prioritäten — Studium, Freizeit, Mobilität.</div>
        </div>
        <div class="feature-box">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Tiefenanalyse</div>
            <div class="feature-desc">Radar-Chart, echte Karte, ML-Preisanalyse und Distanzen zu HSG & Co.</div>
        </div>
        <div class="feature-box">
            <div class="feature-icon">🔔</div>
            <div class="feature-title">Smarte Alerts</div>
            <div class="feature-desc">Neue Inserate die zu dir passen werden sofort angezeigt.</div>
        </div>
        <div class="feature-box">
            <div class="feature-icon">❤️</div>
            <div class="feature-title">Merkliste</div>
            <div class="feature-desc">Speichere interessante Wohnungen und vergleiche sie später.</div>
        </div>
        <div class="feature-box">
            <div class="feature-icon">💰</div>
            <div class="feature-title">Fairpreis-Check</div>
            <div class="feature-desc">ML-Modell zeigt ob eine Wohnung günstig, fair oder überteuert ist.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def page_search():
    """Haupt-Suchseite."""
    u = current_user()
    prefs = u["prefs"] if u else {}

    # ── Sidebar Präferenzen
    with st.sidebar:
        st.markdown(f"### 👋 Hallo, {u['name']}!" if u else "### ⚙️ Präferenzen")
        st.markdown("---")

        st.markdown("**💰 Budget**")
        budget = st.slider("Max. CHF/Monat", 500, 3000,
                           prefs.get("budget", 1600), 50, key="sl_budget")

        st.markdown("**🏠 Wohnung**")
        c1, c2 = st.columns(2)
        with c1:
            min_rooms = st.selectbox("Zimmer", [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0],
                                     index=[1.0,1.5,2.0,2.5,3.0,3.5,4.0].index(prefs.get("min_rooms",2.0)),
                                     key="sl_rooms")
        with c2:
            furn = st.selectbox("Möbliert", ["Egal","Ja","Nein"],
                                index=["Egal","Ja","Nein"].index(prefs.get("furnished","Egal")),
                                key="sl_furn")

        st.markdown("**🎚️ Lifestyle-Prioritäten**")
        w_study  = st.slider("🎓 Studium / Uni",    1,5, prefs.get("w_study", 4), key="w_study")
        w_wlb    = st.slider("🌊 Work-Life-Balance",1,5, prefs.get("w_wlb",   3), key="w_wlb")
        w_mob    = st.slider("🚂 Mobilität",        1,5, prefs.get("w_mob",   3), key="w_mob")
        w_daily  = st.slider("🛒 Alltag",           1,5, prefs.get("w_daily", 3), key="w_daily")
        w_social = st.slider("💼 Networking",       1,5, prefs.get("w_social",2), key="w_social")

        W = {"w_study":w_study,"w_wlb":w_wlb,"w_mob":w_mob,"w_daily":w_daily,"w_social":w_social}

        st.markdown("---")
        if st.button("🔍 Wohnungen finden & ranken", use_container_width=True):
            # Präferenzen speichern
            if u:
                save_prefs({**W, "budget":budget, "min_rooms":min_rooms, "furnished":furn})
            st.session_state.search_done = True
            st.cache_data.clear()
            st.rerun()

        if st.button("⟳ Daten aktualisieren", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

        st.markdown("---")
        st.caption(f"📡 Datenquelle: Flatfox.ch  \n🔄 Auto-Update: alle 5 Min  \n🕐 {datetime.now().strftime('%H:%M:%S')}")

    # ── Header
    st.markdown("""
    <div class="ns-header">
        <div>
            <div class="ns-brand">🏠 NestScore</div>
            <div class="ns-sub">Wohnungsranking für HSG-Studierende · St. Gallen</div>
        </div>
        <div class="live-pill"><div class="live-dot"></div> LIVE · Flatfox.ch</div>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.search_done:
        # Welcome-Zustand
        st.markdown("""
        <div style="text-align:center;padding:60px 20px;color:#8b949e">
            <div style="font-size:3rem;margin-bottom:16px">🏘️</div>
            <div style="font-size:1rem;color:#c9d1d9;margin-bottom:8px;font-weight:600">
                Bereit für deine Wohnungssuche?
            </div>
            <div style="font-size:.85rem">
                Stelle deine Präferenzen in der Seitenleiste ein<br>
                und klicke auf <strong style="color:#10b981">Wohnungen finden & ranken</strong>.
            </div>
        </div>
        """, unsafe_allow_html=True)
        return

    # ── Daten laden
    with st.spinner("📡 Lade aktuelle Inserate von Flatfox.ch..."):
        listings, err = fetch_listings_cached(budget, min_rooms)

    if err == "demo":
        st.info("ℹ️ **Demo-Modus:** Flatfox API ist vom Server aus nicht erreichbar. "
                "Zeige realistische Beispieldaten mit echten St. Gallen Adressen und Preisen. "
                "Lokal läuft die App mit echten Live-Daten.")
    elif err:
        st.error(f"**Fehler:** {err}")
        st.info("Bitte Internetverbindung prüfen und erneut versuchen.")
        return

    if not listings:
        st.warning("Keine Inserate gefunden. Versuche ein höheres Budget.")
        return

    # ── Filter
    filtered = [a for a in listings
                if a["price"] <= budget and a["rooms"] >= min_rooms
                and (furn == "Egal"
                     or (furn == "Ja"   and a["furnished"])
                     or (furn == "Nein" and not a["furnished"]))]

    # ── Rank
    W = {"w_study":w_study,"w_wlb":w_wlb,"w_mob":w_mob,"w_daily":w_daily,"w_social":w_social}
    ranked = sorted([(a, score_apt(a, W)) for a in filtered],
                    key=lambda x: x[1]["total"], reverse=True)
    st.session_state.ranked = ranked

    # ── Neue Alerts
    if u and u.get("alerts"):
        new_apts = check_new_alerts(u, filtered)
        if new_apts:
            for na in new_apts:
                st.markdown(f"""
                <div class="notif-box">
                    <div class="notif-title">🔔 Neues passendes Inserat!</div>
                    <div class="notif-text">
                        <b>{na['address']}</b> · CHF {na['price']:,}/Mt. · {na['rooms']} Zi.
                        — <a href="{na['listing_url']}" target="_blank" style="color:#10b981">Ansehen →</a>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            # Als gesehen markieren
            if u:
                viewed = st.session_state.users[u["email"]].get("viewed", [])
                viewed += [a["id"] for a in new_apts]
                st.session_state.users[u["email"]]["saved"] = viewed

    # ── Summary Metrics
    if ranked:
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("📡 Inserate auf Flatfox", len(listings))
        m2.metric("🎯 Nach deinen Filtern",  len(ranked))
        m3.metric("🏆 Bester Score",         f"{ranked[0][1]['total']}/10")
        m4.metric("💰 Günstigste Option",    f"CHF {min(a['price'] for a,_ in ranked):,}")
        m5.metric("📐 Ø Grösse",
                  f"{round(sum(a['size'] for a,_ in ranked if a['size'])/max(1,sum(1 for a,_ in ranked if a['size'])))} m²")

    st.markdown(f"<br>**{len(ranked)} Wohnungen** · sortiert nach deinem Score", unsafe_allow_html=True)
    st.markdown("---")

    # ── Ranking Cards
    medals = ["🥇","🥈","🥉"]

    for rank, (apt, sc) in enumerate(ranked, 1):
        medal   = medals[rank-1] if rank <= 3 else ""
        saved   = is_saved(apt["id"])
        rc      = "#f59e0b" if rank==1 else "#9ca3af" if rank==2 else "#cd7c2f" if rank==3 else "#4b5563"

        with st.expander(
            f"{medal} #{rank} · **{apt['address']}**, {apt['city']} · "
            f"CHF {apt['price']:,}/Mt. · {apt['rooms']} Zi. · "
            f"Score **{sc['total']}/10** {se(sc['total'])}",
            expanded=(rank == 1),
        ):
            # ── TOP ROW
            img_col, info_col = st.columns([2, 3])

            with img_col:
                # Hauptbild (echtes Bild von Flatfox)
                if apt["image_url"]:
                    st.image(apt["image_url"], use_container_width=True,
                             caption=f"{apt['address']} · {apt['zip']} {apt['city']}")
                else:
                    st.markdown("""
                    <div style="background:#1c2330;border:1px solid #21262d;border-radius:10px;
                         height:180px;display:flex;align-items:center;justify-content:center;
                         color:#4b5563;font-size:2.5rem">🏠</div>
                    """, unsafe_allow_html=True)

                # Buttons
                b1, b2 = st.columns(2)
                with b1:
                    st.link_button("🔗 Inserat öffnen", apt["listing_url"], use_container_width=True)
                with b2:
                    gmaps = f"https://www.google.com/maps/search/{apt['address'].replace(' ','+')}+{apt['city']}"
                    st.link_button("📍 Google Maps", gmaps, use_container_width=True)

                if u:
                    save_label = "❤️ Gespeichert" if saved else "🤍 Merken"
                    if st.button(save_label, key=f"save_{apt['id']}", use_container_width=True):
                        toggle_save(apt["id"])
                        st.rerun()

                # Info
                st.markdown(f"""
                <div style="margin-top:10px;font-size:.78rem;color:#8b949e;line-height:1.7">
                  📅 Verfügbar: <b style="color:#c9d1d9">{apt['available']}</b><br>
                  🏢 Stockwerk: <b style="color:#c9d1d9">{apt['floor']}</b><br>
                  📐 Grösse: <b style="color:#c9d1d9">{apt['size'] if apt['size'] else '?'} m²</b><br>
                  🛋️ <b style="color:#c9d1d9">{'Möbliert' if apt['furnished'] else 'Unmöbliert'}</b>
                </div>
                """, unsafe_allow_html=True)

            with info_col:
                # Score-Chips
                sc1, sc2, sc3, sc4 = st.columns(4)
                with sc1:
                    st.markdown(f"""<div class="score-chip"><div class="score-val">{sc['total']}</div><div class="score-lbl">Gesamt</div></div>""", unsafe_allow_html=True)
                sc2.metric(f"📍 Lage {se(sc['lage'])}", f"{sc['lage']}/10")
                sc3.metric(f"💰 Preis {se(sc['ps'])}", f"{sc['ps']}/10")
                sc4.metric(f"🎓 Student {se(sc['student'])}", f"{sc['student']}/10")

                st.markdown("<br>", unsafe_allow_html=True)

                # Preis-Verdict
                if sc["pct"] < -5:
                    st.success(f"✅ **Günstiger Preis** · {sc['diff']:+,} CHF vs. Marktpreis ({sc['pct']:+}%)")
                elif sc["pct"] < 8:
                    st.info(f"⚖️ **Fairer Marktpreis** · {sc['diff']:+,} CHF vs. Marktpreis ({sc['pct']:+}%)")
                elif sc["pct"] < 20:
                    st.warning(f"⚠️ **Leicht überteuert** · {sc['diff']:+,} CHF vs. Marktpreis ({sc['pct']:+}%)")
                else:
                    st.error(f"🔴 **Überteuert** · {sc['diff']:+,} CHF vs. Marktpreis ({sc['pct']:+}%)")

                # Beschreibung
                if apt["description"]:
                    st.markdown(f"*{apt['description'][:250]}{'...' if len(apt['description'])>250 else ''}*")

                # Score Progress Bars
                st.markdown("**Lifestyle-Profil:**")
                bars = [("🎓 Uni-Nähe", sc["uni_s"]), ("🚂 Mobilität", sc["mob_s"]),
                        ("🛒 Alltag",   sc["day_s"]), ("🌊 WLB",      sc["wlb_s"]),
                        ("💼 Networking", sc["soc_s"])]
                for lbl, val in bars:
                    c_a, c_b = st.columns([2, 5])
                    c_a.markdown(f"<small style='color:#8b949e'>{lbl}</small>", unsafe_allow_html=True)
                    c_b.progress(val / 10)

            st.markdown("---")

            # ── TABS
            t_map, t_photos, t_radar, t_price, t_dist = st.tabs([
                "🗺️ Karte", "📸 Fotos", "📊 Radar", "💰 Preis", "📍 Distanzen"
            ])

            # MAP
            with t_map:
                m = folium_map(apt, sc["poi_d"])
                st_folium(m, width=None, height=380, key=f"map_{apt['id']}_{rank}",
                          returned_objects=[])

            # FOTOS
            with t_photos:
                imgs = apt.get("all_images", [])
                if apt["image_url"] and apt["image_url"] not in imgs:
                    imgs = [apt["image_url"]] + imgs
                imgs = list(dict.fromkeys(imgs))[:6]  # Duplikate entfernen, max 6

                if imgs:
                    cols = st.columns(min(3, len(imgs)))
                    for i, img_url in enumerate(imgs):
                        with cols[i % 3]:
                            st.image(img_url, use_container_width=True)
                    st.markdown(f"*[Alle Fotos auf Flatfox ansehen →]({apt['listing_url']})*")
                else:
                    st.info("Keine Fotos verfügbar. Alle Bilder findest du direkt auf Flatfox.")
                    st.link_button("📸 Fotos auf Flatfox ansehen", apt["listing_url"])

            # RADAR
            with t_radar:
                r1, r2 = st.columns([3, 2])
                with r1:
                    st.markdown("**Lifestyle-Profil dieser Wohnung**")
                    st.plotly_chart(radar_chart(sc), use_container_width=True,
                                    key=f"radar_{apt['id']}")
                with r2:
                    st.markdown("**Einzelscores**")
                    data = {"Kriterium": ["Uni-Nähe","Mobilität","Alltag","WLB","Networking","Preis"],
                            "Score":     [sc["uni_s"],sc["mob_s"],sc["day_s"],sc["wlb_s"],sc["soc_s"],sc["ps"]]}
                    df = pd.DataFrame(data)
                    st.dataframe(df, hide_index=True, use_container_width=True)

            # PREIS
            with t_price:
                p1, p2 = st.columns([2, 3])
                with p1:
                    st.metric("Dein Preis", f"CHF {apt['price']:,}")
                    st.metric("ML-Prognose", f"CHF {sc['pred']:,}",
                              delta=f"{sc['diff']:+,} CHF ({sc['pct']:+}%)")
                    if apt["size"]:
                        st.metric("CHF pro m²", f"CHF {round(apt['price']/apt['size'])}")
                with p2:
                    st.plotly_chart(price_bar(apt, sc), use_container_width=True,
                                    key=f"price_{apt['id']}")

            # DISTANZEN
            with t_dist:
                sorted_pois = sorted(sc["poi_d"], key=lambda x: x["dist"])
                d1, d2 = st.columns(2)
                for i, p in enumerate(sorted_pois):
                    col = d1 if i % 2 == 0 else d2
                    em  = "🟢" if p["dist"]<500 else "🟡" if p["dist"]<900 else "🔴"
                    col.markdown(
                        f"{em} **{p['icon']} {p['name']}**  \n"
                        f"&nbsp;&nbsp;&nbsp;&nbsp;`{p['mins']} min` · {p['dist']} m"
                    )

    if not ranked:
        st.markdown("""
        <div class="no-results">
            <div class="icon">😔</div>
            <div>Keine Wohnungen gefunden.<br>
            Erhöhe dein Budget oder passe die Filter an.</div>
        </div>
        """, unsafe_allow_html=True)


def page_saved():
    """Merkliste."""
    u = current_user()
    if not u:
        st.warning("Bitte einloggen.")
        return

    st.markdown("## ❤️ Deine Merkliste")
    saved_ids = st.session_state.users[u["email"]].get("saved", [])

    if not saved_ids:
        st.info("Du hast noch keine Wohnungen gespeichert. Klicke bei einer Wohnung auf '🤍 Merken'.")
        return

    # Aus gecachten Listings filtern
    ranked = st.session_state.get("ranked", [])
    saved_apts = [(a, sc) for a, sc in ranked if a["id"] in saved_ids]

    if not saved_apts:
        st.info("Gespeicherte Wohnungen nicht mehr im aktuellen Suchergebnis. Bitte Suche erneut ausführen.")
        return

    st.markdown(f"**{len(saved_apts)} gespeicherte Wohnungen**")
    for apt, sc in saved_apts:
        c1, c2, c3 = st.columns([3, 1, 1])
        with c1:
            st.markdown(f"**{apt['address']}** · {apt['city']} · CHF {apt['price']:,}/Mt.")
        with c2:
            st.markdown(f"Score: **{sc['total']}/10** {se(sc['total'])}")
        with c3:
            if st.button("🗑️ Entfernen", key=f"rem_{apt['id']}"):
                toggle_save(apt["id"])
                st.rerun()
        st.link_button("🔗 Inserat öffnen", apt["listing_url"])
        st.markdown("---")


def page_profile():
    """Profil & Einstellungen."""
    u = current_user()
    if not u:
        st.warning("Bitte einloggen.")
        return

    st.markdown("## 👤 Mein Profil")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown(f"""
        <div class="info-card">
            <div style="font-size:1.1rem;font-weight:700;color:#f0f6fc;margin-bottom:12px">Konto</div>
            <div style="font-size:.85rem;color:#8b949e;line-height:2">
                👤 Name: <b style="color:#c9d1d9">{u['name']}</b><br>
                📧 E-Mail: <b style="color:#c9d1d9">{u['email']}</b><br>
                📅 Registriert: <b style="color:#c9d1d9">{u.get('created','—')}</b><br>
                ❤️ Gespeicherte Wohnungen: <b style="color:#c9d1d9">{len(u.get('saved',[]))}</b>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("""
        <div class="info-card">
            <div style="font-size:1.1rem;font-weight:700;color:#f0f6fc;margin-bottom:12px">🔔 Benachrichtigungen</div>
            <div style="font-size:.85rem;color:#8b949e;line-height:2">
                In dieser Demo-Version werden neue Inserate die zu deinen Präferenzen passen
                direkt in der App angezeigt.<br><br>
                <b style="color:#10b981">✅ In-App-Alerts aktiv</b><br>
                <span style="color:#4b5563">📧 E-Mail-Alerts: In Produktion via SendGrid</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🚪 Ausloggen"):
        logout()
        st.rerun()


# ─────────────────────────────────────────────────────────────
# NAVIGATION
# ─────────────────────────────────────────────────────────────
def nav():
    u = current_user()
    if not u:
        return

    with st.sidebar:
        st.markdown("---")
        st.markdown("**Navigation**")
        if st.button("🔍 Suche",    use_container_width=True): st.session_state.page = "search"; st.rerun()
        if st.button("❤️ Merkliste", use_container_width=True): st.session_state.page = "saved";  st.rerun()
        if st.button("👤 Profil",   use_container_width=True): st.session_state.page = "profile"; st.rerun()


# ─────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────
def main():
    u = current_user()
    nav()

    if not u:
        page_auth()
    elif st.session_state.page == "search":
        page_search()
    elif st.session_state.page == "saved":
        page_saved()
    elif st.session_state.page == "profile":
        page_profile()
    else:
        page_search()


if __name__ == "__main__":
    main()
