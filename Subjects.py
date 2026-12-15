import streamlit as st
import pandas as pd
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    add_subject,
    get_student_subjects,
    delete_subject,
    update_subject
)
from academic.recommendations import (
    load_subject_catalog,
    find_subject_details,
    get_subjects_by_semester,
    get_all_semesters
)
from academic.performance import get_performance_category

initialize_database()

st.set_page_config(
    page_title="Subjects & Marks | AI Academic Advisor",
    page_icon="📚",
    layout="wide"
)

st.title("📚 Subjects & Marks Management")
st.write("Record your coursework, marks, and credit weights across Semesters 1 to 8 to power the study planner and performance analyzer.")

student = get_or_create_default_student()
student_id = student["id"]
subjects = get_student_subjects(student_id)
catalog = load_subject_catalog()

# Top metric summary
if subjects:
    total_credits = sum(s["credits"] for s in subjects)
    avg_marks = sum(s["marks"] for s in subjects) / len(subjects)
    col_m1, col_m2, col_m3 = st.columns(3)
    with col_m1:
        st.metric("Total Subjects Enrolled", len(subjects))
    with col_m2:
        st.metric("Total Registered Credits", total_credits)
    with col_m3:
        st.metric("Average Score", f"{avg_marks:.1f}%")

st.markdown("---")

col_add, col_list = st.columns([1, 2])

with col_add:
    st.subheader("➕ Add Subjects")

    tab_single, tab_bulk = st.tabs(["📝 Add Single Course", "⚡ Bulk Add by Semester"])

    with tab_single:
        # Semester filter for catalog selection
        student_sem = int(student["semester"] or 1)
        sem_filter_options = ["All Semesters"] + [f"Semester {i}" for i in range(1, 9)]
        selected_sem_filter = st.selectbox(
            "Filter Catalog by Semester",
            sem_filter_options,
            index=student_sem if 1 <= student_sem <= 8 else 0
        )

        sem_num = None if selected_sem_filter == "All Semesters" else int(selected_sem_filter.replace("Semester ", ""))
        filtered_catalog = get_subjects_by_semester(sem_num)
        filtered_names = [s["name"] for s in filtered_catalog]

        use_catalog = st.checkbox("Pick from curriculum catalog", value=True)

        with st.form("add_subject_form", clear_on_submit=True):
            if use_catalog and filtered_names:
                subject_name = st.selectbox("Subject Name", filtered_names)
                cat_match = next((item for item in filtered_catalog if item["name"] == subject_name), None)
                default_cred = cat_match.get("credits", 4) if cat_match else 3
            else:
                subject_name = st.text_input("Subject Name", placeholder="e.g. Distributed Systems")
                default_cred = 3

            col_in1, col_in2 = st.columns(2)
            with col_in1:
                marks = st.number_input("Marks (%)", min_value=0.0, max_value=100.0, value=75.0, step=1.0)
            with col_in2:
                credits = st.number_input("Credits", min_value=1, max_value=10, value=int(default_cred), step=1)

            submitted = st.form_submit_button("➕ Add Subject to Profile", use_container_width=True, type="primary")

        if submitted:
            if not subject_name.strip():
                st.error("Please provide a valid subject name.")
            else:
                add_subject(student_id, subject_name.strip(), float(marks), int(credits))
                st.success(f"Added '{subject_name.strip()}' successfully!")
                st.rerun()

    with tab_bulk:
        st.markdown("##### 🚀 Quick Enroll Whole Semester")
        st.caption("Quickly add all syllabus subjects for a semester with default credits and a baseline score.")
        bulk_sem = st.selectbox(
            "Choose Semester to Enroll",
            [f"Semester {i}" for i in range(1, 9)],
            index=student_sem - 1 if 1 <= student_sem <= 8 else 0,
            key="bulk_sem_select"
        )
        bulk_sem_num = int(bulk_sem.replace("Semester ", ""))
        bulk_subjects = get_subjects_by_semester(bulk_sem_num)

        st.write(f"**Found {len(bulk_subjects)} subjects in {bulk_sem}:**")
        for bs in bulk_subjects:
            st.caption(f"- **{bs['name']}** ({bs['credits']} credits, {bs['category']})")

        default_bulk_marks = st.number_input("Default Baseline Marks (%) for Bulk Add", min_value=0.0, max_value=100.0, value=70.0, step=5.0)

        if st.button(f"📥 Add All {len(bulk_subjects)} Subjects from {bulk_sem}", type="secondary", use_container_width=True):
            existing_names = [s["name"].lower() for s in subjects]
            added_count = 0
            for bs in bulk_subjects:
                if bs["name"].lower() not in existing_names:
                    add_subject(student_id, bs["name"], float(default_bulk_marks), int(bs["credits"]))
                    added_count += 1
            if added_count > 0:
                st.success(f"Successfully added {added_count} subjects for {bulk_sem}!")
                st.rerun()
            else:
                st.info("All subjects from this semester are already in your profile.")

