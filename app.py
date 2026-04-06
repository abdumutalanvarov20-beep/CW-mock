import streamlit as st
import json
import csv
import os
from datetime import datetime
import io

# --------------------- CONFIGURATION ---------------------
st.set_page_config(page_title="Procrastination & Study Motivation Survey", layout="centered")
st.title("🧠 Psychological Survey System")
st.markdown("### Procrastination & Study Motivation Assessment")

# ==================== REQUIRED VARIABLE TYPES ====================
VERSION_FLOAT: float = 2.0
ALLOWED_EXTENSIONS: set = {".json", ".csv", ".txt"}
USED_FILES: set = set()
QUESTION_WEIGHTS: tuple = (0, 1, 2, 3, 4)
VALIDATION_ATTEMPTS: int = 3
MIN_SCORE: int = 0
MAX_SCORE: int = 100
SCORE_RANGES: frozenset = frozenset([(0, 25), (26, 50), (51, 75), (76, 90), (91, 100)])

# ==================== PSYCHOLOGICAL STATES ====================
PSYCHOLOGICAL_STATES: dict = {
    "High Motivation & Low Procrastination": (0, 25),
    "Moderate Motivation & Occasional Procrastination": (26, 50),
    "Mixed Motivation & Noticeable Procrastination": (51, 75),
    "Low Motivation & Frequent Procrastination": (76, 90),
    "Very Low Motivation & Severe Procrastination": (91, 100)
}


# ==================== DEFAULT QUESTIONS (your corrected version) ====================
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
         "options": [("Very motivated", 0), ("Motivated", 1), ("Neutral", 2), ("Unmotivated", 3),
                     ("Very unmotivated", 4)]},
        {"question": "How often do you set clear academic goals?",
         "options": [("Always", 0), ("Often", 1), ("Sometimes", 2), ("Rarely", 3), ("Never", 4)]},
        {"question": "Do you feel interested in the subjects you study?",
         "options": [("Strongly agree", 0), ("Agree", 1), ("Neutral", 2), ("Disagree", 3), ("Strongly disagree", 4)]},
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
                     ("Often inconsistent", 3), ("Very inconsistent", 4)]}
    ]


# ==================== VALIDATION FUNCTIONS ====================
def validate_name(name: str) -> bool:
    return bool(name.strip()) and all(c.isalpha() or c in " '-" for c in name.strip())


