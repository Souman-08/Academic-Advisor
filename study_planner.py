from datetime import date
from academic.deadline import calculate_deadline_weight, days_until_deadline, get_deadline_status
from utils.calculations import calculate_priority_score
from utils.helpers import to_dict_item, format_duration


def calculate_subject_priority_label(marks):
    """Categorize study priority based on subject marks."""
    if marks < 50:
        return "Very High"
    elif marks < 60:
        return "High"
    elif marks < 70:
        return "Medium"
    else:
        return "Low"


def calculate_task_weight(task):
    """Calculate additional priority based on task priority, task type, difficulty, and deadline."""
    t_dict = to_dict_item(task)
    weight = 0
    priority = t_dict.get("priority", "Medium")

    if priority == "Very High":
        weight += 35
    elif priority == "High":
        weight += 25
    elif priority == "Medium":
        weight += 15
    elif priority == "Low":
        weight += 5

    # Task type weight boost (Exams & Projects get higher urgency)
    task_type = t_dict.get("task_type", "Assignment")
    if task_type == "Exam":
        weight += 20
    elif task_type in ("Project", "Lab"):
        weight += 10

    # Difficulty weight
    difficulty = t_dict.get("difficulty", "Medium")
    if difficulty == "Hard":
        weight += 15
    elif difficulty == "Medium":
        weight += 8

    deadline = t_dict.get("deadline")
    weight += calculate_deadline_weight(deadline)
    return min(100.0, float(weight))


def get_focus_reason(marks, credits, task=None):
    """
    Upgrade #3: Generate clear rationale for Today's Focus item.
    """
    reasons = []
    if marks < 60:
        reasons.append("Weakest subject needing critical intervention")
    elif marks < 75:
        reasons.append("Average performance with improvement potential")
    else:
        reasons.append("Strong subject for mastery & maintenance")

    if task:
        t_dict = to_dict_item(task)
        dead = t_dict.get("deadline")
        d_stat = get_deadline_status(dead)
        reasons.append(f"Upcoming {t_dict.get('task_type', 'Task')}: '{t_dict.get('title')}' ({d_stat})")

    return " • ".join(reasons)


def get_suggested_activity(marks, task=None):
    """Suggest high-impact study activities based on subject performance and active tasks."""
    if task:
        t_dict = to_dict_item(task)
        title = t_dict.get("title", "Task")
        deadline = t_dict.get("deadline", "N/A")
        d_stat = get_deadline_status(deadline)
        return f"Work on {t_dict.get('task_type', 'Task')}: '{title}' ({d_stat})"

    if marks < 50:
        return "Focus on foundational textbook concepts, core formulas, and solve 3 standard problems."
    elif marks < 65:
        return "Review difficult units, resolve textbook exercise questions, and summarize key definitions."
    elif marks < 80:
        return "Practice intermediate problem sets, past exam papers, and code implementation."
    else:
        return "Light revision of key topics, advanced concept exploration, and peer discussions."


