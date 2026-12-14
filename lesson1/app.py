import asyncio
import html
import json
import random
import re

import streamlit as st

import tools  # first: loads .env and the Windows certificate store (NetFree)
from agents import Runner, ToolCallItem, ToolCallOutputItem
from agent_api import run_agent
from agent_sdk import agent

st.set_page_config(page_title="אדריכל התירוצים", page_icon="📐", layout="centered")

# ---------- Look: blueprint paper ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Rubik:wght@400;600;800&display=swap');

.stApp {
    background-color: #0b3d6e;
    background-image:
        linear-gradient(rgba(255,255,255,.07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(255,255,255,.07) 1px, transparent 1px);
    background-size: 24px 24px;
}
.stApp, .stApp * { direction: rtl; font-family: 'Rubik', sans-serif; }
[data-testid="stMarkdownContainer"] p,
[data-testid="stWidgetLabel"] p,
.stApp h1, .stApp h2, .stApp h3 { color: #eaf2ff; }

.hero { text-align: center; padding: 10px 0 20px; }
.hero .logo { font-size: 64px; display: inline-block; animation: wobble 3s ease-in-out infinite; }
.hero h1 { font-size: 46px; font-weight: 800; margin: 0; color: #ffffff; letter-spacing: 1px; }
.hero .sub { color: #9fc4ff; font-size: 17px; margin-top: 6px; }
@keyframes wobble { 0%,100% { transform: rotate(-8deg); } 50% { transform: rotate(8deg); } }

.card {
    background: rgba(255,255,255,.06);
    border: 2px dashed #9fc4ff;
    border-radius: 14px;
    padding: 16px 20px;
    margin: 10px 0;
    color: #eaf2ff;
    font-size: 17px;
    line-height: 1.6;
}
.card-title { font-weight: 600; color: #ffd166; margin-bottom: 6px; font-size: 15px; }
.approved {
    background: #fffaf0;
    color: #1d2b3a;
    border: 3px solid #2ecc71;
    box-shadow: 0 8px 24px rgba(0,0,0,.35);
    position: relative;
}
.approved .card-title { color: #1e8449; font-size: 18px; }
.stamp {
    position: absolute; top: -14px; left: 16px;
    background: #e74c3c; color: white; font-weight: 800;
    padding: 4px 12px; border-radius: 6px; transform: rotate(-6deg);
    font-size: 14px;
}
.footer { text-align: center; color: #9fc4ff; font-size: 14px; margin-top: 30px; }
</style>
""",
    unsafe_allow_html=True,
)

STYLES = {
    "😂 הומוריסטי": "הומוריסטי",
    "🎩 רציני": "רציני",
    "🙏 מתנצל": "מתנצל",
    "🎁 מפתיע": "מפתיע",
    "🎲 תבחר בשבילי": "תבחר בשבילי",
}

LOADING = [
    "מודד את עומק הבור שנפלת אליו... 📏",
    "יוצק יסודות לתירוץ יציב... 🏗️",
    "מתייעץ עם מהנדס הקונסטרוקציה... 👷",
    "בודק שהתירוץ עומד בתקן... 📋",
    "מחזק את הקורות הרעועות... 🔩",
]

PLAN_LABELS = ["📄 תוכנית א׳", "📄 תוכנית ב׳", "📄 תוכנית ג׳", "📄 תוכנית ד׳"]


# ---------- Helpers ----------
def split_suggestions(text: str) -> list[str]:
    parts = re.split(r"(?m)^\s*(?=\d+[.)]\s)", text.strip())
    parts = [re.sub(r"^\d+[.)]\s*", "", p).strip() for p in parts if p.strip()]
    return parts if len(parts) >= 2 else [text.strip()]


def card(body: str, title: str, approved: bool = False):
    safe = html.escape(body.replace("**", "")).replace("\n", "<br>")
    cls = "card approved" if approved else "card"
    stamp = '<div class="stamp">מאושר ✔</div>' if approved else ""
    st.markdown(
        f'<div class="{cls}">{stamp}<div class="card-title">{title}</div>{safe}</div>',
        unsafe_allow_html=True,
    )


def run_with_api(user_text: str):
    calls = []
    final = run_agent(user_text, on_tool=lambda args, result: calls.append((args, result)))
    return final, calls


def run_with_sdk(user_text: str):
    result = asyncio.run(Runner.run(agent, user_text, max_turns=5))
    calls, pending_args = [], []
    for item in result.new_items:
        if isinstance(item, ToolCallItem):
            pending_args.append(json.loads(item.raw_item.arguments))
        elif isinstance(item, ToolCallOutputItem):
            args = pending_args.pop(0) if pending_args else {}
            calls.append((args, str(item.output)))
    return result.final_output, calls


# ---------- Page ----------
st.markdown(
    """
<div class="hero">
  <div class="logo">📐</div>
  <h1>אדריכל התירוצים</h1>
  <div class="sub">משרד אדריכלים לתירוצים כנים בלבד · משקמים מוניטין, קורה אחרי קורה</div>
</div>
""",
    unsafe_allow_html=True,
)

situation = st.text_input(
    "🧱 מה קרה?",
    placeholder="איחרתי לפגישה / שכחתי להחזיר ספר / לא עניתי לבוס בטלפון",
)
style_label = st.radio("🎨 באיזה סגנון לבנות?", list(STYLES), horizontal=True)
engine = st.radio("⚙️ מנוע הבנייה", ["API – הלולאה שכתבנו", "SDK – Runner"], horizontal=True)

if st.button("📐 תכנן לי תירוץ!", type="primary", use_container_width=True):
    if not situation.strip():
        st.warning("אי אפשר לבנות על קרקע ריקה – כתבי קודם מה קרה 🙂")
        st.stop()

    user_text = f"סיטואציה: {situation}\nסגנון: {STYLES[style_label]}"
    runner = run_with_api if engine.startswith("API") else run_with_sdk

    with st.spinner(random.choice(LOADING)):
        try:
            final, calls = runner(user_text)
        except Exception as e:
            st.error("💥 הפיגום קרס! משהו השתבש באתר הבנייה.")
            st.exception(e)
            st.stop()

    for args, result in calls:
        st.markdown(f"### 🗂️ שרטוטים בסגנון {args.get('style', '')}")
        for i, suggestion in enumerate(split_suggestions(result)):
            label = PLAN_LABELS[i] if i < len(PLAN_LABELS) else "📄 תוכנית"
            card(suggestion, label)

    st.markdown("### 🏆 התוכנית שנבחרה")
    card(final or "", "אושר לבנייה ע״י המהנדס הראשי", approved=True)
    st.balloons()

    with st.expander("🔧 מאחורי הקלעים"):
        st.write(f"**מנוע:** {engine}")
        st.write(f"**מספר הפעלות של הכלי:** {len(calls)}")
        for args, _ in calls:
            st.code(f"generate_explanations({json.dumps(args, ensure_ascii=False)})", language="python")

st.markdown(
    '<div class="footer">⚠️ האדריכל בונה רק מחומרים אמיתיים – בלי להמציא עובדות</div>',
    unsafe_allow_html=True,
)