def validate_date_of_birth(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_student_id(sid: str) -> bool:
    return sid.isdigit() and len(sid) >= 5


def interpret_score(score: int) -> str:
    for state, (low, high) in PSYCHOLOGICAL_STATES.items():
        if low <= score <= high:
            return state
    return "Unknown State"


# ==================== FILE HELPERS ====================
def save_to_json(data: dict) -> bytes:
    return json.dumps(data, indent=2, ensure_ascii=False).encode('utf-8')


def save_to_csv(data: dict) -> bytes:
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Field", "Value"])
    for key, value in data.items():
        if key == "answers":
            for i, ans in enumerate(value, 1):
                writer.writerow([f"Question {i}", ans])
        else:
            writer.writerow([key, value])
    return output.getvalue().encode('utf-8')


def save_to_txt(data: dict) -> bytes:
    output = io.StringIO()
    output.write("=" * 60 + "\n")
    output.write("PROCRASTINATION AND STUDY MOTIVATION SURVEY RESULTS\n")
    output.write("=" * 60 + "\n\n")
    for key, value in data.items():
        if key == "answers":
            output.write("ANSWERS:\n")
            output.write("-" * 40 + "\n")
            for i, ans in enumerate(value, 1):
                output.write(f"Q{i}: {ans}\n")
        else:
            output.write(f"{key.upper()}: {value}\n")
    output.write("\n" + "=" * 60 + "\n")
    return output.getvalue().encode('utf-8')


def load_questions_from_json(uploaded_file) -> list:
    try:
        data = json.load(uploaded_file)
        return data.get("questions", [])
    except Exception:
        st.error("Failed to load questions from file.")
        return []


# ==================== MAIN APP ====================
if 'page' not in st.session_state:
    st.session_state.page = "menu"
if 'questions' not in st.session_state:
    st.session_state.questions = get_default_questions()
if 'current_question' not in st.session_state:
    st.session_state.current_question = 0
if 'total_score' not in st.session_state:
    st.session_state.total_score = 0
if 'answers' not in st.session_state:
    st.session_state.answers = []
if 'user_data' not in st.session_state:
    st.session_state.user_data = {}

# ---------------- MAIN MENU ----------------
if st.session_state.page == "menu":
    st.markdown("### Welcome to the Survey")

    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📝 Start New Questionnaire", use_container_width=True):
            st.session_state.page = "user_info"
            st.rerun()
    with col2:
        if st.button("📂 Load Existing Results", use_container_width=True):
            st.session_state.page = "load_results"
            st.rerun()
    with col3:
        if st.button("📥 Load Questions from File", use_container_width=True):
            st.session_state.page = "load_questions"
            st.rerun()

    if st.button("💾 Save Questions Template"):
        template = {"questions": get_default_questions(), "metadata": {
            "version": VERSION_FLOAT,
            "total_questions": len(get_default_questions()),
            "created_date": datetime.now().strftime("%Y-%m-%d")
        }}
        json_str = json.dumps(template, indent=2, ensure_ascii=False)
        st.download_button("Download Questions Template", json_str, "questions_template.json", "application/json")

# ---------------- USER INFORMATION ----------------
elif st.session_state.page == "user_info":
    st.subheader("Participant Information")

    name = st.text_input("Given Name")
    surname = st.text_input("Surname")
    dob = st.text_input("Date of Birth (YYYY-MM-DD)")
    sid = st.text_input("Student ID")

    if st.button("Start Survey →", type="primary"):
        # Validation with for + while loop
        fields = [
            (name, "Given Name", validate_name),
            (surname, "Surname", validate_name),
            (dob, "Date of Birth", validate_date_of_birth),
            (sid, "Student ID", validate_student_id)
        ]

        attempts = 0
        while attempts < VALIDATION_ATTEMPTS:
            errors = [field for value, field, validator in fields if not validator(value)]

            if not errors:
                break

            attempts += 1
            if attempts < VALIDATION_ATTEMPTS:
                st.warning(
                    f"Validation failed (Attempt {attempts}/{VALIDATION_ATTEMPTS}). Please correct the highlighted fields.")
            else:
                st.error("Too many failed attempts. Please try again from the menu.")
                st.session_state.page = "menu"
                st.rerun()

        if not errors:
            st.session_state.user_data = {
                "given_name": name.strip(),
                "surname": surname.strip(),
                "date_of_birth": dob.strip(),
                "student_id": sid.strip(),
                "version": VERSION_FLOAT
            }
            st.session_state.current_question = 0
            st.session_state.total_score = 0
            st.session_state.answers = []
            st.session_state.page = "survey"
            st.rerun()

    if st.button("← Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()

# ---------------- SURVEY (One Question at a Time) ----------------
elif st.session_state.page == "survey":
    if st.session_state.current_question >= len(st.session_state.questions):
        st.session_state.page = "results"
        st.rerun()

    q = st.session_state.questions[st.session_state.current_question]

    progress = (st.session_state.current_question + 1) / len(st.session_state.questions)
    st.progress(progress)
    st.markdown(f"**Question {st.session_state.current_question + 1} of {len(st.session_state.questions)}**")

    st.subheader(q["question"])

    # Radio buttons (options)
    selected_label = st.radio(
        "Choose your answer:",
        options=[opt[0] for opt in q["options"]],
        key=f"q_{st.session_state.current_question}"
    )

    col1, col2 = st.columns(2)
    with col1:
        if st.button("← Previous", disabled=(st.session_state.current_question == 0)):
            st.session_state.current_question -= 1
            st.rerun()
    with col2:
        next_text = "Finish Survey" if st.session_state.current_question == len(
            st.session_state.questions) - 1 else "Next Question →"
        if st.button(next_text, type="primary"):
            # Find score for selected option
            score = next(s for label, s in q["options"] if label == selected_label)
            st.session_state.answers.append({
                "question": q["question"],
                "answer": selected_label,
                "score": score
            })
            st.session_state.total_score += score
            st.session_state.current_question += 1
            st.rerun()

    if st.button("← Back to Menu (Lose Progress)"):
        if st.checkbox("I understand my progress will be lost"):
            st.session_state.page = "menu"
            st.rerun()

# ---------------- RESULTS ----------------
elif st.session_state.page == "results":
    normalized_score = round((st.session_state.total_score / 60) * 100)
    psych_state = interpret_score(normalized_score)

    st.success("🎉 Survey Completed!")
    st.metric("Total Score", f"{normalized_score} / 100")
    st.markdown(f"### Psychological State: **{psych_state}**")

    # Prepare data for saving
    result_data = {
        "given_name": st.session_state.user_data["given_name"],
        "surname": st.session_state.user_data["surname"],
        "date_of_birth": st.session_state.user_data["date_of_birth"],
        "student_id": st.session_state.user_data["student_id"],
        "total_score": normalized_score,
        "psychological_state": psych_state,
        "answers": [ans["answer"] for ans in st.session_state.answers],
        "version": VERSION_FLOAT
    }

    st.subheader("Save Your Results")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.download_button(
            "💾 Download as JSON",
            data=save_to_json(result_data),
            file_name=f"survey_results_{st.session_state.user_data['student_id']}.json",
            mime="application/json"
        )
    with col2:
        st.download_button(
            "📊 Download as CSV",
            data=save_to_csv(result_data),
            file_name=f"survey_results_{st.session_state.user_data['student_id']}.csv",
            mime="text/csv"
        )
    with col3:
        st.download_button(
            "📄 Download as TXT",
            data=save_to_txt(result_data),
            file_name=f"survey_results_{st.session_state.user_data['student_id']}.txt",
            mime="text/plain"
        )

    if st.button("← Back to Main Menu"):
        st.session_state.page = "menu"
        st.rerun()


# ---------------- LOAD EXISTING RESULTS ----------------
elif st.session_state.page == "load_results":
    st.subheader("📂 Load Existing Results")
    st.caption("Upload your result file (JSON/CSV/TXT)")

    uploaded_file = st.file_uploader(
        "Upload your result file", 
        type=["json", "csv", "txt"],
        help="JSON, CSV, or TXT files are supported"
    )
    
    if uploaded_file:
        try:
            file_ext = uploaded_file.name.split('.')[-1].lower()
            
            if file_ext == "json":
                data = json.load(uploaded_file)
                st.success("✅ File loaded successfully!")
                st.json(data)                    # Nice formatted view for JSON
                
            elif file_ext == "csv":
                st.success("✅ File loaded successfully!")
                st.dataframe(
                    pd.read_csv(uploaded_file),   # Requires pandas
                    use_container_width=True
                )
                
            else:  # txt
                content = uploaded_file.getvalue().decode("utf-8")
                st.success("✅ File loaded successfully!")
                st.text_area("File Content", content, height=500)

        except Exception as e:
            st.error(f"Error loading file: {str(e)}")

    if st.button("← Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()

# ---------------- LOAD QUESTIONS FROM FILE ----------------
elif st.session_state.page == "load_questions":
    st.subheader("Load Questions from External File")
    uploaded = st.file_uploader("Upload questions JSON file", type=["json"])

    if uploaded:
        new_questions = load_questions_from_json(uploaded)
        if new_questions:
            st.session_state.questions = new_questions
            st.success(f"Loaded {len(new_questions)} questions successfully!")
            if st.button("Go to User Information"):
                st.session_state.page = "user_info"
                st.rerun()

    if st.button("← Back to Menu"):
        st.session_state.page = "menu"
        st.rerun()

# Footer
st.caption("Made for educational purposes • Version " + str(VERSION_FLOAT))
