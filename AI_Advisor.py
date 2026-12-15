import streamlit as st
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    get_student_subjects,
    get_student_tasks
)
from academic.performance import get_performance_summary
from ai.advisor import ask_ai_advisor
from ai.prompts import get_quick_prompts
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="AI Academic Advisor Chat | AI Academic Advisor",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Academic Advisor (PDR Feature 3)")
st.write("Context-aware academic counselor tailored to your degree, grades, weak subjects, and career goals (PDR Section 7 & 15).")

student = get_or_create_default_student()
student_id = student["id"]
s_dict = to_dict_item(student)
subjects = get_student_subjects(student_id)
tasks = get_student_tasks(student_id)
summary = get_performance_summary(subjects)

# Sidebar with Student Context (PDR Section 7 Architecture)
with st.sidebar:
    st.markdown("### 🎓 Student Context Snapshot (PDR Section 7)")
    st.markdown(f"**Student:** {s_dict.get('name')}")
    st.markdown(f"**Degree:** {s_dict.get('degree', 'B.Tech')} {s_dict.get('branch', 'CSE')}")
    st.markdown(f"**Standing:** Semester {s_dict.get('semester', 4)} (Year {s_dict.get('year', 2)})")
    st.markdown(f"**Career Goal:** 🎯 {s_dict.get('career_goal', 'AI/ML Engineer')}")
    st.markdown(f"**Available Time:** ⏱️ {float(s_dict.get('study_hours', 3.0)):.1f} hours/day")
    st.markdown("---")
    st.markdown(f"**Overall Average:** `{summary['average']:.1f}%`")
    if summary["strongest"]:
        st.markdown(f"**🟢 Strong Subject:** {summary['strongest']['name']} ({summary['strongest']['marks']:.0f}%)")
    if summary["weakest"]:
        st.markdown(f"**🔴 Weak Subject:** {summary['weakest']['name']} ({summary['weakest']['marks']:.0f}%)")

    pending_tasks = [t for t in tasks if t["status"] != "Completed"]
    st.markdown(f"**Active Deadlines:** 📌 {len(pending_tasks)} tasks")
    st.markdown("---")

    if st.button("🧹 Clear Chat History", use_container_width=True):
        st.session_state.chat_messages = []
        st.rerun()

# Initialize chat history
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": f"Hello {s_dict.get('name', 'Student')}! 👋 I am your AI Academic Advisor. I am currently aware of your academic performance in **{s_dict.get('degree', 'B.Tech')} {s_dict.get('branch', 'CSE')} (Semester {s_dict.get('semester', 4)})**, your strong area (**{summary['strongest']['name'] if summary['strongest'] else 'DSA'}**), and your improvement priority (**{summary['weakest']['name'] if summary['weakest'] else 'Operating Systems'}**).\n\nHow can I help you plan your studies or prepare for your career today?"
        }
    ]

# Quick Prompt Buttons from PDR Section 7
st.markdown("##### ⚡ Common Academic Questions (PDR Section 7):")
prompts_list = get_quick_prompts()
col1, col2, col3 = st.columns(3)
col4, col5, col6 = st.columns(3)

selected_prompt = None

with col1:
    if st.button(prompts_list[0], use_container_width=True):
        selected_prompt = "What should I study today?"
with col2:
    if st.button(prompts_list[1], use_container_width=True):
        selected_prompt = "How can I improve my OS marks?"
with col3:
    if st.button(prompts_list[2], use_container_width=True):
        selected_prompt = "Should I learn Python or Java first?"
with col4:
    if st.button(prompts_list[3], use_container_width=True):
        selected_prompt = "What skills do I need for AI/ML?"
with col5:
    if st.button(prompts_list[4], use_container_width=True):
        selected_prompt = "How should I prepare for my semester exams?"
with col6:
    if st.button(prompts_list[5], use_container_width=True):
        selected_prompt = "I have 3 hours today. What should I study?"

# Display Chat Stream
for msg in st.session_state.chat_messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

user_input = st.chat_input("Ask your AI Academic Advisor a question...")

active_prompt = selected_prompt or user_input

if active_prompt:
    st.session_state.chat_messages.append({
        "role": "user",
        "content": active_prompt
    })

    with st.chat_message("user"):
        st.markdown(active_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing your academic context and generating personalized guidance..."):
            response = ask_ai_advisor(
                active_prompt,
                student,
                subjects,
                tasks,
                chat_history=st.session_state.chat_messages[:-1]
            )
            st.markdown(response)

    st.session_state.chat_messages.append({
        "role": "assistant",
        "content": response
    })