with col_list:
    st.subheader("📋 Your Recorded Coursework")
    if not subjects:
        st.info("No subjects added yet. Add your first subject using the options on the left!")
    else:
        # Sort & Filter Controls
        sort_col1, sort_col2 = st.columns([2, 2])
        with sort_col1:
            sort_order = st.selectbox("Sort Subjects By", ["Marks (Lowest First - Weakest First)", "Marks (Highest First)", "Subject Name (A-Z)", "Credits (Highest First)"], index=0)
        with sort_col2:
            filter_cat = st.selectbox("Filter by Standing", ["All Categories", "Weak Subjects (< 60%)", "Needs Focus (< 75%)", "Strong (>= 75%)"], index=0)

        # Convert to list of dicts for sorting/filtering
        subj_list = [dict(s) for s in subjects]
        if sort_order == "Marks (Lowest First - Weakest First)":
            subj_list = sorted(subj_list, key=lambda x: float(x["marks"]))
        elif sort_order == "Marks (Highest First)":
            subj_list = sorted(subj_list, key=lambda x: float(x["marks"]), reverse=True)
        elif sort_order == "Subject Name (A-Z)":
            subj_list = sorted(subj_list, key=lambda x: x["name"].lower())
        elif sort_order == "Credits (Highest First)":
            subj_list = sorted(subj_list, key=lambda x: int(x["credits"]), reverse=True)

        if filter_cat == "Weak Subjects (< 60%)":
            subj_list = [s for s in subj_list if float(s["marks"]) < 60]
        elif filter_cat == "Needs Focus (< 75%)":
            subj_list = [s for s in subj_list if float(s["marks"]) < 75]
        elif filter_cat == "Strong (>= 75%)":
            subj_list = [s for s in subj_list if float(s["marks"]) >= 75]

        if not subj_list:
            st.info("No subjects match the selected filter.")

        for s in subj_list:
            s_id = s["id"]
            name = s["name"]
            marks = float(s["marks"])
            credits = int(s["credits"])
            category = get_performance_category(marks)

            with st.container():
                c1, c2, c3, c4, c5 = st.columns([3, 1.2, 1.2, 2, 1])
                with c1:
                    st.markdown(f"**{name}**")
                    st.progress(min(1.0, max(0.0, marks / 100.0)))
                with c2:
                    st.markdown(f"**{marks:.0f}%**")
                with c3:
                    st.markdown(f"*{credits} credits*")
                with c4:
                    if category == "Excellent":
                        st.success(f"🟢 {category}")
                    elif category == "Good":
                        st.info(f"🔵 {category}")
                    elif category == "Average":
                        st.warning(f"🟡 {category}")
                    elif category == "Needs Improvement":
                        st.warning(f"🟠 {category}")
                    else:
                        st.error(f"🔴 Critical (Weak)")
                with c5:
                    if st.button("🗑️", key=f"del_subj_{s_id}", help="Delete subject"):
                        delete_subject(s_id)
                        st.success(f"Deleted '{name}'")
                        st.rerun()

                # Expandable Edit & Syllabus details
                with st.expander(f"✏️ Edit '{name}' / View Syllabus & Resources"):
                    edit_c1, edit_c2 = st.columns(2)
                    with edit_c1:
                        st.markdown("##### ✏️ Update Subject Details")
                        with st.form(key=f"edit_form_{s_id}"):
                            new_name = st.text_input("Subject Name", value=name, key=f"edit_name_{s_id}")
                            new_marks = st.number_input("Marks (%)", min_value=0.0, max_value=100.0, value=float(marks), step=1.0, key=f"edit_marks_{s_id}")
                            new_credits = st.number_input("Credits", min_value=1, max_value=10, value=int(credits), step=1, key=f"edit_cred_{s_id}")
                            btn_update = st.form_submit_button("💾 Save Updates", type="primary", use_container_width=True)

                        if btn_update:
                            if not new_name.strip():
                                st.error("Subject name cannot be empty.")
                            else:
                                update_subject(s_id, name=new_name.strip(), marks=float(new_marks), credits=int(new_credits))
                                st.success(f"Updated '{new_name.strip()}' successfully!")
                                st.rerun()

                    with edit_c2:
                        st.markdown("##### 📖 Curriculum & Study Resources")
                        details = find_subject_details(name)
                        st.caption(f"Category: **{details.get('category', 'Core CS')}** • Semester: **{details.get('semester', 'N/A')}**")
                        st.markdown("**Key Syllabus Topics:**")
                        for top in details.get("topics", [])[:3]:
                            st.markdown(f"- {top}")
                        st.markdown("**Recommended Learning Resources:**")
                        for res in details.get("resources", [])[:2]:
                            st.markdown(f"- [{res['name']}]({res['url']}) *({res['type']})*")

                st.markdown("<hr style='margin:4px 0px'>", unsafe_allow_html=True)