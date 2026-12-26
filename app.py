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
            item["revision_count"] sightsOnIndia\n- ForumIAS\n- Vajiram & Ravi")

    st.divider()
    st.markdown("**💾 Backup / Restore Tracker**")
    st.download_button(
        "⬇️ Export Progress (.json)",
        data=json.dumps(st.session_state.syllabus, indent=2),
        file_name="upsc_syllabus_progress.json",
        mime="application/json",
        use_container_width=True,
    )
    uploaded = st.file_uploader("Upload saved progress (.json)", type=["json"], label_visibility="collapsed")
    if uploaded is not None:
        try:
            loaded = json.load(uploaded)
            if isinstance(loaded, list) and all("topic" in x and "status" in x for x in loaded):
                st.session_state.syllabus = loaded
                st.success("Progress restored!")
        except Exception:
            st.error("Invalid JSON file.")

# --- HEADER & TOP NAVIGATION ---
st.title("📚 UPSC 360° Prep & Syllabus Command Center")
view = st.radio(
    "Navigation",
    ["🔍 360° Topic Analyzer", "📊 Color-Coded Syllabus Tracker"],
    horizontal=True,
    label_visibility="collapsed",
    key="active_view",
)
st.divider()

# ==========================================
# VIEW 1: 360° TOPIC ANALYZER
# ==========================================
if view == "🔍 360° Topic Analyzer":
    col1, col2 = st.columns([3, 1])
    with col1:
        topic = st.text_input(
            "Enter any UPSC Topic",
            key="topic_input",
            placeholder="e.g., Anti-Defection Law, Governor's Powers, Realism in IR",
        )
    with col2:
        paper_options = ["Auto-Detect", "Prelims + GS-I", "Prelims + GS-II", "Prelims + GS-III", "GS-IV (Ethics)", "PSIR Optional"]
        paper = st.selectbox("Target Paper", paper_options, key="paper_input")

    if st.button("Analyze Topic", type="primary", use_container_width=True):
        if not api_key:
            st.error("Please add your Gemini API key in the sidebar or Streamlit Secrets.")
        elif not topic.strip():
            st.warning("Please enter a topic to analyze.")
        else:
            with st.spinner("Scanning VisionIAS, DrishtiIAS, Insights, ForumIAS & Vajiram..."):
                sources = fetch_coaching_updates(topic)
            with st.spinner("Synthesizing 360° UPSC dossier..."):
                try:
                    dossier = generate_upsc_dossier(api_key, topic, paper, year_focus, sources)
                    t1, t2 = st.tabs(["📖 Complete Topic Dossier", f"🔗 Live Coaching Sources ({len(sources)})"])
                    with t1:
                        st.markdown(dossier)
                        st.download_button(
                            "⬇️ Download Notes (.md)",
                            data=dossier,
                            file_name=f"{topic.lower().replace(' ', '_')}_upsc.md",
                            mime="text/markdown",
                        )
                    with t2:
                        if not sources:
                            st.info("No live links returned for this query. Try a broader topic phrase.")
                        for s in sources:
                            st.markdown(f"**[{s['title']}]({s['url']})**")
                            st.caption(s["snippet"])
                            st.divider()
                except Exception as e:
                    st.error(f"Error generating analysis: {e}")

# ==========================================
# VIEW 2: COLOR-CODED SYLLABUS TRACKER
# ==========================================
else:
    items = st.session_state.syllabus
    total = len(items)
    completed = sum(1 for x in items if x["status"] == "Completed")
    pending = sum(1 for x in items if x["status"] == "Pending")
    todo = sum(1 for x in items if x["status"] == "To-Do")
    pct = int((completed / total) * 100) if total else 0

    # Top KPI row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Overall Progress", f"{pct}%", f"{completed}/{total} topics")
    m2.metric("🟢 Completed", completed)
    m3.metric("🟡 Pending", pending)
    m4.metric("🔴 To-Do", todo)
    st.progress(pct / 100)

    # Filters + Add custom topic
    f1, f2 = st.columns([2, 2])
    papers_list = ["All Papers", "Prelims", "Mains GS-I", "Mains GS-II", "Mains GS-III", "Mains GS-IV", "PSIR Optional"]
    with f1:
        selected_paper = st.selectbox("Filter by Paper", papers_list)
    with f2:
        selected_status = st.multiselect(
            "Filter by Status", ["Completed", "Pending", "To-Do"], default=["Completed", "Pending", "To-Do"]
        )

    with st.expander("➕ Add a Custom Syllabus Topic"):
        c1, c2, c3, c4 = st.columns([1.5, 1.5, 3, 1])
        new_paper = c1.selectbox("Paper", papers_list[1:], key="add_paper")
        new_subj = c2.text_input("Subject", placeholder="e.g., Polity", key="add_subj")
        new_topic = c3.text_input("Topic Name", placeholder="e.g., Uniform Civil Code", key="add_topic")
        if c4.button("Add", use_container_width=True):
            if new_topic.strip():
                st.session_state.syllabus.append({
                    "id": f"CUSTOM-{len(items)+1}",
                    "paper": new_paper,
                    "subject": new_subj.strip() or "General",
                    "topic": new_topic.strip(),
                    "status": "To-Do",
                })
                st.rerun()

    st.divider()

    # Render color-coded topic rows
    filtered = [
        (idx, item) for idx, item in enumerate(items)
        if (selected_paper == "All Papers" or item["paper"] == selected_paper)
        and item["status"] in selected_status
    ]

    if not filtered:
        st.info("No topics match your current filter.")
    else:
        for idx, item in filtered:
            style = STATUS_STYLES[item["status"]]
            c_card, c_status, c_btn = st.columns([5, 1.6, 1.2])

            with c_card:
                st.markdown(
                    f"""
                    <div style="background-color:{style['bg']}; border-left:5px solid {style['border']};
                                padding:10px 14px; border-radius:6px; margin-bottom:6px; color:{style['text']};">
                        <div style="font-size:12px; font-weight:600; opacity:0.85;">
                            {style['icon']} {item['paper']} • {item['subject']}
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
                    st.rerun()

            with c_btn:
                st.button(
                    "Analyze →",
                    key=f"go_{item['id']}_{idx}",
                    use_container_width=True,
                    on_click=jump_to_analyzer,
                    args=(item["topic"], item["paper"]),
                )
