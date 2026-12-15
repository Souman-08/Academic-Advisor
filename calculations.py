"""
Mathematical and Academic Calculation Engine
Implements weighted priority scoring, What-If simulation, holistic student progress scores, and analytics.
"""

def calculate_priority_score(weakness_score, exam_urgency, subject_importance):
    """
    Academic Recommendation Algorithm (PDR Section 16):
    Priority Score = (Weakness Score * 0.5) + (Exam Urgency * 0.3) + (Subject Importance * 0.2)
    """
    priority = (
        (float(weakness_score) * 0.5) +
        (float(exam_urgency) * 0.3) +
        (float(subject_importance) * 0.2)
    )
    return round(priority, 2)


def calculate_simple_average(subjects):
    """Calculate simple arithmetic mean of marks."""
    if not subjects:
        return 0.0
    total = sum(float(s.get("marks", 0.0) if isinstance(s, dict) else s["marks"]) for s in subjects)
    return round(total / len(subjects), 2)


def calculate_weighted_average_gpa(subjects):
    """
    Calculate credit-weighted percentage average and convert to 10-point GPA scale.
    """
    if not subjects:
        return 0.0, 0.0

    total_weighted = 0.0
    total_credits = 0.0

    for s in subjects:
        m = float(s.get("marks", 0.0) if isinstance(s, dict) else s["marks"])
        c = float(s.get("credits", 3) if isinstance(s, dict) else s["credits"] or 3)
        total_weighted += (m * c)
        total_credits += c

    if total_credits == 0:
        avg = calculate_simple_average(subjects)
        return avg, round(avg / 10.0, 2)

    weighted_avg = round(total_weighted / total_credits, 2)
    gpa = round(min(10.0, max(0.0, weighted_avg / 10.0)), 2)
    return weighted_avg, gpa


def get_subject_status_category(marks):
    """Categorize subject marks according to PDR Section 6."""
    marks = float(marks)
    if marks >= 80.0:
        return "Strong"
    elif marks >= 70.0:
        return "Good"
    elif marks >= 60.0:
        return "Needs Improvement"
    else:
        return "Weak"


def simulate_what_if_grade(subjects, target_subject_name, new_marks):
    """
    Upgrade #8: 'What-If?' Analysis Simulator
    Simulates: 'What happens if I score X% in Subject Y?'
    Returns current average, new projected average, delta improvement, current GPA, new GPA.
    """
    if not subjects:
        return None

    clean_subjects = [
        {
            "name": s.get("name", "") if isinstance(s, dict) else s["name"],
            "marks": float(s.get("marks", 0.0) if isinstance(s, dict) else s["marks"]),
            "credits": float(s.get("credits", 3) if isinstance(s, dict) else s["credits"] or 3)
        }
        for s in subjects
    ]

    curr_avg, curr_gpa = calculate_weighted_average_gpa(clean_subjects)

    simulated_subjects = []
    found = False
    for s in clean_subjects:
        if s["name"].lower() == target_subject_name.lower():
            simulated_subjects.append({
                "name": s["name"],
                "marks": float(new_marks),
                "credits": s["credits"]
            })
            found = True
        else:
            simulated_subjects.append(s)

    if not found:
        return None

    new_avg, new_gpa = calculate_weighted_average_gpa(simulated_subjects)
    delta_avg = round(new_avg - curr_avg, 2)
    delta_gpa = round(new_gpa - curr_gpa, 2)
    orig_marks = next(s["marks"] for s in clean_subjects if s["name"].lower() == target_subject_name.lower())

    summary_text = f"Improving {target_subject_name} from {orig_marks:.0f}% to {float(new_marks):.0f}% elevates your cumulative average by {delta_avg:+.1f}% and GPA by {delta_gpa:+.2f} points."

    return {
        "subject": target_subject_name,
        "current_marks": orig_marks,
        "original_marks": orig_marks,
        "target_marks": float(new_marks),
        "current_average": curr_avg,
        "projected_average": new_avg,
        "simulated_overall_average": new_avg,
        "delta_average": delta_avg,
        "current_gpa": curr_gpa,
        "projected_gpa": new_gpa,
        "simulated_gpa": new_gpa,
        "delta_gpa": delta_gpa,
        "gpa_delta": delta_gpa,
        "impact_summary": summary_text
    }


def calculate_holistic_progress_score(academic_avg, completed_tasks_ratio=0.5, study_session_streak=1, recent_improvement=1.0, **kwargs):
    """
    Upgrade #11: Student Holistic Progress Score (0–100%)
    - Academic Performance (40%)
    - Task Completion Rate (20%)
    - Study Consistency / Streak (20%)
    - Improvement Momentum (20%)
    """
    # Accept aliases in kwargs
    if "task_completion_rate" in kwargs:
        completed_tasks_ratio = kwargs["task_completion_rate"]
        if completed_tasks_ratio > 1.0:
            completed_tasks_ratio = completed_tasks_ratio / 100.0
    if "study_streak_days" in kwargs:
        study_session_streak = kwargs["study_streak_days"]
    if "recent_momentum" in kwargs:
        recent_improvement = kwargs["recent_momentum"] / 100.0 if kwargs["recent_momentum"] > 1.0 else kwargs["recent_momentum"]

    # 1. Academic component (0 - 40 pts)
    academic_pts = min(40.0, max(0.0, (float(academic_avg) / 100.0) * 40.0))

    # 2. Task completion component (0 - 20 pts)
    task_pts = min(20.0, max(0.0, float(completed_tasks_ratio) * 20.0))

    # 3. Consistency / Streak component (0 - 20 pts, 7-day streak = max score)
    streak_pts = min(20.0, max(5.0, (min(7.0, float(study_session_streak)) / 7.0) * 20.0))

    # 4. Improvement momentum (0 - 20 pts)
    improvement_pts = min(20.0, max(5.0, float(recent_improvement) * 15.0))

    total_score = round(academic_pts + task_pts + streak_pts + improvement_pts, 1)
    total_score = min(100.0, max(10.0, total_score))

    if total_score >= 85:
        tier = "Excellent Momentum 🚀"
        status_color = "#22c55e"
    elif total_score >= 70:
        tier = "Consistent & Strong 🟢"
        status_color = "#3b82f6"
    elif total_score >= 55:
        tier = "Steady Progress 🟡"
        status_color = "#eab308"
    else:
        tier = "Needs Action 🟠"
        status_color = "#ef4444"

    breakdown = {
        "academic": round(academic_pts, 1),
        "tasks": round(task_pts, 1),
        "consistency": round(streak_pts, 1),
        "momentum": round(improvement_pts, 1),
        "academic_contribution": round(academic_pts, 1),
        "task_contribution": round(task_pts, 1),
        "streak_contribution": round(streak_pts, 1),
        "momentum_contribution": round(improvement_pts, 1)
    }

    result = {
        "progress_score": total_score,
        "tier": tier,
        "status_color": status_color,
        "components": breakdown,
        "progress_breakdown": breakdown
    }
    return result
