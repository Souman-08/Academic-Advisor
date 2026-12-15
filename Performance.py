import streamlit as st
import pandas as pd
import altair as alt
from database.database import initialize_database
from database.models import (
    get_or_create_default_student,
    get_student_subjects,
    get_student_tasks,
    get_study_streak_days
)
from academic.performance import get_performance_summary
from academic.recommendations import get_subject_improvement_guide
from utils.calculations import simulate_what_if_grade
from utils.helpers import to_dict_item

initialize_database()

st.set_page_config(
    page_title="Academic Performance Analyzer | AI Academic Advisor",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Academic Performance & Grade Simulator")
st.write("Analyze your academic standing, root-cause weaknesses, and simulate grade improvements with What-If analysis.")

student = get_or_create_default_student()
student_id = student["id"]
s_dict = to_dict_item(student)
subjects = get_student_subjects(student_id)
tasks = get_student_tasks(student_id)
streak = get_study_streak_days(student_id)

if not subjects:
    st.warning("No subjects found in your profile.")
    st.info("Please navigate to 📚 **Subjects** to add your coursework and marks.")
    st.stop()

summary = get_performance_summary(subjects, tasks, study_streak=streak)

# Top KPI Metric Cards
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Academic Average", f"{summary['average']:.1f}%")
with col2:
    st.metric("Credit-Weighted Avg", f"{summary['weighted_average']:.1f}%")
with col3:
    st.metric("Estimated GPA (10-pt)", f"{summary['estimated_gpa']:.2f} / 10.0")
with col4:
    strongest_name = summary["strongest"]["name"] if summary["strongest"] else "N/A"
    st.metric("🟢 Strongest Subject", strongest_name)

# Holistic Student Progress Score (Upgrade #11)
prog_score = summary.get("progress_score", 70.0)
prog_bk = summary.get("progress_breakdown", {})
with st.container():
    st.markdown("##### 🌟 Holistic Student Progress Score (0–100%)")
    c_p1, c_p2 = st.columns([3, 1])
    with c_p1:
        st.progress(min(1.0, max(0.0, prog_score / 100.0)))
        st.caption(
            f"📚 Academics (40%): **{prog_bk.get('academic_contribution', 0):.1f}** | "
            f"✅ Tasks (20%): **{prog_bk.get('task_contribution', 0):.1f}** | "
            f"🔥 Streak (20%): **{prog_bk.get('streak_contribution', 0):.1f}** | "
            f"⚡ Momentum (20%): **{prog_bk.get('momentum_contribution', 0):.1f}**"
        )
    with c_p2:
        st.metric("Composite Score", f"{prog_score:.1f}%")

# AI Insight Banner
st.info(f"💡 **AI Academic Insight:** {summary['ai_insight']}")

st.markdown("---")

# Main Breakdown Layout
col_table, col_chart = st.columns([1, 1])

with col_table:
    st.subheader("📋 Subject Performance Table")
    table_rows = []
    for s in summary["subjects"]:
        table_rows.append({
            "Subject": s["name"],
            "Marks": f"{s['marks']:.0f}%",
            "Credits": s["credits"],
            "Status": s["status"]
        })
    df_table = pd.DataFrame(table_rows)
    st.dataframe(df_table, use_container_width=True, hide_index=True)

    counts = summary["category_counts"]
    st.markdown("##### 📌 Performance Distribution:")
    st.write(
        f"🟢 Strong: **{counts['Strong']}** | "
        f"🔵 Good: **{counts['Good']}** | "
        f"🟡 Needs Improvement: **{counts['Needs Improvement']}** | "
        f"🔴 Weak: **{counts['Weak']}**"
    )

with col_chart:
    st.subheader("📈 Performance vs 75% Benchmark")
    df_chart = pd.DataFrame([
        {
            "Subject": s["name"],
            "Marks": float(s["marks"]),
            "Status": s["status"]
        }
        for s in summary["subjects"]
    ])

    chart = alt.Chart(df_chart).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X("Subject:N", sort="-y", title="Subject"),
        y=alt.Y("Marks:Q", title="Marks (%)", scale=alt.Scale(domain=[0, 100])),
        color=alt.Color(
            "Status:N",
            scale=alt.Scale(
                domain=["Strong", "Good", "Needs Improvement", "Weak"],
                range=["#22c55e", "#3b82f6", "#eab308", "#ef4444"]
            ),
            legend=alt.Legend(title="Status")
        ),
        tooltip=["Subject", "Marks", "Status"]
    ).properties(height=280)

    benchmark = alt.Chart(pd.DataFrame({"y": [75]})).mark_rule(
        color="gray", strokeDash=[4, 4]
    ).encode(y="y")

    st.altair_chart(chart + benchmark, use_container_width=True)

st.markdown("---")

# "What-If?" Grade Improvement Simulator (Upgrade #8)
st.subheader("🎯 'What-If?' Grade Improvement Simulator")
st.write("Simulate how boosting your score in a specific course elevates your overall standing and 10-point GPA.")

subj_names = [s["name"] for s in subjects]
sim_col1, sim_col2 = st.columns([1, 2])

with sim_col1:
    target_subj = st.selectbox("Select Subject to Simulate", subj_names)
    target_marks = st.slider("Target Simulated Marks (%)", min_value=0, max_value=100, value=85, step=1)

with sim_col2:
    sim_res = simulate_what_if_grade(subjects, target_subj, float(target_marks))
    if sim_res:
        r1, r2, r3, r4 = st.columns(4)
        with r1:
            st.metric("Original Marks", f"{sim_res['original_marks']:.0f}%")
        with r2:
            st.metric("Simulated Avg", f"{sim_res['simulated_overall_average']:.1f}%")
        with r3:
            st.metric("Projected GPA", f"{sim_res['simulated_gpa']:.2f} / 10.0")
        with r4:
            delta = sim_res["gpa_delta"]
            delta_str = f"+{delta:.2f}" if delta >= 0 else f"{delta:.2f}"
            st.metric("GPA Boost (Δ)", delta_str)

        st.success(f"💡 **Advisor Verdict:** {sim_res['impact_summary']}")

st.markdown("---")

# Priority Action Plan for Weak Subjects with Root-Cause Analysis (Upgrade #9)
st.subheader("🛠️ Weakness Diagnosis & Targeted Improvement Roadmaps")
weak_list = [s for s in summary["subjects"] if s["marks"] < 75]

if not weak_list:
    st.success("🎉 All your recorded courses are above 75%! Maintain this momentum with weekly revision.")
else:
    for subj in weak_list:
        guide = get_subject_improvement_guide(subj["name"], subj["marks"])
        status_color = "🔴" if subj["marks"] < 60 else "🟡"
        root_cause = subj.get("weakness_analysis") or "Concept gaps and lack of active recall practice problems."
        with st.expander(f"{status_color} {subj['name']} — Score: {subj['marks']:.0f}% ({subj['status']})", expanded=True):
            st.markdown(f"🔍 **Root-Cause Diagnosis:** {root_cause}")
            c_s1, c_s2 = st.columns([1, 1])
            with c_s1:
                st.markdown(f"**Strategy:**\n{guide['strategy']}")
                st.markdown("**Core Topics to Prioritize:**")
                for top in guide["key_topics"][:4]:
                    st.markdown(f"- {top}")
            with c_s2:
                st.markdown("**Curated Learning Resources:**")
                for res in guide["recommended_resources"]:
                    st.markdown(f"- 🔗 [{res['name']}]({res['url']}) *({res['type']})*")