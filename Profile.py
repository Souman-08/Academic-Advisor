import streamlit as st
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    update_student,
    get_student_subjects
)
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="Student Profile & Preferences | AI Academic Advisor",
    page_icon="👤",
    layout="wide"
)

st.title("👤 Student Profile & Learning Preferences")
st.write("Configure your academic background, career goal, study budget, and learning preferences to personalize all AI recommendations.")

student = get_or_create_default_student()
student_id = student["id"]
s_dict = to_dict_item(student)
subjects = get_student_subjects(student_id)

col_left, col_right = st.columns([2, 1])

with col_left:
    st.subheader("📝 Academic Profile Details")
    with st.form("profile_form"):
        st.markdown("##### 👤 Personal Information")
        col_p1, col_p2, col_p3 = st.columns([2, 1, 2])
        with col_p1:
            name = st.text_input("Full Name", value=s_dict.get("name") or "Alex Sharma")
        with col_p2:
            age = st.number_input("Age", min_value=15, max_value=80, value=int(s_dict.get("age") or 20), step=1)
        with col_p3:
            college = st.text_input("College / University", value=s_dict.get("college") or "National Institute of Engineering")

        st.markdown("##### 🎓 Degree & Semester")
        col_a1, col_a2 = st.columns(2)
        with col_a1:
            degree_options = ["B.Tech", "BCA", "B.Sc", "Diploma", "B.E.", "M.Tech", "MCA", "Other Undergraduate"]
            curr_degree = s_dict.get("degree") or "B.Tech"
            deg_idx = degree_options.index(curr_degree) if curr_degree in degree_options else 0
            degree = st.selectbox("Course / Degree", degree_options, index=deg_idx)
        with col_a2:
            branch = st.text_input("Branch / Specialization", value=s_dict.get("branch") or "CSE")

        col_y1, col_y2 = st.columns(2)
        with col_y1:
            year = st.number_input("Current Year", min_value=1, max_value=6, value=int(s_dict.get("year") or 2), step=1)
        with col_y2:
            semester = st.number_input("Current Semester", min_value=1, max_value=12, value=int(s_dict.get("semester") or 4), step=1)

        st.markdown("##### 🎯 Career Goal & Study Budget")
        col_g1, col_g2 = st.columns(2)
        with col_g1:
            career_options = [
                "AI/ML Engineer",
                "Software Developer",
                "Data Analyst",
                "Cloud & DevOps Engineer",
                "Cybersecurity Specialist",
                "Full Stack Web Developer"
            ]
            current_goal = s_dict.get("career_goal") or "AI/ML Engineer"
            career_idx = career_options.index(current_goal) if current_goal in career_options else 0
            career_goal = st.selectbox("Career Goal", career_options, index=career_idx)
        with col_g2:
            study_hours = st.number_input(
                "Daily Available Study Time (Hours)",
                min_value=0.5,
                max_value=16.0,
                value=float(s_dict.get("study_hours") or 3.0),
                step=0.5,
                help="Available hours per day for self-study and revision."
            )

        st.markdown("##### 🧠 Learning Style & Time Optimization (Upgrade #12)")
        col_ls1, col_ls2 = st.columns(2)
        with col_ls1:
            ls_options = ["Practice-based", "Visual", "Reading/Writing", "Auditory"]
            cur_ls = s_dict.get("learning_style") or "Practice-based"
            ls_idx = ls_options.index(cur_ls) if cur_ls in ls_options else 0
            learning_style = st.selectbox("Preferred Learning Style", ls_options, index=ls_idx)
        with col_ls2:
            pt_options = ["Evening", "Morning", "Afternoon", "Late Night"]
            cur_pt = s_dict.get("preferred_time") or "Evening"
            pt_idx = pt_options.index(cur_pt) if cur_pt in pt_options else 0
            preferred_time = st.selectbox("Peak Productivity Study Time", pt_options, index=pt_idx)

        interests = st.text_input(
            "Interests & Technical Passions",
            value=s_dict.get("interests") or "Artificial Intelligence, Data Structures, Web Development",
            placeholder="e.g. Machine Learning, System Design, Algorithms"
        )

        submitted = st.form_submit_button("💾 Save Profile & Preferences", use_container_width=True, type="primary")

    if submitted:
        if not name.strip():
            st.error("Please enter your name.")
        else:
            updated = update_student(
                student_id,
                name=name.strip(),
                age=int(age),
                college=college.strip() or None,
                degree=degree,
                branch=branch.strip() or None,
                year=int(year),
                semester=int(semester),
                career_goal=career_goal,
                study_hours=float(study_hours),
                interests=interests.strip(),
                learning_style=learning_style,
                preferred_time=preferred_time
            )
            if updated:
                st.success("✅ Profile and learning preferences saved successfully!")
                st.rerun()
            else:
                st.info("No changes were made.")

with col_right:
    st.subheader("🎓 Active Profile Card")
    st.info(
        f"### **{s_dict.get('name', 'Student')}**\n"
        f"🏛️ **College:** {s_dict.get('college', 'University')}\n\n"
        f"🎓 **Degree:** {s_dict.get('degree', 'B.Tech')} ({s_dict.get('branch', 'CSE')})\n\n"
        f"📅 **Standing:** Year {s_dict.get('year', 2)}, Semester {s_dict.get('semester', 4)}\n\n"
        f"🎯 **Career Goal:** {s_dict.get('career_goal', 'AI/ML Engineer')}\n\n"
        f"⏱️ **Study Budget:** {float(s_dict.get('study_hours', 3.0)):.1f} hours/day\n\n"
        f"🧠 **Learning Style:** `{s_dict.get('learning_style', 'Practice-based')}`\n\n"
        f"⏰ **Optimal Study Window:** `{s_dict.get('preferred_time', 'Evening')}`\n\n"
        f"📚 **Enrolled Subjects:** {len(subjects)} courses\n\n"
        f"💡 **Interests:** {s_dict.get('interests', 'Technology')}"
    )

    st.markdown("---")
    st.markdown("#### 🚀 Quick Links")
    st.page_link("pages/Subjects.py", label="📚 Subjects & Marks", icon="📚")
    st.page_link("pages/Performance.py", label="📊 Performance & Simulator", icon="📊")
    st.page_link("pages/Study_Planner.py", label="📅 Study Planner & Timer", icon="📅")
    st.page_link("pages/Career.py", label="🎯 Career Roadmaps", icon="🎯")
    st.page_link("pages/AI_Advisor.py", label="🤖 Ask AI Advisor", icon="🤖")