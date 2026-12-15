import streamlit as st
from datetime import date
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    get_student_subjects,
    get_student_tasks,
    add_task,
    update_task_status,
    delete_task
)
from academic.deadline import get_deadline_status, days_until_deadline, analyze_urgent_deadlines_banner

initialize_database()

st.set_page_config(
    page_title="Tasks & Deadlines | AI Academic Advisor",
    page_icon="📌",
    layout="wide"
)

st.title("📌 Academic Tasks & Smart Deadlines")
st.write("Track assignments, midterm/final exams, lab submissions, and milestones with automated countdown urgency.")

student = get_or_create_default_student()
student_id = student["id"]
subjects = get_student_subjects(student_id)
subject_names = [s["name"] for s in subjects] if subjects else []
tasks = get_student_tasks(student_id)

# 1. Urgent Deadlines Banner
urgent_info = analyze_urgent_deadlines_banner(tasks)
if urgent_info.get("has_urgent"):
    st.error(f"🚨 **Urgent Notice:** {urgent_info['banner_text']}")

# Metrics Summary Bar
pending_tasks = [t for t in tasks if t["status"] != "Completed"]
completed_tasks = [t for t in tasks if t["status"] == "Completed"]
overdue_tasks = [t for t in pending_tasks if days_until_deadline(t.get("deadline")) is not None and days_until_deadline(t.get("deadline")) < 0]
due_today_tasks = [t for t in pending_tasks if days_until_deadline(t.get("deadline")) == 0]

m1, m2, m3, m4 = st.columns(4)
with m1:
    st.metric("Active Tasks", len(pending_tasks))
with m2:
    st.metric("🚨 Overdue", len(overdue_tasks))
with m3:
    st.metric("⚡ Due Today", len(due_today_tasks))
with m4:
    st.metric("✅ Completed", len(completed_tasks))

st.markdown("---")

col_add, col_list = st.columns([1, 2])

with col_add:
    st.subheader("➕ Add New Deadline / Task")
    with st.form("add_task_form", clear_on_submit=True):
        if subject_names:
            subject_options = subject_names + ["General / Independent Study", "Custom Subject..."]
            chosen_subj = st.selectbox("Related Subject", subject_options)
            if chosen_subj == "Custom Subject...":
                subject = st.text_input("Enter Custom Subject Name", placeholder="e.g. Machine Learning")
            else:
                subject = chosen_subj
        else:
            subject = st.text_input("Subject", value="General", placeholder="e.g. Operating Systems")

        title = st.text_input("Task / Exam Title", placeholder="e.g. Midterm Exam, Assignment 3, Lab Report")
        
        c_t1, c_t2 = st.columns(2)
        with c_t1:
            task_type = st.selectbox("Task Type", ["Assignment", "Midterm Exam", "Final Exam", "Project", "Lab", "Quiz"])
        with c_t2:
            difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)

        c_d1, c_d2 = st.columns(2)
        with c_d1:
            deadline = st.date_input("Deadline Date", value=date.today())
        with c_d2:
            priority = st.selectbox("Priority Level", ["Low", "Medium", "High", "Very High"], index=2)

        submitted = st.form_submit_button("📌 Add Academic Task", use_container_width=True, type="primary")

    if submitted:
        if not subject or not subject.strip():
            st.error("Please specify a subject.")
        elif not title or not title.strip():
            st.error("Please enter a task title.")
        else:
            add_task(
                student_id,
                subject.strip(),
                title.strip(),
                deadline.isoformat(),
                priority,
                task_type=task_type,
                difficulty=difficulty
            )
            st.success("Task added to your study schedule!")
            st.rerun()

with col_list:
    st.subheader("📋 Active Deadlines & Tasks")

    if not tasks:
        st.info("No tasks recorded yet! Add upcoming assignments or exams to automatically boost their study priority.")
    else:
        tab_pending, tab_completed = st.tabs(["⏳ Active / Pending", "✅ Completed"])

        with tab_pending:
            if not pending_tasks:
                st.success("🎉 You're all caught up! No active pending tasks.")
            else:
                for task in pending_tasks:
                    t_id = task["id"]
                    t_title = task["title"]
                    t_subj = task["subject"]
                    t_dead = task["deadline"]
                    t_prio = task["priority"]
                    t_stat = task["status"]
                    t_type = task["task_type"] or "Assignment"
                    t_diff = task["difficulty"] or "Medium"

                    days = days_until_deadline(t_dead)
                    d_stat = get_deadline_status(t_dead)

                    with st.container():
                        c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
                        with c1:
                            st.markdown(f"**{t_title}** `[{t_type}]` `({t_diff})`")
                            st.caption(f"📚 {t_subj} • Priority: **{t_prio}**")
                        with c2:
                            st.markdown(f"📅 `{t_dead or 'No date'}`")
                            if "Overdue" in d_stat:
                                st.error(d_stat)
                            elif "Due Today" in d_stat:
                                st.warning(d_stat)
                            elif "Due Tomorrow" in d_stat or "Due in" in d_stat:
                                st.warning(d_stat)
                            else:
                                st.success(d_stat)
                        with c3:
                            new_status = st.selectbox(
                                "Status",
                                ["Pending", "In Progress", "Completed"],
                                index=["Pending", "In Progress", "Completed"].index(t_stat) if t_stat in ["Pending", "In Progress", "Completed"] else 0,
                                key=f"status_select_{t_id}",
                                label_visibility="collapsed"
                            )
                            if new_status != t_stat:
                                update_task_status(t_id, new_status)
                                st.rerun()
                        with c4:
                            if st.button("🗑️", key=f"del_task_{t_id}", help="Delete Task"):
                                delete_task(t_id)
                                st.rerun()
                        st.markdown("<hr style='margin:4px 0px'>", unsafe_allow_html=True)

        with tab_completed:
            if not completed_tasks:
                st.info("No completed tasks yet.")
            else:
                for task in completed_tasks:
                    t_id = task["id"]
                    c1, c2, c3 = st.columns([4, 2, 1])
                    with c1:
                        st.markdown(f"~~{task['title']}~~ *({task['subject']})* `[{task['task_type'] or 'Assignment'}]`")
                    with c2:
                        st.caption(f"Completed • Deadline was {task['deadline'] or 'N/A'}")
                    with c3:
                        if st.button("🗑️", key=f"del_comp_task_{t_id}", help="Delete Task"):
                            delete_task(t_id)
                            st.rerun()