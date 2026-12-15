import streamlit as st
from datetime import date
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    get_student_subjects,
    get_student_tasks,
    save_study_plan_entry,
    add_study_session,
    get_today_studied_minutes,
    get_study_streak_days
)
from academic.study_planner import generate_daily_plan, generate_weekly_rotation_plan
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="AI Study Planner & Timer | AI Academic Advisor",
    page_icon="📅",
    layout="wide"
)

st.title("📅 AI Study Planner & Live Study Timer")
st.write("Generates an optimized study schedule prioritizing: **Weakness (50%) + Exam Urgency (30%) + Course Credits (20%)**.")

student = get_or_create_default_student()
student_id = student["id"]
s_dict = to_dict_item(student)
subjects = get_student_subjects(student_id)
tasks = get_student_tasks(student_id)

if not subjects:
    st.warning("No subjects found in your profile.")
    st.info("Please navigate to 📚 **Subjects** to add your coursework and grades.")
    st.stop()

# Live Study Timer Widget (Upgrade #4)
st.subheader("⏱️ Live Study Timer & Session Logger")
with st.container():
    t_c1, t_c2, t_c3 = st.columns([2, 1, 1])
    subj_names = [s["name"] for s in subjects]
    
    with t_c1:
        log_subj = st.selectbox("Subject Studied", subj_names, key="timer_log_subj")
    with t_c2:
        log_mins = st.number_input("Session Duration (Minutes)", min_value=5, max_value=240, value=25, step=5)
    with t_c3:
        st.write("")
        st.write("")
        if st.button("✅ Log Study Session", use_container_width=True, type="primary"):
            add_study_session(student_id, log_subj, float(log_mins), notes="Completed focused study session")
            st.success(f"🎉 Logged {log_mins} mins for {log_subj}!")
            st.rerun()

    today_mins = get_today_studied_minutes(student_id)
    streak_days = get_study_streak_days(student_id)
    s_col1, s_col2 = st.columns(2)
    with s_col1:
        st.info(f"🔥 **Current Study Streak:** `{streak_days} days` in a row!")
    with s_col2:
        st.info(f"⏱️ **Today's Total Time:** `{today_mins} minutes` logged.")

st.markdown("---")

col_ctrl, col_plan = st.columns([1, 2])

with col_ctrl:
    st.subheader("⚙️ Planner Parameters")
    default_hours = float(s_dict.get("study_hours", 3.0) or 3.0)

    daily_hours = st.slider(
        "Available Daily Study Time (Hours)",
        min_value=0.5,
        max_value=12.0,
        value=default_hours,
        step=0.5,
        help="Adjust the total hours you have available to study today."
    )

    include_tasks = st.checkbox("Factor in active exams & assignment deadlines", value=True)
    active_tasks = tasks if include_tasks else []

    st.markdown("---")
    st.markdown("##### 🧮 Recommendation Formula:")
    st.code(
        "Priority = (Weakness * 0.5) + (Urgency * 0.3) + (Importance * 0.2)",
        language="python"
    )

    pending_count = len([t for t in tasks if t["status"] != "Completed"])
    if pending_count > 0:
        st.info(f"📌 **{pending_count} pending deadlines** factored in.")

with col_plan:
    tab_today, tab_multi_day = st.tabs(["📅 Today's Focus Schedule", "🗓️ Multi-Day Rotating Schedule"])

    with tab_today:
        st.subheader(f"📚 Today's Focus Allocation ({daily_hours:.1f} Hours Total)")
        plan = generate_daily_plan(subjects, daily_hours, active_tasks)

        if not plan:
            st.error("Unable to generate study plan.")
        else:
            for idx, item in enumerate(plan):
                rank_icon = "1️⃣" if idx == 0 else ("2️⃣" if idx == 1 else ("3️⃣" if idx == 2 else f"#{idx+1}"))
                prio_icon = "🔴" if item["marks"] < 60 else ("🟡" if item["marks"] < 75 else "🟢")
                with st.container():
                    c1, c2, c3 = st.columns([3, 2, 2])
                    with c1:
                        st.markdown(f"#### **{rank_icon} {item['subject']}**")
                        st.caption(f"Score: **{item['marks']:.0f}%** • {item['credits']} credits")
                    with c2:
                        st.markdown(f"⏱️ **{item['duration_formatted']}**")
                        st.caption(f"Priority Score: `{item['priority_score']:.1f}`")
                    with c3:
                        if item.get("urgent_task"):
                            st.warning(f"🚨 {item['urgent_task']}")
                        else:
                            st.write(f"{prio_icon} {item['priority']} Priority")

                    focus_reason = item.get("focus_reason") or item.get("activity")
                    st.info(f"💡 **Focus Rationale:** {focus_reason}")
                    st.markdown("<hr style='margin:4px 0px'>", unsafe_allow_html=True)

            col_b1, col_b2 = st.columns(2)
            with col_b1:
                if st.button("💾 Save Schedule in History", use_container_width=True):
                    today_str = date.today().isoformat()
                    for p in plan:
                        save_study_plan_entry(student_id, today_str, p["subject"], p["hours"], p["activity"])
                    st.success("Today's study plan saved in history!")
            with col_b2:
                st.page_link("pages/AI_Advisor.py", label="🤖 Ask AI Advisor for Topic Explanations", icon="🤖", use_container_width=True)

    with tab_multi_day:
        st.subheader("🗓️ Multi-Day Rotating Schedule (Weekly Distribution)")
        st.caption("Rotating schedule allocating higher hours to weak subjects while reserving dedicated revision blocks.")
        weekly_plan = generate_weekly_rotation_plan(subjects, daily_hours, active_tasks)

        for day_name, day_blocks in weekly_plan.items():
            with st.expander(f"📌 {day_name} Schedule", expanded=True if day_name in ("Monday", "Tuesday") else False):
                for b in day_blocks:
                    st.markdown(f"- **{b['duration']}** ➔ **{b['subject']}** *({b['activity']})*")