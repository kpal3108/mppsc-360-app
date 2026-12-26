import json
from datetime import date, timedelta
import streamlit as st
import streamlit.components.v1 as components
from duckduckgo_search import DDGS
from google import genai
from google.genai import types

try:
    import pandas as pd
    from streamlit_gsheets import GSheetsConnection
    GSHEETS_AVAILABLE = True
except ImportError:
    GSHEETS_AVAILABLE = False

st.set_page_config(page_title="MPPSC 360° Topper Command Center", page_icon="🏛️", layout="wide")

# --- BILINGUAL UI DICTIONARY (ENGLISH / HINDI) ---
UI_TEXT = {
    "English": {
        "title": "🏛️ MPPSC 360° State Service Command Center",
        "quote_label": "✒️ Daily Essay & Ethics Quote • Theme:",
        "nav": [
            "🔍 360° Topic Analyzer",
            "📰 Live Monthly Current Affairs",
            "📖 Paper-V Hindi Lab (200M)",
            "📝 30-Q MPPSC Prelims Mock",
            "✍️ Mains Evaluator & Timer",
            "🧠 Paper-VI & GS-IV Studio",
            "📊 Syllabus & Study Plan",
        ],
        "analyze_btn": "Analyze Topic (MPPSC Dossier + MP Value-Add Sheet)",
        "topic_placeholder": "e.g., Tribes of MP (Bhil/Gond/Baiga), Holkar & Scindia Dynasties, Panchayati Raj in MP",
        "continue_plan": "▶️ Continue Prep Plan",
        "ca_title": "📰 Live Monthly Current Affairs (MPPSC Syllabus-Mapped)",
        "ca_btn": "📡 Fetch Live Monthly Current Affairs",
        "hindi_title": "📖 Paper-V General Hindi Refresher & Drill (200 Marks — Merit Paper)",
        "mock_title": "📝 30-Question Unit-Wise MPPSC Prelims Mock Test",
        "mock_btn": "🚀 Generate 30-Q Mock",
        "eval_btn": "Evaluate with Strict MPPSC Rubric",
        "essay_btn": "Generate MPPSC Essay / Draft Blueprint",
        "ethics_btn": "Run GS-IV Ethics & Management Studio",
        "plan_title": "🗓️ Personalized MPPSC Study Plan Configurator",
        "lang_instruction": "Write the entire response in crisp, formal, high-scoring MPPSC English.",
    },
    "हिंदी (Hindi)": {
        "title": "🏛️ MPPSC 360° राज्य सेवा कमांड सेंटर",
        "quote_label": "✒️ दैनिक निबंध एवं नीतिशास्त्र उद्धरण • विषय:",
        "nav": [
            "🔍 360° टॉपिक विश्लेषक",
            "📰 लाइव मासिक करंट अफेयर्स",
            "📖 पेपर-V सामान्य हिंदी लैब",
            "📝 30-प्रश्न प्रीलिम्स मॉक",
            "✍️ उत्तर मूल्यांकन व टाइमर",
            "🧠 पेपर-VI व GS-IV स्टूडियो",
            "📊 सिलेबस व स्टडी प्लान",
        ],
        "analyze_btn": "टॉपिक का विश्लेषण करें (डोज़ियर + म.प्र. वैल्यू-ऐड शीट)",
        "topic_placeholder": "उदा., म.प्र. की जनजातियाँ, होलकर व सिंधिया राजवंश, म.प्र. में पंचायती राज",
        "continue_plan": "▶️ स्टडी प्लान जारी रखें",
        "ca_title": "📰 लाइव मासिक करंट अफेयर्स (MPPSC सिलेबस से जुड़ा)",
        "ca_btn": "📡 लाइव मासिक करंट अफेयर्स निकालें",
        "hindi_title": "📖 पेपर-V सामान्य हिंदी एवं व्याकरण लैब (200 अंक)",
        "mock_title": "📝 30-प्रश्नों का इकाई-वार MPPSC प्रीलिम्स मॉक टेस्ट",
        "mock_btn": "🚀 30-प्रश्नों का मॉक बनाएं",
        "eval_btn": "सख्त MPPSC शब्द-सीमा व मानदंड पर जांचें",
        "essay_btn": "MPPSC निबंध / प्रारूप लेखन ब्लूप्रिंट बनाएं",
        "ethics_btn": "GS-IV नीतिशास्त्र व प्रबंधन स्टूडियो चलाएं",
        "plan_title": "🗓️ व्यक्तिगत MPPSC स्टडी प्लान कॉन्फ़िगरेटर",
        "lang_instruction": (
            "Write the ENTIRE response strictly in standard, formal MPPSC Hindi (Devanagari script), "
            "using authentic Hindi-medium administrative, constitutional, and Madhya Pradesh terminology."
        ),
    },
}

# --- DAILY ESSAY & ETHICS QUOTES BANK (BILINGUAL) ---
DAILY_QUOTES = [
    {"en": "Be the change that you wish to see in the world.", "hi": "स्वयं वह बदलाव बनिए जो आप दुनिया में देखना चाहते हैं।", "author": "Mahatma Gandhi / महात्मा गांधी", "theme": "Ethics, Leadership & Social Reform"},
    {"en": "Cultivation of mind should be the ultimate aim of human existence.", "hi": "मन का विकास मानव अस्तित्व का अंतिम लक्ष्य होना चाहिए।", "author": "Dr. B.R. Ambedkar / डॉ. बी.आर. अम्बेडकर", "theme": "Education & Constitutional Morality"},
    {"en": "Knowledge without character is a dangerous thing.", "hi": "चरित्र के बिना ज्ञान एक खतरनाक वस्तु है।", "author": "Swami Vivekananda / स्वामी विवेकानंद", "theme": "GS-IV Ethics & Civil Services"},
    {"en": "Real development is the expansion of human freedoms.", "hi": "वास्तविक विकास मानव स्वतंत्रताओं का विस्तार है।", "author": "Amartya Sen / अमर्त्य सेन", "theme": "Inclusive Growth & MP Economy"},
    {"en": "The earth provides enough to satisfy every man's needs, but not every man's greed.", "hi": "पृथ्वी हर मनुष्य की आवश्यकता पूरी करने के लिए पर्याप्त संसाधन देती है, पर लालच के लिए नहीं।", "author": "Mahatma Gandhi / महात्मा गांधी", "theme": "Environment & Sustainable Development"},
    {"en": "Arise, awake, and stop not till the goal is reached.", "hi": "उठो, जागो और तब तक मत रुको जब तक लक्ष्य प्राप्त न हो जाए।", "author": "Swami Vivekananda / स्वामी विवेकानंद", "theme": "Youth, Perseverance & Self-Mastery"},
    {"en": "Injustice anywhere is a threat to justice everywhere.", "hi": "कहीं भी होने वाला अन्याय, हर जगह के न्याय के लिए खतरा है।", "author": "Martin Luther King Jr.", "theme": "Tribal Rights & Social Justice"},
    {"en": "Good governance with good intentions is the hallmark of administration.", "hi": "सद्भावना के साथ सुशासन ही श्रेष्ठ प्रशासन की पहचान है।", "author": "Indian Administrative Ethos", "theme": "Governance, Probity & Citizen Welfare"},
    {"en": "Technology is a useful servant but a dangerous master.", "hi": "प्रौद्योगिकी एक उपयोगी सेवक है, लेकिन एक खतरनाक स्वामी है।", "author": "Christian Lous Lange", "theme": "Unit 9 ICT, AI & Cyber Ethics"},
    {"en": "An unexamined life is not worth living.", "hi": "बिना परखा हुआ जीवन जीने योग्य नहीं है।", "author": "Socrates / सुकरात", "theme": "GS-IV Philosophy & Self-Reflection"},
]

# --- MPPSC STUDY PLAN CONFIGS (REVISED 2024–2027 SYLLABUS) ---
STUDY_PLANS = {
    "1-Year Study Plan (365 Days)": {
        "days": 365,
        "papers": ["Prelims", "Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV", "Paper V & VI (Hindi/Essay)"],
        "desc": "Complete MPPSC State Service roadmap: Prelims 10 Units + Mains GS I–IV + Hindi/Essay + 3 revision cycles.",
    },
    "6-Month Study Plan (180 Days)": {
        "days": 180,
        "papers": ["Prelims", "Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV", "Paper V & VI (Hindi/Essay)"],
        "desc": "High-intensity integrated MPPSC Prelims + Mains sprint with daily 2/7/10-marker writing.",
    },
    "3-Month Study Plan (90 Days)": {
        "days": 90,
        "papers": ["Prelims", "Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV", "Paper V & VI (Hindi/Essay)"],
        "desc": "Fast-track high-yield coverage focused on MP GK, Unit 10 Tribes, ICT, and high-weightage Mains units.",
    },
    "45-Day Prelims Revision Plan": {
        "days": 45,
        "papers": ["Prelims"],
        "desc": "Strict 10-Unit MPPSC Prelims-only sprint aligned to the 300-mark (+3/-1) revised pattern.",
    },
}

