from utils.calculations import (
    calculate_simple_average,
    calculate_weighted_average_gpa,
    get_subject_status_category,
    simulate_what_if_grade,
    calculate_holistic_progress_score
)
from utils.helpers import to_dict_item


def get_performance_category(marks):
    """Categorize performance based on marks percentage according to PDR Section 6."""
    return get_subject_status_category(marks)


def calculate_average(subjects):
    """Calculate simple arithmetic average marks."""
    clean = [to_dict_item(s) for s in subjects]
    return calculate_simple_average(clean)


def calculate_weighted_average(subjects):
    """Calculate credit-weighted average marks."""
    clean = [to_dict_item(s) for s in subjects]
    weighted_avg, _ = calculate_weighted_average_gpa(clean)
    return weighted_avg


def calculate_estimated_gpa(subjects):
    """Estimate a 10-point CGPA / GPA from marks."""
    clean = [to_dict_item(s) for s in subjects]
    _, gpa = calculate_weighted_average_gpa(clean)
    return gpa


def get_strongest_subject(subjects):
    """Find the subject with the highest marks."""
    if not subjects:
        return None
    clean = [to_dict_item(s) for s in subjects]
    return max(clean, key=lambda subject: float(subject["marks"]))


def get_weakest_subject(subjects):
    """Find the subject with the lowest marks."""
    if not subjects:
        return None
    clean = [to_dict_item(s) for s in subjects]
    return min(clean, key=lambda subject: float(subject["marks"]))


def analyze_subjects(subjects):
    """Categorize and rank every subject from highest to lowest."""
    clean = [to_dict_item(s) for s in subjects]
    # Sort descending by marks for ranking
    sorted_subjs = sorted(clean, key=lambda s: float(s["marks"]), reverse=True)

    analysis = []
    for rank, subject in enumerate(sorted_subjs, 1):
        marks = float(subject["marks"])
        category = get_performance_category(marks)
        analysis.append({
            "id": subject.get("id"),
            "rank": rank,
            "name": subject["name"],
            "marks": marks,
            "credits": subject.get("credits", 3),
            "category": category,
            "status": category
        })
    return analysis


def explain_subject_weakness(subject, overall_average, tasks=None):
    """
    Upgrade #9: Personalized Weakness Detection Explainer
    Explains why a subject needs immediate attention with concrete reasons.
    """
    s_dict = to_dict_item(subject)
    marks = float(s_dict.get("marks", 0.0))
    credits = int(s_dict.get("credits", 3) or 3)
    name = s_dict.get("name", "Subject")

    concerns = []
    if marks < overall_average:
        diff = overall_average - marks
        concerns.append(f"Score is {diff:.1f}% lower than your overall average ({overall_average:.1f}%).")
    if credits >= 4:
        concerns.append(f"High credit weight ({credits} credits) significantly impacts your semester GPA.")

    # Check related active tasks
    if tasks:
        clean_tasks = [to_dict_item(t) for t in tasks]
        related_tasks = [
            t for t in clean_tasks
            if (t.get("subject") or "").lower() == name.lower() and (t.get("status") or "").title() != "Completed"
        ]
        if related_tasks:
            concerns.append(f"You have {len(related_tasks)} pending deadline(s) in this course.")

    if not concerns:
        concerns.append("Current marks have room for improvement before final exams.")

    rec_time = "45–60 mins" if marks < 60 else "30–45 mins"
    recommendation = f"Increase {name} daily study time by {rec_time} and practice 3 exam problems per session."

    return {
        "subject": name,
        "marks": marks,
        "concerns": concerns,
        "recommendation": recommendation
    }


def get_performance_summary(subjects, tasks=None, study_streak=1):
    """Generate complete academic performance analytics matching PDR Section 6 & Upgrades."""
    if not subjects:
        return {
            "average": 0.0,
            "weighted_average": 0.0,
            "estimated_gpa": 0.0,
            "strongest": None,
            "weakest": None,
            "subjects": [],
            "category_counts": {"Strong": 0, "Good": 0, "Needs Improvement": 0, "Weak": 0},
            "weak_subjects": [],
            "strong_subjects": [],
            "ai_insight": "Add your subjects and marks to receive personalized academic insights.",
            "progress_score": 50,
            "progress_data": calculate_holistic_progress_score(50.0, 0.5, 1)
        }

    clean = [to_dict_item(s) for s in subjects]
    average = calculate_average(clean)
    weighted_average, estimated_gpa = calculate_weighted_average_gpa(clean)
    strongest = get_strongest_subject(clean)
    weakest = get_weakest_subject(clean)
    analyzed_subjects = analyze_subjects(clean)

    counts = {"Strong": 0, "Good": 0, "Needs Improvement": 0, "Weak": 0}
    weak_subjects = []
    strong_subjects = []

    for s in analyzed_subjects:
        cat = s["category"]
        if cat in counts:
            counts[cat] += 1
        elif cat == "Excellent":
            counts["Strong"] += 1
        elif cat == "Critical":
            counts["Weak"] += 1

        if cat in ("Weak", "Needs Improvement", "Critical"):
            # Attach weakness explanation
            s["weakness_explanation"] = explain_subject_weakness(s, average, tasks)
            weak_subjects.append(s)
        elif cat in ("Strong", "Good", "Excellent"):
            strong_subjects.append(s)

    # Calculate Holistic Progress Score
    clean_tasks = [to_dict_item(t) for t in tasks] if tasks else []
    task_ratio = 0.6
    if clean_tasks:
        comp = sum(1 for t in clean_tasks if (t.get("status") or "").title() == "Completed")
        task_ratio = comp / len(clean_tasks) if len(clean_tasks) > 0 else 0.8

    progress_data = calculate_holistic_progress_score(weighted_average, task_ratio, study_streak)

    # PDR Section 6 AI Insight phrasing
    if strongest and weakest:
        if strongest["name"] == weakest["name"]:
            ai_insight = f"Your current recorded subject is **{strongest['name']}** ({strongest['marks']:.0f}%)."
        else:
            ai_insight = (
                f"Your strongest area is **{strongest['name']}** ({strongest['marks']:.0f}%). "
                f"**{weakest['name']}** ({weakest['marks']:.0f}%) should receive the highest priority "
                f"because it has the lowest score."
            )
    else:
        ai_insight = "Performance data calculated."

    return {
        "average": average,
        "weighted_average": weighted_average,
        "estimated_gpa": estimated_gpa,
        "strongest": strongest,
        "weakest": weakest,
        "subjects": analyzed_subjects,
        "category_counts": counts,
        "weak_subjects": weak_subjects,
        "strong_subjects": strong_subjects,
        "ai_insight": ai_insight,
        "progress_score": progress_data["progress_score"],
        "progress_data": progress_data
    }