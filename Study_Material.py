import streamlit as st
from database.database import initialize_database
from database.models import get_or_create_default_student, get_student_subjects
from ai.study_material import generate_study_material_ai
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="AI Study Notes & Mini-Quiz | AI Academic Advisor",
    page_icon="📖",
    layout="wide"
)

st.title("📖 AI Study Material & Mini-Quiz Generator")
st.write("Generate high-yield concept summaries, core formulas, practice problems, and interactive 4-question quizzes.")

student = get_or_create_default_student()
student_id = student["id"]
subjects = get_student_subjects(student_id)
subject_names = [s["name"] for s in subjects] if subjects else ["Operating Systems", "Data Structures", "Computer Networks"]

col_input1, col_input2, col_input3 = st.columns([2, 2, 1])

with col_input1:
    selected_subj = st.selectbox("Select Subject", subject_names)
with col_input2:
    custom_topic = st.text_input("Specific Topic / Concept (Optional)", placeholder="e.g. CPU Scheduling & Mutex")
with col_input3:
    difficulty = st.selectbox("Difficulty Level", ["Easy", "Medium", "Hard"], index=1)

if st.button("✨ Generate Concept Notes & Quiz", use_container_width=True, type="primary"):
    with st.spinner("AI is synthesizing notes, formulas, and quiz questions..."):
        materials = generate_study_material_ai(selected_subj, custom_topic.strip() or None, difficulty)
        st.session_state.study_materials = materials
        st.session_state.quiz_submitted = False

if "study_materials" in st.session_state:
    data = st.session_state.study_materials
    
    tab_notes, tab_practice, tab_quiz = st.tabs(["📚 Concept Notes & Formulas", "💡 Practice Problems", "📝 Interactive Mini-Quiz"])

    with tab_notes:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown(data.get("quick_notes", ""))
        with c2:
            st.markdown(data.get("key_formulas", ""))

    with tab_practice:
        st.subheader("💡 Practice Problems with Step-by-Step Solutions")
        for idx, p in enumerate(data.get("practice_problems", []), 1):
            with st.expander(f"📌 Problem {idx}: {p['question']}", expanded=True):
                st.info(f"💡 **Hint:** {p.get('hint', '')}")
                st.markdown(f"**Step-by-Step Solution:**\n\n{p.get('answer', '')}")

    with tab_quiz:
        st.subheader("📝 Interactive 4-Question Mini-Quiz")
        quiz_list = data.get("mini_quiz", [])
        
        user_answers = {}
        for q in quiz_list:
            st.markdown(f"#### {q['id']}. {q['question']}")
            ans = st.radio(
                "Choose an answer:",
                q["options"],
                key=f"quiz_opt_{q['id']}",
                label_visibility="collapsed"
            )
            user_answers[q["id"]] = ans
            st.markdown("<hr style='margin:4px 0px'>", unsafe_allow_html=True)

        if st.button("✅ Submit Quiz & Evaluate Score", use_container_width=True, type="primary"):
            st.session_state.quiz_submitted = True

        if st.session_state.get("quiz_submitted"):
            score = 0
            for q in quiz_list:
                correct_ans = q["options"][q["correct_index"]]
                user_choice = user_answers.get(q["id"])
                if user_choice == correct_ans:
                    score += 1
                    st.success(f"**Question {q['id']}: Correct!** ✅\n\n{q['explanation']}")
                else:
                    st.error(f"**Question {q['id']}: Incorrect.** ❌\n\nYour answer: `{user_choice}`\n\nCorrect answer: `{correct_ans}`\n\n**Explanation:** {q['explanation']}")

            total = len(quiz_list)
            pct = (score / total) * 100 if total > 0 else 0
            st.metric("Final Quiz Score", f"{score} / {total} ({pct:.0f}%)")
