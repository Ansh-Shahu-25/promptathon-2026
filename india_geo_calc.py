import streamlit as st
from google import genai
from google.genai import types
import json
import random
from datetime import datetime

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(page_title="India Geopolitical Calculator", page_icon="🇮🇳", layout="centered")

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@400;600;700&family=Source+Serif+4:ital,wght@0,300;0,400;1,300&display=swap');
html,body,[class*="css"]{ font-family:'Source Serif 4',serif; background-color:#0d0f14; color:#e8e2d6; }
h1,h2,h3,h4{ font-family:'Rajdhani',sans-serif !important; }
.stApp{ background:linear-gradient(160deg,#0d0f14 0%,#12161f 60%,#0d1117 100%); }

/* Flag emoji fallback font */
.flag{ font-family:'Segoe UI Emoji','Apple Color Emoji','Noto Color Emoji',sans-serif !important; font-style:normal; }

.geo-header{ border-left:4px solid #f4831f; padding:0.5rem 1rem; margin-bottom:1.5rem; background:rgba(244,131,31,0.07); border-radius:0 6px 6px 0; }
.geo-header h1{ font-size:2rem; font-weight:700; color:#f4831f; margin:0; letter-spacing:1px; }
.geo-header p{ color:#8a9ab0; font-size:0.85rem; margin:0.2rem 0 0; font-family:'Rajdhani',sans-serif; letter-spacing:0.5px; }

.scenario-badge{ display:inline-block; background:rgba(244,131,31,0.15); color:#f4831f; font-family:'Rajdhani',sans-serif; font-size:0.75rem; font-weight:600; letter-spacing:1.5px; padding:2px 10px; border-radius:20px; border:1px solid rgba(244,131,31,0.3); margin-bottom:0.5rem; text-transform:uppercase; }

.score-grid{ display:grid; grid-template-columns:1fr 1fr; gap:1rem; margin:1.2rem 0; }
.score-card{ background:rgba(255,255,255,0.04); border:1px solid rgba(255,255,255,0.08); border-radius:10px; padding:1rem 1.2rem; text-align:center; }
.score-card .s-label{ font-family:'Rajdhani',sans-serif; font-size:0.72rem; letter-spacing:1.5px; text-transform:uppercase; color:#6b7a8d; margin-bottom:0.3rem; }
.score-card .s-value{ font-family:'Rajdhani',sans-serif; font-size:2.4rem; font-weight:700; line-height:1; }
.score-card .s-tag{ font-family:'Rajdhani',sans-serif; font-size:0.75rem; font-weight:600; letter-spacing:1px; margin-top:0.2rem; text-transform:uppercase; }

.result-block{ background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.07); border-radius:10px; padding:1.1rem 1.3rem; margin:0.8rem 0; }
.result-block .rb-title{ font-family:'Rajdhani',sans-serif; font-size:0.72rem; letter-spacing:2px; text-transform:uppercase; color:#6b7a8d; margin-bottom:0.5rem; }
.result-block .rb-content{ font-size:0.95rem; line-height:1.65; color:#c8d0dc; }

.action-block{ background:rgba(244,131,31,0.09); border:1px solid rgba(244,131,31,0.25); border-radius:10px; padding:1.1rem 1.3rem; margin:0.8rem 0; }
.action-block .rb-title{ font-family:'Rajdhani',sans-serif; font-size:0.72rem; letter-spacing:2px; text-transform:uppercase; color:#f4831f; margin-bottom:0.5rem; }
.action-block .rb-content{ font-size:0.95rem; line-height:1.65; color:#e8d8c0; }

.quiz-box{ background:rgba(99,179,237,0.06); border:1px solid rgba(99,179,237,0.2); border-radius:10px; padding:1.1rem 1.3rem; margin:0.8rem 0; }
.quiz-box .qb-title{ font-family:'Rajdhani',sans-serif; font-size:0.72rem; letter-spacing:2px; text-transform:uppercase; color:#63b3ed; margin-bottom:0.4rem; }
.quiz-correct{ background:rgba(61,220,132,0.09); border:1px solid rgba(61,220,132,0.3); border-radius:8px; padding:0.9rem 1rem; margin:0.4rem 0; color:#c8d0dc; font-size:0.92rem; }
.quiz-wrong{   background:rgba(224,82,82,0.08);  border:1px solid rgba(224,82,82,0.25);  border-radius:8px; padding:0.9rem 1rem; margin:0.4rem 0; color:#c8d0dc; font-size:0.92rem; }

.hist-card{ background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.06); border-radius:8px; padding:0.85rem 1rem; margin:0.5rem 0; }
.hist-card .hc-meta{ font-family:'Rajdhani',sans-serif; font-size:0.7rem; letter-spacing:1px; color:#4a5568; margin-bottom:0.4rem; text-transform:uppercase; }
.hist-card .hc-row{ display:flex; gap:1rem; margin-top:0.3rem; flex-wrap:wrap; }
.hist-card .hc-score{ font-family:'Rajdhani',sans-serif; font-size:0.78rem; }

.geo-divider{ border:none; border-top:1px solid rgba(255,255,255,0.07); margin:1.5rem 0; }

.manual-section{ margin-bottom:1.1rem; }
.manual-section .ms-heading{ font-family:'Rajdhani',sans-serif; font-size:0.72rem; letter-spacing:2px; text-transform:uppercase; color:#f4831f; margin-bottom:0.35rem; }
.manual-section .ms-body{ font-family:'Rajdhani',sans-serif; font-size:0.78rem; color:#7a8898; line-height:1.65; }
.manual-section .ms-body b{ color:#a0aab8; font-weight:600; }
.manual-section .ms-body ul{ margin:0.3rem 0 0 1rem; padding:0; }
.manual-section .ms-body li{ margin-bottom:0.2rem; }

/* All buttons uniform */
div.stButton > button{
    background:#f4831f !important; color:#0d0f14 !important;
    font-family:'Rajdhani',sans-serif !important; font-weight:700 !important;
    font-size:0.9rem !important; letter-spacing:1px !important;
    border:none !important; border-radius:6px !important;
    padding:0.45rem 0.6rem !important; width:100% !important;
    transition:opacity 0.2s; line-height:1.3 !important;
    white-space:nowrap; min-height:2.2rem !important;
}
div.stButton > button:hover{ opacity:0.85 !important; }

section[data-testid="stSidebar"]{ background:#0a0c10 !important; border-right:1px solid rgba(255,255,255,0.06); }
section[data-testid="stSidebar"] label{ font-family:'Rajdhani',sans-serif !important; color:#8a9ab0 !important; font-size:0.8rem; letter-spacing:1px; text-transform:uppercase; }
div[data-baseweb="select"]{ border-radius:6px !important; }
.stTextArea textarea{ background:rgba(255,255,255,0.04) !important; border:1px solid rgba(255,255,255,0.1) !important; color:#e8e2d6 !important; border-radius:6px !important; font-family:'Source Serif 4',serif !important; font-size:0.9rem !important; }
.stSpinner > div{ border-top-color:#f4831f !important; }
div[data-testid="stRadio"] label{ font-family:'Source Serif 4',serif !important; font-size:0.92rem !important; color:#c8d0dc !important; }
.favorable{ color:#3ddc84; } .neutral{ color:#f4c842; } .hostile{ color:#e05252; }
</style>
""", unsafe_allow_html=True)


# ── Scenario Data ─────────────────────────────────────────────────────────────
SCENARIO_FLAGS = {
    "China escalates LAC military presence":              "🇨🇳",
    "Pakistan signs defence deal with Turkey & China":    "🇵🇰",
    "USA proposes semiconductor tech-sharing with India": "🇺🇸",
    "Russia faces heavy Western sanctions, turns to India":"🇷🇺",
    "Bangladesh shifts diplomatic alignment toward China": "🇧🇩",
    "Sri Lanka requests emergency economic aid from India":"🇱🇰",
    "Iran restricts Chabahar Port access for India":      "🇮🇷",
    "Nepal passes new map legislation claiming Indian territory":"🇳🇵",
}

SCENARIOS = {
    "China escalates LAC military presence":
        "China has significantly increased military infrastructure along the LAC in Eastern Ladakh and Arunachal Pradesh. New forward bases and airstrips have been built within weeks. India-China bilateral trade stands at ~$120B.",
    "Pakistan signs defence deal with Turkey & China":
        "Pakistan has signed a trilateral defence cooperation deal with Turkey and China, acquiring advanced drone technology and naval assets. Joint exercises near the Arabian Sea directly impact India's western maritime security.",
    "USA proposes semiconductor tech-sharing with India":
        "The United States has proposed a bilateral semiconductor and AI technology-sharing agreement under IPEF. The deal includes chip fabrication plants and joint R&D labs on Indian soil worth $20B.",
    "Russia faces heavy Western sanctions, turns to India":
        "Russia, under extensive G7 sanctions, is seeking India as its primary economic partner for oil exports, arms maintenance, and food imports. India currently imports ~40% of its defence equipment from Russia.",
    "Bangladesh shifts diplomatic alignment toward China":
        "Bangladesh's new government has signed a BRI agreement worth $5B, including a deep-sea port at Cox's Bazar. India-Bangladesh trade is $14B annually with significant border and water-sharing interests.",
    "Sri Lanka requests emergency economic aid from India":
        "Sri Lanka faces its second economic crisis in three years. It has approached India, China, and the IMF for emergency assistance. India extended $4B in credit lines in 2022. Hambantota port lease to China remains active.",
    "Iran restricts Chabahar Port access for India":
        "Iran, under China's economic influence, has restricted Indian cargo handling at Chabahar Port — India's strategic gateway to Afghanistan and Central Asia. India has invested $500M in the port's development.",
    "Nepal passes new map legislation claiming Indian territory":
        "Nepal's parliament has amended its constitution to include Lipulekh, Kalapani, and Limpiyadhura — territories administered by India. China is believed to have encouraged the move. India-Nepal trade relations worth $8B are at stake.",
}

QUIZ_OPTIONS = {
    "China escalates LAC military presence": {
        "question": "China is building military bases along the LAC. What is India's best response?",
        "options": [
            "A. Seek immediate UN Security Council mediation and pause all border activity",
            "B. Accelerate border infrastructure, fast-track Quad dialogue, and diversify supply chains away from China",
            "C. Impose blanket trade sanctions on all Chinese imports immediately",
            "D. Request direct bilateral talks with Beijing and reduce Indian military presence at LAC",
        ],
        "correct": 1,
        "explanation": "Sanctions without leverage backfire, and UN mediation fails against a UNSC veto-holder. Reducing military presence rewards aggression. The correct play is multi-pronged: deny China the infrastructure advantage, deepen Quad deterrence, and reduce economic vulnerability simultaneously."
    },
    "Pakistan signs defence deal with Turkey & China": {
        "question": "Pakistan has a new trilateral defence pact with Turkey and China. What should India do?",
        "options": [
            "A. Recall India's ambassadors from both Turkey and Pakistan immediately",
            "B. Publicly announce a nuclear deterrence upgrade",
            "C. Deepen I2U2 partnership for counter-drone tech and raise Arabian Sea concerns at SCO and the UN",
            "D. Request NATO to intervene and monitor Arabian Sea activity",
        ],
        "correct": 2,
        "explanation": "Recalling ambassadors and nuclear signalling escalate without strategic gain. NATO has no Arabian Sea mandate and such a request would embarrass India diplomatically. The correct move is building a capable counter-coalition via I2U2 and using multilateral platforms to isolate Pakistan's narrative."
    },
    "USA proposes semiconductor tech-sharing with India": {
        "question": "The US is offering a $20B semiconductor deal under IPEF. How should India negotiate?",
        "options": [
            "A. Decline the deal and pursue fully self-reliant chip manufacturing",
            "B. Accept all terms immediately to fast-track economic growth",
            "C. Accept only assembly contracts; avoid full technology transfer for now",
            "D. Accept with strong IP protections, negotiate for full fab tech transfer, and fast-track PLI incentives",
        ],
        "correct": 3,
        "explanation": "Declining surrenders a generational opportunity. Accepting blindly leaves India as a low-margin assembly hub. Limiting to assembly is the same trap that kept many nations dependent. The correct play maximises technology depth, protects India's IP rights, and builds a domestic industrial base around the investment."
    },
    "Russia faces heavy Western sanctions, turns to India": {
        "question": "Russia is isolated and offering India discounted oil and arms. What is the right strategy?",
        "options": [
            "A. Fully align with Western sanctions to protect the US-India relationship",
            "B. Buy discounted Russian oil via non-dollar channels while reducing long-term arms dependency over 7 years",
            "C. Publicly oppose Western sanctions at the UN General Assembly",
            "D. Offer to mediate peace between Russia and the West",
        ],
        "correct": 1,
        "explanation": "Full Western alignment abandons strategic autonomy and forfeits discounted energy. Open opposition invites secondary sanctions on India. Mediation is beyond India's current diplomatic weight. The right balance is extracting near-term economic gains while quietly building long-term defence independence from Russia."
    },
    "Bangladesh shifts diplomatic alignment toward China": {
        "question": "Bangladesh has signed a $5B BRI deal with China. How should India respond?",
        "options": [
            "A. Impose trade restrictions on Bangladesh to signal strong displeasure",
            "B. Propose a counter-investment package, leverage trade ties, and strengthen people-to-people links",
            "C. Ask China to withdraw the BRI offer through back-channel diplomacy",
            "D. Accelerate military cooperation with Myanmar to offset the Bay of Bengal shift",
        ],
        "correct": 1,
        "explanation": "Trade restrictions push Bangladesh further into China's orbit — the opposite of the goal. Asking China to withdraw is naive. Myanmar cooperation brings its own serious instability risks. The correct approach is to outcompete China economically and culturally — offer a demonstrably better deal, not just resistance."
    },
    "Sri Lanka requests emergency economic aid from India": {
        "question": "Sri Lanka needs an emergency bailout and has asked India, China, and the IMF. What should India do?",
        "options": [
            "A. Decline aid to avoid appearing to exploit a neighbour's crisis",
            "B. Provide unconditional grants to maximise goodwill and outbid China",
            "C. Wait for the IMF to act first before committing Indian funds",
            "D. Lead with a fast-disbursing credit line, coordinate with the IMF, and push for a Hambantota port review",
        ],
        "correct": 3,
        "explanation": "Declining cedes the field entirely to China. Unconditional grants waste strategic leverage without addressing the Hambantota security concern. Waiting lets China move first and capture the goodwill. The correct play is acting decisively as the first responder while using IMF coordination and port access to extract strategic value."
    },
    "Iran restricts Chabahar Port access for India": {
        "question": "Iran has restricted Indian access to Chabahar. What is India's best move?",
        "options": [
            "A. Abandon Chabahar entirely and redirect the $500M investment elsewhere",
            "B. Impose tariffs on Iranian goods until full port access is restored",
            "C. Invoke arbitration clauses, accelerate the INSTC backup route, and link Iran sanctions neutrality to port access",
            "D. Request US diplomatic pressure on Iran to restore access",
        ],
        "correct": 2,
        "explanation": "Abandoning Chabahar surrenders the entire Central Asia access corridor. Tariffs on Iran have no leverage and damage the relationship further. Asking the US creates a direct conflict with India's carefully maintained Iran neutrality. The right play uses legal arbitration, builds a backup route, and sends a firm diplomatic signal."
    },
    "Nepal passes new map legislation claiming Indian territory": {
        "question": "Nepal's new map claims Indian-administered territories. How should India respond?",
        "options": [
            "A. Accept the new map to preserve the open-border friendship with Nepal",
            "B. Deploy additional troops to Kalapani and Limpiyadhura immediately",
            "C. Firmly reject the map, send a calibrated cross-border economic signal, and propose a bilateral dialogue mechanism",
            "D. Publicly blame China and request Beijing to stop encouraging Nepal's claims",
        ],
        "correct": 2,
        "explanation": "Accepting the map sets a catastrophic territorial precedent. Immediate troop deployment risks escalation with a historically friendly smaller neighbour. Publicly blaming China is diplomatically unverifiable and inflames Nepal. The correct play is unambiguous legal rejection, measured economic signalling using the $8B trade lever, and a structured dialogue to de-escalate."
    },
}

SCENARIO_KEYS = list(SCENARIOS.keys())
RANDOM_POOL   = SCENARIO_KEYS[:]


# ── Helpers ───────────────────────────────────────────────────────────────────
def score_color(s):
    return "#3ddc84" if s >= 65 else ("#f4c842" if s >= 40 else "#e05252")

def stance_class(stance):
    s = stance.lower()
    if "favor" in s: return "favorable"
    if "hostile" in s or "adverse" in s: return "hostile"
    return "neutral"


# ── Models ────────────────────────────────────────────────────────────────────
MODELS = {
    "gemini-2.5-flash-lite":   "Gemini 2.5 Flash-Lite  ⭐ Newest · fastest · highest free quota",
    "gemini-2.5-flash":        "Gemini 2.5 Flash  ⭐ Newest · best price-performance",
    "gemini-2.0-flash-lite":   "Gemini 2.0 Flash-Lite  (lightweight, separate quota)",
    "gemini-2.0-flash":        "Gemini 2.0 Flash  (fast, separate quota)",
    "gemini-1.5-flash-8b-001": "Gemini 1.5 Flash 8B  (small model, separate quota)",
    "gemini-1.5-flash":        "Gemini 1.5 Flash  (stable 1.5 series)",
}

SYSTEM_PROMPT = """You are India's top geopolitical strategy analyst advising the Prime Minister's Office.
Evaluate scenarios strictly from India's national interest perspective.
Return ONLY a valid JSON object — no markdown, no extra text:
{
  "alliance_score": <integer 0-100>,
  "economic_leverage": <integer 0-100>,
  "stance": <"Favorable"|"Neutral"|"Hostile">,
  "summary": "<2-3 sentences on what this means for India>",
  "suggested_action": "<1-2 sentences: the single sharpest action India should take now>"
}
Scoring: alliance 80-100=strong,50-79=manageable,20-49=strained,0-19=adversarial.
Economic 80-100=India holds leverage,50-79=balanced,20-49=dependency risk,0-19=critical vulnerability.
Be direct. Policy-grade. No fluff."""


def _parse_quota_error(msg):
    import re
    m = re.search(r"retry[^\d]*(\d+)", msg, re.IGNORECASE)
    delay = f" Retry in ~{m.group(1)}s." if m else ""
    if "PerDay" in msg or "limit: 0" in msg:
        return f"Daily free-tier quota exhausted.{delay}\n👉 Switch model in the sidebar, or wait until tomorrow."
    if "PerMinute" in msg:
        return f"Per-minute rate limit hit.{delay}\n👉 Wait a moment, then retry."
    return f"Quota/rate-limit error.{delay}"


def validate_api_key(api_key, model):
    try:
        client = genai.Client(api_key=api_key)
        resp = client.models.generate_content(model=model, contents="Reply: OK",
               config=types.GenerateContentConfig(max_output_tokens=5))
        return (True, f"API key valid ✅  (model: {model})") if resp.text else (False, "Empty response.")
    except Exception as e:
        msg = str(e)
        if "API_KEY_INVALID" in msg or "api key not valid" in msg.lower():
            return False, "Invalid API key ❌"
        if "429" in msg or "RESOURCE_EXHAUSTED" in msg or "quota" in msg.lower():
            return True, "⚠️ Key valid but: " + _parse_quota_error(msg)
        return False, f"Unexpected error: {msg}"


def analyze_scenario(api_key, model, scenario_text):
    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(model=model, contents=scenario_text,
           config=types.GenerateContentConfig(system_instruction=SYSTEM_PROMPT))
    raw = resp.text.strip()
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"): raw = raw[4:]
    return json.loads(raw.strip())


# ── Demo Mode ─────────────────────────────────────────────────────────────────
DEMO_RESPONSES = {
    "China escalates LAC military presence": {"alliance_score":28,"economic_leverage":35,"stance":"Hostile","summary":"China's aggressive infrastructure push along the LAC directly threatens India's territorial integrity and creates a two-front vulnerability alongside Pakistan. The $120B trade relationship gives Beijing economic leverage it is clearly willing to weaponise.","suggested_action":"Accelerate border infrastructure in Arunachal and Ladakh, fast-track the Quad security dialogue, and signal readiness to diversify supply chains away from Chinese imports."},
    "Pakistan signs defence deal with Turkey & China": {"alliance_score":22,"economic_leverage":60,"stance":"Hostile","summary":"A trilateral Pakistan-Turkey-China defence axis encircles India's western flank and elevates drone and naval threats in the Arabian Sea. Turkey's NATO membership adds a diplomatic wrinkle that complicates India's response.","suggested_action":"Deepen the I2U2 partnership with Israel, UAE, and the US for counter-drone technology, and formally raise Arabian Sea security at the next SCO and UN Security Council session."},
    "USA proposes semiconductor tech-sharing with India": {"alliance_score":82,"economic_leverage":78,"stance":"Favorable","summary":"The US semiconductor proposal under IPEF is a generational opportunity for India to enter high-value manufacturing and reduce Chinese electronics dependency. India holds significant negotiating leverage as the US seeks a reliable democratic manufacturing partner.","suggested_action":"Accept the framework with IP protections, negotiate full fab technology transfer rather than assembly-only contracts, and fast-track PLI incentives to attract Intel and TSMC."},
    "Russia faces heavy Western sanctions, turns to India": {"alliance_score":55,"economic_leverage":68,"stance":"Neutral","summary":"Russia's isolation creates genuine economic opportunity — discounted oil, ruble-rupee trade, arms pricing leverage — but deepening ties risks secondary sanctions from the US and EU. India's strategic autonomy doctrine is under real stress.","suggested_action":"Continue purchasing discounted Russian oil through non-dollar channels while accelerating domestic defence production to reduce the 40% arms dependency within a 7-year horizon."},
    "Bangladesh shifts diplomatic alignment toward China": {"alliance_score":38,"economic_leverage":52,"stance":"Hostile","summary":"A Chinese port at Cox's Bazar gives the PLA Navy a Bay of Bengal foothold, threatening India's eastern coastline and Andaman outpost. Losing Bangladesh to BRI would signal a failure of India's neighbourhood-first policy.","suggested_action":"Propose a counter-investment package at preferential rates, leverage the $14B trade relationship, and activate people-to-people ties to maintain influence in Dhaka."},
    "Sri Lanka requests emergency economic aid from India": {"alliance_score":72,"economic_leverage":75,"stance":"Favorable","summary":"Sri Lanka's crisis is a strategic opening for India to cement its role as the region's first responder and counter the China debt-trap narrative. Colombo's multi-directional outreach signals room for India to reassert primacy.","suggested_action":"Lead with a fast-disbursing credit line tied to northern infrastructure, coordinate with the IMF to structure favourable conditionalities, and push for a Hambantota port access review."},
    "Iran restricts Chabahar Port access for India": {"alliance_score":33,"economic_leverage":30,"stance":"Hostile","summary":"Iran's restrictions cut India's only land-bypass route to Afghanistan and Central Asia, ceding that corridor to China-Pakistan. India's $500M investment risks becoming strategically worthless.","suggested_action":"Invoke the bilateral Chabahar arbitration clauses, accelerate the INSTC through Bandar Abbas as a backup, and signal that India's neutrality on Iran sanctions is contingent on port access."},
    "Nepal passes new map legislation claiming Indian territory": {"alliance_score":30,"economic_leverage":62,"stance":"Hostile","summary":"Nepal's cartographic move, believed to be Beijing-encouraged, sets a dangerous precedent for Chinese influence weaponising India's neighbourhood relationships. India's $8B trade lever and open border give significant economic power New Delhi has been reluctant to use.","suggested_action":"Firmly reject the new map through official channels, temporarily slow non-essential cross-border flows as a calibrated signal, and propose a bilateral dialogue mechanism to resolve Kalapani before it becomes a flashpoint."},
}

def demo_analyze(scenario_key, custom_text):
    import hashlib
    if scenario_key in DEMO_RESPONSES:
        return DEMO_RESPONSES[scenario_key]
    h = int(hashlib.md5(custom_text.encode()).hexdigest(), 16)
    return {"alliance_score": 20+(h%60), "economic_leverage": 20+((h>>8)%60),
            "stance": ["Favorable","Neutral","Hostile"][h%3],
            "summary": "⚠️ Demo Mode — placeholder for a custom scenario. Scores are hash-derived. Connect a live API key for a real analysis.",
            "suggested_action": "Add your Gemini API key in the sidebar and disable Demo Mode for a genuine recommendation."}


# ── Result Renderer ───────────────────────────────────────────────────────────
def render_result(result, hist_label):
    a_score = int(result.get("alliance_score", 50))
    e_score = int(result.get("economic_leverage", 50))
    stance  = result.get("stance", "Neutral")
    summary = result.get("summary", "")
    action  = result.get("suggested_action", "")
    sc      = stance_class(stance)

    st.markdown(f"""
    <div class="score-grid">
      <div class="score-card">
        <div class="s-label">Alliance Score</div>
        <div class="s-value" style="color:{score_color(a_score)}">{a_score}</div>
        <div class="s-tag" style="color:{score_color(a_score)}">/ 100</div>
      </div>
      <div class="score-card">
        <div class="s-label">Economic Leverage</div>
        <div class="s-value" style="color:{score_color(e_score)}">{e_score}</div>
        <div class="s-tag" style="color:{score_color(e_score)}">/ 100</div>
      </div>
    </div>
    <div style="text-align:center;margin:-0.5rem 0 1rem;">
      <span class="scenario-badge {sc}" style="font-size:0.85rem;padding:4px 16px;">Stance: {stance}</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(f"""
    <div class="result-block">
      <div class="rb-title">📋 Situation Summary</div>
      <div class="rb-content">{summary}</div>
    </div>
    <div class="action-block">
      <div class="rb-title">⚡ Suggested Action for India</div>
      <div class="rb-content">{action}</div>
    </div>
    """, unsafe_allow_html=True)

    st.session_state["history"].insert(0, {
        "label": hist_label, "time": datetime.now().strftime("%H:%M:%S"),
        "alliance": a_score, "economic": e_score,
        "stance": stance, "summary": summary, "action": action,
    })
    st.session_state["history"] = st.session_state["history"][:15]


# ── Session State ─────────────────────────────────────────────────────────────
for _k, _v in [("history",[]),("random_pick",None),("key_status",None),
                ("demo_mode",False),("quiz_state",{}),("_last_scenario",None)]:
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:

    st.markdown("### 🔑 API Key")
    api_key = st.text_input("Gemini API Key", type="password", placeholder="AIza...", key="api_key_input")

    st.markdown("### 🤖 Model")
    selected_model = st.selectbox("Gemini Model", options=list(MODELS.keys()),
        format_func=lambda m: MODELS[m], index=0, key="model_select",
        help="Each model has its own free-tier quota bucket.")
    st.caption("💡 Hit a quota limit? Try **Gemini 2.5 Flash-Lite** — separate free-tier bucket.")

    st.markdown("### 🎭 Demo Mode")
    demo_mode = st.toggle("Run without API (offline)", value=st.session_state["demo_mode"],
        key="demo_toggle", help="Pre-built responses, no API key or quota needed.")
    st.session_state["demo_mode"] = demo_mode
    if demo_mode:
        st.info("🎭 Demo Mode ON — no API call made.")

    st.markdown("##### Validate Key")
    btn_col1, btn_col2 = st.columns(2)
    with btn_col1:
        validate_clicked = st.button("✅ Validate", key="validate_btn")
    with btn_col2:
        clear_clicked = st.button("✖ Clear", key="clear_key_btn")

    if validate_clicked:
        st.session_state["key_status"] = (False,"Enter a key first.") if not api_key else validate_api_key(api_key, selected_model)
    if clear_clicked:
        st.session_state["key_status"] = None

    if st.session_state["key_status"]:
        ok, msg = st.session_state["key_status"]
        if ok:
            st.success(msg)
        else:
            st.error(msg)

    st.markdown('<hr style="border-color:rgba(255,255,255,0.07);margin:1rem 0">', unsafe_allow_html=True)

    st.markdown("### 📖 User Manual")
    st.markdown("""
<div class="manual-section">
  <div class="ms-heading">What this app does</div>
  <div class="ms-body">
    An interactive geopolitical strategy tool that analyses situations <b>strictly from India's perspective</b>.
    It combines a multiple-choice quiz with live Gemini AI analysis — test your own strategic judgement
    first, then see how it compares to the AI recommendation.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Step 1 — API Key or Demo Mode</div>
  <div class="ms-body">
    <b>Live mode:</b> Paste a Google Gemini API key above. Get one free at <b>aistudio.google.com</b>.
    Click <b>✅ Validate</b> to confirm it works before running an analysis.<br><br>
    <b>Offline / Demo mode:</b> Toggle <b>Demo Mode ON</b>. No API key, no quota, no internet needed.
    All 8 pre-built scenarios return hand-crafted realistic responses.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Step 2 — Model Selection</div>
  <div class="ms-body">
    Each Gemini model has its own independent free-tier quota. If one is exhausted, switch to another.
    <b>Recommended order when hitting limits:</b>
    <ul>
      <li>Gemini 2.5 Flash-Lite ⭐ (try first)</li>
      <li>Gemini 2.5 Flash ⭐</li>
      <li>Gemini 2.0 Flash-Lite</li>
      <li>Gemini 1.5 Flash 8B</li>
      <li>Gemini 1.5 Flash</li>
    </ul>
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Step 3 — Quiz Mode (pre-built)</div>
  <div class="ms-body">
    Select one of the <b>8 pre-built scenarios</b> in the <b>Pre-built Scenarios</b> tab.
    You will see a 4-option multiple choice question — <i>what should India do?</i><br><br>
    After picking an answer and clicking <b>Submit Answer</b>, the app reveals:
    <ul>
      <li>Whether you were correct ✅ or wrong ❌</li>
      <li>An explanation of <i>why</i> that option is correct</li>
      <li>A button to run the full Gemini analysis with scores</li>
    </ul>
    Click <b>↩ Try Again</b> to reset the quiz for the same scenario.
    Use <b>🎲 Random</b> to get a surprise scenario.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Step 4 — Custom Scenario</div>
  <div class="ms-body">
    Use the <b>✏️ Custom Scenario</b> tab to type any geopolitical situation in free text.
    Custom scenarios skip the quiz and go straight to Gemini analysis.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Understanding the Output</div>
  <div class="ms-body">
    <b>Alliance Score (0–100)</b> — India's diplomatic standing in this scenario.<br>
    ≥65 = Strong &nbsp;|&nbsp; 40–64 = Caution &nbsp;|&nbsp; &lt;40 = Weak<br><br>
    <b>Economic Leverage (0–100)</b> — India's trade/economic power.<br>
    ≥65 = Leverage &nbsp;|&nbsp; 40–64 = Balanced &nbsp;|&nbsp; &lt;40 = Dependency risk<br><br>
    <b>Stance</b> — Favorable / Neutral / Hostile (India's overall posture)<br>
    <b>Summary</b> — 2–3 line brief of the situation<br>
    <b>Suggested Action</b> — One sharp, policy-grade recommendation
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">How Demo / Offline Mode Works</div>
  <div class="ms-body">
    Demo Mode uses <b>hand-written response dictionaries</b> stored directly in the app's Python code.
    When you select a pre-built scenario, the app returns a pre-crafted set of scores, summary, and
    action — <b>zero network calls are made</b>. For custom scenarios, scores are derived from a
    <b>deterministic hash</b> of your input text (same text always gives the same scores).
    This is useful when API quota is exhausted, for UI testing, or for demonstrations without internet.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Analysis History</div>
  <div class="ms-body">
    Every completed analysis is saved to the <b>📂 History</b> section at the bottom of the page
    (session only, max 15 entries). History is lost on refresh. Use <b>🗑 Clear History</b> to reset it.
  </div>
</div>

<div class="manual-section">
  <div class="ms-heading">Disclaimer</div>
  <div class="ms-body">
    All scores and recommendations are <b>AI-generated estimates</b> for educational and analytical
    purposes only. Not affiliated with any government body. Not for use in actual policy decisions.
  </div>
</div>
""", unsafe_allow_html=True)

    st.markdown('<hr style="border-color:rgba(255,255,255,0.07);margin:1rem 0">', unsafe_allow_html=True)
    st.markdown("<span style='font-family:Rajdhani;font-size:0.7rem;color:#2d3748;letter-spacing:1px;'>INDIA GEOPOLITICAL CALCULATOR v1.4<br>Powered by Gemini API</span>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MAIN PAGE
# ══════════════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="geo-header">
  <h1><span class="flag">🇮🇳</span> India Geopolitical Calculator</h1>
  <p>ALLIANCE SCORING · ECONOMIC LEVERAGE · STRATEGIC ACTION — INDIA PERSPECTIVE</p>
</div>
""", unsafe_allow_html=True)

tab_preset, tab_custom = st.tabs(["🗂 Pre-built Scenarios", "✏️ Custom Scenario"])


# ── Tab 1: Pre-built + Quiz ───────────────────────────────────────────────────
with tab_preset:

    use_random = st.checkbox("🎲 Pick a random scenario", key="use_random")

    if use_random:
        if st.button("🎲 Randomise", key="randomise_btn"):
            pick = random.choice(RANDOM_POOL)
            st.session_state["random_pick"] = pick
            st.session_state["quiz_state"] = {}
            st.session_state["_last_scenario"] = pick
        active_key = st.session_state.get("random_pick") or RANDOM_POOL[0]
    else:
        active_key = st.selectbox(
            "Select a scenario",
            options=SCENARIO_KEYS,
            key="scenario_select",
            format_func=lambda k: f"{SCENARIO_FLAGS.get(k,'')} {k}",
        )

    # Reset quiz when scenario changes
    if st.session_state.get("_last_scenario") != active_key:
        st.session_state["quiz_state"] = {}
        st.session_state["_last_scenario"] = active_key

    f = SCENARIO_FLAGS.get(active_key, "")
    st.markdown(f"""
    <div style="margin:0.8rem 0 0.3rem;">
      <span class="scenario-badge"><span class="flag">{f}</span> Scenario</span><br>
      <span style="font-family:'Rajdhani',sans-serif;font-size:1.1rem;font-weight:600;color:#c8d0dc;">
        <span class="flag">{f}</span> {active_key}
      </span>
    </div>
    """, unsafe_allow_html=True)
    st.info(SCENARIOS[active_key])

    # ── Quiz ──────────────────────────────────────────────────────────────────
    st.markdown('<hr class="geo-divider">', unsafe_allow_html=True)
    qdata      = QUIZ_OPTIONS[active_key]
    quiz_state = st.session_state["quiz_state"].get(active_key, {"answered": False, "choice": None})

    st.markdown(f"""
    <div class="quiz-box">
      <div class="qb-title">🧠 Strategic Quiz — What should India do?</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"**{qdata['question']}**")

    if not quiz_state["answered"]:
        choice = st.radio("Choose your answer:", options=list(range(4)),
                          format_func=lambda i: qdata["options"][i],
                          key=f"quiz_radio_{active_key}", label_visibility="collapsed")
        if st.button("Submit Answer", key=f"submit_{active_key}"):
            st.session_state["quiz_state"][active_key] = {"answered": True, "choice": choice}
            st.rerun()

    else:
        user_choice = quiz_state["choice"]
        correct_idx = qdata["correct"]
        is_correct  = (user_choice == correct_idx)

        for i, opt in enumerate(qdata["options"]):
            if i == correct_idx and i == user_choice:
                st.markdown(f"<div class='quiz-correct'>✅ <b>Your answer — Correct!</b><br>{opt}</div>", unsafe_allow_html=True)
            elif i == user_choice:
                st.markdown(f"<div class='quiz-wrong'>❌ <b>Your answer</b><br>{opt}</div>", unsafe_allow_html=True)
            elif i == correct_idx:
                st.markdown(f"<div class='quiz-correct'>✅ <b>Correct answer</b><br>{opt}</div>", unsafe_allow_html=True)

        verdict = "🎯 Correct!" if is_correct else "📚 Not quite — here's why:"
        st.markdown(f"""
        <div class="result-block" style="margin-top:0.7rem">
          <div class="rb-title">{verdict}</div>
          <div class="rb-content">{qdata['explanation']}</div>
        </div>
        """, unsafe_allow_html=True)

        retry_col, _ = st.columns([1, 3])
        with retry_col:
            if st.button("↩ Try Again", key=f"retry_{active_key}"):
                st.session_state["quiz_state"][active_key] = {"answered": False, "choice": None}
                st.rerun()

        st.markdown('<hr class="geo-divider">', unsafe_allow_html=True)
        if st.button("⚡ Run Full Gemini Analysis", key="analyse_preset"):
            _is_demo = st.session_state.get("demo_mode", False)
            if not _is_demo and not api_key:
                st.error("Enter your Gemini API Key in the sidebar, or enable Demo Mode.")
            else:
                with st.spinner("🎭 Loading demo..." if _is_demo else "Consulting Gemini..."):
                    try:
                        result = demo_analyze(active_key, SCENARIOS[active_key]) if _is_demo \
                                 else analyze_scenario(api_key, selected_model, SCENARIOS[active_key])
                        render_result(result, active_key)
                    except json.JSONDecodeError:
                        st.error("Gemini returned an unexpected format. Please try again.")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ── Tab 2: Custom ─────────────────────────────────────────────────────────────
with tab_custom:
    st.markdown("Describe any geopolitical situation and receive an India-perspective analysis. No quiz — straight to results.")
    custom_text = st.text_area("Describe the scenario:",
        placeholder="e.g. Maldives has expelled Indian military personnel and invited Chinese naval vessels into its EEZ...",
        height=130, key="custom_text_input")

    if st.button("⚡ Analyse Custom Scenario", key="analyse_custom"):
        if not custom_text.strip():
            st.warning("Please describe a scenario above.")
        else:
            _is_demo = st.session_state.get("demo_mode", False)
            if not _is_demo and not api_key:
                st.error("Enter your Gemini API Key in the sidebar, or enable Demo Mode.")
            else:
                with st.spinner("🎭 Loading demo..." if _is_demo else "Consulting Gemini..."):
                    try:
                        result = demo_analyze("", custom_text.strip()) if _is_demo \
                                 else analyze_scenario(api_key, selected_model, custom_text.strip())
                        render_result(result, "✏️ " + custom_text.strip()[:55])
                    except json.JSONDecodeError:
                        st.error("Gemini returned an unexpected format. Please try again.")
                    except Exception as e:
                        st.error(f"Error: {e}")


# ── Analysis History ──────────────────────────────────────────────────────────
if st.session_state["history"]:
    st.markdown('<hr class="geo-divider">', unsafe_allow_html=True)
    hdr1, hdr2 = st.columns([3, 1])
    with hdr1:
        st.markdown("### 📂 Analysis History")
    with hdr2:
        if st.button("🗑 Clear History", key="clear_hist"):
            st.session_state["history"] = []
            st.rerun()
    st.caption(f"{len(st.session_state['history'])} result(s) this session · newest first")

    for i, entry in enumerate(st.session_state["history"]):
        sc_h = stance_class(entry["stance"])
        sc_color = {"favorable":"#3ddc84","neutral":"#f4c842","hostile":"#e05252"}.get(sc_h,"#f4c842")
        # Clean label for expander — strip emoji prefix for safety
        display_label = entry["label"][:60]
        with st.expander(f"{display_label}  ·  {entry['time']}", expanded=(i == 0)):
            st.markdown(f"""
            <div class="hist-card">
              <div class="hc-meta">Analysed at {entry['time']}</div>
              <div class="hc-row">
                <span class="hc-score">🤝 Alliance: <b style="color:{score_color(entry['alliance'])}">{entry['alliance']}/100</b></span>
                <span class="hc-score">💰 Economic: <b style="color:{score_color(entry['economic'])}">{entry['economic']}/100</b></span>
                <span class="hc-score">🏷 Stance: <b style="color:{sc_color}">{entry['stance']}</b></span>
              </div>
            </div>
            <div class="result-block" style="margin-top:0.5rem">
              <div class="rb-title">📋 Summary</div>
              <div class="rb-content">{entry['summary']}</div>
            </div>
            <div class="action-block">
              <div class="rb-title">⚡ Suggested Action</div>
              <div class="rb-content">{entry['action']}</div>
            </div>
            """, unsafe_allow_html=True)
