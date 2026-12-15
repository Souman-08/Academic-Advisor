import streamlit as st
from database.database import initialize_database
from database.models import get_or_create_default_student, get_student_subjects, update_student
from ai.career_advisor import get_all_career_profiles, analyze_career_readiness
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="Career Advisor & Roadmaps | AI Academic Advisor",
    page_icon="🎯",
    layout="wide"
)

st.title("🎯 Career Advisor & Skill Roadmaps (PDR Feature 5)")
st.write("Connects your academic coursework with tech career paths, required skills, and project portfolios (PDR Section 9 & 14).")

student = get_or_create_default_student()
student_id = student["id"]
s_dict = to_dict_item(student)
subjects = get_student_subjects(student_id)
all_careers = get_all_career_profiles()
career_names = list(all_careers.keys())

col_sel1, col_sel2 = st.columns(2)
with col_sel1:
    interests = st.text_input("Area of Interest", value=s_dict.get("interests") or "Artificial Intelligence")
with col_sel2:
    current_goal = s_dict.get("career_goal") or "AI/ML Engineer"
    selected_career = st.selectbox(
        "Target Career Goal",
        career_names,
        index=career_names.index(current_goal) if current_goal in career_names else 0
    )

if selected_career != current_goal or interests != s_dict.get("interests"):
    if st.button("💾 Save as Primary Career Pathway"):
        update_student(student_id, career_goal=selected_career, interests=interests)
        st.success(f"Updated primary goal to '{selected_career}'!")
        st.rerun()

readiness = analyze_career_readiness(
    {"career_goal": selected_career, "name": s_dict.get("name")},
    subjects
)

st.markdown("---")

# Career Header & Flowchart Banner
col_head, col_score = st.columns([3, 2])
with col_head:
    st.subheader(f"💼 Role: {readiness['career_goal']}")
    st.write(readiness["description"])
    # Visual roadmap sequence (PDR Section 9)
    st.markdown("##### 🚀 Progressive Learning Path:")
    st.info(f"**{readiness['visual_roadmap']}**")

with col_score:
    st.subheader("📊 Career Readiness Score")
    score = readiness["readiness_score"]
    st.metric("Academic Prerequisite Alignment", f"{score}%")
    st.progress(score / 100)
    if score >= 70:
        st.success("🟢 Strong foundation in core prerequisite coursework!")
    elif score >= 40:
        st.info("🔵 Moderate alignment. Focus on missing electives and practical projects.")
    else:
        st.warning("🟡 Foundation stage. Solidify core programming and mathematics.")

st.markdown("---")

# Prerequisites & Skills Grid
col_subjs, col_skills = st.columns(2)

with col_subjs:
    st.markdown("### 📚 Academic Alignment")
    st.markdown("##### ✅ Enrolled Prerequisite Subjects")
    if readiness["matched_subjects"]:
        for match in readiness["matched_subjects"]:
            icon = "🟢" if match["status"] == "Completed" else "🟠"
            st.write(f"{icon} **{match['name']}** — Score: `{match['marks']:.0f}%` *({match['status']})*")
    else:
        st.info("No prerequisite courses recorded yet.")

    if readiness["missing_subjects"]:
        st.markdown("##### 📌 Recommended Future Electives")
        for miss in readiness["missing_subjects"]:
            st.write(f"🔹 **{miss}**")

with col_skills:
    st.markdown("### 🛠️ Industry Skill Checklist (PDR Section 14)")
    st.markdown("##### ⚡ Next Critical Skills to Master:")
    for sk in readiness["next_skills"]:
        st.markdown(f"- 🚀 **{sk}**")

    st.markdown("##### 📋 Complete Skill Competencies:")
    st.caption(", ".join(readiness["all_core_skills"]))

st.markdown("---")

# 5-Phase Detailed Roadmap
st.subheader("🗺️ Step-by-Step Learning Roadmap")
for step in readiness["roadmap"]:
    with st.expander(f"📌 {step['phase']}", expanded=True):
        st.write(f"**Technologies & Concepts:**\n{step['skills']}")

st.markdown("---")

# Project Portfolio Recommendations
st.subheader("💻 Recommended Portfolio Projects (PDR Section 9)")
st.write("Demonstrate your skills with projects matched to your current academic stage:")

for proj in readiness["project_ideas"]:
    level_color = "🟢" if proj["level"] == "Beginner" else ("🔵" if proj["level"] == "Intermediate" else "🟣")
    with st.container():
        st.markdown(f"#### {level_color} **{proj['title']}** *({proj['level']})*")
        st.write(proj["desc"])
        st.markdown("<hr style='margin:4px 0px'>", unsafe_allow_html=True)