def calculate_study_hours(subjects, total_hours, tasks=None):
    """
    Allocate study hours using the formula from PDR Section 16:
    Priority Score = (Weakness Score * 0.5) + (Exam Urgency * 0.3) + (Subject Importance * 0.2)
    """
    if not subjects or total_hours <= 0:
        return []

    if tasks is None:
        tasks = []

    clean_subjects = [to_dict_item(s) for s in subjects]
    clean_tasks = [to_dict_item(t) for t in tasks]

    weights = []

    for subject in clean_subjects:
        marks = float(subject.get("marks", 0.0))
        credits = float(subject.get("credits", 3) or 3)

        # 1. Weakness Score (0 - 100): Lower marks = higher weakness score
        weakness_score = max(15.0, (100.0 - marks))

        # 2. Exam Urgency (0 - 100)
        subject_name = subject.get("name", "").strip().lower()
        subject_tasks = [
            t for t in clean_tasks
            if t.get("subject", "").strip().lower() == subject_name
            and t.get("status") != "Completed"
        ]

        most_urgent_task = None
        highest_urgency = 0.0
        for t in subject_tasks:
            tw = calculate_task_weight(t)
            if tw > highest_urgency:
                highest_urgency = tw
                most_urgent_task = t

        exam_urgency = highest_urgency

        # 3. Subject Importance (0 - 100): Scaled by credits
        subject_importance = min(100.0, max(20.0, credits * 22.0))

        # Composite priority using PDR Section 16 formula
        priority_score = calculate_priority_score(weakness_score, exam_urgency, subject_importance)
        focus_reason = get_focus_reason(marks, credits, most_urgent_task)

        weights.append({
            "subject": subject,
            "weight": priority_score,
            "urgent_task": most_urgent_task,
            "has_tasks": len(subject_tasks) > 0,
            "focus_reason": focus_reason
        })

    total_weight = sum(item["weight"] for item in weights)
    if total_weight <= 0:
        return []

    plan = []
    for rank_idx, item in enumerate(sorted(weights, key=lambda x: x["weight"], reverse=True), 1):
        subject = item["subject"]
        weight = item["weight"]
        urgent_task = item["urgent_task"]
        focus_reason = item["focus_reason"]

        allocated_hours = (weight / total_weight) * total_hours
        hours_rounded = round(allocated_hours, 2)
        duration_formatted = format_duration(allocated_hours)
        marks = float(subject.get("marks", 0.0))
        activity = get_suggested_activity(marks, urgent_task)

        rank_emojis = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣", "6️⃣", "7️⃣", "8️⃣"]
        rank_icon = rank_emojis[rank_idx - 1] if rank_idx <= len(rank_emojis) else f"#{rank_idx}"

        plan.append({
            "rank": rank_idx,
            "rank_icon": rank_icon,
            "subject": subject.get("name", "Unknown"),
            "marks": marks,
            "credits": subject.get("credits", 3),
            "hours": hours_rounded,
            "duration_formatted": duration_formatted,
            "priority_score": weight,
            "priority": calculate_subject_priority_label(marks),
            "activity": activity,
            "focus_reason": focus_reason,
            "urgent_task": urgent_task.get("title") if urgent_task else None
        })

    return plan


def generate_daily_plan(subjects, total_hours, tasks=None):
    """Generate personalized daily study plan."""
    return calculate_study_hours(subjects, total_hours, tasks)


def generate_weekly_rotation_plan(subjects, daily_hours, tasks=None):
    """
    Generate a realistic weekly schedule (Monday through Saturday)
    as demonstrated in PDR Section 8, rotating subjects and revision blocks.
    """
    base_plan = calculate_study_hours(subjects, daily_hours, tasks)
    if not base_plan:
        return {}

    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
    weekly_schedule = {}

    sorted_by_weakness = sorted(base_plan, key=lambda x: x["marks"])

    for i, day in enumerate(days):
        day_schedule = []
        if len(sorted_by_weakness) == 1:
            day_schedule.append({
                "subject": sorted_by_weakness[0]["subject"],
                "duration": format_duration(daily_hours),
                "activity": sorted_by_weakness[0]["activity"]
            })
        elif len(sorted_by_weakness) >= 2:
            main_subj = sorted_by_weakness[i % len(sorted_by_weakness)]
            sec_subj = sorted_by_weakness[(i + 1) % len(sorted_by_weakness)]

            half_time = daily_hours * 0.5
            rev_time = daily_hours * 0.2
            rem_time = max(0.25, daily_hours - half_time - rev_time)

            day_schedule.append({
                "subject": main_subj["subject"],
                "duration": format_duration(half_time),
                "activity": f"Deep study: {main_subj['activity']}"
            })
            day_schedule.append({
                "subject": sec_subj["subject"],
                "duration": format_duration(rem_time),
                "activity": f"Practice problems: {sec_subj['subject']}"
            })
            day_schedule.append({
                "subject": "Revision & Notes",
                "duration": format_duration(rev_time),
                "activity": "Active recall & summarizing daily learnings"
            })

        weekly_schedule[day] = day_schedule

    return weekly_schedule