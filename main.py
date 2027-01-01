
import os
import json
import re
import html
import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from google import genai

from database import *

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="SkillTrail AI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

load_dotenv()
MODEL_NAME = "gemini-3.5-flash-lite"


@st.cache_resource
def gemini_client():
    key = os.getenv("GEMINI_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            key = None

    return genai.Client(api_key=key) if key else None


# =========================================================
# PREMIUM PASTEL DESIGN
# =========================================================

def apply_design():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #FAF7FC;
        --white: #FFFFFF;
        --ink: #302B3D;
        --muted: #827B91;
        --lavender: #DCD5F5;
        --pink: #F8DDE8;
        --mint: #D9EBDD;
        --coral: #F29A91;
        --border: #EEE8F2;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at 85% 5%, #F5E9F2 0, transparent 24%),
            radial-gradient(circle at 5% 40%, #EEEAFB 0, transparent 25%),
            var(--bg);
        color: var(--ink);
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2.2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3, h4 {
        font-family: 'Manrope', sans-serif !important;
        color: var(--ink) !important;
        letter-spacing: -0.7px;
        font-weight: 800 !important;
    }

    h1 { font-size: 2.25rem !important; }
    h2 { font-size: 1.55rem !important; }
    h3 { font-size: 1.12rem !important; }

    p, label, li, .stMarkdown {
        color: var(--ink);
    }

    [data-testid="stSidebar"] {
        background: #F3EFF9;
        border-right: 1px solid #E9E1F1;
    }

    [data-testid="stSidebar"] > div:first-child {
        padding: 1.4rem 1rem;
    }

    [data-testid="stSidebar"] .stRadio label {
        padding: 9px 12px;
        border-radius: 12px;
        transition: all .2s ease;
    }

    [data-testid="stSidebar"] .stRadio label:hover {
        background: #E8E0F5;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #6F657F;
    }

    [data-testid="stMetric"] {
        background: white;
        padding: 20px 22px;
        border: 1px solid var(--border);
        border-radius: 20px;
        box-shadow: 0 5px 18px rgba(65, 45, 85, .045);
        min-height: 120px;
    }

    [data-testid="stMetricLabel"] {
        color: var(--muted);
        font-size: 13px;
        font-weight: 600;
    }

    [data-testid="stMetricValue"] {
        color: var(--ink);
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
    }

    .stButton > button,
    .stFormSubmitButton > button {
        background: linear-gradient(115deg, #B9A9E8, #E9AFC6);
        color: #302B3D;
        border: 0;
        border-radius: 13px;
        padding: .65rem 1.25rem;
        font-weight: 700;
        min-height: 43px;
        transition: all .2s ease;
        box-shadow: 0 4px 12px rgba(170, 145, 205, .15);
    }

    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        transform: translateY(-2px);
        border: 0;
        color: #302B3D;
        background: linear-gradient(115deg, #AA98E0, #E49BB9);
        box-shadow: 0 7px 18px rgba(170, 145, 205, .23);
    }

    .stButton > button:focus,
    .stFormSubmitButton > button:focus {
        color: #302B3D;
        border: 0;
    }

    .stTextInput input,
    .stTextArea textarea,
    [data-baseweb="select"] > div {
        border-radius: 12px !important;
        border-color: #E8DFEF !important;
        background: white !important;
    }

    div[role="radiogroup"] {
        gap: 10px;
    }

    div[role="radiogroup"] label {
        background: #FFFFFF;
        border: 1px solid #EEE7F3;
        border-radius: 12px;
        padding: 10px 14px;
    }

    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #B9A9E8, #F0A9C4);
        border-radius: 20px;
    }

    [data-testid="stExpander"] {
        background: white;
        border: 1px solid var(--border);
        border-radius: 16px;
        overflow: hidden;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border);
        border-radius: 15px;
    }

    .stChatMessage {
        background: white;
        border: 1px solid var(--border);
        border-radius: 18px;
        padding: 15px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border-radius: 16px;
    }

    hr {
        border-color: #EAE3EF;
        margin: 1.6rem 0;
    }

    /* Brand */

    .brand {
        display: flex;
        align-items: center;
        gap: 11px;
        padding: 12px 5px 20px;
    }

    .brand-icon {
        background: linear-gradient(140deg, #BFB0ED, #F4C6D8);
        width: 43px;
        height: 43px;
        border-radius: 15px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 23px;
        box-shadow: 0 5px 12px #C8B8DF55;
    }

    .brand-name {
        font-family: 'Manrope', sans-serif;
        color: #302B3D;
        font-size: 19px;
        font-weight: 800;
        line-height: 1.2;
    }

    .brand-tag {
        color: #91869E;
        font-size: 10px;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-top: 3px;
    }

    .side-label {
        color: #A095AF;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 1.8px;
        text-transform: uppercase;
        margin: 18px 0 7px 8px;
    }

    /* Hero */

    .hero {
        position: relative;
        overflow: hidden;
        background: linear-gradient(115deg, #E6DFF8 0%, #F8E2EC 55%, #FCEDE4 100%);
        border: 1px solid #E9DDF0;
        border-radius: 28px;
        padding: 38px 40px;
        margin-bottom: 28px;
        box-shadow: 0 10px 30px rgba(90, 65, 110, .06);
    }

    .hero:after {
        content: "✦";
        position: absolute;
        right: 65px;
        top: 25px;
        font-size: 100px;
        color: #FFFFFF80;
    }

    .eyebrow {
        color: #927AAB;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 12px;
    }

    .hero h1 {
        font-size: 34px !important;
        margin: 0 0 10px 0;
        line-height: 1.25;
    }

    .hero p {
        color: #6F657E;
        font-size: 15px;
        max-width: 600px;
        line-height: 1.7;
    }

    /* Section headings */

    .section-top {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 28px 0 15px;
    }

    .section-dot {
        width: 9px;
        height: 9px;
        border-radius: 50%;
        background: #D4A8D7;
    }

    .section-title {
        color: #302B3D;
        font-family: 'Manrope', sans-serif;
        font-size: 19px;
        font-weight: 800;
    }

    .section-label {
        color: #A17DA8;
        font-size: 11px;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
        margin-bottom: 7px;
    }

    /* Feature cards */

    .feature-card {
        position: relative;
        background: white;
        border: 1px solid #EEE7F3;
        border-radius: 20px;
        padding: 21px;
        min-height: 165px;
        margin-bottom: 14px;
        box-shadow: 0 5px 18px rgba(70, 45, 85, .035);
        transition: .2s ease;
    }

    .feature-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 10px 24px rgba(70, 45, 85, .09);
    }

    .feature-icon {
        width: 43px;
        height: 43px;
        display: flex;
        align-items: center;
        justify-content: center;
        border-radius: 14px;
        font-size: 22px;
        margin-bottom: 15px;
    }

    .lavender { background: #EAE4FA; }
    .pink { background: #FBE7EF; }
    .mint { background: #E3F1E5; }
    .peach { background: #FCE9E1; }

    .feature-card h3 {
        font-size: 16px !important;
        margin: 0 0 6px;
    }

    .feature-card p {
        color: #8A8294;
        font-size: 12px;
        line-height: 1.6;
        margin: 0;
    }

    /* Information panels */

    .panel {
        background: white;
        border: 1px solid #EEE7F3;
        border-radius: 20px;
        padding: 22px;
        margin-bottom: 16px;
        box-shadow: 0 4px 16px rgba(70, 45, 85, .035);
    }

    .panel-title {
        color: #302B3D;
        font-family: 'Manrope', sans-serif;
        font-weight: 800;
        font-size: 16px;
        margin-bottom: 7px;
    }

    .panel-subtitle {
        color: #91899A;
        font-size: 12px;
        margin-bottom: 15px;
    }

    .mini-tag {
        display: inline-block;
        padding: 5px 10px;
        border-radius: 20px;
        background: #F0EAF9;
        color: #8875A7;
        font-size: 11px;
        font-weight: 700;
    }

    .roadmap-step {
        background: white;
        border: 1px solid #EEE7F3;
        border-radius: 17px;
        padding: 18px;
        margin-bottom: 12px;
    }

    .roadmap-step h4 {
        margin: 0 0 6px;
        font-size: 15px;
    }

    .roadmap-step p {
        color: #827B91;
        font-size: 13px;
        margin: 0;
    }

    .welcome-note {
        color: #8D8299;
        font-size: 13px;
        margin-top: -8px;
        margin-bottom: 24px;
    }

    @media(max-width: 768px) {
        .block-container {
            padding: 1rem;
        }
        .hero {
            padding: 25px;
        }
        .hero h1 {
            font-size: 26px !important;
        }
        .hero:after {
            right: 15px;
            font-size: 65px;
        }
    }
    </style>
    """, unsafe_allow_html=True)


def section_heading(title, subtitle=None):
    st.markdown(
        f'<div class="section-top"><div class="section-dot"></div>'
        f'<div class="section-title">{html.escape(title)}</div></div>',
        unsafe_allow_html=True
    )
    if subtitle:
        st.caption(subtitle)


def hero(title, description, eyebrow="YOUR PERSONAL LEARNING SPACE"):
    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">{html.escape(eyebrow)}</div>
        <h1>{html.escape(title)}</h1>
        <p>{html.escape(description)}</p>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# QUESTION BANK
# =========================================================

BANK = {
    "Variables": [
        {
            "question": "Which symbol is used to assign a value to a variable?",
            "options": {"A": "=", "B": "==", "C": ":"},
            "answer": "A"
        },
        {
            "question": "Which of these is a valid variable name?",
            "options": {"A": "2name", "B": "user_name", "C": "user-name"},
            "answer": "B"
        },
        {
            "question": "Which data type is used for 10.5?",
            "options": {"A": "int", "B": "str", "C": "float"},
            "answer": "C"
        }
    ],

    "Lists": [
        {
            "question": "Which brackets are used to create a list?",
            "options": {"A": "()", "B": "[]", "C": "{}"},
            "answer": "B"
        },
        {
            "question": "What is the index of the first list element?",
            "options": {"A": "0", "B": "1", "C": "-1"},
            "answer": "A"
        },
        {
            "question": "Which method adds an item to a list?",
            "options": {"A": "add()", "B": "insert_end()", "C": "append()"},
            "answer": "C"
        }
    ],

    "Dictionaries": [
        {
            "question": "A dictionary stores data in which format?",
            "options": {
                "A": "Key-value pairs",
                "B": "Only numbers",
                "C": "Only lists"
            },
            "answer": "A"
        },
        {
            "question": "Which brackets create a dictionary?",
            "options": {"A": "[]", "B": "{}", "C": "()"},
            "answer": "B"
        },
        {
            "question": "How do you access a dictionary value?",
            "options": {
                "A": "Using its key",
                "B": "Using its index only",
                "C": "Using append()"
            },
            "answer": "A"
        }
    ]
}


NOTES = {
    "Variables": 'Variables store data. Example: name = "Pragya"; age = 20. The = symbol assigns a value.',
    "Lists": 'A list stores multiple items. Example: fruits = ["apple", "banana"]. Lists are ordered and mutable; indexing starts at 0.',
    "Dictionaries": 'A dictionary stores key-value pairs. Example: student = {"name": "Pragya"}. Access a value using student["name"].'
}


# =========================================================
# DATABASE SETUP
# =========================================================

def setup():
    create_table()
    create_attempts_table()
    create_roadmap_table()


# =========================================================
# GEMINI AI
# =========================================================

def ai(prompt, instruction=None):
    if not client:
        raise RuntimeError(
            "Gemini is unavailable. Check GEMINI_API_KEY in your .env file."
        )

    config = {"system_instruction": instruction} if instruction else None

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=config
        )
        return response.text or "No response returned."

    except Exception as e:
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            raise RuntimeError(
                "Gemini is temporarily busy. Please wait a minute and try again."
            )
        raise


# =========================================================
# MCQ PARSER
# =========================================================

def parse_mcqs(raw, count):
    raw = re.sub(
        r"^```(?:json)?\s*|\s*```$",
        "",
        (raw or "").strip()
    )

    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.S)
        if not match:
            raise ValueError("Gemini did not return valid JSON. Please try again.")
        data = json.loads(match.group())

    qs = data.get("questions", [])

    if len(qs) != count:
        raise ValueError(
            f"Expected {count} questions but Gemini returned {len(qs)}."
        )

    out = []

    for q in qs:
        opts = q.get("options", {})

        if isinstance(opts, list):
            opts = dict(zip("ABC", opts))

        ans = str(q.get("answer", "")).upper().strip()

        if (
            not q.get("question")
            or any(k not in opts for k in "ABC")
            or ans not in "ABC"
            or len(ans) != 1
        ):
            raise ValueError("Gemini returned an incomplete question.")

        out.append({
            "question": q["question"],
            "options": {k: str(opts[k]) for k in "ABC"},
            "answer": ans,
            "explanation": q.get("explanation", "")
        })

    return out


# =========================================================
# INTERACTIVE ANALYTICS HELPERS
# =========================================================

def go_to_page(page_name):
    """Navigate to a page from a dashboard quick-action button."""
    page_labels = {
        "Home": "🏠 Home",
        "Practice Quiz": "🧠 Practice Quiz",
        "Personal Revision": "🔁 Personal Revision",
        "AI Tutor": "🤖 AI Tutor",
        "AI Recommendations": "✨ AI Recommendations",
        "Adaptive AI Quiz": "🎯 Adaptive AI Quiz",
        "Learning Analytics": "📊 Learning Analytics",
        "Learning Roadmap": "🧭 Learning Roadmap",
        "Doubt & Error Analyzer": "🔍 Doubt & Error Analyzer",
        "Student Dashboard": "👤 Student Dashboard",
        "History & Mistakes": "📚 History & Mistakes"
    }

    st.session_state.main_navigation = page_labels[page_name]
    st.rerun()

def render_donut_chart(correct, incorrect):
    """Display a correct vs incorrect donut chart using Vega-Lite."""
    if correct + incorrect == 0:
        st.info("No answer data available yet.")
        return

    chart_data = pd.DataFrame({
        "Result": ["Correct", "Incorrect"],
        "Answers": [correct, incorrect]
    })

    spec = {
        "mark": {
            "type": "arc",
            "innerRadius": 65,
            "cornerRadius": 7
        },
        "encoding": {
            "theta": {
                "field": "Answers",
                "type": "quantitative"
            },
            "color": {
                "field": "Result",
                "type": "nominal",
                "scale": {
                    "domain": ["Correct", "Incorrect"],
                    "range": ["#B9A9E8", "#F29A91"]
                },
                "legend": {"orient": "bottom"}
            },
            "tooltip": [
                {"field": "Result"},
                {"field": "Answers"}
            ]
        },
        "view": {"stroke": None}
    }

    st.vega_lite_chart(
        chart_data,
        spec,
        use_container_width=True
    )

def render_topic_charts(topics):
    """Display topic accuracy and correct/incorrect comparisons."""
    if not topics:
        st.info("Complete some quizzes to unlock topic analytics.")
        return

    df = pd.DataFrame(topics)

    required = {
        "topic", "correct_answers",
        "incorrect_answers", "accuracy_percent"
    }

    if not required.issubset(df.columns):
        st.warning("Topic analytics are not available in the expected format.")
        return

    df = df.copy()
    df["accuracy_percent"] = pd.to_numeric(
        df["accuracy_percent"], errors="coerce"
    ).fillna(0)

    df = df.sort_values("accuracy_percent", ascending=False)

    st.markdown("**Accuracy by topic**")
    accuracy_df = df.set_index("topic")[["accuracy_percent"]]
    st.bar_chart(
        accuracy_df,
        horizontal=True,
        color="#B9A9E8"
    )

    st.markdown("**Correct vs incorrect answers**")
    comparison_df = df.set_index("topic")[
        ["correct_answers", "incorrect_answers"]
    ]

    st.bar_chart(
        comparison_df,
        color=["#B9A9E8", "#F29A91"]
    )

def render_session_trend(sessions):
    """Display performance across saved quiz sessions."""
    if not sessions:
        st.info("Your quiz trend will appear after you complete quizzes.")
        return

    trend = []

    for index, session in enumerate(sessions, start=1):
        accuracy = session.get("accuracy_percent")

        if accuracy is None:
            continue

        trend.append({
            "Quiz": f"Quiz {index}",
            "Accuracy": float(accuracy)
        })

    if not trend:
        st.info("Not enough session performance data to show a trend.")
        return

    df = pd.DataFrame(trend)

    st.line_chart(
        df.set_index("Quiz"),
        color="#C49BD8"
    )

# =========================================================
# PERSONAL LEARNING GOALS
# =========================================================

def learning_goals(name, total_questions):
    st.markdown("### 🎯 Your learning goal")

    goal_key = f"learning_goal_{name}"

    if goal_key not in st.session_state:
        st.session_state[goal_key] = 20

    target = st.number_input(
        "Set your question practice target",
        min_value=5,
        max_value=500,
        step=5,
        value=st.session_state[goal_key],
        key=f"goal_input_{name}"
    )

    if st.button("Save my target", key=f"save_goal_{name}"):
        st.session_state[goal_key] = target
        st.success("Your learning target has been updated!")
        st.rerun()

    target = st.session_state[goal_key]

    progress = min(total_questions / target, 1.0) if target else 0

    col1, col2 = st.columns(2)

    col1.metric("Questions attempted", total_questions)
    col2.metric("Target", target)

    st.progress(progress)

    if total_questions >= target:
        st.success("🎉 You've reached your learning target!")
    else:
        st.caption(
            f"{max(0, target - total_questions)} more questions "
            "to reach your target."
        )

# =========================================================
# QUICK ACTIONS
# =========================================================

def quick_actions():
    st.markdown("### ⚡ Quick actions")

    a, b, c = st.columns(3)

    with a:
        if st.button("🧠 Take a quiz", use_container_width=True):
            go_to_page("Practice Quiz")

    with b:
        if st.button("🤖 Ask AI Tutor", use_container_width=True):
            go_to_page("AI Tutor")

    with c:
        if st.button("🔁 Revise mistakes", use_container_width=True):
            go_to_page("Personal Revision")


# =========================================================
# INTERACTIVE QUIZ INTERFACE — UPGRADED VERSION
# =========================================================

def quiz_ui(title, questions, session_id, key):
    section_heading(title, "Answer each question at your own pace.")

    if not questions:
        st.info("No questions are available.")
        return

    # Unique quiz identity: resets the interface for a new quiz/session.
    quiz_marker = (
        str(session_id),
        tuple(q["question"] for q in questions)
    )

    marker_key = key + "_quiz_marker"
    result_key = key + "_result"
    current_key = key + "_current_question"

    # Initialise or reset quiz state when a new quiz starts.
    if st.session_state.get(marker_key) != quiz_marker:
        for i in range(len(questions)):
            st.session_state.pop(f"{key}_answer_{i}", None)

        st.session_state[marker_key] = quiz_marker
        st.session_state[current_key] = 0
        st.session_state.pop(result_key, None)

    # Show completed results instead of restarting the quiz.
    if result_key in st.session_state:
        score, results = st.session_state[result_key]
        total = len(results)
        percentage = score / total * 100 if total else 0

        st.markdown("""
        <div class="panel">
            <div class="eyebrow">QUIZ COMPLETED</div>
            <div class="panel-title">You've completed this learning session!</div>
            <div class="panel-subtitle">
                Here's a breakdown of your performance.
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Results metrics
        a, b, c = st.columns(3)

        a.metric("Your score", f"{score}/{total}")
        b.metric("Accuracy", f"{percentage:.1f}%")
        c.metric("Incorrect", total - score)

        st.progress(percentage / 100)

        if percentage == 100:
            st.success("🌟 Perfect score! You've got every question right.")
        elif percentage >= 70:
            st.success("Great work! You're building a strong understanding.")
        elif percentage >= 40:
            st.info("Good attempt! Review the explanations to improve.")
        else:
            st.warning("Keep practising. Every attempt helps you improve.")

        # Correct vs incorrect chart
        section_heading("Your answer breakdown")

        render_donut_chart(score, total - score)

        st.divider()

        # Detailed answer review
        section_heading("Review your answers")

        for i, (q, chosen, ok) in enumerate(results):
            with st.expander(
                f"{'✅' if ok else '❌'} Question {i+1}: {q['question']}",
                expanded=not ok
            ):
                st.markdown(f"**Your answer:** {chosen}. {q['options'][chosen]}")

                if ok:
                    st.success("Correct answer!")
                else:
                    correct = q["answer"]
                    st.error(
                        f"Correct answer: {correct}. {q['options'][correct]}"
                    )

                if q.get("explanation"):
                    st.markdown("**Explanation**")
                    st.write(q["explanation"])

        st.divider()

        if st.button(
            "🔄 Start a fresh quiz",
            key=key + "_restart",
            use_container_width=True
        ):
            st.session_state.pop(result_key, None)
            st.session_state.pop(marker_key, None)
            st.session_state.pop(current_key, None)

            for i in range(len(questions)):
                st.session_state.pop(f"{key}_answer_{i}", None)

            st.rerun()

        return

    # Current question
    current = st.session_state.get(current_key, 0)
    current = max(0, min(current, len(questions) - 1))

    total = len(questions)
    answered = sum(
        1 for i in range(total)
        if st.session_state.get(f"{key}_answer_{i}") is not None
    )

    # Quiz progress header
    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">YOUR QUIZ PROGRESS</div>
        <div style="display:flex;justify-content:space-between;align-items:center">
            <div class="panel-title">
                Question {current + 1} of {total}
            </div>
            <span class="mini-tag">{answered}/{total} ANSWERED</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress((current + 1) / total)

    q = questions[current]
    answer_key = f"{key}_answer_{current}"

    # Question card
    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">QUESTION {current + 1}</div>
        <div style="font-family:Manrope;font-size:21px;
                    font-weight:800;color:#302B3D;line-height:1.5">
            {html.escape(q['question'])}
        </div>
        <div style="color:#91899A;font-size:12px;margin-top:10px">
            Select one correct option below.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Answer selection
    st.radio(
        "Choose your answer",
        ["A", "B", "C"],
        format_func=lambda x: f"{x}. {q['options'][x]}",
        key=answer_key,
        index=None
    )

    chosen = st.session_state.get(answer_key)

    # Instant feedback after selection
    if chosen is not None:
        st.divider()

        if chosen == q["answer"]:
            st.success("🎉 Correct! Well done.")
        else:
            correct = q["answer"]
            st.error(
                f"Not quite! The correct answer is "
                f"{correct}. {q['options'][correct]}"
            )

        if q.get("explanation"):
            st.info("💡 " + q["explanation"])

    st.divider()

    # Navigation buttons
    previous_col, next_col = st.columns(2)

    with previous_col:
        if st.button(
            "← Previous",
            disabled=current == 0,
            key=key + "_previous",
            use_container_width=True
        ):
            st.session_state[current_key] = current - 1
            st.rerun()

    with next_col:
        if current < total - 1:
            if st.button(
                "Next question →",
                disabled=chosen is None,
                key=key + "_next",
                use_container_width=True
            ):
                st.session_state[current_key] = current + 1
                st.rerun()

    # Question navigation
    section_heading("Question navigator")

    nav_cols = st.columns(min(total, 5))

    for i in range(total):
        with nav_cols[i % len(nav_cols)]:
            saved_answer = st.session_state.get(f"{key}_answer_{i}")

            label = (
                f"✓ {i+1}" if saved_answer is not None
                else f"{i+1}"
            )

            if st.button(
                label,
                key=f"{key}_jump_{i}",
                use_container_width=True
            ):
                st.session_state[current_key] = i
                st.rerun()

    st.caption("✓ indicates that you have answered that question.")

    st.divider()

    # Submit quiz only when every question has been answered.
    if answered == total:
        st.markdown("### Ready to see your results?")

        if st.button(
            "Submit quiz and view results →",
            key=key + "_submit",
            type="primary",
            use_container_width=True
        ):
            score = 0
            results = []

            for i, question in enumerate(questions):
                selected = st.session_state.get(f"{key}_answer_{i}")
                correct_answer = question["answer"]
                is_correct = selected == correct_answer

                score += int(is_correct)

                # Save each answer once, at final submission.
                save_attempt(
                    session_id,
                    question["question"],
                    selected,
                    correct_answer,
                    is_correct
                )

                results.append(
                    (question, selected, is_correct)
                )

            st.session_state[result_key] = (score, results)
            st.rerun()

    else:
        st.info(
            f"Answer all {total} questions to submit. "
            f"You have {total - answered} remaining."
        )


# =========================================================
# HOME PAGE
# =========================================================


def home(name):
    d = get_user_dashboard_data(name)

    hero(
        f"Welcome back, {name} ✨",
        "Your learning journey is made of small wins. "
        "Keep practising and watch your progress grow."
    )

    section_heading("Your learning at a glance")

    a, b, c = st.columns(3)

    a.metric("Questions attempted", d["total_questions"])
    b.metric("Overall accuracy", f"{d['overall_accuracy']:.1f}%")
    c.metric("Quiz sessions", d["total_quiz_sessions"])

    st.divider()

    quick_actions()

    st.divider()

    learning_goals(name, d["total_questions"])

    st.divider()

    section_heading("Your performance overview")

    render_topic_charts(d["topics"])

    st.divider()

    section_heading("Your recent learning trend")

    render_session_trend(d["sessions"])

    st.divider()

    section_heading("Explore your learning space")

    cards = [
        ("🧠", "Practice Quiz", "Test your Python knowledge."),
        ("🤖", "AI Tutor", "Ask questions and understand concepts."),
        ("✨", "AI Recommendations", "Get personalised learning advice."),
        ("🧭", "Learning Roadmap", "Follow your learning journey."),
        ("📊", "Student Dashboard", "Track your learning progress."),
        ("📈", "Learning Analytics", "Understand your performance.")
    ]

    cols = st.columns(3)

    for i, (emoji, title, desc) in enumerate(cards):
        with cols[i % 3]:
            st.markdown(f"""
            <div class="feature-card">
                <div class="feature-icon lavender">{emoji}</div>
                <h3>{title}</h3>
                <p>{desc}</p>
            </div>
            """, unsafe_allow_html=True)

            if st.button(
                f"Open {title}",
                key=f"home_{i}",
                use_container_width=True
            ):
                go_to_page(title)

    st.divider()

    st.markdown("""
    <div class="panel">
        <div class="panel-title">🌷 Progress over perfection</div>
        <div style="color:#827B91;font-size:13px;line-height:1.8">
            Don't worry about learning everything at once.
            Understand your mistakes, practise consistently
            and celebrate the small improvements.
        </div>
    </div>
    """, unsafe_allow_html=True)


def dashboard(name):
    d = get_user_dashboard_data(name)
    rp = get_roadmap_progress(name)

    topics = ["Variables", "Lists", "Dictionaries"]

    done = [
        t for t in topics
        if rp.get(t, {}).get("completed")
    ]

    st.markdown(
        '<div class="section-label">YOUR LEARNING SPACE</div>',
        unsafe_allow_html=True
    )
    st.title("Your Dashboard")
    st.caption(f"Welcome back, {name}! Here's how you're progressing.")

    # Main metrics
    cols = st.columns(4)

    metrics = [
        ("Quiz sessions", d["total_quiz_sessions"]),
        ("Questions", d["total_questions"]),
        ("Correct answers", d["correct_answers"]),
        ("Accuracy", f"{d['overall_accuracy']:.1f}%")
    ]

    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)

    st.divider()

    # Learning goals
    learning_goals(name, d["total_questions"])

    st.divider()

    # Topic filter
    section_heading("Performance explorer")

    available_topics = [
        t["topic"] for t in d["topics"]
    ]

    if available_topics:
        selected = st.selectbox(
            "Explore a particular topic",
            ["All topics"] + available_topics
        )

        filtered_topics = (
            d["topics"] if selected == "All topics"
            else [t for t in d["topics"] if t["topic"] == selected]
        )

        render_topic_charts(filtered_topics)

        if selected != "All topics":
            selected_data = filtered_topics[0]

            x, y, z = st.columns(3)
            x.metric("Accuracy", f"{selected_data['accuracy_percent']:.1f}%")
            y.metric("Correct", selected_data["correct_answers"])
            z.metric("Incorrect", selected_data["incorrect_answers"])
    else:
        st.info("Complete a quiz to unlock performance insights.")

    st.divider()

    # Correct vs incorrect
    section_heading("Answer distribution")

    left, right = st.columns([1, 1])

    with left:
        render_donut_chart(
            d["correct_answers"],
            max(0, d["total_questions"] - d["correct_answers"])
        )

    with right:
        st.markdown("**What your numbers mean**")

        st.write(
            f"🟣 Correct answers: {d['correct_answers']}"
        )
        st.write(
            f"🪸 Incorrect answers: "
            f"{max(0, d['total_questions'] - d['correct_answers'])}"
        )
        st.write(
            f"📚 Total questions: {d['total_questions']}"
        )

    st.divider()

    # Roadmap
    section_heading("Your learning roadmap")

    roadmap_progress = len(done) / len(topics)

    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">ROADMAP COMPLETION</div>
        <div style="font-size:34px;font-weight:800;color:#302B3D">
            {len(done)}/{len(topics)}
        </div>
        <div style="color:#827B91;font-size:13px">
            Topics completed
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(roadmap_progress)

    for t in topics:
        st.write(("✅ " if t in done else "○ ") + t)

    if st.button("Open my roadmap"):
        go_to_page("Learning Roadmap")

    st.divider()

    # Weak topics
    section_heading("Topics that need more attention")

    weak = sorted(
        [
            t for t in d["topics"]
            if t["accuracy_percent"] < 60
        ],
        key=lambda x: x["accuracy_percent"]
    )

    if weak:
        for t in weak:
            st.warning(
                f"**{t['topic']}** — "
                f"{t['accuracy_percent']:.1f}% accuracy"
            )
    else:
        st.success("No clearly weak topics based on your current quiz data.")

    st.divider()

    # Quiz trend
    section_heading("Your quiz performance trend")

    render_session_trend(d["sessions"])

    st.divider()

    # Recent sessions
    section_heading("Recent quiz activity")

    if not d["sessions"]:
        st.info("Your recent quiz sessions will appear here.")
    else:
        for s in reversed(d["sessions"][-5:]):
            st.markdown(f"""
            <div class="panel">
                <div class="panel-title">
                    {html.escape(str(s["topic"]))}
                </div>
                <div style="color:#827B91;font-size:13px">
                    {s["correct_answers"]}/{s["total_questions"]} correct
                    · {s["accuracy_percent"]:.1f}% accuracy
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    # AI advice
    section_heading("Your next learning move")

    if st.button("✨ Generate my personalised next step"):
        try:
            context = {
                "performance": d["topics"],
                "accuracy": d["overall_accuracy"],
                "mistakes": get_user_learning_context(name)["unresolved_mistakes"],
                "completed": done
            }

            with st.spinner("Analysing your progress..."):
                st.session_state.dash_advice = ai(
                    f"Using only this student data {context}, recommend "
                    "the best next topic, two practical study actions "
                    "and encouragement. Respect prerequisites "
                    "Variables, then Lists, then Dictionaries. "
                    "Use simple English."
                )

        except Exception as e:
            st.error(str(e))

    if st.session_state.get("dash_advice"):
        st.markdown(st.session_state.dash_advice)

# =========================================================
# AI TUTOR
# =========================================================

def tutor(name, topic):
    st.markdown('<div class="section-label">PERSONAL AI LEARNING ASSISTANT</div>', unsafe_allow_html=True)
    st.title("Your AI Tutor")

    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">CURRENTLY LEARNING</div>
        <div class="panel-title">📖 {html.escape(topic)}</div>
        <div class="panel-subtitle">{html.escape(NOTES[topic])}</div>
        <span class="mini-tag">BEGINNER FRIENDLY</span>
    </div>
    """, unsafe_allow_html=True)

    if not client:
        st.warning("Gemini is unavailable. Check your .env file.")
        return

    if (
        st.session_state.get("tutor_topic") != topic
        or st.session_state.get("tutor_name") != name
    ):
        ctx = get_user_learning_context(name)

        instruction = (
            f"You are SkillTrail AI, a friendly beginner Python tutor. "
            f"Student {name}; topic {topic}; saved learning context {ctx}. "
            "Use simple English, tiny examples, explain errors, personalise "
            "using actual data and never invent history."
        )

        st.session_state.tutor_chat = client.chats.create(
            model=MODEL_NAME,
            config={"system_instruction": instruction}
        )

        st.session_state.tutor_messages = []
        st.session_state.tutor_topic = topic
        st.session_state.tutor_name = name

    for m in st.session_state.tutor_messages:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    prompt = st.chat_input(
        "Ask a doubt, paste code/error, or type /simpler or /practice"
    )

    if prompt:
        original_prompt = prompt

        if prompt.lower() == "/simpler":
            prompt = (
                f"Explain {topic} again in simpler English "
                "with a different analogy and tiny example."
            )

        elif prompt.lower() == "/practice":
            prompt = (
                f"Give me three beginner practice questions about {topic}, "
                "one at a time."
            )

        st.session_state.tutor_messages.append({
            "role": "user",
            "content": original_prompt
        })

        with st.chat_message("user"):
            st.markdown(original_prompt)

        with st.chat_message("assistant"):
            try:
                answer = (
                    st.session_state.tutor_chat.send_message(prompt).text
                    or "No response."
                )
            except Exception as e:
                answer = f"Gemini error: {e}"

            st.markdown(answer)

        st.session_state.tutor_messages.append({
            "role": "assistant",
            "content": answer
        })


# =========================================================
# LEARNING ROADMAP
# =========================================================

def roadmap(name):
    st.markdown('<div class="section-label">YOUR PERSONAL LEARNING PATH</div>', unsafe_allow_html=True)
    st.title("Learning Roadmap")
    st.caption("Build your Python foundation one topic at a time.")

    topics = ["Variables", "Lists", "Dictionaries"]

    goals = [
        "Understand variables, naming and data types.",
        "Store multiple values, use indexes and list methods.",
        "Store key-value pairs and retrieve values using keys."
    ]

    prereq = {
        "Variables": [],
        "Lists": ["Variables"],
        "Dictionaries": ["Variables", "Lists"]
    }

    progress = get_roadmap_progress(name)

    completed = [
        t for t in topics
        if progress.get(t, {}).get("completed")
    ]

    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">YOUR LEARNING JOURNEY</div>
        <div style="font-size:32px;font-weight:800;color:#302B3D">
            {len(completed)}/3
        </div>
        <div style="color:#827B91;font-size:13px">
            Topics completed
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.progress(len(completed) / 3)

    for i, (t, g) in enumerate(zip(topics, goals)):
        status = "COMPLETED" if t in completed else f"STEP {i+1}"

        st.markdown(f"""
        <div class="roadmap-step">
            <span class="mini-tag">{status}</span>
            <h4 style="margin-top:12px">{'✅' if t in completed else '🌱'} {t}</h4>
            <p>{g}</p>
            <p style="margin-top:8px">
                Prerequisites: {', '.join(prereq[t]) or 'None'}
            </p>
        </div>
        """, unsafe_allow_html=True)

    section_heading("Update your progress")

    selected = st.selectbox("Select a topic", topics)

    missing = [
        x for x in prereq[selected]
        if x not in completed
    ]

    if missing:
        st.info("Complete prerequisites first: " + ", ".join(missing))

    if st.button("Mark topic as completed", disabled=bool(missing)):
        mark_roadmap_topic_completed(name, selected)
        st.success(selected + " marked completed.")
        st.rerun()

    st.divider()

    if st.button("Get AI roadmap advice"):
        try:
            with st.spinner("Creating your learning guidance..."):
                advice = ai(
                    f"Student performance: {get_user_learning_context(name)}. "
                    f"Completed topics: {completed}. Give short next steps, "
                    "respect prerequisites and use simple English."
                )
            st.markdown(advice)
        except Exception as e:
            st.error(str(e))



def analytics():
    st.markdown(
        '<div class="section-label">UNDERSTAND YOUR PROGRESS</div>',
        unsafe_allow_html=True
    )
    st.title("Learning Analytics")
    st.caption("Explore your learning patterns and quiz performance.")

    data = get_progress_data()

    if not data["total_questions"]:
        st.info("Complete a quiz to unlock your analytics dashboard.")
        return

    total = data["total_questions"]
    correct = data["correct_answers"]
    incorrect = max(0, total - correct)
    accuracy = correct / total * 100 if total else 0

    # Main metrics
    a, b, c, d = st.columns(4)

    a.metric("Questions attempted", total)
    b.metric("Correct answers", correct)
    c.metric("Incorrect answers", incorrect)
    d.metric("Overall accuracy", f"{accuracy:.1f}%")

    st.divider()

    # Topic chart data
    chart_data = []

    for topic, topic_total, topic_correct in data["topics"]:
        topic_incorrect = max(0, topic_total - topic_correct)

        chart_data.append({
            "Topic": topic,
            "Correct": topic_correct,
            "Incorrect": topic_incorrect,
            "Accuracy": round(
                topic_correct / topic_total * 100, 1
            ) if topic_total else 0
        })

    if not chart_data:
        st.info("Not enough topic data available yet.")
        return

    df = pd.DataFrame(chart_data)

    # Topic selector
    section_heading("Explore topic performance")

    selected = st.selectbox(
        "Select a topic",
        ["All topics"] + df["Topic"].tolist()
    )

    filtered = (
        df if selected == "All topics"
        else df[df["Topic"] == selected]
    )

    # Accuracy chart
    section_heading("Accuracy comparison")

    st.bar_chart(
        filtered.set_index("Topic")[["Accuracy"]],
        horizontal=True,
        color="#B9A9E8"
    )

    # Correct vs incorrect chart
    section_heading("Correct vs incorrect answers")

    st.bar_chart(
        filtered.set_index("Topic")[["Correct", "Incorrect"]],
        color=["#B9A9E8", "#F29A91"]
    )

    # Donut chart
    section_heading("Overall answer distribution")

    left, right = st.columns([1, 1])

    with left:
        render_donut_chart(correct, incorrect)

    with right:
        st.markdown("**Your answer breakdown**")
        st.metric("Correct", correct)
        st.metric("Incorrect", incorrect)

        st.caption(
            f"You have answered {accuracy:.1f}% of questions correctly."
        )

    st.divider()

    # Strong and weak topics
    section_heading("Your strongest and weakest topics")

    sorted_df = df.sort_values("Accuracy", ascending=False)

    strongest = sorted_df.iloc[0]
    weakest = sorted_df.iloc[-1]

    left, right = st.columns(2)

    with left:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">STRONGEST TOPIC</div>
            <div class="panel-title">🌱 Keep it up!</div>
        </div>
        """, unsafe_allow_html=True)

        st.metric(
            str(strongest["Topic"]),
            f"{strongest['Accuracy']:.1f}%"
        )

    with right:
        st.markdown("""
        <div class="panel">
            <div class="eyebrow">NEEDS MORE PRACTICE</div>
            <div class="panel-title">🎯 Your next focus</div>
        </div>
        """, unsafe_allow_html=True)

        st.metric(
            str(weakest["Topic"]),
            f"{weakest['Accuracy']:.1f}%"
        )

    st.divider()

    # Detailed table
    section_heading("Detailed performance report")

    st.dataframe(
        df.rename(columns={
            "Topic": "Learning topic",
            "Correct": "Correct answers",
            "Incorrect": "Incorrect answers",
            "Accuracy": "Accuracy (%)"
        }),
        use_container_width=True,
        hide_index=True
    )
# =========================================================
# AI RECOMMENDATIONS
# =========================================================

def recommendations():
    st.markdown('<div class="section-label">POWERED BY GEMINI AI</div>', unsafe_allow_html=True)
    st.title("AI Learning Recommendations")

    st.markdown("""
    <div class="panel">
        <div class="panel-title">Your personal learning guide ✨</div>
        <div class="panel-subtitle">
            Get suggestions based on your actual quiz performance
            and recorded mistakes.
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Analyse my performance"):
        rows = get_topic_performance()

        if not rows:
            st.info("Complete a quiz first.")
            return

        report = []

        for topic, total, correct, incorrect in rows:
            report.append({
                "topic": topic,
                "total": total,
                "correct": correct or 0,
                "incorrect": incorrect or 0,
                "accuracy": round(
                    (correct or 0) / total * 100, 1
                ) if total else 0,
                "pending_mistakes": [
                    x[0] for x in get_mistakes_by_topic(topic)
                ]
            })

        try:
            with st.spinner("Analysing your learning performance..."):
                st.session_state.ai_recommendations = ai(
                    f"Analyse this actual student performance: {report}. "
                    "Give overview, strong and weak topics, mistake analysis, "
                    "what to learn next, a study plan and encouragement. "
                    "Simple English, no invented data."
                )

        except Exception as e:
            st.error(str(e))

    if st.session_state.get("ai_recommendations"):
        st.divider()
        section_heading("Your personalised report")
        st.markdown(st.session_state.ai_recommendations)


# =========================================================
# ADAPTIVE AI QUIZ
# =========================================================

def adaptive(name, selected_topic):
    st.markdown('<div class="section-label">PERSONALISED PRACTICE</div>', unsafe_allow_html=True)
    st.title("Adaptive AI Quiz")

    st.caption("Questions are adjusted according to your performance.")

    rows = [
        r for r in get_topic_performance()
        if r[0] in BANK
    ]

    if rows:
        weakest = min(
            rows,
            key=lambda r: (r[2] or 0) / r[1] if r[1] else 0
        )

        topic = weakest[0]
        accuracy = (
            (weakest[2] or 0) / weakest[1] * 100
            if weakest[1] else 0
        )
    else:
        topic, accuracy = selected_topic, None

    difficulty = (
        "medium" if accuracy is None
        else "easy" if accuracy < 50
        else "medium" if accuracy < 80
        else "hard"
    )

    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">YOUR RECOMMENDED PRACTICE</div>
        <div class="panel-title">🎯 {html.escape(topic)}</div>
        <span class="mini-tag">{difficulty.upper()} DIFFICULTY</span>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Generate 5 adaptive questions"):
        try:
            prompt = f"""
            Create exactly 5 original beginner Python MCQs about
            {topic}, difficulty {difficulty}.

            Return ONLY JSON:
            {{"questions":[
                {{"question":"...","options":{{"A":"...","B":"...","C":"..."}},
                "answer":"A","explanation":"..."}}
            ]}}
            """

            with st.spinner("Creating your personalised quiz..."):
                st.session_state.adaptive_qs = parse_mcqs(ai(prompt), 5)

            st.session_state.adaptive_sid = save_session(
                name, "Python", topic
            )

            st.session_state.adaptive_topic = topic
            st.session_state.pop("adaptive_result", None)

        except Exception as e:
            st.error(str(e))

    if st.session_state.get("adaptive_qs"):
        quiz_ui(
            "Adaptive quiz — " + st.session_state.adaptive_topic,
            st.session_state.adaptive_qs,
            st.session_state.adaptive_sid,
            "adaptive"
        )


# =========================================================
# DOUBT & ERROR ANALYSER
# =========================================================

def analyzer(name):
    st.markdown('<div class="section-label">LEARN FROM YOUR MISTAKES</div>', unsafe_allow_html=True)
    st.title("Doubt & Error Analyzer")

    st.caption("Understand why you got a question wrong and practise it again.")
    st.markdown("### 📚 Your revision overview")

    if st.button("Open my complete mistake history"):
        go_to_page("History & Mistakes")

    mistakes = get_unresolved_mistakes_detailed()

    if not mistakes:
        st.success("No unresolved mistakes found. Great work!")
        return

    grouped = {}

    for topic, q, chosen, correct in mistakes:
        grouped.setdefault(topic, []).append({
            "question": q,
            "your_answer": chosen,
            "correct_answer": correct
        })

    st.markdown(f"""
    <div class="panel">
        <div class="eyebrow">REVISION OVERVIEW</div>
        <div style="font-size:32px;font-weight:800;color:#302B3D">
            {len(mistakes)}
        </div>
        <div style="color:#827B91;font-size:13px">
            Recorded unresolved mistakes
        </div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("Analyse my mistakes"):
        try:
            with st.spinner("Understanding your mistakes..."):
                st.session_state.mistake_report = ai(
                    f"Analyse these actual mistakes {grouped}. "
                    "For each, explain likely misunderstanding, why chosen "
                    "answer is wrong, why correct answer is right, and one tip. "
                    "Simple English; do not invent."
                )
        except Exception as e:
            st.error(str(e))

    if st.session_state.get("mistake_report"):
        section_heading("Your mistake analysis")
        st.markdown(st.session_state.mistake_report)

    topic = max(grouped, key=lambda t: len(grouped[t]))

    st.divider()
    section_heading("Targeted practice")

    st.caption(f"Your most frequent mistake topic: {topic}")

    if st.button("Generate 3 targeted practice questions"):
        try:
            prompt = f"""
            Create exactly 3 new beginner MCQs about {topic}
            based on mistakes {grouped[topic]}.

            Return ONLY JSON:
            {{"questions":[
                {{"question":"...","options":{{"A":"...","B":"...","C":"..."}},
                "answer":"A","explanation":"..."}}
            ]}}
            """

            st.session_state.mistake_qs = parse_mcqs(ai(prompt), 3)

            st.session_state.mistake_sid = save_session(
                name, "Python", topic
            )

            st.session_state.mistake_topic = topic

            st.session_state.pop("mistake_practice_result", None)

        except Exception as e:
            st.error(str(e))

    if st.session_state.get("mistake_qs"):
        quiz_ui(
            "Targeted practice — " + st.session_state.mistake_topic,
            st.session_state.mistake_qs,
            st.session_state.mistake_sid,
            "mistake_practice"
        )


# =========================================================
# LEARNING HISTORY
# =========================================================

def history():
    st.markdown('<div class="section-label">YOUR LEARNING JOURNEY</div>', unsafe_allow_html=True)
    st.title("Learning History & Mistakes")

    section_heading("Previous learning sessions")

    sessions = get_sessions()

    if sessions:
        st.dataframe(
            [
                {
                    "Name": s[1],
                    "Subject": s[2],
                    "Topic": s[3]
                }
                for s in sessions
            ],
            use_container_width=True
        )
    else:
        st.info("No sessions saved yet.")

    st.divider()
    section_heading("Mistake history")

    mistakes = get_mistakes()

    if mistakes:
        st.dataframe(
            [
                {
                    "Question": q,
                    "Your answer": a,
                    "Correct answer": c
                }
                for q, a, c in mistakes
            ],
            use_container_width=True
        )
    else:
        st.success("No mistakes recorded.")


# =========================================================
# MAIN APPLICATION
# =========================================================

def main():
    apply_design()
    setup()

    with st.sidebar:
        st.markdown("""
        <div class="brand">
            <div class="brand-icon">🎓</div>
            <div>
                <div class="brand-name">SkillTrail AI</div>
                <div class="brand-tag">Learn beyond limits</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown('<div class="side-label">YOUR PROFILE</div>', unsafe_allow_html=True)

        name = st.text_input(
            "Your name",
            key="student_name",
            placeholder="Enter your name..."
        ).strip()

        st.markdown('<div class="side-label">LEARNING SPACE</div>', unsafe_allow_html=True)

        page = st.radio(
            "Choose a section",
            [
                "🏠 Home",
                "🧠 Practice Quiz",
                "🔁 Personal Revision",
                "🤖 AI Tutor",
                "✨ AI Recommendations",
                "🎯 Adaptive AI Quiz",
                "📊 Learning Analytics",
                "🧭 Learning Roadmap",
                "🔍 Doubt & Error Analyzer",
                "👤 Student Dashboard",
                "📚 History & Mistakes"
            ],
            key="main_navigation",
            label_visibility="collapsed"
        )

        st.markdown('<div class="side-label">YOUR SUBJECT</div>', unsafe_allow_html=True)

        topic = st.selectbox(
            "Python topic",
            list(BANK),
            label_visibility="collapsed"
        )

        st.divider()

        st.markdown("""
        <div style="background:#EAE3F4;padding:15px;border-radius:15px">
            <div style="font-size:12px;font-weight:800;color:#665878">
                KEEP GOING 🌷
            </div>
            <div style="font-size:11px;color:#8B8196;margin-top:5px">
                Small steps lead to big progress.
            </div>
        </div>
        <div style="text-align:center;color:#A69BAF;font-size:10px;margin-top:20px">
            MADE WITH PYTHON · STREAMLIT · GEMINI
        </div>
        """, unsafe_allow_html=True)

    page = page.split(" ", 1)[1]

    if not name:
        hero(
            "Your learning journey starts here 🎓",
            "Your personal AI-powered learning companion. Learn new concepts, "
            "practise with quizzes, understand your mistakes and track your growth.",
            "WELCOME TO SKILLTRAIL AI"
        )

        section_heading("What you can do here")

        cols = st.columns(3)

        features = [
            ("🧠", "Practise", "Test your knowledge with quizzes."),
            ("🤖", "Learn with AI", "Ask questions and understand concepts."),
            ("📈", "Track progress", "See your learning growth over time.")
        ]

        for col, (emoji, title, desc) in zip(cols, features):
            with col:
                st.markdown(f"""
                <div class="feature-card">
                    <div class="feature-icon lavender">{emoji}</div>
                    <h3>{title}</h3>
                    <p>{desc}</p>
                </div>
                """, unsafe_allow_html=True)

        st.info("Enter your name in the sidebar to begin.")
        return

    if page == "Home":
        home(name)

    elif page == "Practice Quiz":
        token = f"{name}_{topic}"

        if st.session_state.get("practice_token") != token:
            st.session_state.practice_token = token
            st.session_state.practice_sid = save_session(
                name, "Python", topic
            )
            st.session_state.pop("practice_result", None)

        quiz_ui(
            topic + " practice quiz",
            BANK[topic],
            st.session_state.practice_sid,
            "practice"
        )

        if st.button("Start a fresh quiz"):
            st.session_state.practice_sid = save_session(
                name, "Python", topic
            )
            st.session_state.pop("practice_result", None)
            st.rerun()

    elif page == "Personal Revision":
        mistakes = {
            x[0] for x in get_mistakes_by_topic(topic)
        }

        qs = [
            q for q in BANK[topic]
            if q["question"] in mistakes
        ]

        st.markdown('<div class="section-label">REVISIT WHAT YOU LEARNED</div>', unsafe_allow_html=True)
        st.title("Personal Revision")

        if not qs:
            st.success("No pending mistakes for this topic!")
        else:
            token = f"{name}_{topic}"

            if st.session_state.get("revision_token") != token:
                st.session_state.revision_token = token
                st.session_state.revision_sid = save_session(
                    name, "Python", topic
                )
                st.session_state.pop("revision_result", None)

            quiz_ui(
                "Revise previous mistakes",
                qs,
                st.session_state.revision_sid,
                "revision"
            )

    elif page == "AI Tutor":
        tutor(name, topic)

    elif page == "AI Recommendations":
        recommendations()

    elif page == "Adaptive AI Quiz":
        adaptive(name, topic)

    elif page == "Learning Analytics":
        analytics()

    elif page == "Learning Roadmap":
        roadmap(name)

    elif page == "Doubt & Error Analyzer":
        analyzer(name)

    elif page == "Student Dashboard":
        dashboard(name)

    elif page == "History & Mistakes":
        history()


if __name__ == "__main__":
    main()
