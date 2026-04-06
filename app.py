"""
Procrastination & Study Motivation Survey — Streamlit Web Version
Version 2.0
"""

import streamlit as st
import json
import csv
import re
import io
import uuid
from datetime import datetime

# ==================== PAGE CONFIG ====================
st.set_page_config(
    page_title="Procrastination & Study Motivation Survey",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ==================== REQUIRED VARIABLE TYPES ====================
# All 10 required types: int, str, float, list, tuple, range, bool, dict, set, frozenset
VERSION_FLOAT: float = 2.0
APP_TITLE: str = "Psychological Survey System"
ALLOWED_EXTENSIONS: set = {".json", ".csv", ".txt"}
USED_FILES: set = set()
STUDENT_RECORD: dict = {}
QUESTION_WEIGHTS: tuple = (0, 1, 2, 3, 4)
VALIDATION_ATTEMPTS: int = 3
MIN_SCORE: int = 0
MAX_SCORE: int = 100
VALID_AGE_RANGE: range = range(16, 101)
SURVEY_ACTIVE: bool = True
DEFAULT_OPTIONS: list = ["Rarely", "Sometimes", "Often", "Always"]
SCORE_RANGES: frozenset = frozenset([
    (0, 25), (26, 50), (51, 75), (76, 90), (91, 100)
])

# ==================== PSYCHOLOGICAL STATES ====================
PSYCHOLOGICAL_STATES: dict = {
    "High Motivation & Low Procrastination": (0, 25),
    "Moderate Motivation & Occasional Procrastination": (26, 50),
    "Mixed Motivation & Noticeable Procrastination": (51, 75),
    "Low Motivation & Frequent Procrastination": (76, 90),
    "Very Low Motivation & Severe Procrastination": (91, 100),
}


# ==================== CUSTOM CSS ====================
def inject_css():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    .stApp { font-family: 'Inter', sans-serif; }
    #MainMenu, footer, header { visibility: hidden; }

    .hero-title {
        font-size: 2.6rem; font-weight: 800; text-align: center; margin-bottom: .3rem;
        background: linear-gradient(135deg, #14b8a6 0%, #8b5cf6 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        font-size: 1.1rem; color: #94a3b8; text-align: center;
        margin-bottom: 2.5rem; font-weight: 300;
    }
    .section-title {
        font-size: 1.6rem; font-weight: 700; text-align: center;
        color: #e2e8f0; margin-bottom: .3rem;
    }
    .section-sub {
        font-size: .95rem; color: #94a3b8; text-align: center; margin-bottom: 1.5rem;
    }
    .divider {
        height: 1px; margin: 1.5rem 0;
        background: linear-gradient(90deg, transparent, rgba(20,184,166,.35), transparent);
    }
    .glass-card {
        background: linear-gradient(145deg, rgba(26,26,46,.85), rgba(26,26,46,.45));
        border: 1px solid rgba(255,255,255,.07); border-radius: 18px;
        padding: 1.8rem 2rem; margin: .8rem 0;
        box-shadow: 0 6px 28px rgba(0,0,0,.25);
    }
    .q-number {
        font-size: .82rem; color: #14b8a6; font-weight: 700;
        text-transform: uppercase; letter-spacing: 2px; margin-bottom: .4rem;
    }
    .q-text {
        font-size: 1.2rem; font-weight: 600; color: #e2e8f0;
        line-height: 1.55; margin-bottom: .5rem;
    }
    .prog-bg {
        background: rgba(255,255,255,.06); border-radius: 10px;
        height: 7px; overflow: hidden; margin-bottom: 1.5rem;
    }
    .prog-fill {
        height: 100%; border-radius: 10px;
        background: linear-gradient(90deg, #14b8a6, #8b5cf6);
        transition: width .4s ease;
    }
    .prog-label {
        font-size: .82rem; color: #94a3b8; margin-bottom: .4rem;
        display: flex; justify-content: space-between;
    }
    .score-big {
        font-size: 4rem; font-weight: 800; text-align: center;
        background: linear-gradient(135deg, #14b8a6, #22c55e);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        line-height: 1;
    }
    .score-caption { font-size: .95rem; color: #94a3b8; text-align: center; margin-top: .3rem; }
    .state-badge {
        display: inline-block; width: 100%; text-align: center; margin: .8rem 0;
        background: linear-gradient(135deg, rgba(139,92,246,.15), rgba(20,184,166,.15));
        border: 1px solid rgba(139,92,246,.25); border-radius: 14px;
        padding: .8rem 1.2rem; font-size: 1.05rem; font-weight: 600; color: #c4b5fd;
    }
    .info-row {
        display: flex; justify-content: space-between;
        padding: .55rem 0; border-bottom: 1px solid rgba(255,255,255,.05);
    }
    .info-label { color: #94a3b8; font-size: .88rem; }
    .info-value { color: #e2e8f0; font-weight: 500; font-size: .88rem; }
    .stButton > button {
        border-radius: 12px !important; font-weight: 600 !important;
        font-family: 'Inter', sans-serif !important;
        transition: all .25s ease !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 4px 16px rgba(20,184,166,.25) !important;
    }
    .stDownloadButton > button {
        border-radius: 12px !important; font-weight: 600 !important;
        width: 100% !important;
    }
    .stRadio > div { gap: .35rem; }
    </style>
    """, unsafe_allow_html=True)


inject_css()


# ==================== SESSION STATE ====================
def init_session_state():
    defaults = {
        "page": "menu",
        "questions": [],
        "current_question": 0,
        "answers": {},
        "user_data": {},
        "survey_id": "",
        "show_confirm_leave": False,
        "custom_questions_loaded": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


init_session_state()


# ==================== HELPERS ====================
def navigate(page: str):
    st.session_state.page = page
    st.rerun()


def reset_survey():
    st.session_state.page = "menu"
    st.session_state.current_question = 0
    st.session_state.answers = {}
    st.session_state.user_data = {}
    st.session_state.survey_id = ""
    st.session_state.show_confirm_leave = False
    st.rerun()


# ==================== VALIDATION ====================
def validate_name(name: str) -> bool:
    if not name.strip():
        return False
    return bool(re.match(r"^[a-zA-Z\s'\-]+$", name))


def validate_date_of_birth(dob: str) -> bool:
    try:
        birth = datetime.strptime(dob, "%Y-%m-%d")
        today = datetime.now()
        age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
        return age in VALID_AGE_RANGE
    except ValueError:
        return False


def validate_student_id(sid: str) -> bool:
    return sid.isdigit() and len(sid) >= 5


def interpret_score(score: int) -> str:
    for state, (lo, hi) in PSYCHOLOGICAL_STATES.items():
        if lo <= score <= hi:
            return state
    return "Unknown State"


# ==================== FILE GENERATION ====================
def build_results_data() -> dict:
    answers_list = []
    for i in range(len(st.session_state.questions)):
        ans = st.session_state.answers.get(i)
        answers_list.append(ans["answer"] if ans else "Not answered")

    total = sum(a["score"] for a in st.session_state.answers.values())
    max_possible = sum(
        max(s for _, s in q["options"]) for q in st.session_state.questions
    )
    normalized = round((total / max_possible) * 100) if max_possible > 0 else 0

    return {
        "given_name": st.session_state.user_data.get("given_name", ""),
        "surname": st.session_state.user_data.get("surname", ""),
        "date_of_birth": st.session_state.user_data.get("date_of_birth", ""),
        "student_id": st.session_state.user_data.get("student_id", ""),
        "total_score": normalized,
        "psychological_state": interpret_score(normalized),
        "answers": answers_list,
        "version": VERSION_FLOAT,
        "date_completed": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def to_json(data: dict) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


def to_csv(data: dict) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Field", "Value"])
    for k, v in data.items():
        if k == "answers":
            for i, a in enumerate(v, 1):
                w.writerow([f"Question {i}", a])
        else:
            w.writerow([k, v])
    return buf.getvalue()


def to_txt(data: dict) -> str:
    lines = ["=" * 60, "PROCRASTINATION AND STUDY MOTIVATION SURVEY RESULTS", "=" * 60, ""]
    for k, v in data.items():
        if k == "answers":
            lines += ["ANSWERS:", "-" * 40]
            for i, a in enumerate(v, 1):
                lines.append(f"Q{i}: {a}")
        else:
            lines.append(f"{k.upper()}: {v}")
    lines += ["", "=" * 60]
    return "\n".join(lines)


# ==================== FILE LOADING ====================
def parse_results_file(uploaded) -> dict:
    try:
        ext = uploaded.name.rsplit(".", 1)[-1].lower()
        text = uploaded.read().decode("utf-8")
        if ext == "json":
            return json.loads(text)
        elif ext == "csv":
            data, answers = {}, []
            rdr = csv.reader(io.StringIO(text))
            next(rdr)
            for row in rdr:
                if len(row) >= 2:
                    if row[0].startswith("Question"):
                        answers.append(row[1])
                    else:
                        data[row[0]] = row[1]
            data["answers"] = answers
            return data
        elif ext == "txt":
            return {"content": text}
        return {"content": text}
    except Exception as e:
        st.error(f"Failed to parse file: {e}")
        return {}


def parse_questions_file(uploaded) -> list:
    try:
        text = uploaded.read().decode("utf-8")
        return json.loads(text).get("questions", [])
    except Exception as e:
        st.error(f"Failed to load questions: {e}")
        return []


# ==================== DEFAULT QUESTIONS ====================
def get_default_questions() -> list:
    return [
        {"question": "How often do you delay starting assignments until the last minute?",
         "options": [("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "How frequently do you get distracted (phone, social media) while studying?",
         "options": [("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "Do you postpone difficult tasks even when they are important?",
         "options": [("Disagree", 1), ("Neutral", 2), ("Agree", 3), ("Strongly agree", 4)]},
        {"question": "How often do you underestimate how long tasks will take?",
         "options": [("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "Do you rush assignments close to deadlines instead of working gradually?",
         "options": [("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "How motivated do you feel to study regularly?",
         "options": [("Very motivated", 0), ("Motivated", 1), ("Neutral", 2),
                     ("Unmotivated", 3), ("Very unmotivated", 4)]},
        {"question": "How often do you set clear academic goals?",
         "options": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]},
        {"question": "Do you feel interested in the subjects you study?",
         "options": [("Strongly agree", 0), ("Agree", 1), ("Neutral", 2),
                     ("Disagree", 3), ("Strongly disagree", 4)]},
        {"question": "How often do you feel satisfied after completing study tasks?",
         "options": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]},
        {"question": "How often do you give up when studying becomes difficult?",
         "options": [("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "How often do you feel overwhelmed by your academic workload?",
         "options": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "How often do you feel anxious about deadlines?",
         "options": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "Do you believe you can manage your study time effectively?",
         "options": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]},
        {"question": "How often do you feel guilty after procrastinating?",
         "options": [("Never", 0), ("Rarely", 1), ("Sometimes", 2), ("Often", 3), ("Always", 4)]},
        {"question": "How consistent are your study habits?",
         "options": [("Very consistent", 0), ("Fairly consistent", 1), ("Sometimes inconsistent", 2),
                     ("Often inconsistent", 3), ("Very inconsistent", 4)]},
    ]


# ══════════════════════════════════════════════════════════
# PAGE: MAIN MENU
# ══════════════════════════════════════════════════════════
def render_menu():
    st.markdown("")  # spacing
    st.markdown('<div class="hero-title">🧠 Psychological Survey System</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Procrastination &amp; Study Motivation Assessment</div>',
                unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2.2, 1])
    with col:
        if st.button("📝  Start New Questionnaire", use_container_width=True, type="primary"):
            navigate("info_form")

        st.markdown("")  # small gap

        # ── Load existing results ──
        with st.expander("📂  Load Existing Results"):
            up = st.file_uploader("Upload a results file", type=["json", "csv", "txt"],
                                  key="load_results_up", label_visibility="collapsed")
            if up:
                data = parse_results_file(up)
                if data:
                    st.session_state.loaded_results = data
                    navigate("loaded_results")

        # ── Load questions from file ──
        with st.expander("📥  Load Questions from File"):
            up2 = st.file_uploader("Upload questions JSON", type=["json"],
                                   key="load_q_up", label_visibility="collapsed")
            if up2:
                qs = parse_questions_file(up2)
                if qs:
                    st.session_state.questions = qs
                    st.session_state.custom_questions_loaded = True
                    st.success(f"✅ Loaded {len(qs)} questions! Start a new questionnaire to use them.")

        # ── Save questions template ──
        with st.expander("💾  Save Questions Template"):
            template = {
                "questions": get_default_questions(),
                "metadata": {
                    "version": VERSION_FLOAT,
                    "total_questions": len(get_default_questions()),
                    "created_date": datetime.now().strftime("%Y-%m-%d"),
                },
            }
            st.download_button(
                "⬇️  Download Template JSON",
                data=json.dumps(template, indent=2, ensure_ascii=False),
                file_name="questions_template.json",
                mime="application/json",
                use_container_width=True,
            )

    # Footer
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<p style="text-align:center;color:#64748b;font-size:.78rem;">Version {VERSION_FLOAT} · '
        f'Built with Streamlit</p>',
        unsafe_allow_html=True,
    )


# ══════════════════════════════════════════════════════════
# PAGE: INFO FORM
# ══════════════════════════════════════════════════════════
def render_info_form():
    st.markdown('<div class="section-title">Participant Information</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">Please fill in your details to begin the survey</div>',
                unsafe_allow_html=True)

    # Load defaults if not loaded
    if not st.session_state.questions:
        st.session_state.questions = get_default_questions()

    with st.container():
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        given = st.text_input("Given Name", key="inp_given", placeholder="e.g. John")
        surname = st.text_input("Surname", key="inp_surname", placeholder="e.g. Smith")
        dob = st.text_input("Date of Birth (YYYY-MM-DD)", key="inp_dob", placeholder="e.g. 2002-05-14")
        sid = st.text_input("Student ID (min 5 digits)", key="inp_sid", placeholder="e.g. 12345")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("")

    c1, c2 = st.columns(2)
    with c1:
        if st.button("← Back to Menu", use_container_width=True):
            navigate("menu")
    with c2:
        if st.button("Start Survey →", use_container_width=True, type="primary"):
            # Validate
            errors = []
            if not validate_name(given):
                errors.append("**Given Name** — letters, hyphens, apostrophes only")
            if not validate_name(surname):
                errors.append("**Surname** — letters, hyphens, apostrophes only")
            if not validate_date_of_birth(dob):
                errors.append("**Date of Birth** — YYYY-MM-DD format, age 16-100")
            if not validate_student_id(sid):
                errors.append("**Student ID** — at least 5 digits")

            if errors:
                for e in errors:
                    st.error(e)
            else:
                st.session_state.user_data = {
                    "given_name": given.strip(),
                    "surname": surname.strip(),
                    "date_of_birth": dob.strip(),
                    "student_id": sid.strip(),
                    "version": VERSION_FLOAT,
                }
                st.session_state.current_question = 0
                st.session_state.answers = {}
                st.session_state.survey_id = str(uuid.uuid4())[:8]
                st.session_state.show_confirm_leave = False
                navigate("survey")


# ══════════════════════════════════════════════════════════
# PAGE: SURVEY QUESTIONS
# ══════════════════════════════════════════════════════════
def render_survey():
    q_idx = st.session_state.current_question
    questions = st.session_state.questions
    total_q = len(questions)

    if q_idx >= total_q:
        navigate("results")
        return

    q = questions[q_idx]
    progress = (q_idx + 1) / total_q

    # ── Progress ──
    st.markdown(
        f'<div class="prog-label"><span>Question {q_idx + 1} of {total_q}</span>'
        f'<span>{int(progress * 100)}%</span></div>'
        f'<div class="prog-bg"><div class="prog-fill" style="width:{progress * 100}%"></div></div>',
        unsafe_allow_html=True,
    )

    # ── Question card ──
    st.markdown(f'<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(f'<div class="q-number">Question {q_idx + 1}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="q-text">{q["question"]}</div>', unsafe_allow_html=True)

    option_labels = [opt[0] for opt in q["options"]]
    prev_idx = None
    if q_idx in st.session_state.answers:
        prev_idx = st.session_state.answers[q_idx]["selected_idx"]

    selected = st.radio(
        "Choose your answer",
        options=option_labels,
        index=prev_idx,
        key=f"radio_{st.session_state.survey_id}_{q_idx}",
        label_visibility="collapsed",
    )
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Confirm-leave warning ──
    if st.session_state.show_confirm_leave:
        st.warning("⚠️ Your survey progress will be lost. Are you sure?")
        lc, rc = st.columns(2)
        with lc:
            if st.button("Cancel", use_container_width=True, key="cancel_leave"):
                st.session_state.show_confirm_leave = False
                st.rerun()
        with rc:
            if st.button("Yes, leave", use_container_width=True, type="primary", key="confirm_leave"):
                reset_survey()
        return

    # ── Navigation buttons ──
    cols = st.columns([1, 1, 1])

    with cols[0]:
        if st.button("⬅️ Previous", use_container_width=True,
                      disabled=(q_idx == 0), key="btn_prev"):
            # Save current selection before going back (if answered)
            if selected is not None:
                sel_idx = option_labels.index(selected)
                st.session_state.answers[q_idx] = {
                    "question": q["question"],
                    "answer": selected,
                    "score": q["options"][sel_idx][1],
                    "selected_idx": sel_idx,
                }
            st.session_state.current_question -= 1
            st.rerun()

    with cols[1]:
        if st.button("🏠 Menu", use_container_width=True, key="btn_menu"):
            st.session_state.show_confirm_leave = True
            st.rerun()

    with cols[2]:
        is_last = q_idx == total_q - 1
        label = "✅ Finish" if is_last else "Next ➡️"
        if st.button(label, use_container_width=True, type="primary", key="btn_next"):
            if selected is None:
                st.warning("Please select an answer before continuing.")
            else:
                sel_idx = option_labels.index(selected)
                st.session_state.answers[q_idx] = {
                    "question": q["question"],
                    "answer": selected,
                    "score": q["options"][sel_idx][1],
                    "selected_idx": sel_idx,
                }
                st.session_state.current_question += 1
                st.rerun()


# ══════════════════════════════════════════════════════════
# PAGE: RESULTS
# ══════════════════════════════════════════════════════════
def render_results():
    data = build_results_data()
    score = data["total_score"]
    state = data["psychological_state"]

    st.markdown("")
    st.markdown('<div class="section-title">🎉 Survey Completed!</div>', unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── Score card ──
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="info-row"><span class="info-label">Name</span>'
        f'<span class="info-value">{data["given_name"]} {data["surname"]}</span></div>'
        f'<div class="info-row"><span class="info-label">Student ID</span>'
        f'<span class="info-value">{data["student_id"]}</span></div>'
        f'<div class="info-row"><span class="info-label">Date of Birth</span>'
        f'<span class="info-value">{data["date_of_birth"]}</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="score-big">{score}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="score-caption">out of {MAX_SCORE}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="state-badge">{state}</div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Answer breakdown ──
    with st.expander("📋 View All Answers"):
        for i, q in enumerate(st.session_state.questions):
            ans = st.session_state.answers.get(i)
            ans_text = ans["answer"] if ans else "Not answered"
            ans_score = ans["score"] if ans else 0
            st.markdown(
                f"**Q{i+1}.** {q['question']}  \n"
                f"&nbsp;&nbsp;&nbsp;&nbsp;→ *{ans_text}* (score: {ans_score})"
            )

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # ── Download buttons ──
    st.markdown('<div class="section-sub">Download your results</div>', unsafe_allow_html=True)
    sid = data["student_id"]
    c1, c2, c3 = st.columns(3)
    with c1:
        st.download_button(
            "💾 JSON", data=to_json(data),
            file_name=f"survey_results_{sid}.json",
            mime="application/json", use_container_width=True,
        )
    with c2:
        st.download_button(
            "📊 CSV", data=to_csv(data),
            file_name=f"survey_results_{sid}.csv",
            mime="text/csv", use_container_width=True,
        )
    with c3:
        st.download_button(
            "📄 TXT", data=to_txt(data),
            file_name=f"survey_results_{sid}.txt",
            mime="text/plain", use_container_width=True,
        )

    st.markdown("")
    if st.button("← Back to Main Menu", use_container_width=True):
        reset_survey()


# ══════════════════════════════════════════════════════════
# PAGE: LOADED RESULTS
# ══════════════════════════════════════════════════════════
def render_loaded_results():
    st.markdown('<div class="section-title">📂 Loaded Results</div>', unsafe_allow_html=True)
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    results = st.session_state.get("loaded_results", {})
    if not results:
        st.info("No results loaded.")
    else:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        for key, val in results.items():
            if key == "answers":
                st.markdown("**Answers:**")
                for i, a in enumerate(val, 1):
                    st.markdown(f"&nbsp;&nbsp;Q{i}: {a}")
            elif key == "content":
                st.text(val)
            else:
                st.markdown(
                    f'<div class="info-row"><span class="info-label">{key}</span>'
                    f'<span class="info-value">{val}</span></div>',
                    unsafe_allow_html=True,
                )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("")
    if st.button("← Back to Main Menu", use_container_width=True):
        navigate("menu")


# ══════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════
page = st.session_state.page
if page == "menu":
    render_menu()
elif page == "info_form":
    render_info_form()
elif page == "survey":
    render_survey()
elif page == "results":
    render_results()
elif page == "loaded_results":
    render_loaded_results()
else:
    render_menu()