# --- DEFAULT MPPSC SYLLABUS (REVISED 10 PRELIMS UNITS + 6 MAINS PAPERS) ---
DEFAULT_SYLLABUS = [
    {"id": "MP-U1", "paper": "Prelims", "subject": "Unit 1: Indian History", "topic": "Ancient Indian Knowledge Tradition, Vedas, Ancient, Medieval & Modern India", "status": "Pending", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U2", "paper": "Prelims", "subject": "Unit 2: MP History & Culture", "topic": "History, Dynasties (Parmar, Chandel, Holkar, Scindia), Art, Architecture & Literature of MP", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U3", "paper": "Prelims", "subject": "Unit 3: Indian Geography", "topic": "Physical Features, Monsoon, Rivers, Soils, Agriculture, Minerals & Disaster Management", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U4", "paper": "Prelims", "subject": "Unit 4: MP Geography", "topic": "MP Physiography, Rivers, Climate, Forests, National Parks, Minerals, Irrigation & 55 Districts", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U5", "paper": "Prelims", "subject": "Unit 5: Polity (India & MP)", "topic": "Constitutional System of India & MP, Governor, Vidhan Sabha, Panchayati Raj & Commissions", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U6", "paper": "Prelims", "subject": "Unit 6: Economy (India & MP)", "topic": "MP Economic Survey, ODOP, Agriculture, MSMEs, RBI, NITI Aayog & Sustainable Development", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U7", "paper": "Prelims", "subject": "Unit 7: Sci, Env & Health", "topic": "Basic Science, Space Tech (ISRO), Nutrition, Diseases, Health Schemes & Biodiversity", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U8", "paper": "Prelims", "subject": "Unit 8: Current Affairs", "topic": "International, National & Madhya Pradesh Current Affairs, Sports & Awards (2025–2026)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U9", "paper": "Prelims", "subject": "Unit 9: ICT", "topic": "Computers, Internet, E-Governance, AI, Robotics, Cyber Security & Digital India", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "MP-U10", "paper": "Prelims", "subject": "Unit 10: MP Tribes", "topic": "Tribes of MP (Bhil, Gond, Baiga, Bharia, Sahariya), PVTGs, PESA Act, Tribal Heroes & Folk Culture", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M1-A1", "paper": "Mains GS-I", "subject": "Part A: History", "topic": "Indian History, Freedom Struggle, Integration & MP Princely States (Gondwana, Bundeli, Bagheli, Bhopal)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M1-A2", "paper": "Mains GS-I", "subject": "Part A: MP Tribal Heroes", "topic": "Tribal Freedom Fighters of MP (Tantya Bhil, Shankar Shah, Bhima Nayak, Badal Bhoi, Ganjan Singh Korku)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M1-B1", "paper": "Mains GS-I", "subject": "Part B: Geography", "topic": "Indian & MP Geography, Water Management, Remote Sensing, GIS & Disaster Management", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M2-A1", "paper": "Mains GS-II", "subject": "Part A: Polity & Admin", "topic": "Constitution, Federalism, MP Political & Administrative Structure, Local Self-Government & Thinkers", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M2-B1", "paper": "Mains GS-II", "subject": "Part B: Sociology", "topic": "Indian Concept of Society (Varna, Ashram, Purushartha, Sanskar), Social Harmony & MP Rural-Urban Issues", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M3-A1", "paper": "Mains GS-III", "subject": "Part A: Economics", "topic": "Indian Economy, Fiscal Policy, MP Agriculture, Industries, Infrastructure & Welfare Schemes", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M3-B1", "paper": "Mains GS-III", "subject": "Part B: Sci, Health & Stats", "topic": "AYUSH, Yoga, National Health Programs, AI/Cloud, Environment & Basic Statistics (Mean/Median/Probability)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M4-A1", "paper": "Mains GS-IV", "subject": "Part A: Philosophy & Ethics", "topic": "Thinkers (Socrates to Savitribai Phule, Bhagavad Gita), Attitude, Emotional Intelligence & Case Studies", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M4-B1", "paper": "Mains GS-IV", "subject": "Part B: Entrepreneurship & Mgmt", "topic": "Entrepreneurship, Startup India, Leadership, Time Management, Conflict Resolution & Personality Development", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M5-1", "paper": "Paper V & VI (Hindi/Essay)", "subject": "Paper V: General Hindi", "topic": "संधि, समास, अलंकार, अनुवाद, पल्लवन, संक्षेपण व प्रशासनिक शब्दावली (200 Marks)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
    {"id": "M6-1", "paper": "Paper V & VI (Hindi/Essay)", "subject": "Paper VI: Essay & Drafting", "topic": "हिंदी निबंध (1000 & 500 शब्द) + प्रारूप लेखन (शासकीय/अर्धशासकीय पत्र, परिपत्र) व प्रतिवेदन (100 Marks)", "status": "To-Do", "revision_count": 0, "last_revised": "", "important": True},
]

PAPER5_TOPICS = [
    "संधि (स्वर, व्यंजन, विसर्ग संधि — Rules & PYQs)",
    "समास (अव्ययीभाव, तत्पुरुष, कर्मधारय, द्विगु, द्वंद्व, बहुव्रीहि)",
    "अलंकार (शब्दालंकार: अनुप्रास, यमक, श्लेष | अर्थालंकार: उपमा, रूपक, उत्प्रेक्षा)",
    "प्रशासनिक पारिभाषिक शब्दावली (English ↔ Hindi Official Glossary)",
    "विलोम, पर्यायवाची, तत्सम-तद्भव व अनेक शब्दों के लिए एक शब्द",
    "वाक्य अनुवाद (English → Hindi & Hindi → English Translation)",
    "पल्लवन (भाव विस्तार) एवं संक्षेपण (Precis Writing)",
    "मुहावरे, लोकोक्तियाँ एवं विराम चिह्न (Punctuation)",
]

STATUS_STYLES = {
    "Completed": {"bg": "#DCFCE7", "text": "#166534", "border": "#22C55E", "icon": "🟢"},
    "Pending":   {"bg": "#FEF9C3", "text": "#854D0E", "border": "#EAB308", "icon": "🟡"},
    "To-Do":     {"bg": "#FEE2E2", "text": "#991B1B", "border": "#EF4444", "icon": "🔴"},
}


# ==========================================
# ACCESS CONTROL GATE (ADMIN / PAID / FREE DEMO)
# ==========================================
def parse_user_codes() -> dict:
    raw = st.secrets.get("USER_CODES", "")
    mapping = {}
    for pair in str(raw).split(","):
        if ":" in pair:
            uname, code = pair.split(":", 1)
            if uname.strip() and code.strip():
                mapping[code.strip()] = uname.strip()
    return mapping


def enforce_access_gate():
    admin_pin = str(st.secrets.get("ADMIN_PIN", "")).strip()
    if not admin_pin:
        st.session_state.auth_role = "admin"
        st.session_state.auth_user = "Admin (Owner)"
        return

    if st.session_state.get("auth_role") in ("admin", "user", "demo"):
        return

    st.title("🔐 MPPSC 360° Command Center — Private Access")
    st.caption("Authorized aspirants only. Unauthorized sharing, copying, or redistribution is prohibited.")
    tab_paid, tab_demo = st.tabs(["🔑 Paid Member / Admin Login", "🎁 Claim Free Demo Offer"])

    with tab_paid:
        with st.form("login_form"):
            entered_code = st.text_input("Personal Access Code / Admin PIN", type="password")
            if st.form_submit_button("Unlock Full Access", type="primary", use_container_width=True):
                user_map = parse_user_codes()
                if entered_code.strip() == admin_pin:
                    st.session_state.auth_role = "admin"
                    st.session_state.auth_user = "Admin (Owner)"
                    st.rerun()
                elif entered_code.strip() in user_map:
                    st.session_state.auth_role = "user"
                    st.session_state.auth_user = user_map[entered_code.strip()]
                    st.rerun()
                else:
                    st.error("Invalid Access Code. Contact the Admin for your personal key.")

    with tab_demo:
        st.info("Try **1 Free Topic Dossier**, **1 Free Monthly Current Affairs Digest**, **1 Free Paper-V Hindi Drill**, **1 Free 30-Q Mock**, and **1 Free Mains Evaluation**.")
        with st.form("demo_form"):
            demo_name = st.text_input("Full Name")
            demo_contact = st.text_input("WhatsApp Number or Email")
            offer_code = st.text_input("Promo / Offer Code", placeholder="e.g., MPPSCFREE")
            if st.form_submit_button("Start Free Demo →", type="primary", use_container_width=True):
                expected_demo = str(st.secrets.get("DEMO_CODE", "MPPSCFREE")).strip()
                if not demo_name.strip() or len(demo_contact.strip()) < 6:
                    st.warning("Please enter your name and a valid WhatsApp number or email.")
                elif expected_demo and offer_code.strip().upper() != expected_demo.upper():
                    st.error("Invalid or expired Offer Code.")
                else:
                    st.session_state.auth_role = "demo"
                    st.session_state.auth_user = f"{demo_name.strip()} ({demo_contact.strip()})"
                    st.session_state.demo_usage = {"eval": 0, "mock": 0, "analyze": 0, "ca": 0, "hindi": 0}
                    st.rerun()

    st.stop()


enforce_access_gate()
IS_ADMIN = st.session_state.get("auth_role") == "admin"
IS_DEMO = st.session_state.get("auth_role") == "demo"
AUTH_USER = st.session_state.get("auth_user", "Guest")
DEMO_LIMITS = {"eval": 1, "mock": 1, "analyze": 1, "ca": 1, "hindi": 1}


def has_demo_credit(feature: str) -> bool:
    if not IS_DEMO:
        return True
    used = st.session_state.get("demo_usage", {}).get(feature, 0)
    return used < DEMO_LIMITS.get(feature, 0)


def consume_demo_credit(feature: str):
    if IS_DEMO:
        if "demo_usage" not in st.session_state:
            st.session_state.demo_usage = {"eval": 0, "mock": 0, "analyze": 0, "ca": 0, "hindi": 0}
        st.session_state.demo_usage[feature] = st.session_state.demo_usage.get(feature, 0) + 1


def render_upgrade_paywall(feature_label: str):
    pay_url = str(st.secrets.get("PAYMENT_URL", "")).strip()
    st.warning(f"🔒 Your free demo quota for **{feature_label}** is used up.")
    st.markdown(
        "**Upgrade to MPPSC 360° Full Access** to unlock:\n"
        "- Unlimited Live Monthly Syllabus-Mapped Current Affairs (MP + National)\n"
        "- Unlimited Paper-V General Hindi Refresher, Grammar Drills & Grader\n"
        "- Unlimited 30-Q MPPSC Prelims Mocks (+3 / -1) & Handwritten Mains Evaluations"
    )
    if pay_url:
        st.link_button("💳 Upgrade Now via UPI (GPay / PhonePe)", pay_url, type="primary", use_container_width=True)
    else:
        st.info("Contact the Admin on WhatsApp/Telegram to get your personal Access Code.")


# Anti-copy & anti-replication UI lock for Non-Admin Users
if not IS_ADMIN:
    st.markdown(
        """
        <style>
            #MainMenu {visibility: hidden !important;}
            header [data-testid="stToolbar"] {visibility: hidden !important;}
            footer {visibility: hidden !important;}
            .stApp { -webkit-user-select: none; -moz-user-select: none; -ms-user-select: none; user-select: none; }
            input, textarea { -webkit-user-select: text !important; user-select: text !important; }
        </style>
        """,
        unsafe_allow_html=True,
    )
    components.html(
        """
        <script>
            window.parent.document.addEventListener('contextmenu', e => e.preventDefault());
            window.parent.document.addEventListener('keydown', e => {
                if ((e.ctrlKey || e.metaKey) && ['c', 's', 'u', 'p'].includes(e.key.toLowerCase())) {
                    if (!['INPUT', 'TEXTAREA'].includes(e.target.tagName)) e.preventDefault();
                }
            });
        </script>
        """,
        height=0,
    )


# --- STORAGE & SCHEDULE HELPERS ---
def normalize_syllabus(items: list) -> list:
    normalized = []
    for idx, raw in enumerate(items):
        item = dict(raw)
        item.setdefault("id", f"MP-{idx+1}")
        item.setdefault("paper", "Prelims")
        item.setdefault("subject", "General")
        item.setdefault("topic", "Untitled Topic")
        item.setdefault("status", "To-Do")
        item.setdefault("important", True)
        try:
            item["revision_count"] = int(item.get("revision_count", 0) or 0)
        except (TypeError, ValueError):
            item["revision_count"] = 0
        last_rev = item.get("last_revised", "")
        item["last_revised"] = "" if str(last_rev).lower() in ("nan", "none", "") else str(last_rev)
        normalized.append(item)
    return normalized


def gsheets_configured() -> bool:
    if not GSHEETS_AVAILABLE or not IS_ADMIN:
        return False
    try:
        return "connections" in st.secrets and "gsheets" in st.secrets["connections"]
    except Exception:
        return False


def load_syllabus_from_gsheets():
    try:
        conn = st.connection("gsheets", type=GSheetsConnection)
        df = conn.read(ttl=0)
        if df is not None and not df.empty and "topic" in df.columns:
            return normalize_syllabus(df.to_dict(orient="records"))
    except Exception:
        pass
    return None


def sync_syllabus_to_gsheets(items: list) -> bool:
    if not gsheets_configured():
        return False
    try:
        conn = st.connection("gsheets", type=GSheetsConnection)
        conn.update(data=pd.DataFrame(items))
        return True
    except Exception:
        return False


def is_due_for_revision(item: dict, threshold_days: int = 15) -> bool:
    if item.get("status") != "Completed":
        return False
    last_rev = item.get("last_revised", "")
    if not last_rev:
        return True
    try:
        return (date.today() - date.fromisoformat(last_rev)).days >= threshold_days
    except ValueError:
        return False


def build_plan_schedule(items: list, plan_name: str, start_dt: date) -> dict:
    cfg = STUDY_PLANS[plan_name]
    allowed_papers = set(cfg["papers"])
    total_days = cfg["days"]
    eligible_ids = [x["id"] for x in items if x["paper"] in allowed_papers]
    schedule = {}
    if not eligible_ids:
        return schedule
    days_per_topic = max(1, total_days / len(eligible_ids))
    for i, tid in enumerate(eligible_ids):
        t_start = start_dt + timedelta(days=int(i * days_per_topic))
        t_end = start_dt + timedelta(days=max(int(i * days_per_topic), int((i + 1) * days_per_topic) - 1))
        schedule[tid] = {"start": t_start, "end": t_end, "order": i + 1}
    return schedule


def get_next_plan_topic(items: list, plan_name: str, start_dt: date):
    schedule = build_plan_schedule(items, plan_name, start_dt)
    plan_items = [x for x in items if x["id"] in schedule]
    for status_priority in ("Pending", "To-Do"):
        for item in plan_items:
            if item["status"] == status_priority:
                return item, schedule[item["id"]]
    return None, None


# --- SESSION STATE INIT ---
if "syllabus" not in st.session_state:
    cloud_data = load_syllabus_from_gsheets() if gsheets_configured() else None
    st.session_state.syllabus = cloud_data if cloud_data else normalize_syllabus(DEFAULT_SYLLABUS)
if "language" not in st.session_state:
    st.session_state.language = "English"
if "active_tab_idx" not in st.session_state:
    st.session_state.active_tab_idx = 0
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""
if "paper_input" not in st.session_state:
    st.session_state.paper_input = "Auto-Detect"
if "active_topic_id" not in st.session_state:
    st.session_state.active_topic_id = None
if "confirm_complete_id" not in st.session_state:
    st.session_state.confirm_complete_id = None
if "selected_plan" not in st.session_state:
    st.session_state.selected_plan = "1-Year Study Plan (365 Days)"
if "plan_start_date" not in st.session_state:
    st.session_state.plan_start_date = date.today()
if "rev_popup_shown" not in st.session_state:
    st.session_state.rev_popup_shown = False
if "mock_questions" not in st.session_state:
    st.session_state.mock_questions = []
if "mock_submitted" not in st.session_state:
    st.session_state.mock_submitted = False
if "mock_subject" not in st.session_state:
    st.session_state.mock_subject = "Unit 10: Tribes of Madhya Pradesh"
if "hindi_drill_qs" not in st.session_state:
    st.session_state.hindi_drill_qs = []
if "hindi_drill_submitted" not in st.session_state:
    st.session_state.hindi_drill_submitted = False


# --- 15-DAY SPACED REPETITION POP-UP ---
@st.dialog("🔁 15-Day Spaced-Repetition Revision Pop-Up")
def show_revision_popup(due_list: list):
    st.markdown(f"You have **{len(due_list)} important completed MPPSC topic(s)** not revised in **15+ days**.")
    for item in due_list:
        idx = next((i for i, x in enumerate(st.session_state.syllabus) if x["id"] == item["id"]), None)
        if idx is None:
            continue
        col_a, col_b, col_c = st.columns([3.2, 1.3, 1.3])
        with col_a:
            star = "⭐ " if item.get("important", True) else ""
            st.markdown(f"**{star}{item['topic']}**")
            st.caption(f"{item['paper']} • {item['subject']} • R{item['revision_count']} • Last: {item['last_revised'] or 'Never'}")
        with col_b:
            if st.button("✅ Revised", key=f"pop_rev_{item['id']}", use_container_width=True):
                st.session_state.syllabus[idx]["revision_count"] += 1
                st.session_state.syllabus[idx]["last_revised"] = date.today().isoformat()
                sync_syllabus_to_gsheets(st.session_state.syllabus)
                st.rerun()
        with col_c:
            if st.button("📖 Study", key=f"pop_go_{item['id']}", use_container_width=True):
                jump_to_analyzer(item["topic"], item["paper"], item["id"])
                st.rerun()
        st.divider()
    if st.button("Remind Me Later", use_container_width=True):
        st.rerun()


# --- AI & SEARCH HELPERS ---
def fetch_mppsc_coaching_updates(topic: str):
    portals = (
        "site:drishtiias.com OR site:sanskritiias.com OR site:championsquareias.com "
        "OR site:pw.live OR site:mgicsindore.com OR site:kautilyaacademy.com"
    )
    queries = [
        f"{topic} MPPSC syllabus notes ({portals})",
        f"{topic} MPPSC current affairs Madhya Pradesh 2025 2026 ({portals})",
        f"{topic} MPPSC previous year questions PYQ ({portals})",
    ]
    results, seen_urls = [], set()
    with DDGS() as ddgs:
        for q in queries:
            try:
                for r in ddgs.text(q, max_results=4):
                    url = r.get("href", "")
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        results.append({"title": r.get("title", ""), "url": url, "snippet": r.get("body", "")})
            except Exception:
                continue
    return results


def fetch_monthly_current_affairs_sources(month_label: str, scope: str, syllabus_filter: str):
    portals = (
        "site:drishtiias.com OR site:sanskritiias.com OR site:pw.live "
        "OR site:mgicsindore.com OR site:mpinfo.org OR site:pib.gov.in"
    )
    topic_hint = "" if syllabus_filter == "All Units & Papers" else f" {syllabus_filter}"
    queries = []
    if scope in ("MP State + National + International", "Madhya Pradesh State Only"):
        queries.append(f"Madhya Pradesh current affairs {month_label} MPPSC{topic_hint} ({portals})")
        queries.append(f"MP government schemes news {month_label} ({portals})")
    if scope in ("MP State + National + International", "National & International Only"):
        queries.append(f"India current affairs {month_label} MPPSC UPSC{topic_hint} ({portals})")
        queries.append(f"important awards sports summits bills {month_label} India ({portals})")

    results, seen_urls = [], set()
    with DDGS() as ddgs:
        for q in queries:
            try:
                for r in ddgs.text(q, max_results=5):
                    url = r.get("href", "")
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        results.append({"title": r.get("title", ""), "url": url, "snippet": r.get("body", "")})
            except Exception:
                continue
    return results


def call_gemini(api_key: str, model_name: str, prompt: str, uploaded_images=None, json_mode: bool = False) -> str:
    client = genai.Client(api_key=api_key)
    contents = [prompt]
    if uploaded_images:
        for img in uploaded_images:
            contents.append(types.Part.from_bytes(data=img.getvalue(), mime_type=img.type or "image/jpeg"))
    config = types.GenerateContentConfig(response_mime_type="application/json") if json_mode else None
    response = client.models.generate_content(model=model_name.strip(), contents=contents, config=config)
    return response.text


def generate_monthly_ca_digest(api_key: str, model_name: str, month_label: str, scope: str, syllabus_filter: str, web_results: list, lang_rule: str) -> str:
    context_text = "\n\n".join(
        [f"Source: {r['title']} ({r['url']})\nSnippet: {r['snippet']}" for r in web_results]
    ) or "No live snippets returned; focus on verified major MP & India developments for this period and clearly flag if live web retrieval was sparse."

    prompt = f"""
You are an MPPSC Current Affairs Editor preparing the official **{month_label}** Monthly Current Affairs Compilation.
Scope: {scope} | Syllabus Filter: {syllabus_filter}
LANGUAGE REQUIREMENT: {lang_rule}

Live retrieved snippets from MPPSC & official portals:
{context_text}

Produce an ultra-structured, exam-ready Monthly Digest strictly mapped to the revised MPPSC Syllabus:

### 1. Monthly Executive Dashboard (Table)
Create a clean Markdown table of the **8–10 most crucial news items** of {month_label} with columns:
`| # | News Event | Exact MPPSC Prelims Unit (Unit 1–10) | Mains Paper & Linked Syllabus Topic | Exam Importance |`

### 2. Madhya Pradesh State Spotlight ({month_label})
- Cover 4–5 crucial MP-specific events (schemes, cabinet decisions, districts, tribal welfare, awards, GI tags, infrastructure).
- For EACH item, explicitly attach:
  - **Attached Syllabus Topic:** (e.g., `Prelims Unit 4 (MP Geo) / Unit 10 (MP Tribes) + Mains GS-III Part A`)
  - **Prelims +3/-1 Fact Hook** & **Mains 2M/7M Usable Line**.

### 3. National, International, Science & Sports Highlights ({month_label})
- Cover 4–5 high-probability non-MP developments (bills, SC judgments, ISRO/AI, indices, global summits, sports).
- Explicitly attach the exact **Prelims Unit (1–10)** and **Mains Paper/Topic** to every single item.

### 4. Rapid-Fire {month_label} Current Affairs Quiz (5 MCQs)
- 5 MPPSC-style Prelims MCQs based on this month's news with answer key and 1-line explanations.
"""
    return call_gemini(api_key, model_name, prompt)


def generate_hindi_refresher(api_key: str, model_name: str, topic: str, beginner_bridge: bool) -> str:
    bridge_rule = (
        "CRITICAL: The student has NOT studied Hindi since 2017. Explain every grammar rule step-by-step in simple **English + Hinglish**, "
        "give memory shortcuts/tricks, include English phonetic hints for tricky Devanagari terms, AND provide exact exam-ready Devanagari examples so they can score 140+/200 in MPPSC Paper-V."
        if beginner_bridge
        else "Write the entire lesson strictly in standard, formal MPPSC Hindi (Devanagari script) at graduate exam level."
    )
    prompt = f"""
You are a top MPPSC Paper-V (General Hindi & Grammar — 200 Marks, 2 Hours) coach.
Create a complete, high-scoring lesson on: "{topic}".
{bridge_rule}

Structure cleanly into:
### 1. Exam Weightage & How MPPSC Paper-V Asks This Topic
### 2. Core Rules Made Effortless (with 3-Second Recognition Tricks)
### 3. High-Yield Exam Examples Table (Minimum 12 MPPSC-level examples in Devanagari)
### 4. Top 5 Common Spelling (वर्तनी) & Rule Traps to Avoid
### 5. Previous Year MPPSC Paper-V Questions (Solved)
"""
    return call_gemini(api_key, model_name, prompt)


def generate_hindi_drill(api_key: str, model_name: str, topic: str, beginner_bridge: bool) -> list:
    exp_lang = (
        "Write the explanation in clear English + Hindi (Devanagari) so a student returning to Hindi after years easily understands the rule."
        if beginner_bridge
        else "Write the explanation in crisp, formal Hindi (Devanagari)."
    )
    prompt = f"""
Generate 10 MPPSC Mains Paper-V (General Hindi & Grammar) practice MCQs on "{topic}".
All Hindi words/sentences MUST be in accurate Devanagari script.
{exp_lang}

Return ONLY a valid JSON array of 10 objects:
[
  {{
    "question": "Question text in Devanagari (with brief English cue if helpful)...",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_index": 0,
    "explanation": "Clear rule breakdown explaining why this option is correct."
  }}
]
"""
    raw = call_gemini(api_key, model_name, prompt, json_mode=True)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(cleaned)
    valid = []
    for q in data:
        if isinstance(q, dict) and "question" in q and isinstance(q.get("options"), list) and len(q["options"]) == 4:
            idx = int(q.get("correct_index", 0))
            if 0 <= idx < 4:
                valid.append({
                    "question": str(q["question"]),
                    "options": [str(o) for o in q["options"]],
                    "correct_index": idx,
                    "explanation": str(q.get("explanation", "")),
                })
    return valid


def grade_paper5_practice(api_key: str, model_name: str, task_type: str, prompt_text: str, user_text: str, uploaded_images, beginner_bridge: bool) -> str:
    fb_lang = "Give feedback in encouraging English + Hindi (highlighting exact Devanagari spelling/matra corrections)." if beginner_bridge else "Give feedback strictly in formal Hindi."
    prompt = f"""
You are an MPPSC Paper-V (General Hindi — 200 Marks) examiner grading a student who is rebuilding their Hindi writing speed and accuracy.
Task Type: {task_type}
Original Question / Passage: {prompt_text}
Student's Typed Response: {user_text.strip() or "(See attached handwritten Devanagari sheet)"}
{fb_lang}

Evaluate strictly under:
### 1. Score & Readiness Verdict
### 2. Spelling (वर्तनी), Matra & Grammar Audit (list exact wrong word → right Devanagari word)
### 3. Administrative Vocabulary & Expression Check
### 4. Ideal MPPSC Paper-V Model Answer (in clean Devanagari)
"""
    return call_gemini(api_key, model_name, prompt, uploaded_images=uploaded_images)


def generate_mppsc_dossier(api_key: str, model_name: str, topic: str, paper: str, year_focus: str, web_results: list, lang_rule: str) -> str:
    context_text = "\n\n".join(
        [f"Source: {r['title']} ({r['url']})\nSnippet: {r['snippet']}" for r in web_results]
    ) or "No live snippets retrieved; rely on core MPPSC revised syllabus knowledge."

    prompt = f"""
You are a senior MPPSC State Service (Deputy Collector / DSP) mentor. Build a comprehensive, exam-ready dossier on: "{topic}".
Target Paper: {paper} | Target Exam: {year_focus} (Revised MPPSC Syllabus: 10 Prelims Units, 300-mark Prelims with +3/-1, Mains 2/7/10-marker format)
LANGUAGE REQUIREMENT: {lang_rule}

Live snippets from MPPSC coaching portals:
{context_text}

Structure your response strictly into these 5 sections:
### 1. Revised MPPSC Syllabus Mapping & Question Pattern
### 2. Complete Static & Madhya Pradesh-Specific Coverage (with -1 Negative Marking Traps)
### 3. Last 10 Years' MPPSC PYQs (2016–2026) (tag "[Theme/Trend]" if exact year/wording is uncertain)
### 4. Madhya Pradesh & National Current Affairs Linkage (2025–2026)
### 5. Probable Practice Questions for {year_focus} (2 Prelims MCQs + 1 Very Short 2M/20w, 1 Short 7M/60w, 1 Long 10M/200w outline)
"""
    return call_gemini(api_key, model_name, prompt)


def generate_mp_value_add_sheet(api_key: str, model_name: str, topic: str, paper: str, lang_rule: str) -> str:
    prompt = f"""
You are an MPPSC Top-10 Ranker (Deputy Collector) creating a 1-page memorizable "MP Value-Addition Micro-Sheet" on: "{topic}" (Paper: {paper}).
LANGUAGE REQUIREMENT: {lang_rule}
Keep it ultra-dense:
### 1. Constitutional Articles, MP Acts & Institutions
### 2. Key MP Facts, Districts (out of 55), Personalities & Committees
### 3. MP Economic Survey, Budget & Government Schemes
### 4. Ready-to-Use 2-Marker (20-word) Fact Bullets (5 crisp bullets)
### 5. 15-Second Madhya Pradesh Map / Flowchart Sketch Idea for Mains
"""
    return call_gemini(api_key, model_name, prompt)


def generate_mppsc_mock_batch(api_key: str, model_name: str, unit: str, attempt_tier: str, batch_num: int, lang_rule: str, count: int = 15) -> list:
    prompt = f"""
Generate {count} original, exam-grade MPPSC State Service Prelims GS Paper-I MCQs on "{unit}" (Aspirant Level: {attempt_tier}, Batch {batch_num}).
LANGUAGE REQUIREMENT: {lang_rule} (Write every question, option, and explanation in that language, keeping JSON keys in English.)
Strictly follow the MPPSC 2025–2027 Prelims pattern (+3 / -1 marking).

Return ONLY a valid JSON array of {count} objects:
[
  {{
    "question": "Full question text...",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_index": 0,
    "explanation": "Concise, high-yield explanation."
  }}
]
"""
    raw = call_gemini(api_key, model_name, prompt, json_mode=True)
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    data = json.loads(cleaned)
    valid = []
    for q in data:
        if isinstance(q, dict) and "question" in q and isinstance(q.get("options"), list) and len(q["options"]) == 4:
            idx = int(q.get("correct_index", 0))
            if 0 <= idx < 4:
                valid.append({
                    "question": str(q["question"]),
                    "options": [str(o) for o in q["options"]],
                    "correct_index": idx,
                    "explanation": str(q.get("explanation", "")),
                })
    return valid


def evaluate_mppsc_answer(api_key: str, model_name: str, question: str, paper: str, q_type: str, typed_answer: str, uploaded_images, lang_rule: str) -> str:
    prompt = f"""
You are a strict MPPSC Mains examiner. Evaluate strictly as per MPPSC's revised 2024–2027 marking & word-limit rules.
LANGUAGE REQUIREMENT: {lang_rule}

**Paper:** {paper} | **Question Format:** {q_type}
**Question:** {question}
**Candidate's Typed Answer (if provided):**
{typed_answer.strip() or "(See attached handwritten answer sheet images)"}

Evaluate under these exact headings:
### 1. Realistic MPPSC Score
### 2. Word-Limit & Space Compliance Audit
### 3. Rubric Breakdown (Factual Density, MP Context, Structure/Visuals)
### 4. Topper Upgrade Plan (+25% Marks — 3 plug-and-play additions)
### 5. Ideal MPPSC Model Answer (Strictly Within Word Limit)
"""
    return call_gemini(api_key, model_name, prompt, uploaded_images=uploaded_images)


def generate_mppsc_essay_or_draft(api_key: str, model_name: str, mode: str, topic: str, lang_rule: str) -> str:
    if mode == "Essay":
        prompt = f"""
You are an MPPSC Paper-VI (Hindi Essay — 100 Marks) topper mentor. Create a high-scoring blueprint for: "{topic}"
LANGUAGE REQUIREMENT: {lang_rule}
Include:
### 1. Core Theme & Madhya Pradesh / National Context
### 2. Opening Quote & Hook (2 Options)
### 3. Multi-Dimensional Flow (1000-word or 500-word structure)
### 4. Curated Quotes, MP Schemes & Real Examples
### 5. Visionary Conclusion
"""
    else:
        prompt = f"""
You are an MPPSC Paper-VI Drafting (प्रारूप लेखन) & Report Writing (प्रतिवेदन) mentor.
Task: "{topic}" (250 words).
LANGUAGE REQUIREMENT: {lang_rule}
Provide:
### 1. Exact Official MP Government Format (पत्र क्रमांक, प्रेषक, प्रेषिती, विषय, संदर्भ, मुख्य भाग, हस्ताक्षर, प्रतिलिपि)
### 2. Complete Model Draft / Report
### 3. Common Formatting Mistakes in MPPSC Paper-VI
"""
    return call_gemini(api_key, model_name, prompt)


def generate_mppsc_gs4_studio(api_key: str, model_name: str, theme: str, custom_case: str, lang_rule: str) -> str:
    task_block = (
        f"Solve this MPPSC GS-IV Case Study:\n{custom_case}"
        if custom_case.strip()
        else f"Generate an MPPSC GS-IV (18-Mark) administrative/entrepreneurial case study on '{theme}', then provide a model solution."
    )
    prompt = f"""
You are an MPPSC GS-IV (Philosophy, Psychology, Ethics & Management — 300 Marks) mentor. {task_block}
LANGUAGE REQUIREMENT: {lang_rule}
Format strictly for MPPSC Mains (18 Marks):
### 1. Core Ethical / Managerial Dilemma & Facts
### 2. Stakeholders Table
### 3. Options Evaluated (Merits & Demerits)
### 4. Final Action Plan (Immediate + Institutional)
### 5. Philosophical / Thinker Anchor (Bhagavad Gita, Gandhi, Ambedkar, Vivekananda, Kant, or Management Principles)
"""
    return call_gemini(api_key, model_name, prompt)


def render_countdown_timer(title: str, default_seconds: int, presets: list, autostart: bool = False):
    btns_html = "".join([
        f'<button onclick="setTimer({sec})" style="background:#1E293B; color:#E2E8F0; border:1px solid #334155; padding:6px 10px; border-radius:6px; cursor:pointer;">{label}</button>'
        for label, sec in presets
    ])
    autostart_js = "startTimer();" if autostart else ""
    timer_html = f"""
    <div style="font-family: -apple-system, BlinkMacSystemFont, sans-serif; background:#0F172A; color:#F8FAFC;
                padding:14px 18px; border-radius:10px; display:flex; align-items:center; justify-content:space-between; flex-wrap:wrap; gap:10px;">
        <div>
            <div style="font-size:12px; color:#94A3B8; font-weight:600; letter-spacing:0.5px;">{title}</div>
            <div id="clock" style="font-size:32px; font-weight:700; font-variant-numeric:tabular-nums; color:#38BDF8;">00:00</div>
        </div>
        <div style="display:flex; gap:6px; flex-wrap:wrap;">
            {btns_html}
            <button onclick="startTimer()" style="background:#16A34A; color:#fff; border:none; padding:6px 12px; border-radius:6px; font-weight:600; cursor:pointer;">Start</button>
            <button onclick="pauseTimer()" style="background:#D97706; color:#fff; border:none; padding:6px 12px; border-radius:6px; font-weight:600; cursor:pointer;">Pause</button>
            <button onclick="resetTimer()" style="background:#DC2626; color:#fff; border:none; padding:6px 12px; border-radius:6px; font-weight:600; cursor:pointer;">Reset</button>
        </div>
    </div>
    <script>
        let defaultSec = {default_seconds};
        let remaining = {default_seconds};
        let interval = null;
        function render() {{
            const m = String(Math.floor(remaining / 60)).padStart(2, '0');
            const s = String(remaining % 60).padStart(2, '0');
            const el = document.getElementById('clock');
            el.textContent = m + ':' + s;
            el.style.color = remaining <= 120 ? '#F87171' : '#38BDF8';
        }}
        function setTimer(sec) {{ pauseTimer(); defaultSec = sec; remaining = sec; render(); }}
        function startTimer() {{
            if (interval) return;
            interval = setInterval(() => {{
                if (remaining > 0) {{ remaining--; render(); }}
                else {{ pauseTimer(); document.getElementById('clock').textContent = "TIME UP!"; }}
            }}, 1000);
        }}
        function pauseTimer() {{ clearInterval(interval); interval = null; }}
        function resetTimer() {{ pauseTimer(); remaining = defaultSec; render(); }}
        render();
        {autostart_js}
    </script>
    """
    components.html(timer_html, height=96)


def jump_to_analyzer(topic: str, paper: str, topic_id: str = None):
    st.session_state.topic_input = topic
    st.session_state.active_topic_id = topic_id
    st.session_state.confirm_complete_id = None
    paper_map = {
        "Prelims": "Prelims (10 Units)",
        "Mains GS-I": "Mains GS-I (History & Geo)",
        "Mains GS-II": "Mains GS-II (Polity & Sociology)",
        "Mains GS-III": "Mains GS-III (Econ, Sci & Health)",
        "Mains GS-IV": "Mains GS-IV (Ethics & Mgmt)",
        "Paper V & VI (Hindi/Essay)": "Paper V & VI (Hindi/Essay)",
    }
    st.session_state.paper_input = paper_map.get(paper, "Auto-Detect")
    st.session_state.active_tab_idx = 0


# --- TRIGGER 15-DAY REVISION POP-UP ONCE PER SESSION ---
due_important = [x for x in st.session_state.syllabus if is_due_for_revision(x, threshold_days=15)]
if due_important and not st.session_state.rev_popup_shown:
    st.session_state.rev_popup_shown = True
    show_revision_popup(due_important)


# --- SIDEBAR ---
with st.sidebar:
    role_badge = " 🛡️ *Admin*" if IS_ADMIN else (" 🎁 *Free Demo*" if IS_DEMO else " 🔒 *Licensed*")
    st.markdown(f"**👤 Session:** `{AUTH_USER}`{role_badge}")

    st.session_state.language = st.radio(
        "🌐 Language / भाषा",
        ["English", "हिंदी (Hindi)"],
        index=0 if st.session_state.language == "English" else 1,
        horizontal=True,
    )
    T = UI_TEXT[st.session_state.language]
    LANG_RULE = T["lang_instruction"]

    year_focus = st.selectbox("Target Exam", ["MPPSC SSE 2027", "MPPSC SSE 2026", "MPPSC SSE 2028"])

    if IS_DEMO:
        usage = st.session_state.get("demo_usage", {"eval": 0, "mock": 0, "analyze": 0, "ca": 0, "hindi": 0})
        st.divider()
        st.markdown("**🎁 Free Demo Credits Left**")
        st.caption(
            f"- Topic Analyzer: **{max(0, 1 - usage.get('analyze', 0))}/1**\n"
            f"- Monthly Current Affairs: **{max(0, 1 - usage.get('ca', 0))}/1**\n"
            f"- Paper-V Hindi Drill: **{max(0, 1 - usage.get('hindi', 0))}/1**\n"
            f"- 30-Q Prelims Mock: **{max(0, 1 - usage.get('mock', 0))}/1**\n"
            f"- Mains Evaluator: **{max(0, 1 - usage.get('eval', 0))}/1**"
        )
        pay_url = str(st.secrets.get("PAYMENT_URL", "")).strip()
        if pay_url:
            st.link_button("💳 Upgrade to Full Access", pay_url, type="primary", use_container_width=True)

    if IS_ADMIN:
        st.divider()
        st.header("🛡️ Admin Controls")
        api_key = st.secrets.get("GEMINI_API_KEY", "") or st.text_input(
            "Gemini API Key", type="password", help="Free key from aistudio.google.com"
        )
        model_name = st.text_input(
            "Gemini Model",
            value=st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            help="Switch models anytime without editing code.",
        )

        with st.expander("🔐 Access & Demo Settings"):
            user_map = parse_user_codes()
            st.caption(f"Paid Guest Codes: **{len(user_map)}** | Demo Code: `{st.secrets.get('DEMO_CODE', 'MPPSCFREE')}`")
            st.caption("Edit `ADMIN_PIN`, `USER_CODES`, `DEMO_CODE`, and `PAYMENT_URL` in Streamlit Secrets.")

        if due_important:
            if st.button(f"🔔 15-Day Revision Pop-Up ({len(due_important)})", use_container_width=True):
                show_revision_popup(due_important)

        st.divider()
        if gsheets_configured():
            st.success("☁️ Google Sheets Sync: Active")
        else:
            st.caption("☁️ Storage: Local Session + JSON Backup")

        st.markdown("**💾 Admin Backup / Restore**")
        st.download_button(
            "⬇️ Export Progress (.json)",
            data=json.dumps(st.session_state.syllabus, indent=2),
            file_name="mppsc_syllabus_progress.json",
            mime="application/json",
            use_container_width=True,
        )
        uploaded = st.file_uploader("Upload saved progress (.json)", type=["json"], label_visibility="collapsed")
        if uploaded is not None:
            try:
                loaded = json.load(uploaded)
                if isinstance(loaded, list) and all("topic" in x and "status" in x for x in loaded):
                    st.session_state.syllabus = normalize_syllabus(loaded)
                    sync_syllabus_to_gsheets(st.session_state.syllabus)
                    st.success("Progress restored!")
            except Exception:
                st.error("Invalid JSON file.")
    else:
        api_key = st.secrets.get("GEMINI_API_KEY", "")
        model_name = st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash-lite")

    if str(st.secrets.get("ADMIN_PIN", "")).strip():
        st.divider()
        if st.button("🚪 Lock / Sign Out", use_container_width=True):
            st.session_state.auth_role = None
            st.session_state.auth_user = None
            st.rerun()


# --- HEADER, WATERMARK, DAILY QUOTE & NAVIGATION ---
if not IS_ADMIN:
    st.markdown(
        f"<div style='text-align:right; font-size:11px; color:#64748B;'>🔒 Licensed exclusively to <b>{AUTH_USER}</b> • Do not share or replicate</div>",
        unsafe_allow_html=True,
    )

st.title(T["title"])

today_quote = DAILY_QUOTES[date.today().toordinal() % len(DAILY_QUOTES)]
q_text = today_quote["hi"] if st.session_state.language == "हिंदी (Hindi)" else today_quote["en"]
st.markdown(
    f"""
    <div style="background: linear-gradient(90deg, #EEF2FF, #F8FAFC); border-left: 5px solid #4F46E5;
                padding: 10px 16px; border-radius: 8px; margin-bottom: 12px; color: #1E1B4B;">
        <div style="font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: #4338CA;">
            {T['quote_label']} {today_quote['theme']}
        </div>
        <div style="font-size: 15px; font-style: italic; font-weight: 500; margin-top: 3px;">
            "{q_text}" — <strong>{today_quote['author']}</strong>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

nav_labels = T["nav"]
selected_label = st.radio(
    "Navigation",
    nav_labels,
    index=min(st.session_state.active_tab_idx, len(nav_labels) - 1),
    horizontal=True,
    label_visibility="collapsed",
)
st.session_state.active_tab_idx = nav_labels.index(selected_label)
st.divider()

# ==========================================
# VIEW 0: 360° MPPSC TOPIC ANALYZER
# ==========================================
if st.session_state.active_tab_idx == 0:
    next_item, next_sched = get_next_plan_topic(
        st.session_state.syllabus, st.session_state.selected_plan, st.session_state.plan_start_date
    )

    with st.container(border=True):
        p_col1, p_col2 = st.columns([3.5, 1.5])
        with p_col1:
            if next_item:
                st.markdown(
                    f"🎯 **Active Plan ({st.session_state.selected_plan}) — Up Next (#{next_sched['order']}):** "
                    f"`{next_item['paper']}` • **{next_item['topic']}**"
                )
                st.caption(f"Window: {next_sched['start'].strftime('%d %b %Y')} → {next_sched['end'].strftime('%d %b %Y')}")
            else:
                st.success(f"🏆 All topics in your **{st.session_state.selected_plan}** are Completed!")
        with p_col2:
            if next_item:
                st.button(
                    T["continue_plan"],
                    type="secondary",
                    use_container_width=True,
                    on_click=jump_to_analyzer,
                    args=(next_item["topic"], next_item["paper"], next_item["id"]),
                )

    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input("Enter any MPPSC Topic / विषय दर्ज करें", key="topic_input", placeholder=T["topic_placeholder"])
    with col2:
        paper_options = [
            "Auto-Detect",
            "Prelims (10 Units)",
            "Mains GS-I (History & Geo)",
            "Mains GS-II (Polity & Sociology)",
            "Mains GS-III (Econ, Sci & Health)",
            "Mains GS-IV (Ethics & Mgmt)",
            "Paper V & VI (Hindi/Essay)",
        ]
        paper = st.selectbox("Target Paper", paper_options, key="paper_input")

    matched_idx = None
    if st.session_state.active_topic_id:
        matched_idx = next((i for i, x in enumerate(st.session_state.syllabus) if x["id"] == st.session_state.active_topic_id), None)
    if matched_idx is None and topic.strip():
        matched_idx = next((i for i, x in enumerate(st.session_state.syllabus) if x["topic"].lower() == topic.strip().lower()), None)

    if matched_idx is not None:
        matched_item = st.session_state.syllabus[matched_idx]
        if matched_item["status"] != "Completed":
            if st.session_state.confirm_complete_id != matched_item["id"]:
                if st.button(f"✅ Mark '{matched_item['topic']}' as Completed", use_container_width=True):
                    st.session_state.confirm_complete_id = matched_item["id"]
                    st.rerun()
            else:
                st.warning(f"Confirm marking **{matched_item['topic']}** ({matched_item['paper']}) as **🟢 Completed**?")
                cc1, cc2 = st.columns(2)
                if cc1.button("🟢 Yes, Confirm Complete", type="primary", use_container_width=True):
                    st.session_state.syllabus[matched_idx]["status"] = "Completed"
                    st.session_state.syllabus[matched_idx]["last_revised"] = date.today().isoformat()
                    if st.session_state.syllabus[matched_idx]["revision_count"] == 0:
                        st.session_state.syllabus[matched_idx]["revision_count"] = 1
                    sync_syllabus_to_gsheets(st.session_state.syllabus)
                    st.session_state.confirm_complete_id = None
                    st.rerun()
                if cc2.button("Cancel", use_container_width=True):
                    st.session_state.confirm_complete_id = None
                    st.rerun()
        else:
            st.success(f"🟢 Completed in tracker (R{matched_item['revision_count']}, Last revised: {matched_item['last_revised']}).")

    if st.button(T["analyze_btn"], type="primary", use_container_width=True):
        if not has_demo_credit("analyze"):
            render_upgrade_paywall("360° MPPSC Topic Analyzer")
        elif not api_key:
            st.error("API key is not configured.")
        elif not topic.strip():
            st.warning("Please enter a topic to analyze.")
        else:
            with st.spinner("Scanning Drishti PCS, Sanskriti, Champion Square, PW, MGICS & Kautilya..."):
                sources = fetch_mppsc_coaching_updates(topic)
            try:
                with st.spinner("Synthesizing 360° MPPSC dossier..."):
                    dossier = generate_mppsc_dossier(api_key, model_name, topic, paper, year_focus, sources, LANG_RULE)
                with st.spinner("Extracting MP-Specific Value-Add Micro-Sheet..."):
                    value_sheet = generate_mp_value_add_sheet(api_key, model_name, topic, paper, LANG_RULE)
                consume_demo_credit("analyze")

                t1, t2, t3 = st.tabs([
                    "📖 Complete MPPSC Dossier",
                    "⚡ MP Value-Add Micro-Sheet",
                    f"🔗 Live MPPSC Sources ({len(sources)})",
                ])
                with t1:
                    st.markdown(dossier)
                    if IS_ADMIN:
                        st.download_button("⬇️ Download Dossier (.md)", data=dossier, file_name=f"{topic.lower().replace(' ', '_')}_mppsc.md", mime="text/markdown")
                with t2:
                    st.markdown(value_sheet)
                    if IS_ADMIN:
                        st.download_button("⬇️ Download MP Value-Add (.md)", data=value_sheet, file_name=f"{topic.lower().replace(' ', '_')}_mp_value.md", mime="text/markdown")
                with t3:
                    if not sources:
                        st.info("No live links returned for this query. Try a broader topic phrase.")
                    for s in sources:
                        st.markdown(f"**[{s['title']}]({s['url']})**")
                        st.caption(s["snippet"])
                        st.divider()
            except Exception as e:
                st.error(f"Error generating analysis: {e}")

# ==========================================
# VIEW 1: LIVE MONTHLY CURRENT AFFAIRS (SYLLABUS-MAPPED)
# ==========================================
elif st.session_state.active_tab_idx == 1:
    st.subheader(T["ca_title"])
    st.caption("Pulls live Madhya Pradesh & National news for any month and maps every single item to its exact **MPPSC Prelims Unit (1–10)** & **Mains Paper/Topic**.")

    months_list = [
        "December 2026", "November 2026", "October 2026", "September 2026",
        "August 2026", "July 2026", "June 2026", "May 2026",
        "April 2026", "March 2026", "February 2026", "January 2026",
        "January 2027", "February 2027", "March 2027",
    ]
    ca1, ca2, ca3 = st.columns([1.3, 1.8, 1.9])
    with ca1:
        selected_month = st.selectbox("Select Month", months_list, index=0)
    with ca2:
        ca_scope = st.selectbox(
            "Coverage Scope",
            ["MP State + National + International", "Madhya Pradesh State Only", "National & International Only"],
        )
    with ca3:
        syllabus_filter = st.selectbox(
            "Filter by Syllabus Unit / Paper",
            [
                "All Units & Papers",
                "Unit 2 & 10: MP Culture & Tribes",
                "Unit 4 & 6: MP Geography, Schemes & Economy",
                "Unit 5: Polity & Governance (India & MP)",
                "Unit 7 & 9: Science, Health, Env & ICT",
                "Unit 8: Awards, Sports & Summits",
            ],
        )

    if st.button(T["ca_btn"], type="primary", use_container_width=True):
        if not has_demo_credit("ca"):
            render_upgrade_paywall("Live Monthly Current Affairs")
        elif not api_key:
            st.error("API key is not configured.")
        else:
            with st.spinner(f"Scanning MPPSC portals & PIB/MPInfo for {selected_month}..."):
                ca_sources = fetch_monthly_current_affairs_sources(selected_month, ca_scope, syllabus_filter)
            with st.spinner(f"Mapping {selected_month} news to MPPSC Prelims Units & Mains Syllabus..."):
                try:
                    digest = generate_monthly_ca_digest(
                        api_key, model_name, selected_month, ca_scope, syllabus_filter, ca_sources, LANG_RULE
                    )
                    consume_demo_credit("ca")
                    ct1, ct2 = st.tabs([f"📰 {selected_month} Syllabus-Mapped Digest", f"🔗 Live Sources ({len(ca_sources)})"])
                    with ct1:
                        st.markdown(digest)
                        if IS_ADMIN:
                            st.download_button(
                                f"⬇️ Download {selected_month} CA (.md)",
                                data=digest,
                                file_name=f"mppsc_ca_{selected_month.lower().replace(' ', '_')}.md",
                                mime="text/markdown",
                            )
                    with ct2:
                        if not ca_sources:
                            st.info("No live links returned for this month/filter. Try switching scope to 'MP State + National + International'.")
                        for s in ca_sources:
                            st.markdown(f"**[{s['title']}]({s['url']})**")
                            st.caption(s["snippet"])
                            st.divider()
                except Exception as e:
                    st.error(f"Error generating monthly current affairs: {e}")

# ==========================================
# VIEW 2: PAPER-V GENERAL HINDI LAB (200 MARKS — BEGINNER REFRESHER)
# ==========================================
elif st.session_state.active_tab_idx == 2:
    st.subheader(T["hindi_title"])
    st.caption("Conducted strictly in **Hindi Medium (200 Marks, 2 Hours)** and counted in final merit. Built with an optional **English + Hinglish Refresher Bridge** for anyone returning to Hindi after years.")

    beginner_bridge = st.toggle(
        "🌉 Beginner Refresher Mode (Explain Hindi grammar rules in English + Hinglish with memory tricks)",
        value=True,
    )

    h_tab1, h_tab2, h_tab3 = st.tabs([
        "📚 Zero-to-Pro Grammar Refresher",
        "🎯 10-Q Interactive Paper-V Drill",
        "✍️ Translation / Pallavan / Sankshepan Grader",
    ])

    with h_tab1:
        h_topic = st.selectbox("Select MPPSC Paper-V Topic", PAPER5_TOPICS, key="p5_learn_topic")
        if st.button("📖 Generate Easy Refresher Notes & PYQs", type="primary", use_container_width=True):
            if not has_demo_credit("hindi"):
                render_upgrade_paywall("Paper-V Hindi Refresher")
            elif not api_key:
                st.error("API key is not configured.")
            else:
                with st.spinner("Building Paper-V Hindi Refresher Notes..."):
                    try:
                        notes = generate_hindi_refresher(api_key, model_name, h_topic, beginner_bridge)
                        consume_demo_credit("hindi")
                        st.markdown(notes)
                        if IS_ADMIN:
                            st.download_button("⬇️ Download Paper-V Notes (.md)", data=notes, file_name="mppsc_paper5_hindi.md", mime="text/markdown")
                    except Exception as e:
                        st.error(f"Error: {e}")

    with h_tab2:
        d_topic = st.selectbox("Select Topic for 10-Question Drill", PAPER5_TOPICS, key="p5_drill_topic")
        if st.button("🚀 Start 10-Question Hindi Grammar Drill", type="primary", use_container_width=True):
            if not has_demo_credit("hindi"):
                render_upgrade_paywall("Paper-V Hindi Grammar Drill")
            elif not api_key:
                st.error("API key is not configured.")
            else:
                st.session_state.hindi_drill_qs = []
                st.session_state.hindi_drill_submitted = False
                with st.spinner("Generating 10 MPPSC Paper-V practice questions..."):
                    try:
                        qs = generate_hindi_drill(api_key, model_name, d_topic, beginner_bridge)
                        st.session_state.hindi_drill_qs = qs
                        consume_demo_credit("hindi")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Could not generate drill: {e}")

        if st.session_state.hindi_drill_qs:
            h_qs = st.session_state.hindi_drill_qs
            with st.form("hindi_drill_form"):
                for i, q in enumerate(h_qs):
                    st.markdown(f"**Q{i+1}.** {q['question']}")
                    st.radio(f"H_Ans_{i}", options=q["options"], index=None, key=f"h_ans_{i}", label_visibility="collapsed")
                    st.divider()
                if st.form_submit_button("✅ Check My Hindi Score", type="primary", use_container_width=True):
                    st.session_state.hindi_drill_submitted = True

            if st.session_state.hindi_drill_submitted:
                score = 0
                for i, q in enumerate(h_qs):
                    if st.session_state.get(f"h_ans_{i}") == q["options"][q["correct_index"]]:
                        score += 1
                st.success(f"🎯 **Paper-V Drill Score:** {score} / {len(h_qs)}")
                for i, q in enumerate(h_qs):
                    u_ans = st.session_state.get(f"h_ans_{i}")
                    r_ans = q["options"][q["correct_index"]]
                    tag = "✅" if u_ans == r_ans else f"❌ (You picked: {u_ans or 'Skipped'})"
                    st.markdown(f"**Q{i+1}.** {tag} — **Correct:** `{r_ans}`")
                    st.caption(q["explanation"])
                    st.divider()

    with h_tab3:
        p5_task = st.selectbox(
            "Practice Type",
            [
                "English → Hindi Administrative Translation (अनुवाद)",
                "Hindi → English Translation (अनुवाद)",
                "पल्लवन (भाव विस्तार — Expansion of a Proverb/Line)",
                "संक्षेपण (Precis Writing — 1/3rd Summary)",
                "संधि-विच्छेद / समास-विग्रह Handwritten Sheet",
            ],
        )
        p5_prompt = st.text_area("Paste the Question / Sentence / Passage", placeholder="e.g., Translate: 'The District Collector issued an immediate circular regarding disaster relief.'", height=85)
        p5_img = st.file_uploader("📸 Upload Handwritten Devanagari Practice Photo (optional)", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)
        p5_typed = st.text_area("Or type your Hindi answer here", height=110)

        if st.button("✍️ Check Spelling (वर्तनी), Grammar & Score", type="primary", use_container_width=True):
            if not has_demo_credit("hindi"):
                render_upgrade_paywall("Paper-V Hindi Grader")
            elif not api_key:
                st.error("API key is not configured.")
            elif not p5_prompt.strip() or (not p5_img and not p5_typed.strip()):
                st.warning("Please enter the question and either type an answer or upload a photo.")
            else:
                with st.spinner("Auditing Devanagari spelling (वर्तनी) & Paper-V accuracy..."):
                    try:
                        res = grade_paper5_practice(api_key, model_name, p5_task, p5_prompt, p5_typed, p5_img, beginner_bridge)
                        consume_demo_credit("hindi")
                        st.markdown(res)
                    except Exception as e:
                        st.error(f"Error grading practice: {e}")

# ==========================================
# VIEW 3: 30-Q MPPSC PRELIMS MOCK TEST (+3 / -1 REVISED PATTERN)
# ==========================================
elif st.session_state.active_tab_idx == 3:
    st.subheader(T["mock_title"])
    st.caption("Revised MPPSC Prelims Scheme (2026–2027): **+3.0** Correct | **-1.0** Wrong | **0** Skipped • Time Limit: **36 min + 5 min buffer = 41 min**")

    mc1, mc2, mc3 = st.columns([2.2, 1.3, 1.2])
    with mc1:
        mock_unit = st.selectbox(
            "Select MPPSC Prelims Unit",
            [
                "Unit 1: History of India & Ancient Knowledge Tradition",
                "Unit 2: History, Culture & Literature of Madhya Pradesh",
                "Unit 3: Geography of India",
                "Unit 4: Geography of Madhya Pradesh",
                "Unit 5: Constitutional System of India & MP",
                "Unit 6: Economy of India & MP",
                "Unit 7: Science, Environment & Health",
                "Unit 8: International, National & MP Current Affairs",
                "Unit 9: Information & Communication Technology (ICT)",
                "Unit 10: Tribes of Madhya Pradesh",
                "Full 10-Unit MPPSC GS Paper-I Mix",
            ],
        )
    with mc2:
        attempt_tier = st.selectbox(
            "Aspirant Attempt Tier",
            ["1st Attempt (Foundation)", "2nd–3rd Attempt (Cutoff Breaker)", "Veteran (Rank Maximizer)"],
        )
    with mc3:
        st.write("")
        gen_mock = st.button(T["mock_btn"], type="primary", use_container_width=True)

    if gen_mock:
        if not has_demo_credit("mock"):
            render_upgrade_paywall("30-Question MPPSC Prelims Mock Test")
        elif not api_key:
            st.error("API key is not configured.")
        else:
            st.session_state.mock_questions = []
            st.session_state.mock_submitted = False
            st.session_state.mock_subject = mock_unit
            prog = st.progress(0, text="Generating Batch 1 of 2 (Questions 1–15)...")
            try:
                b1 = generate_mppsc_mock_batch(api_key, model_name, mock_unit, attempt_tier, 1, LANG_RULE, count=15)
                prog.progress(50, text="Generating Batch 2 of 2 (Questions 16–30)...")
                b2 = generate_mppsc_mock_batch(api_key, model_name, mock_unit, attempt_tier, 2, LANG_RULE, count=15)
                prog.progress(100, text="30-Question MPPSC Mock Ready!")
                st.session_state.mock_questions = (b1 + b2)[:30]
                consume_demo_credit("mock")
                st.rerun()
            except Exception as e:
                st.error(f"Could not generate mock test: {e}")

    if st.session_state.mock_questions:
        render_countdown_timer(
            title=f"⏱️ MPPSC PRELIMS TIMER — {st.session_state.mock_subject.upper()} (36m + 5m BUFFER)",
            default_seconds=41 * 60,
            presets=[("41m (36+5 Buffer)", 41 * 60), ("36m (Strict MPPSC)", 36 * 60)],
            autostart=not st.session_state.mock_submitted,
        )
        st.write("")

        questions = st.session_state.mock_questions
        with st.form("mppsc_mock_form"):
            for i, q in enumerate(questions):
                st.markdown(f"**Q{i+1}.** {q['question']}")
                st.radio(f"Answer Q{i+1}", options=q["options"], index=None, key=f"mock_ans_{i}", label_visibility="collapsed")
                st.divider()
            if st.form_submit_button("✅ Submit 30-Q Mock & Calculate MPPSC Score (+3 / -1)", type="primary", use_container_width=True):
                st.session_state.mock_submitted = True

        if st.session_state.mock_submitted:
            correct_cnt = wrong_cnt = skipped_cnt = 0
            for i, q in enumerate(questions):
                user_ans = st.session_state.get(f"mock_ans_{i}")
                if user_ans is None:
                    skipped_cnt += 1
                elif user_ans == q["options"][q["correct_index"]]:
                    correct_cnt += 1
                else:
                    wrong_cnt += 1

            raw_score = (correct_cnt * 3) - (wrong_cnt * 1)
            attempted = correct_cnt + wrong_cnt
            accuracy = round((correct_cnt / attempted) * 100, 1) if attempted else 0.0

            k1, k2, k3, k4, k5 = st.columns(5)
            k1.metric("MPPSC Net Score", f"{raw_score} / {len(questions)*3}")
            k2.metric("✅ Correct (+3)", correct_cnt)
            k3.metric("❌ Wrong (-1)", wrong_cnt)
            k4.metric("⏭️ Skipped", skipped_cnt)
            k5.metric("🎯 Accuracy", f"{accuracy}%")

            with st.expander("📖 Detailed Answer Key & Explanations", expanded=True):
                for i, q in enumerate(questions):
                    user_ans = st.session_state.get(f"mock_ans_{i}")
                    right_ans = q["options"][q["correct_index"]]
                    badge = "⏭️ Skipped" if user_ans is None else ("✅ Correct" if user_ans == right_ans else f"❌ Wrong (Picked: {user_ans})")
                    st.markdown(f"**Q{i+1}.** {badge} — **Answer:** `{right_ans}`")
                    st.caption(q["explanation"])
                    st.divider()

# ==========================================
# VIEW 4: MPPSC MAINS HANDWRITTEN EVALUATOR & TIMER
# ==========================================
elif st.session_state.active_tab_idx == 4:
    render_countdown_timer(
        title="⏱️ MPPSC MAINS ANSWER TIMER (REVISED 2 / 7 / 10 / 18 MARKERS)",
        default_seconds=300,
        presets=[("2m (2M/20w)", 120), ("5m (7M/60w)", 300), ("10m (10M/200w)", 600), ("18m (Case Study)", 1080)],
        autostart=False,
    )
    st.write("")

    c1, c2 = st.columns([1.8, 2.2])
    with c1:
        eval_paper = st.selectbox(
            "Paper",
            ["Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV (Ethics & Mgmt)", "Paper V (General Hindi)", "Paper VI (Hindi Essay/Drafting)"],
        )
    with c2:
        q_type = st.selectbox(
            "MPPSC Question Type & Word Limit",
            [
                "Very Short — 2 Marks (20 Words)",
                "Short — 7 Marks (60 Words)",
                "Long — 10 Marks (200 Words — GS I/II/III)",
                "Long — 11 Marks (200 Words — GS IV)",
                "Case Study — 18 Marks (GS IV)",
            ],
        )

    question = st.text_area("Paste the MPPSC Mains Question", height=90)
    uploaded_pages = st.file_uploader("📸 Upload Handwritten Answer Sheet Photos (JPG/PNG)", type=["jpg", "jpeg", "png", "webp"], accept_multiple_files=True)
    typed_answer = st.text_area("Or paste typed answer (optional if uploading photos)", height=140)

    if st.button(T["eval_btn"], type="primary", use_container_width=True):
        if not has_demo_credit("eval"):
            render_upgrade_paywall("Handwritten Mains Answer Evaluation")
        elif not api_key:
            st.error("API key is not configured.")
        elif not question.strip():
            st.warning("Please enter the MPPSC question first.")
        elif not uploaded_pages and not typed_answer.strip():
            st.warning("Upload at least one photo or paste a typed answer.")
        else:
            with st.spinner("Grading strictly as per MPPSC word-limit & rubric..."):
                try:
                    feedback = evaluate_mppsc_answer(api_key, model_name, question, eval_paper, q_type, typed_answer, uploaded_pages, LANG_RULE)
                    consume_demo_credit("eval")
                    st.markdown(feedback)
                    if IS_ADMIN:
                        st.download_button("⬇️ Download Evaluation (.md)", data=feedback, file_name="mppsc_answer_evaluation.md", mime="text/markdown")
                except Exception as e:
                    st.error(f"Error evaluating answer: {e}")

# ==========================================
# VIEW 5: PAPER-VI ESSAY/DRAFTING & GS-IV STUDIO
# ==========================================
elif st.session_state.active_tab_idx == 5:
    if IS_DEMO:
        render_upgrade_paywall("Paper-VI Essay/Drafting & GS-IV Studio")
    else:
        sub1, sub2 = st.tabs(["✒️ Paper-VI: Hindi Essay & प्रारूप लेखन (Drafting)", "⚖️ GS-IV: Ethics & Management Case Study"])

        with sub1:
            st.info(f"**Today's Quote:** \"{q_text}\" — *{today_quote['author']}* ({today_quote['theme']})")
            p6_mode = st.radio("Select Paper-VI Task", ["Essay", "Drafting / Report Writing (प्रारूप लेखन / प्रतिवेदन)"], horizontal=True)
            essay_topic = st.text_input(
                "Enter Essay Topic or Official Drafting Prompt",
                placeholder="e.g., मध्य प्रदेश में जनजातीय सशक्तिकरण / शासकीय पत्र का प्रारूप लिखिए...",
            )
            if st.button(T["essay_btn"], type="primary", use_container_width=True):
                if not api_key:
                    st.error("API key is not configured.")
                elif not essay_topic.strip():
                    st.warning("Please enter a topic.")
                else:
                    with st.spinner("Building Paper-VI Blueprint..."):
                        try:
                            out = generate_mppsc_essay_or_draft(api_key, model_name, "Essay" if p6_mode == "Essay" else "Draft", essay_topic, LANG_RULE)
                            st.markdown(out)
                            if IS_ADMIN:
                                st.download_button("⬇️ Download Paper-VI Output (.md)", data=out, file_name="mppsc_paper6.md", mime="text/markdown")
                        except Exception as e:
                            st.error(f"Error: {e}")

        with sub2:
            theme = st.selectbox(
                "Generate an 18-Mark MPPSC GS-IV Dilemma",
                [
                    "District Administration: Flood Relief & Resource Allocation",
                    "Tribal Land Acquisition (PESA Act) vs. Industrial Project",
                    "Conflict of Interest & Corruption in Public Procurement",
                    "Entrepreneurship & Startup Ethics (GS-IV Part B)",
                    "Workplace Conflict Resolution & Emotional Intelligence",
                ],
            )
            custom_case = st.text_area("Or paste your own GS-IV Case Study (leave blank to auto-generate)", height=110)
            if st.button(T["ethics_btn"], type="primary", use_container_width=True):
                if not api_key:
                    st.error("API key is not configured.")
                else:
                    with st.spinner("Building MPPSC GS-IV 18-Mark Case Study..."):
                        try:
                            case_out = generate_mppsc_gs4_studio(api_key, model_name, theme, custom_case, LANG_RULE)
                            st.markdown(case_out)
                            if IS_ADMIN:
                                st.download_button("⬇️ Download Case Study (.md)", data=case_out, file_name="mppsc_gs4_case.md", mime="text/markdown")
                        except Exception as e:
                            st.error(f"Error: {e}")

# ==========================================
# VIEW 6: PERSONALIZED STUDY PLAN & SYLLABUS TRACKER
# ==========================================
else:
    items = st.session_state.syllabus

    with st.container(border=True):
        st.subheader(T["plan_title"])
        pc1, pc2, pc3 = st.columns([2.2, 1.3, 1.5])
        with pc1:
            chosen_plan = st.selectbox(
                "Choose Study Plan (Revised MPPSC Syllabus)",
                list(STUDY_PLANS.keys()),
                index=list(STUDY_PLANS.keys()).index(st.session_state.selected_plan),
            )
            st.session_state.selected_plan = chosen_plan
        with pc2:
            chosen_start = st.date_input("Plan Start Date", value=st.session_state.plan_start_date)
            st.session_state.plan_start_date = chosen_start
        with pc3:
            end_dt = chosen_start + timedelta(days=STUDY_PLANS[chosen_plan]["days"])
            st.metric("Target Finish Date", end_dt.strftime("%d %b %Y"), f"{STUDY_PLANS[chosen_plan]['days']} days")
        st.caption(STUDY_PLANS[chosen_plan]["desc"])

    plan_schedule = build_plan_schedule(items, st.session_state.selected_plan, st.session_state.plan_start_date)
    due_items = [x for x in items if is_due_for_revision(x, threshold_days=15)]

    if due_items:
        warn_c1, warn_c2 = st.columns([4, 1.2])
        warn_c1.warning(f"🔁 **15-Day Spaced-Repetition Alert:** {len(due_items)} completed topic(s) due for revision.")
        if warn_c2.button("🔔 Open Pop-Up", use_container_width=True):
            show_revision_popup(due_items)

    total = len(items)
    completed = sum(1 for x in items if x["status"] == "Completed")
    pending = sum(1 for x in items if x["status"] == "Pending")
    todo = sum(1 for x in items if x["status"] == "To-Do")
    pct = int((completed / total) * 100) if total else 0

    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Overall Progress", f"{pct}%", f"{completed}/{total}")
    m2.metric("🟢 Completed", completed)
    m3.metric("🟡 Pending", pending)
    m4.metric("🔴 To-Do", todo)
    m5.metric("🔁 Due (15d+)", len(due_items))
    st.progress(pct / 100)

    f1, f2, f3, f4 = st.columns([1.8, 2, 1.2, 1.3])
    papers_list = ["All Papers", "Prelims", "Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV", "Paper V & VI (Hindi/Essay)"]
    with f1:
        selected_paper = st.selectbox("Filter by Paper", papers_list)
    with f2:
        selected_status = st.multiselect("Filter by Status", ["Completed", "Pending", "To-Do"], default=["Completed", "Pending", "To-Do"])
    with f3:
        st.write("")
        only_plan = st.checkbox("🗓️ Active Plan Only", value=(st.session_state.selected_plan == "45-Day Prelims Revision Plan"))
    with f4:
        st.write("")
        only_due = st.checkbox("🔁 Due Only (15d+)")

    if IS_ADMIN:
        with st.expander("➕ Add a Custom MPPSC Topic (Admin Only)"):
            c1, c2, c3, c4 = st.columns([1.5, 1.5, 3, 1])
            new_paper = c1.selectbox("Paper", papers_list[1:], key="add_paper")
            new_subj = c2.text_input("Unit / Subject", placeholder="e.g., Unit 10: MP Tribes", key="add_subj")
            new_topic = c3.text_input("Topic Name", placeholder="e.g., PESA Act Implementation in MP", key="add_topic")
            if c4.button("Add", use_container_width=True):
                if new_topic.strip():
                    st.session_state.syllabus.append({
                        "id": f"CUSTOM-{len(items)+1}",
                        "paper": new_paper,
                        "subject": new_subj.strip() or "General",
                        "topic": new_topic.strip(),
                        "status": "To-Do",
                        "revision_count": 0,
                        "last_revised": "",
                        "important": True,
                    })
                    sync_syllabus_to_gsheets(st.session_state.syllabus)
                    st.rerun()

    st.divider()

    filtered = [
        (idx, item) for idx, item in enumerate(items)
        if (selected_paper == "All Papers" or item["paper"] == selected_paper)
        and item["status"] in selected_status
        and (not only_plan or item["id"] in plan_schedule)
        and (not only_due or is_due_for_revision(item, threshold_days=15))
    ]

    if not filtered:
        st.info("No topics match your current filter.")
    else:
        for idx, item in filtered:
            style = STATUS_STYLES[item["status"]]
            due_badge = " • 🔁 DUE (15d+)" if is_due_for_revision(item, threshold_days=15) else ""
            rev_meta = f"R{item['revision_count']}"
            if item["last_revised"]:
                rev_meta += f" • Last: {item['last_revised']}"
            sched_str = ""
            if item["id"] in plan_schedule:
                sc = plan_schedule[item["id"]]
                sched_str = f" • 🗓️ {sc['start'].strftime('%d %b')}–{sc['end'].strftime('%d %b')}"

            c_card, c_status, c_rev, c_btn = st.columns([4.4, 1.4, 1.0, 1.1])

            with c_card:
                st.markdown(
                    f"""
                    <div style="background-color:{style['bg']}; border-left:5px solid {style['border']};
                                padding:10px 14px; border-radius:6px; margin-bottom:6px; color:{style['text']};">
                        <div style="font-size:12px; font-weight:600; opacity:0.88;">
                            {style['icon']} {item['paper']} • {item['subject']} • {rev_meta}{sched_str}{due_badge}
                        </div>
                        <div style="font-size:15px; font-weight:600; margin-top:2px;">
                            {item['topic']}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            with c_status:
                new_status = st.selectbox(
                    "Status",
                    ["Completed", "Pending", "To-Do"],
                    index=["Completed", "Pending", "To-Do"].index(item["status"]),
                    key=f"status_{item['id']}_{idx}",
                    label_visibility="collapsed",
                )
                if new_status != item["status"]:
                    st.session_state.syllabus[idx]["status"] = new_status
                    if new_status == "Completed":
                        st.session_state.syllabus[idx]["last_revised"] = date.today().isoformat()
                        if st.session_state.syllabus[idx]["revision_count"] == 0:
                            st.session_state.syllabus[idx]["revision_count"] = 1
                    sync_syllabus_to_gsheets(st.session_state.syllabus)
                    st.rerun()

            with c_rev:
                if st.button("🔁 +1 Rev", key=f"rev_{item['id']}_{idx}", use_container_width=True):
                    st.session_state.syllabus[idx]["revision_count"] += 1
                    st.session_state.syllabus[idx]["last_revised"] = date.today().isoformat()
                    sync_syllabus_to_gsheets(st.session_state.syllabus)
                    st.rerun()

            with c_btn:
                st.button(
                    "Analyze →",
                    key=f"go_{item['id']}_{idx}",
                    use_container_width=True,
                    on_click=jump_to_analyzer,
                    args=(item["topic"], item["paper"], item["id"]),
                )
