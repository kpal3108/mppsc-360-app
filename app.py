import json
import streamlit as st
from duckduckgo_search import DDGS
from google import genai

st.set_page_config(page_title="UPSC 360° Prep & Tracker", page_icon="📚", layout="wide")

# --- DEFAULT SYLLABUS (PRELIMS, MAINS GS I-IV, PSIR OPTIONAL) ---
DEFAULT_SYLLABUS = [
    # Prelims
    {"id": "P1", "paper": "Prelims", "subject": "Polity", "topic": "Historical Background & Making of the Constitution", "status": "Pending"},
    {"id": "P2", "paper": "Prelims", "subject": "Polity", "topic": "Preamble, Fundamental Rights, DPSP & Fundamental Duties", "status": "To-Do"},
    {"id": "P3", "paper": "Prelims", "subject": "Polity", "topic": "Parliament, State Legislatures & Anti-Defection Law", "status": "To-Do"},
    {"id": "P4", "paper": "Prelims", "subject": "Polity", "topic": "Judiciary, Judicial Review & Constitutional Bodies", "status": "To-Do"},
    {"id": "P5", "paper": "Prelims", "subject": "Economy", "topic": "National Income, Inflation, RBI & Monetary Policy", "status": "To-Do"},
    {"id": "P6", "paper": "Prelims", "subject": "Economy", "topic": "Union Budget, Fiscal Policy & Balance of Payments", "status": "To-Do"},
    {"id": "P7", "paper": "Prelims", "subject": "History", "topic": "Ancient, Medieval & Indian Art and Culture", "status": "To-Do"},
    {"id": "P8", "paper": "Prelims", "subject": "History", "topic": "Modern Indian History & National Movement (1857–1947)", "status": "To-Do"},
    {"id": "P9", "paper": "Prelims", "subject": "Geography", "topic": "Physical, Indian & World Geography + Mapping", "status": "To-Do"},
    {"id": "P10", "paper": "Prelims", "subject": "Environment", "topic": "Ecology, Biodiversity, Protected Areas & Climate Treaties", "status": "To-Do"},
    {"id": "P11", "paper": "Prelims", "subject": "Sci & Tech", "topic": "Space, Defence, AI, Biotech & Emerging Tech", "status": "To-Do"},

    # Mains GS-I
    {"id": "G1-1", "paper": "Mains GS-I", "subject": "Culture & History", "topic": "Indian Heritage, Art Forms, Literature & Architecture", "status": "To-Do"},
    {"id": "G1-2", "paper": "Mains GS-I", "subject": "History", "topic": "Post-Independence Consolidation & World History", "status": "To-Do"},
    {"id": "G1-3", "paper": "Mains GS-I", "subject": "Society", "topic": "Indian Society, Women, Urbanization, Globalization & Secularism", "status": "To-Do"},
    {"id": "G1-4", "paper": "Mains GS-I", "subject": "Geography", "topic": "Geophysical Phenomena, Resource Distribution & Industrial Location", "status": "To-Do"},

    # Mains GS-II
    {"id": "G2-1", "paper": "Mains GS-II", "subject": "Polity", "topic": "Federalism, Centre-State Relations & Separation of Powers", "status": "To-Do"},
    {"id": "G2-2", "paper": "Mains GS-II", "subject": "Governance", "topic": "Transparency, Accountability, E-Governance & Civil Services", "status": "To-Do"},
    {"id": "G2-3", "paper": "Mains GS-II", "subject": "Social Justice", "topic": "Welfare Schemes, Health, Education & Poverty Alleviation", "status": "To-Do"},
    {"id": "G2-4", "paper": "Mains GS-II", "subject": "IR", "topic": "India & Neighborhood, Bilateral/Global Groupings & Indian Diaspora", "status": "To-Do"},

    # Mains GS-III
    {"id": "G3-1", "paper": "Mains GS-III", "subject": "Economy", "topic": "Inclusive Growth, Budgeting, Infrastructure & Investment Models", "status": "To-Do"},
    {"id": "G3-2", "paper": "Mains GS-III", "subject": "Agriculture", "topic": "MSP, Cropping Patterns, PDS, Food Processing & Land Reforms", "status": "To-Do"},
    {"id": "G3-3", "paper": "Mains GS-III", "subject": "Env & DM", "topic": "Conservation, EIA & Disaster Management", "status": "To-Do"},
    {"id": "G3-4", "paper": "Mains GS-III", "subject": "Security", "topic": "Internal Security, Cyber Security, Border Management & Money Laundering", "status": "To-Do"},

    # Mains GS-IV
    {"id": "G4-1", "paper": "Mains GS-IV", "subject": "Ethics", "topic": "Ethics & Human Interface, Attitude, Emotional Intelligence", "status": "To-Do"},
    {"id": "G4-2", "paper": "Mains GS-IV", "subject": "Governance Ethics", "topic": "Public Service Values, Probity, Citizen Charters & Case Studies", "status": "To-Do"},

    # PSIR Optional
    {"id": "PS1A-1", "paper": "PSIR Optional", "subject": "Paper 1A", "topic": "Political Theory: Meaning, Approaches & Theories of the State", "status": "To-Do"},
    {"id": "PS1A-2", "paper": "PSIR Optional", "subject": "Paper 1A", "topic": "Justice, Equality, Rights, Democracy & Concept of Power", "status": "To-Do"},
    {"id": "PS1A-3", "paper": "PSIR Optional", "subject": "Paper 1A", "topic": "Political Ideologies: Liberalism, Socialism, Marxism, Fascism, Feminism", "status": "To-Do"},
    {"id": "PS1A-4", "paper": "PSIR Optional", "subject": "Paper 1A", "topic": "Indian & Western Political Thought (Plato to Marx; Kautilya to Ambedkar)", "status": "To-Do"},
    {"id": "PS1B-1", "paper": "PSIR Optional", "subject": "Paper 1B", "topic": "Indian Nationalism, Making of Constitution & Salient Features", "status": "To-Do"},
    {"id": "PS1B-2", "paper": "PSIR Optional", "subject": "Paper 1B", "topic": "Federalism, Party System, Social Movements, Caste & Religion in Politics", "status": "To-Do"},
    {"id": "PS2A-1", "paper": "PSIR Optional", "subject": "Paper 2A", "topic": "Comparative Politics & Approaches to International Relations", "status": "To-Do"},
    {"id": "PS2A-2", "paper": "PSIR Optional", "subject": "Paper 2A", "topic": "Changing International Order, UN, Regionalization & Global Concerns", "status": "To-Do"},
    {"id": "PS2B-1", "paper": "PSIR Optional", "subject": "Paper 2B", "topic": "India's Foreign Policy: Determinants, NAM, South Asia & Major Powers", "status": "To-Do"},
]

