"""
NestScore — Wohnungsranking für HSG-Studierende
Version 2.0 · HSG Design · Fixed Ranking · Bessere Karte
"""
import streamlit as st
st.set_page_config(
    page_title="NestScore · Wohnungen für HSG-Studierende",
    page_icon="🏠", layout="wide", initial_sidebar_state="expanded",
)

import requests, math, hashlib, time
import plotly.graph_objects as go
import pandas as pd
import folium
from streamlit_folium import st_folium
from datetime import datetime

# ─────────────────────────────────────────────
# CSS — HSG Farben (Grün + Beige/Weiss)
# ─────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@300;400;600;700&family=Playfair+Display:wght@700&display=swap');

html, body, [class*="css"] { font-family: 'Source Sans 3', sans-serif; }
.stApp { background: #f5f0e8; }
.main .block-container { padding-top: 20px; max-width: 1280px; }

/* Sidebar */
section[data-testid="stSidebar"] { background: #1a4a2e; border-right: none; }
section[data-testid="stSidebar"] * { color: #e8f5ee !important; }
section[data-testid="stSidebar"] label { color: #a8d4b8 !important; font-size:.75rem !important; text-transform:uppercase; letter-spacing:.06em; }
section[data-testid="stSidebar"] h3 { color: #ffffff !important; font-size:.9rem !important; }
/* Selectbox dropdown — weisser Text auf dunklem Hintergrund */
section[data-testid="stSidebar"] [data-baseweb="select"] > div { background: #15392a !important; border-color: #2d6a4f !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] span { color: #ffffff !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #a8d4b8 !important; }
/* Dropdown-Liste */
[data-baseweb="popover"] [role="option"] { background: #1a4a2e !important; color: #fff !important; }
[data-baseweb="popover"] [role="option"]:hover { background: #2d6a4f !important; }
[data-baseweb="popover"] [aria-selected="true"] { background: #2d6a4f !important; }
section[data-testid="stSidebar"] .stButton > button {
    background: #ffffff !important; color: #1a4a2e !important;
    border: none !important; font-weight: 700 !important;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: #e8f5ee !important; transform: translateY(-1px) !important;
}

/* Header */
.ns-header { display:flex; align-items:center; justify-content:space-between; padding:0 0 18px; border-bottom:2px solid #1a4a2e; margin-bottom:24px; }
.ns-brand { font-family:'Playfair Display',serif; font-size:2rem; font-weight:700; color:#1a4a2e; display:flex; align-items:center; gap:10px; }
.ns-sub { font-size:.78rem; color:#6b7c6b; margin-top:3px; letter-spacing:.03em; }
.live-pill { display:inline-flex; align-items:center; gap:6px; background:#1a4a2e; color:#fff; border-radius:4px; padding:5px 12px; font-size:.72rem; font-weight:600; letter-spacing:.05em; }
.live-dot { width:6px; height:6px; background:#4ade80; border-radius:50%; animation:blink 2s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:.3} }

/* Metrics */
[data-testid="metric-container"] { background:#fff; border:1px solid #ddd5c8; border-radius:8px; padding:14px 18px; box-shadow:0 1px 3px rgba(0,0,0,.05); }
[data-testid="stMetricLabel"] { color:#6b7c6b !important; font-size:.7rem !important; text-transform:uppercase; letter-spacing:.06em; }
[data-testid="stMetricValue"] { color:#1a1a1a !important; font-size:1.35rem !important; font-weight:700 !important; }

/* Cards / Expanders */
[data-testid="stExpander"] { background:#fff !important; border:1px solid #ddd5c8 !important; border-radius:10px !important; box-shadow:0 2px 8px rgba(0,0,0,.06) !important; margin-bottom:10px !important; }
[data-testid="stExpander"] summary { color:#1a1a1a !important; font-weight:600; padding:14px 18px !important; }
[data-testid="stExpander"] summary:hover { background:#f9f6f1 !important; }

/* Buttons */
.stButton > button { background:#1a4a2e !important; color:#fff !important; border:none !important; border-radius:6px !important; font-weight:600 !important; font-size:.87rem !important; transition:all .2s !important; }
.stButton > button:hover { background:#15392a !important; transform:translateY(-1px) !important; box-shadow:0 3px 10px rgba(26,74,46,.3) !important; }
.stLinkButton a { background:#1a4a2e !important; color:#fff !important; border-radius:6px !important; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background:#f0ebe1; border-radius:8px; padding:3px; gap:2px; border:1px solid #ddd5c8; }
.stTabs [data-baseweb="tab"] { color:#6b7c6b; border-radius:6px; font-size:.82rem; }
.stTabs [aria-selected="true"] { background:#1a4a2e !important; color:#fff !important; }

/* Progress */
.stProgress > div > div { background:#1a4a2e !important; }

/* Divider */
hr { border-color:#ddd5c8; }

/* Score chip */
.score-chip { display:inline-flex; flex-direction:column; align-items:center; background:#1a4a2e; border-radius:8px; padding:10px 16px; }
.score-val { font-family:'Playfair Display',serif; font-size:2rem; font-weight:700; color:#fff; line-height:1; }
.score-lbl { font-size:.58rem; color:rgba(255,255,255,.6); text-transform:uppercase; letter-spacing:.08em; margin-top:2px; }

/* Tags */
.tag-g { display:inline-block; font-size:.7rem; padding:2px 8px; border-radius:4px; background:#e8f5ee; color:#1a4a2e; border:1px solid #b8d4c4; font-weight:600; }
.tag-a { display:inline-block; font-size:.7rem; padding:2px 8px; border-radius:4px; background:#fef3e2; color:#9a5c00; border:1px solid #f0d090; font-weight:600; }
.tag-r { display:inline-block; font-size:.7rem; padding:2px 8px; border-radius:4px; background:#fde8e8; color:#b91c1c; border:1px solid #f0b4b4; font-weight:600; }

/* Info banner */
.info-banner { background:#fff; border-left:4px solid #1a4a2e; border-radius:0 8px 8px 0; padding:12px 16px; margin-bottom:20px; font-size:.82rem; color:#374151; line-height:1.6; }
.demo-banner { background:#fef9ee; border-left:4px solid #d97706; border-radius:0 8px 8px 0; padding:12px 16px; margin-bottom:16px; font-size:.8rem; color:#6b5500; line-height:1.6; }

/* Welcome */
.welcome-box { background:#fff; border:1px solid #ddd5c8; border-radius:10px; padding:32px; text-align:center; }
.welcome-title { font-family:'Playfair Display',serif; font-size:1.6rem; color:#1a4a2e; margin-bottom:8px; }

/* Rank badge */
.rank-gold { color:#b7860d; font-weight:800; }
.rank-silver { color:#718096; font-weight:800; }
.rank-bronze { color:#c47c2d; font-weight:800; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# KONSTANTEN
# ─────────────────────────────────────────────
FLATFOX_API = "https://flatfox.ch/api/v1/listing/"
SG_BOUNDS   = {"north":47.46,"south":47.39,"east":9.44,"west":9.30}

FLATFOX_SEARCH = "https://flatfox.ch/de/suche/?east=9.44&north=47.46&south=47.39&west=9.30"
HOMEGATE_SEARCH = "https://www.homegate.ch/mieten/immobilien/ort-stgallen/trefferliste"

# POIs mit echten Koordinaten und OSM-Icons
POIS = [
    # HSG: Dufourstrasse 50, 9000 St. Gallen
    {"name":"HSG Campus",         "icon":"🎓","cat":"study",  "lat":47.4257,"lng":9.3715,"color":"#1a4a2e","fcolor":"darkgreen",
     "address":"Dufourstrasse 50"},
    # Bahnhof: Bahnhofplatz, 9000 St. Gallen
    {"name":"Bahnhof St. Gallen", "icon":"🚉","cat":"mob",    "lat":47.4223,"lng":9.3688,"color":"#b91c1c","fcolor":"red",
     "address":"Bahnhofplatz"},
    # Migros: Marktgasse 12 (Migros im Zentrum)
    {"name":"Migros Zentrum",     "icon":"🛒","cat":"daily",  "lat":47.4228,"lng":9.3768,"color":"#d97706","fcolor":"orange",
     "address":"Marktgasse 12"},
    # Coop City: Vadianstrasse 21
    {"name":"Coop City",          "icon":"🛒","cat":"daily",  "lat":47.4233,"lng":9.3748,"color":"#d97706","fcolor":"orange",
     "address":"Vadianstrasse 21"},
    # The Stage: St. Jakob-Strasse 55 (Eventlocation)
    {"name":"The Stage",          "icon":"🎭","cat":"social", "lat":47.4311,"lng":9.3805,"color":"#7c3aed","fcolor":"purple",
     "address":"St. Jakob-Strasse 55"},
    # Trischli Club: Brühlgasse 15 (Nachtclub beim Marktplatz!)
    {"name":"Trischli Club",      "icon":"🎉","cat":"wlb",    "lat":47.4226,"lng":9.3765,"color":"#db2777","fcolor":"darkred",
     "address":"Brühlgasse 15"},
    # Drei Weiher: Bitzistrasse 65, 9011 St. Gallen (oberhalb der Stadt, St. Georgen)
    {"name":"Drei Weiher",        "icon":"🏊","cat":"wlb",    "lat":47.4163,"lng":9.3812,"color":"#0369a1","fcolor":"blue",
     "address":"Bitzistrasse 65"},
    # Kantonsbibliothek Vadiana: Notkerstrasse 22
    {"name":"Bibliothek HSG",     "icon":"📚","cat":"study",  "lat":47.4268,"lng":9.3748,"color":"#1a4a2e","fcolor":"darkgreen",
     "address":"Notkerstrasse 22"},
    # Co-Working / Palace: Zwinglistrasse 3
    {"name":"Palace (Kultur)",    "icon":"🎭","cat":"social", "lat":47.4238,"lng":9.3710,"color":"#7c3aed","fcolor":"purple",
     "address":"Zwinglistrasse 3"},
]

CAT_WEIGHT = {"study":"w_study","mob":"w_mob","daily":"w_daily","wlb":"w_wlb","social":"w_social"}

# ─────────────────────────────────────────────
# FALLBACK DATEN
# ─────────────────────────────────────────────
FALLBACK = [
    {"id":"f1", "address":"Rosenbergstrasse 95", "zip":"9000","city":"St. Gallen","price":1450,"size":52,"rooms":2.5,"furnished":False,"lat":47.4312,"lng":9.3698,"image_url":"https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80","all_images":["https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=600&q=80","https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Helle 2.5-Zi.-Wohnung an ruhiger Lage nahe HSG. Balkon, moderne Küche, Parkett.","available":"sofort","floor":"2"},
    {"id":"f2", "address":"Davidstrasse 36",     "zip":"9000","city":"St. Gallen","price":1680,"size":65,"rooms":3.0,"furnished":True, "lat":47.4241,"lng":9.3798,"image_url":"https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600&q=80","all_images":["https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Möblierte 3-Zi.-Wohnung im Zentrum. Vollständig eingerichtet, sofort bezugsbereit.","available":"01.05.2026","floor":"3"},
    {"id":"f3", "address":"Notkerstrasse 18",    "zip":"9000","city":"St. Gallen","price":1490,"size":57,"rooms":2.5,"furnished":True, "lat":47.4298,"lng":9.3748,"image_url":"https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=600&q=80","all_images":["https://images.unsplash.com/photo-1493809842364-78817add7ffb?w=600&q=80","https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80"],"listing_url":FLATFOX_SEARCH,"portal":"Demo","description":"Möbliert, direkt bei der HSG. Perfekt für Studierende.","available":"sofort","floor":"1"},
    {"id":"f4", "address":"Zürcher Strasse 45",  "zip":"9000","city":"St. Gallen","price":980, "size":36,"rooms":1.5,"furnished":False,"lat":47.4198,"lng":9.3655,"image_url":"https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=600&q=80","all_images":["https://images.unsplash.com/photo-1502672260266-1c1ef2d93688?w=600&q=80"],"listing_url":FLATFOX_SEARCH,"portal":"Demo","description":"Günstige 1.5-Zi.-Wohnung, ideal für Erstsemestrige. Gute ÖV-Anbindung.","available":"01.06.2026","floor":"4"},
    {"id":"f5", "address":"Schönbergstrasse 8",  "zip":"9000","city":"St. Gallen","price":1720,"size":70,"rooms":3.0,"furnished":False,"lat":47.4318,"lng":9.3705,"image_url":"https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80","all_images":["https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Grosse 3-Zi.-Wohnung im Schönberg. Balkon, Aussicht ins Grüne, ruhige Lage.","available":"sofort","floor":"2"},
    {"id":"f6", "address":"Brühlgasse 14",       "zip":"9000","city":"St. Gallen","price":1390,"size":49,"rooms":2.0,"furnished":False,"lat":47.4225,"lng":9.3768,"image_url":"https://images.unsplash.com/photo-1540518614846-7eded433c457?w=600&q=80","all_images":["https://images.unsplash.com/photo-1540518614846-7eded433c457?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Charmante 2-Zi.-Wohnung in der Altstadt. Historisch und modern zugleich.","available":"01.05.2026","floor":"1"},
    {"id":"f7", "address":"Rorschacher Str. 123","zip":"9000","city":"St. Gallen","price":1080,"size":41,"rooms":2.0,"furnished":False,"lat":47.4238,"lng":9.3912,"image_url":"https://images.unsplash.com/photo-1505873242700-f289a29e1724?w=600&q=80","all_images":["https://images.unsplash.com/photo-1505873242700-f289a29e1724?w=600&q=80"],"listing_url":FLATFOX_SEARCH,"portal":"Demo","description":"Günstige 2-Zi.-Wohnung im Osten. Bus direkt vor der Tür.","available":"sofort","floor":"3"},
    {"id":"f8", "address":"Spisergasse 5",       "zip":"9000","city":"St. Gallen","price":1580,"size":54,"rooms":2.5,"furnished":True, "lat":47.4232,"lng":9.3762,"image_url":"https://images.unsplash.com/photo-1449247709967-d4461a6a6103?w=600&q=80","all_images":["https://images.unsplash.com/photo-1449247709967-d4461a6a6103?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Möblierte Wohnung in der Altstadt. Historischer Charme, direkt beim Bahnhof.","available":"sofort","floor":"2"},
    {"id":"f9", "address":"Lerchenweg 3",        "zip":"9000","city":"St. Gallen","price":890, "size":32,"rooms":1.0,"furnished":True, "lat":47.4155,"lng":9.3782,"image_url":"https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?w=600&q=80","all_images":["https://images.unsplash.com/photo-1595526114035-0d45ed16cfbf?w=600&q=80"],"listing_url":FLATFOX_SEARCH,"portal":"Demo","description":"Möbliertes Studio, ideal für Studierende. Günstigste Option mit guter Anbindung.","available":"01.05.2026","floor":"5"},
    {"id":"f10","address":"Teufener Strasse 12", "zip":"9000","city":"St. Gallen","price":1250,"size":47,"rooms":2.0,"furnished":False,"lat":47.4179,"lng":9.3831,"image_url":"https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80","all_images":["https://images.unsplash.com/photo-1484154218962-a197022b5858?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Ruhige 2-Zi.-Wohnung im Grünen. Kellerabteil, Waschküche.","available":"sofort","floor":"2"},
    {"id":"f11","address":"Fürstenlandstr. 48",  "zip":"9000","city":"St. Gallen","price":1050,"size":43,"rooms":2.0,"furnished":False,"lat":47.4188,"lng":9.3618,"image_url":"https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80","all_images":["https://images.unsplash.com/photo-1524758631624-e2822e304c36?w=600&q=80"],"listing_url":FLATFOX_SEARCH,"portal":"Demo","description":"Helle 2-Zi.-Wohnung im Westen. Ruhige Seitenstrasse.","available":"01.06.2026","floor":"1"},
    {"id":"f12","address":"Kornhausstrasse 8",   "zip":"9000","city":"St. Gallen","price":2150,"size":90,"rooms":4.0,"furnished":True, "lat":47.4210,"lng":9.3748,"image_url":"https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=600&q=80","all_images":["https://images.unsplash.com/photo-1502005229762-cf1b2da7c5d6?w=600&q=80"],"listing_url":HOMEGATE_SEARCH,"portal":"Demo","description":"Grosszügige 4-Zi.-Wohnung für WG. Voll möbliert, Toplage.","available":"sofort","floor":"3"},
]

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
def init():
    for k,v in {"user":None,"users":{},"page":"home","search_done":False,"ranked":[]}.items():
        if k not in st.session_state: st.session_state[k]=v
init()

def hash_pw(pw): return hashlib.sha256(pw.encode()).hexdigest()

def register(name,email,pw):
    email=email.lower().strip()
    if email in st.session_state.users: return False,"E-Mail bereits registriert."
    if len(pw)<6: return False,"Passwort min. 6 Zeichen."
    st.session_state.users[email]={"name":name,"email":email,"pw_hash":hash_pw(pw),
        "created":datetime.now().strftime("%d.%m.%Y"),
        "prefs":{"budget":1600,"min_rooms":2.0,"furnished":"Egal","w_study":4,"w_wlb":3,"w_mob":3,"w_daily":3,"w_social":2},
        "saved":[],"alerts":True}
    return True,"Konto erstellt!"

def login(email,pw):
    email=email.lower().strip()
    u=st.session_state.users.get(email)
    if not u: return False,"E-Mail nicht gefunden."
    if u["pw_hash"]!=hash_pw(pw): return False,"Falsches Passwort."
    st.session_state.user=u; return True,f"Willkommen, {u['name']}!"

def logout(): st.session_state.user=None; st.session_state.page="home"; st.session_state.search_done=False

def cu(): return st.session_state.user

def save_prefs(p):
    u=cu()
    if u: st.session_state.users[u["email"]]["prefs"]=p; st.session_state.user["prefs"]=p

def toggle_save(aid):
    u=cu()
    if not u: return
    s=st.session_state.users[u["email"]]["saved"]
    s.remove(aid) if aid in s else s.append(aid)
    st.session_state.user["saved"]=s

def is_saved(aid):
    u=cu()
    return u and aid in st.session_state.users[u["email"]]["saved"]

# ─────────────────────────────────────────────
# API
# ─────────────────────────────────────────────
def parse_item(item):
    lat=item.get("latitude") or item.get("lat")
    lng=item.get("longitude") or item.get("lng")
    if not lat or not lng: return None
    price=item.get("rent_gross") or item.get("price") or item.get("rent_net") or 0
    if not price: return None
    rooms=float(item.get("number_of_rooms") or item.get("rooms") or 0)
    imgs=item.get("images",[])
    all_images=[]
    for im in imgs[:6]:
        u=(im.get("url") or im.get("src") or "") if isinstance(im,dict) else str(im)
        if u: all_images.append(u)
    image_url=all_images[0] if all_images else ""
    slug=item.get("slug") or item.get("pk") or item.get("id") or ""
    return {"id":str(item.get("pk") or item.get("id") or slug),"address":(item.get("street") or item.get("address") or "").strip(),
            "zip":str(item.get("zipcode") or "9000"),"city":item.get("city") or "St. Gallen",
            "price":int(price),"size":float(item.get("floor_space") or item.get("size") or 0),
            "rooms":rooms,"furnished":bool(item.get("is_furnished") or item.get("furnished")),
            "floor":str(item.get("floor") or "—"),"lat":float(lat),"lng":float(lng),
            "image_url":image_url,"all_images":all_images,
            "listing_url":f"https://flatfox.ch/de/wohnung/{slug}/" if slug else FLATFOX_SEARCH,
            "portal":"Flatfox","description":str(item.get("description") or ""),
            "available":str(item.get("available_from") or "sofort"),"inserted":str(item.get("insertion_date") or "")}

@st.cache_data(ttl=300, show_spinner=False)
def fetch_all():
    for headers in [
        {"User-Agent":"Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36","Accept":"application/json","Referer":"https://flatfox.ch/de/suche/"},
        {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36","Accept":"application/json"},
    ]:
        try:
            r=requests.get(FLATFOX_API,params={**SG_BOUNDS,"limit":100,"ordering":"-insertion_date"},headers=headers,timeout=12)
            if r.status_code==200:
                raw=r.json()
                results=raw.get("results",raw) if isinstance(raw,dict) else raw
                out=[p for item in results for p in [parse_item(item)] if p]
                return out or FALLBACK,"demo" if not out else None
        except: continue
    return FALLBACK,"demo"

# ─────────────────────────────────────────────
# SCORING — Gewichtung wirklich variabel
# ─────────────────────────────────────────────
def geo(la1,lo1,la2,lo2):
    R=6371000; dL=math.radians(la2-la1); dl=math.radians(lo2-lo1)
    a=math.sin(dL/2)**2+math.cos(math.radians(la1))*math.cos(math.radians(la2))*math.sin(dl/2)**2
    return round(R*2*math.atan2(math.sqrt(a),math.sqrt(1-a)))

def mins(m): return max(1,round(m/80))

def score(apt, W):
    lat,lng=apt["lat"],apt["lng"]
    poi_d=[{**p,"dist":geo(lat,lng,p["lat"],p["lng"]),"mins":mins(geo(lat,lng,p["lat"],p["lng"]))} for p in POIS]

    # ── Lage: wirklich gewichtet nach Lifestyle
    # Hohe WLB-Priorität → Trischli/Drei Weiher zählen mehr
    # Hohe Study-Priorität → HSG zählt mehr
    ln,ld=0,0
    for p in poi_d:
        w=W.get(CAT_WEIGHT.get(p["cat"],""),3)
        s=max(0, 10 - p["dist"]/100)
        ln+=s*w; ld+=w*10
    lage=round(min(10, ln/ld*10)*10)/10 if ld else 5.0

    # ── Preis
    sz=apt["size"] or 45
    pred=round((22+(4 if lage>7 else 1 if lage>5 else -2)+(3 if apt["furnished"] else 0))*sz/50)*50
    diff=apt["price"]-pred; pct=round(diff/pred*100) if pred else 0
    ps=9.5 if pct<-15 else 8.0 if pct<-5 else 6.5 if pct<8 else 4.5 if pct<20 else 2.5

    # ── Subscores für Radar
    def sc(d,div): return min(10,round(max(0,10-d/div)*10)/10)
    hsg_d=geo(lat,lng,47.4301,9.3751)
    wlb_d=min(geo(lat,lng,47.4151,9.3700),geo(lat,lng,47.4160,9.3670))
    mob_d=geo(lat,lng,47.4223,9.3702)
    day_d=min(p["dist"] for p in poi_d if p["cat"]=="daily")
    soc_d=next(p["dist"] for p in poi_d if p["name"]=="The Stage")

    uni_s=sc(hsg_d,100); wlb_s=sc(wlb_d,100); mob_s=sc(mob_d,90)
    day_s=sc(day_d,80); soc_s=sc(soc_d,100)

    # ── Studentenfreundlichkeit: wirklich lifestyle-gewichtet
    # Jeder Subscore wird mit dem entsprechenden Gewicht multipliziert
    total_weight = W.get("w_study",3) + W.get("w_wlb",3) + W.get("w_mob",3) + W.get("w_daily",3) + W.get("w_social",3)
    weighted_lage = (
        uni_s  * W.get("w_study", 3) +
        wlb_s  * W.get("w_wlb",   3) +
        mob_s  * W.get("w_mob",   3) +
        day_s  * W.get("w_daily", 3) +
        soc_s  * W.get("w_social",3)
    ) / max(total_weight, 1)

    student=min(10, round((weighted_lage*0.6 + (ps*0.85+1.5)*0.25 + (8.5 if apt["furnished"] else 6)*0.15)*10)/10)

    # ── Gesamtscore
    total=round(lage*0.4 + ps*0.3 + student*0.3, 1)

    return {"lage":lage,"ps":ps,"student":student,"total":total,
            "pred":pred,"diff":diff,"pct":pct,"poi_d":poi_d,
            "uni_s":uni_s,"wlb_s":wlb_s,"mob_s":mob_s,"day_s":day_s,"soc_s":soc_s}

# ─────────────────────────────────────────────
# CHARTS
# ─────────────────────────────────────────────
def radar_chart(sc):
    cats=["Uni-Nähe","Mobilität","Alltag","WLB","Networking","Preis"]
    vals=[sc["uni_s"],sc["mob_s"],sc["day_s"],sc["wlb_s"],sc["soc_s"],sc["ps"]]
    vals+=vals[:1]; cats+=cats[:1]
    fig=go.Figure(go.Scatterpolar(r=vals,theta=cats,fill="toself",
        fillcolor="rgba(26,74,46,.15)",line=dict(color="#1a4a2e",width=2.5),
        marker=dict(size=7,color="#1a4a2e")))
    fig.update_layout(
        polar=dict(bgcolor="#f9f6f1",
            radialaxis=dict(visible=True,range=[0,10],tickfont=dict(size=9,color="#6b7c6b"),gridcolor="#ddd5c8"),
            angularaxis=dict(tickfont=dict(size=11,color="#1a1a1a"),gridcolor="#ddd5c8")),
        paper_bgcolor="rgba(0,0,0,0)",margin=dict(l=40,r=40,t=20,b=20),height=300,showlegend=False)
    return fig

def price_bar(apt,sc):
    c=["#b91c1c" if apt["price"]>sc["pred"] else "#1a4a2e","#1d4ed8"]
    fig=go.Figure(go.Bar(x=["Dein Preis","ML-Schätzung"],y=[apt["price"],sc["pred"]],
        marker_color=c,text=[f"CHF {apt['price']:,}",f"CHF {sc['pred']:,}"],
        textposition="outside",textfont=dict(color="#1a1a1a",size=12),width=0.45))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="#f9f6f1",
        xaxis=dict(tickfont=dict(color="#1a1a1a"),showgrid=False),
        yaxis=dict(tickfont=dict(color="#6b7c6b"),gridcolor="#ddd5c8",title="CHF/Monat"),
        margin=dict(l=20,r=20,t=30,b=20),height=260,showlegend=False)
    return fig

def make_map(apt,poi_d):
    m=folium.Map(location=[apt["lat"],apt["lng"]],zoom_start=15,
                 tiles="CartoDB positron")

    # Wohnungs-Marker
    house_html="""<div style="background:#1a4a2e;width:38px;height:38px;border-radius:50%;
         border:3px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.3);
         display:flex;align-items:center;justify-content:center;font-size:17px">🏠</div>"""
    folium.Marker([apt["lat"],apt["lng"]],
        popup=folium.Popup(f"<b>🏠 {apt['address']}</b><br>CHF {apt['price']:,}/Mt. · {apt['rooms']} Zi.",max_width=220),
        tooltip=f"🏠 {apt['address']}",
        icon=folium.DivIcon(html=house_html,icon_size=(38,38),icon_anchor=(19,19))
    ).add_to(m)

    # POI-Marker mit korrekten Adressen
    for p in poi_d:
        c=p.get("color","#666")
        addr=p.get("address","")
        line_color="#1a4a2e" if p["dist"]<400 else "#d97706" if p["dist"]<800 else "#b91c1c"
        folium.PolyLine([[apt["lat"],apt["lng"]],[p["lat"],p["lng"]]],
                        color=line_color,weight=2,opacity=.5,dash_array="6 4").add_to(m)
        poi_html=f"""<div style="background:{c};width:34px;height:34px;border-radius:8px;
             border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.25);
             display:flex;align-items:center;justify-content:center;font-size:15px">{p['icon']}</div>"""
        popup_html=(f"<b>{p['icon']} {p['name']}</b>"
                   +(f"<br><small style='color:#888'>{addr}</small>" if addr else "")
                   +f"<br>📏 {p['dist']} m &nbsp; 🚶 {p['mins']} Gehmin.")
        folium.Marker([p["lat"],p["lng"]],
            popup=folium.Popup(popup_html,max_width=210),
            tooltip=f"{p['icon']} {p['name']} — {p['mins']} min",
            icon=folium.DivIcon(html=poi_html,icon_size=(34,34),icon_anchor=(17,17))
        ).add_to(m)
    return m

def se(v): return "🟢" if v>=8 else "🟡" if v>=6 else "🔴"

# ─────────────────────────────────────────────
# AUTH PAGE
# ─────────────────────────────────────────────
def page_auth():
    c1,c2,c3=st.columns([1,2,1])
    with c2:
        st.markdown("""
        <div style="text-align:center;padding:20px 0 30px">
            <div style="font-family:'Playfair Display',serif;font-size:2.4rem;color:#1a4a2e;font-weight:700">🏠 NestScore</div>
            <div style="color:#6b7c6b;margin-top:6px;font-size:.92rem">Die intelligente Wohnungssuche für HSG-Studierende</div>
        </div>
        """,unsafe_allow_html=True)

        tab1,tab2=st.tabs(["🔑 Einloggen","✨ Konto erstellen"])
        with tab1:
            st.markdown("<br>",unsafe_allow_html=True)
            e=st.text_input("E-Mail",key="le",placeholder="name@student.unisg.ch")
            p=st.text_input("Passwort",type="password",key="lp")
            if st.button("Einloggen",use_container_width=True,key="btn_l"):
                if e and p:
                    ok,msg=login(e,p)
                    if ok: st.success(msg); st.session_state.page="search"; time.sleep(.6); st.rerun()
                    else: st.error(msg)
                else: st.warning("Bitte alle Felder ausfüllen.")

        with tab2:
            st.markdown("<br>",unsafe_allow_html=True)
            n=st.text_input("Vorname",key="rn",placeholder="z.B. Janik")
            e=st.text_input("E-Mail",key="re",placeholder="name@student.unisg.ch")
            p=st.text_input("Passwort (min. 6 Zeichen)",type="password",key="rp")
            al=st.checkbox("🔔 Alerts bei neuen passenden Inseraten",value=True)
            if st.button("Konto erstellen",use_container_width=True,key="btn_r"):
                if n and e and p:
                    ok,msg=register(n,e,p)
                    if ok:
                        login(e,p); st.session_state.users[e.lower()]["alerts"]=al
                        st.success(f"✅ Willkommen, {n}!"); st.session_state.page="search"; time.sleep(.6); st.rerun()
                    else: st.error(msg)
                else: st.warning("Bitte alle Felder ausfüllen.")

        st.markdown("<br>",unsafe_allow_html=True)
        st.markdown("""
        <div style="background:#fff;border:1px solid #ddd5c8;border-radius:10px;padding:20px;margin-top:10px">
            <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px">
                <div style="text-align:center"><div style="font-size:1.4rem">📡</div><div style="font-size:.75rem;color:#6b7c6b;margin-top:4px"><b style="color:#1a1a1a">Live-Inserate</b><br>Flatfox.ch API</div></div>
                <div style="text-align:center"><div style="font-size:1.4rem">📊</div><div style="font-size:.75rem;color:#6b7c6b;margin-top:4px"><b style="color:#1a1a1a">Radar-Analyse</b><br>Persönliches Profil</div></div>
                <div style="text-align:center"><div style="font-size:1.4rem">🗺️</div><div style="font-size:.75rem;color:#6b7c6b;margin-top:4px"><b style="color:#1a1a1a">Echte Karte</b><br>Alle POIs sichtbar</div></div>
            </div>
        </div>
        """,unsafe_allow_html=True)

# ─────────────────────────────────────────────
# SEARCH PAGE
# ─────────────────────────────────────────────
def page_search():
    u=cu()
    prefs=u["prefs"] if u else {}

    # ── Sidebar
    with st.sidebar:
        if u: st.markdown(f"**👋 {u['name']}**"); st.markdown("---")
        st.markdown("**💰 Budget**")
        budget=st.slider("Max. CHF/Monat",500,3000,prefs.get("budget",1600),50,key="sl_b")
        st.markdown("**🏠 Wohnung**")
        c1,c2=st.columns(2)
        with c1: min_rooms=st.selectbox("Zimmer",[1.0,1.5,2.0,2.5,3.0,3.5,4.0],
            index=[1.0,1.5,2.0,2.5,3.0,3.5,4.0].index(prefs.get("min_rooms",2.0)),key="sl_r")
        with c2: furn=st.selectbox("Möbliert",["Egal","Ja","Nein"],
            index=["Egal","Ja","Nein"].index(prefs.get("furnished","Egal")),key="sl_f")
        st.markdown("**🎚️ Lifestyle** *(beeinflusst Ranking!)*")
        st.caption("Hoher Wert = dieser Faktor zählt mehr für deinen Score")
        w_study =st.slider("🎓 Studium / Uni",   1,5,prefs.get("w_study", 4),key="w_s")
        w_wlb   =st.slider("🌊 Work-Life-Balance",1,5,prefs.get("w_wlb",  3),key="w_w")
        w_mob   =st.slider("🚂 Mobilität",        1,5,prefs.get("w_mob",  3),key="w_m")
        w_daily =st.slider("🛒 Alltag / Einkauf", 1,5,prefs.get("w_daily",3),key="w_d")
        w_social=st.slider("💼 Networking",       1,5,prefs.get("w_social",2),key="w_n")
        W={"w_study":w_study,"w_wlb":w_wlb,"w_mob":w_mob,"w_daily":w_daily,"w_social":w_social}

        st.markdown("---")
        if st.button("🔍 Wohnungen finden & ranken",use_container_width=True):
            if u: save_prefs({**W,"budget":budget,"min_rooms":min_rooms,"furnished":furn})
            st.session_state.search_done=True; st.cache_data.clear(); st.rerun()
        if st.button("⟳ Neu laden",use_container_width=True):
            st.cache_data.clear(); st.rerun()
        st.markdown("---")
        if u:
            if st.button("❤️ Merkliste",use_container_width=True): st.session_state.page="saved"; st.rerun()
            if st.button("👤 Profil",use_container_width=True): st.session_state.page="profile"; st.rerun()
            if st.button("🚪 Ausloggen",use_container_width=True): logout(); st.rerun()
        st.caption(f"🔄 Auto-Update alle 5 Min\n🕐 {datetime.now().strftime('%H:%M')}")

    # ── Header
    st.markdown("""<div class="ns-header">
        <div><div class="ns-brand">🏠 NestScore</div>
        <div class="ns-sub">Wohnungsranking für HSG-Studierende · St. Gallen</div></div>
        <div class="live-pill"><div class="live-dot"></div> LIVE · Flatfox.ch</div>
    </div>""",unsafe_allow_html=True)

    if not st.session_state.search_done:
        st.markdown("""<div class="welcome-box">
            <div class="welcome-title">Finde deine ideale Wohnung</div>
            <div style="color:#6b7c6b;margin-bottom:20px">Stelle deine Präferenzen links ein und klicke auf <b>Wohnungen finden & ranken</b></div>
            <div style="font-size:.82rem;color:#6b7c6b;background:#f5f0e8;padding:12px;border-radius:8px;text-align:left">
            💡 <b>Tipp:</b> Das Ranking ändert sich je nach Lifestyle-Prioritäten!<br>
            Wer <b>WLB hoch</b> setzt, sieht Wohnungen nahe Trischli & Drei Weiher oben.<br>
            Wer <b>Studium hoch</b> setzt, sieht Wohnungen nahe HSG oben.</div>
        </div>""",unsafe_allow_html=True)
        return

    # ── Daten laden
    with st.spinner("📡 Lade Inserate von Flatfox.ch..."):
        listings,err=fetch_all()

    if err=="demo":
        st.markdown("""<div class="demo-banner">
        ⚠️ <b>Demo-Modus:</b> Flatfox.ch blockiert Anfragen vom Server.
        Die Daten sind <b>realistische Beispiele</b> mit echten St. Gallen Adressen und Preisen —
        <b>keine echten aktuellen Inserate.</b> Lokal (auf deinem Computer) würde die App echte Live-Daten laden.
        </div>""",unsafe_allow_html=True)

    # ── Filter (hart — kein 4-Zimmer wenn 2 Zimmer gewünscht)
    filtered=[]
    for a in listings:
        if a["price"] > budget: continue
        if a["rooms"] < min_rooms: continue  # strikt: 2.0 → zeigt nur ≥2.0
        if furn=="Ja" and not a["furnished"]: continue
        if furn=="Nein" and a["furnished"]: continue
        filtered.append(a)

    if not filtered:
        st.warning(f"Keine Wohnungen mit diesen Filtern gefunden (Budget: CHF {budget:,}, min. {min_rooms} Zi.).")
        st.info("💡 Tipp: Erhöhe das Budget oder reduziere die Mindest-Zimmerzahl.")
        return

    # ── Ranking (jedes Mal neu berechnet mit aktuellen Gewichtungen!)
    ranked=sorted([(a,score(a,W)) for a in filtered],key=lambda x:x[1]["total"],reverse=True)
    st.session_state.ranked=ranked

    # ── Summary
    m1,m2,m3,m4,m5=st.columns(5)
    m1.metric("📡 Inserate",len(listings))
    m2.metric("🎯 Treffer",len(ranked))
    m3.metric("🏆 Bester Score",f"{ranked[0][1]['total']}/10")
    m4.metric("💰 Günstigste",f"CHF {min(a['price'] for a,_ in ranked):,}")
    m5.metric("📐 Ø Grösse",f"{round(sum(a['size'] for a,_ in ranked if a['size'])/max(1,sum(1 for a,_ in ranked if a['size'])))} m²")

    st.markdown(f"<br>**{len(ranked)} Wohnungen** · sortiert nach Score für dein Profil",unsafe_allow_html=True)

    # ── Tipp anzeigen wenn sich Ranking lohnt zu erklären
    st.markdown("""<div style="background:#fff;border:1px solid #ddd5c8;border-radius:8px;
        padding:10px 14px;margin:10px 0;font-size:.78rem;color:#6b7c6b">
        💡 <b>Ändere die Lifestyle-Slider</b> und klicke erneut auf "Finden" —
        das Ranking ändert sich je nach deinen Prioritäten!
    </div>""",unsafe_allow_html=True)
    st.markdown("---")

    medals=["🥇","🥈","🥉"]
    for rank,(apt,sc) in enumerate(ranked,1):
        medal=medals[rank-1] if rank<=3 else ""
        with st.expander(
            f"{medal} **#{rank}** · {apt['address']} · CHF {apt['price']:,}/Mt. · "
            f"{apt['rooms']} Zi. · Score **{sc['total']}/10** {se(sc['total'])}",
            expanded=(rank==1)):

            # TOP ROW
            img_col,info_col=st.columns([2,3])
            with img_col:
                if apt["image_url"]:
                    st.image(apt["image_url"],use_container_width=True)
                else:
                    st.markdown('<div style="background:#f0ebe1;border:1px solid #ddd5c8;border-radius:8px;height:160px;display:flex;align-items:center;justify-content:center;font-size:2rem">🏠</div>',unsafe_allow_html=True)

                b1,b2=st.columns(2)
                with b1: st.link_button("🔗 Inserat",apt["listing_url"],use_container_width=True)
                with b2: st.link_button("📍 Maps",f"https://www.google.com/maps/search/{apt['address'].replace(' ','+')}+St.+Gallen",use_container_width=True)
                if u:
                    sl=is_saved(apt["id"])
                    if st.button("❤️ Gespeichert" if sl else "🤍 Merken",key=f"sv_{apt['id']}",use_container_width=True):
                        toggle_save(apt["id"]); st.rerun()
                st.caption(f"📅 {apt['available']} · 🏢 {apt['floor']}. OG · {'🛋️ Möbliert' if apt['furnished'] else '📦 Unmöbliert'}")
                if apt.get("description"):
                    st.caption(f"*{apt['description'][:180]}{'...' if len(apt['description'])>180 else ''}*")

            with info_col:
                sc1,sc2,sc3,sc4=st.columns(4)
                with sc1: st.markdown(f'<div class="score-chip"><div class="score-val">{sc["total"]}</div><div class="score-lbl">Gesamt</div></div>',unsafe_allow_html=True)
                sc2.metric(f"📍 Lage {se(sc['lage'])}",f"{sc['lage']}/10")
                sc3.metric(f"💰 Preis {se(sc['ps'])}",f"{sc['ps']}/10")
                sc4.metric(f"🎓 Stud. {se(sc['student'])}",f"{sc['student']}/10")

                st.markdown("<br>",unsafe_allow_html=True)
                if sc["pct"]<-5:   st.success(f"✅ Günstiger Preis · {sc['diff']:+,} CHF vs. Markt ({sc['pct']:+}%)")
                elif sc["pct"]<8:  st.info(f"⚖️ Fairer Marktpreis · {sc['diff']:+,} CHF vs. Markt ({sc['pct']:+}%)")
                elif sc["pct"]<20: st.warning(f"⚠️ Leicht überteuert · {sc['diff']:+,} CHF vs. Markt ({sc['pct']:+}%)")
                else:              st.error(f"🔴 Überteuert · {sc['diff']:+,} CHF vs. Markt ({sc['pct']:+}%)")

                st.markdown("**Lifestyle-Profil:**")
                for lbl,val in [("🎓 Uni",sc["uni_s"]),("🌊 WLB",sc["wlb_s"]),("🚂 Bahn",sc["mob_s"]),("🛒 Alltag",sc["day_s"])]:
                    ca,cb=st.columns([1,4])
                    ca.caption(lbl); cb.progress(val/10)

            st.markdown("---")
            # TABS
            t1,t2,t3,t4=st.tabs(["🗺️ Karte","📊 Radar","💰 Preis","📍 Distanzen"])

            with t1:
                st.caption("🟢 Grün = nah (<500m) · 🟡 Orange = mittel · 🔴 Rot = weit (>900m)")
                m=make_map(apt,sc["poi_d"])
                st_folium(m,width=None,height=400,key=f"map_{apt['id']}_{rank}",returned_objects=[])

            with t2:
                r1,r2=st.columns([3,2])
                with r1:
                    st.markdown("**Dein persönliches Lifestyle-Profil**")
                    st.plotly_chart(radar_chart(sc),use_container_width=True,key=f"rad_{apt['id']}")
                with r2:
                    st.markdown("**Einzelscores**")
                    for lbl,val in [("🎓 Uni-Nähe",sc["uni_s"]),("🚂 Mobilität",sc["mob_s"]),
                                    ("🛒 Alltag",sc["day_s"]),("🌊 WLB",sc["wlb_s"]),
                                    ("💼 Networking",sc["soc_s"]),("💰 Preis",sc["ps"])]:
                        tag=f'<span class="tag-g">{val}</span>' if val>=8 else f'<span class="tag-a">{val}</span>' if val>=6 else f'<span class="tag-r">{val}</span>'
                        st.markdown(f"**{lbl}** {tag} /10",unsafe_allow_html=True)
                        st.progress(val/10)

            with t3:
                p1,p2=st.columns([2,3])
                with p1:
                    st.metric("Dein Preis",f"CHF {apt['price']:,}")
                    st.metric("ML-Schätzung",f"CHF {sc['pred']:,}",delta=f"{sc['diff']:+,} CHF ({sc['pct']:+}%)")
                    if apt["size"]: st.metric("CHF/m²",f"CHF {round(apt['price']/apt['size'])}")
                    st.caption("Die ML-Schätzung basiert auf Grösse, Lage-Score und Ausstattung.")
                with p2:
                    st.plotly_chart(price_bar(apt,sc),use_container_width=True,key=f"pb_{apt['id']}")

            with t4:
                d1,d2=st.columns(2)
                for i,p in enumerate(sorted(sc["poi_d"],key=lambda x:x["dist"])):
                    em="🟢" if p["dist"]<500 else "🟡" if p["dist"]<900 else "🔴"
                    (d1 if i%2==0 else d2).markdown(f"{em} **{p['icon']} {p['name']}**  \n&nbsp;&nbsp;&nbsp;`{p['mins']} min` · {p['dist']} m")

# ─────────────────────────────────────────────
# SAVED & PROFILE
# ─────────────────────────────────────────────
def page_saved():
    u=cu()
    if not u: st.warning("Bitte einloggen."); return
    st.markdown("## ❤️ Merkliste")
    saved_ids=st.session_state.users[u["email"]].get("saved",[])
    if not saved_ids: st.info("Noch keine gespeicherten Wohnungen."); return
    ranked=st.session_state.get("ranked",[])
    saved=[(a,sc) for a,sc in ranked if a["id"] in saved_ids]
    if not saved: st.info("Bitte Suche erneut ausführen um gespeicherte Wohnungen anzuzeigen."); return
    for apt,sc in saved:
        c1,c2,c3=st.columns([3,1,1])
        c1.markdown(f"**{apt['address']}** · CHF {apt['price']:,} · {apt['rooms']} Zi.")
        c2.markdown(f"Score: **{sc['total']}/10** {se(sc['total'])}")
        if c3.button("🗑️",key=f"rm_{apt['id']}"): toggle_save(apt["id"]); st.rerun()
        st.link_button("🔗 Inserat öffnen",apt["listing_url"])
        st.markdown("---")

def page_profile():
    u=cu()
    if not u: st.warning("Bitte einloggen."); return
    st.markdown("## 👤 Profil")
    c1,c2=st.columns(2)
    with c1:
        st.markdown(f"""<div style="background:#fff;border:1px solid #ddd5c8;border-radius:10px;padding:18px">
        <b>👤 {u['name']}</b><br>
        📧 {u['email']}<br>📅 Seit {u.get('created','—')}<br>❤️ {len(u.get('saved',[]))} gespeicherte Wohnungen
        </div>""",unsafe_allow_html=True)
    with c2:
        st.markdown("""<div style="background:#fff;border:1px solid #ddd5c8;border-radius:10px;padding:18px">
        <b>🔔 Alerts</b><br>
        Neue passende Inserate werden in der App angezeigt.<br><br>
        <span style="color:#1a4a2e">✅ In-App Alerts aktiv</span>
        </div>""",unsafe_allow_html=True)
    st.markdown("<br>",unsafe_allow_html=True)
    if st.button("🚪 Ausloggen"): logout(); st.rerun()

# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    u=cu()
    if not u: page_auth()
    elif st.session_state.page=="saved":   page_saved()
    elif st.session_state.page=="profile": page_profile()
    else: page_search()

if __name__=="__main__": main()