STATUS_STYLES = {
    "Completed": {"bg": "#DCFCE7", "text": "#166534", "border": "#22C55E", "icon": "🟢"},
    "Pending":   {"bg": "#FEF9C3", "text": "#854D0E", "border": "#EAB308", "icon": "🟡"},
    "To-Do":     {"bg": "#FEE2E2", "text": "#991B1B", "border": "#EF4444", "icon": "🔴"},
}

# --- SESSION STATE INIT ---
if "syllabus" not in st.session_state:
    st.session_state.syllabus = [item.copy() for item in DEFAULT_SYLLABUS]
if "active_view" not in st.session_state:
    st.session_state.active_view = "🔍 360° Topic Analyzer"
if "topic_input" not in st.session_state:
    st.session_state.topic_input = ""
if "paper_input" not in st.session_state:
    st.session_state.paper_input = "Auto-Detect"

# --- HELPER FUNCTIONS ---
def fetch_coaching_updates(topic: str):
    portals = (
        "site:visionias.in OR site:drishtiias.com OR site:insightsonindia.com "
        "OR site:forumias.com OR site:vajiramandravi.com"
    )
    queries = [
        f"{topic} UPSC notes syllabus ({portals})",
        f"{topic} UPSC current affairs 2025 2026 ({portals})",
        f"{topic} UPSC previous year questions PYQ ({portals})"
    ]
    results, seen_urls = [], set()
    with DDGS() as ddgs:
        for q in queries:
            try:
                for r in ddgs.text(q, max_results=4):
                    url = r.get("href", "")
                    if url and url not in seen_urls:
                        seen_urls.add(url)
                        results.append({
                            "title": r.get("title", ""),
                            "url": url,
                            "snippet": r.get("body", "")
                        })
            except Exception:
                continue
    return results


def generate_upsc_dossier(api_key: str, topic: str, paper: str, year_focus: str, web_results: list):
    client = genai.Client(api_key=api_key)
    context_text = "\n\n".join(
        [f"Source: {r['title']} ({r['url']})\nSnippet: {r['snippet']}" for r in web_results]
    ) or "No live snippets retrieved; rely on core UPSC knowledge."

    prompt = f"""
You are a senior UPSC CSE mentor. Build a comprehensive, exam-ready dossier on: "{topic}".
Target Paper: {paper} | Target Exam: {year_focus}

Live snippets from UPSC coaching portals:
{context_text}

Structure your response strictly into these 5 sections:

### 1. Updated Syllabus & Question Pattern Analysis
- Exact syllabus linkage (Prelims & Mains GS / Optional).
- How UPSC's questioning pattern on this topic has shifted over the last 3–5 years.

### 2. Complete Static & Conceptual Coverage
- Core concepts, constitutional/legal/institutional framework, key committees, data, or thinkers.
- High-yield Prelims traps and distinctions.

### 3. Last 10 Years' UPSC PYQs (2016–2026)
- Actual or closely representative Prelims & Mains questions (mention year & stage; tag "[Theme/Trend]" if verbatim recall is uncertain).

### 4. Current Affairs Linkage (2025–2026)
- Recent bills, judgments, reports, or global developments linked to this topic from the coaching updates.

### 5. Probable Practice Questions for {year_focus}
- 2 UPSC-style Prelims MCQs (with answer key & explanation).
- 1 Mains 150-word question with a 3-point outline (Intro, Body, Way Forward).
"""
    response = client.models.generate_content(model="gemini-2.5-flash", contents=prompt)
    return response.text


def jump_to_analyzer(topic: str, paper: str):
    st.session_state.topic_input = topic
    paper_map = {
        "Prelims": "Prelims + GS-II",
        "Mains GS-I": "Prelims + GS-I",
        "Mains GS-II": "Prelims + GS-II",
        "Mains GS-III": "Prelims + GS-III",
        "Mains GS-IV": "GS-IV (Ethics)",
        "PSIR Optional": "PSIR Optional",
    }
    st.session_state.paper_input = paper_map.get(paper, "Auto-Detect")
    st.session_state.active_view = "🔍 360° Topic Analyzer"


# --- SIDEBAR ---
with st.sidebar:
    st.header("⚙️ Configuration")
    api_key = st.secrets.get("GEMINI_API_KEY", "") or st.text_input(
        "Gemini API Key", type="password", help="Free key from aistudio.google.com"
    )
    year_focus = st.selectbox("Target Attempt", ["UPSC CSE 2027", "UPSC CSE 2026", "UPSC CSE 2028"])

    st.divider()
    st.markdown("**Monitored Coaching Portals:**")
    st.markdown("- VisionIAS\n- DrishtiIAS\n- InsightsOnIndia\n- ForumIAS\n- Vajiram & Ravi")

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
