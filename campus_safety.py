"""
Campus Life & Academic Safety Net Module
Handles Attendance & Safe-to-Miss calculations, Graduation CGPA Target Planning,
and University Exam Timetable Conflict Detection with Emergency Buffer Schedules.
"""

import math
from datetime import datetime, date
from typing import List, Dict, Any, Optional


def calculate_attendance_status(total_classes: int, attended_classes: int, min_pct: float = 75.0) -> Dict[str, Any]:
    """
    Calculates attendance percentage, safe-to-miss margin, or number of consecutive classes
    needed to recover from shortage penalty.
    """
    total = max(0, int(total_classes))
    attended = max(0, min(total, int(attended_classes)))
    cutoff = float(min_pct or 75.0) / 100.0

    if total == 0:
        return {
            "total_classes": 0,
            "attended_classes": 0,
            "current_pct": 100.0,
            "min_requirement_pct": min_pct,
            "status": "Safe",
            "badge_color": "emerald",
            "safe_to_miss": 0,
            "classes_needed": 0,
            "verdict": "No classes held yet. Perfect attendance standing."
        }

    current_pct = (attended / total) * 100.0

    if current_pct >= (cutoff * 100.0):
        # Student is currently above the cutoff
        # Formula: attended / (total + x) >= cutoff  =>  x <= (attended / cutoff) - total
        max_total_possible = attended / cutoff
        safe_to_miss = max(0, int(math.floor(max_total_possible - total)))
        
        status = "Safe" if current_pct >= (cutoff * 100.0 + 5.0) else "Borderline"
        badge_color = "emerald" if status == "Safe" else "amber"
        
        if safe_to_miss > 0:
            verdict = f"🟢 You can safely miss the next {safe_to_miss} class{'es' if safe_to_miss > 1 else ''} while maintaining {min_pct}%."
        else:
            verdict = f"🟡 On track at {current_pct:.1f}%. Attend your next class to build a buffer."

        return {
            "total_classes": total,
            "attended_classes": attended,
            "current_pct": round(current_pct, 1),
            "min_requirement_pct": min_pct,
            "status": status,
            "badge_color": badge_color,
            "safe_to_miss": safe_to_miss,
            "classes_needed": 0,
            "verdict": verdict
        }
    else:
        # Student is in attendance shortage
        # Formula: (attended + y) / (total + y) >= cutoff  =>  y >= (cutoff * total - attended) / (1 - cutoff)
        classes_needed = int(math.ceil((cutoff * total - attended) / (1.0 - cutoff)))
        
        status = "Shortage Alert"
        badge_color = "rose"
        verdict = f"🚨 Shortage Warning ({current_pct:.1f}%). You must attend the next {classes_needed} consecutive class{'es' if classes_needed > 1 else ''} without missing to reach {min_pct}%."

        return {
            "total_classes": total,
            "attended_classes": attended,
            "current_pct": round(current_pct, 1),
            "min_requirement_pct": min_pct,
            "status": status,
            "badge_color": badge_color,
            "safe_to_miss": 0,
            "classes_needed": classes_needed,
            "verdict": verdict
        }


def calculate_graduation_cgpa_plan(
    current_gpa: float,
    completed_credits: int,
    target_cgpa: float,
    remaining_credits: int
) -> Dict[str, Any]:
    """
    Calculates the exact SGPA and percentage performance required across all remaining semesters
    to graduate with the desired target CGPA.
    """
    c_gpa = max(0.0, min(10.0, float(current_gpa or 7.5)))
    comp_cred = max(1, int(completed_credits or 60))
    t_cgpa = max(0.0, min(10.0, float(target_cgpa or 8.5)))
    rem_cred = max(1, int(remaining_credits or 60))

    total_credits = comp_cred + rem_cred
    required_total_points = t_cgpa * total_credits
    current_points = c_gpa * comp_cred
    needed_future_points = required_total_points - current_points

    required_sgpa = needed_future_points / rem_cred

    # Determine feasibility
    if required_sgpa <= c_gpa:
        feasibility = "Easily Achievable"
        color = "emerald"
        strategy = f"Maintain your current GPA standard ({c_gpa:.2f}). You are already on track for your {t_cgpa:.2f} graduation goal."
    elif required_sgpa <= 8.5:
        feasibility = "Very Realistic"
        color = "emerald"
        strategy = f"Aim for ~{required_sgpa:.2f} SGPA in upcoming semesters with balanced study hours."
    elif required_sgpa <= 9.5:
        feasibility = "Challenging (Focus Required)"
        color = "amber"
        strategy = f"Requires high focus (~{required_sgpa:.2f} SGPA). Maximize credits in high-weight core subjects."
    elif required_sgpa <= 10.0:
        feasibility = "Near Perfect Performance Required"
        color = "orange"
        strategy = f"Requires top grades (~{required_sgpa:.2f} SGPA) across all remaining coursework and projects."
    else:
        feasibility = "Mathematically Impossible"
        color = "rose"
        strategy = f"Even with a 10.0 SGPA in remaining semesters, max achievable CGPA is {((current_points + 10.0 * rem_cred) / total_credits):.2f}. Adjust target to a realistic goal."

    # Semester roadmap estimation (assuming ~20 credits per semester)
    rem_semesters = max(1, int(math.ceil(rem_cred / 20.0)))
    semester_milestones = []
    running_comp = comp_cred
    running_points = current_points

    target_per_sem = min(10.0, max(0.0, required_sgpa))
    for i in range(1, rem_semesters + 1):
        sem_cred = min(20, rem_cred - (i - 1) * 20)
        running_comp += sem_cred
        running_points += target_per_sem * sem_cred
        proj_cgpa = running_points / running_comp
        semester_milestones.append({
            "semester_label": f"Future Semester {i}",
            "target_sgpa": round(target_per_sem, 2),
            "projected_cumulative_gpa": round(proj_cgpa, 2)
        })

    return {
        "current_gpa": c_gpa,
        "completed_credits": comp_cred,
        "target_cgpa": t_cgpa,
        "remaining_credits": rem_cred,
        "required_future_sgpa": round(required_sgpa, 2),
        "feasibility": feasibility,
        "badge_color": color,
        "strategy": strategy,
        "semester_milestones": semester_milestones
    }


def detect_exam_schedule_conflicts(tasks: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Analyzes student tasks and examination deadlines to detect same-day or consecutive-day conflicts
    and generates an automated emergency pre-exam buffer schedule.
    """
    exam_tasks = []
    for t in tasks:
        t_type = (t.get("task_type") or "Assignment").lower()
        if any(e_kw in t_type for e_kw in ["exam", "midterm", "quiz", "final", "test"]) or t.get("priority") == "Very High":
            if t.get("deadline") and t.get("status") != "Completed":
                exam_tasks.append(t)

    # Sort exams chronologically
    def parse_date(d_str):
        try:
            return datetime.strptime(d_str, "%Y-%m-%d").date()
        except Exception:
            return date.max

    exam_tasks.sort(key=lambda x: parse_date(x.get("deadline", "")))

    conflicts = []
    same_day_groups = {}
    consecutive_pairs = []

    for i in range(len(exam_tasks)):
        d1_str = exam_tasks[i].get("deadline")
        d1 = parse_date(d1_str)
        if d1 == date.max:
            continue

        same_day_groups.setdefault(d1_str, []).append(exam_tasks[i])

        if i + 1 < len(exam_tasks):
            d2_str = exam_tasks[i + 1].get("deadline")
            d2 = parse_date(d2_str)
            if d2 != date.max:
                gap_days = (d2 - d1).days
                if gap_days == 1:
                    consecutive_pairs.append({
                        "exam1": exam_tasks[i]["title"],
                        "exam2": exam_tasks[i + 1]["title"],
                        "date1": d1_str,
                        "date2": d2_str,
                        "risk": "⚡ Consecutive Exams (Back-to-Back Days)"
                    })

    # Record same day clashes
    for d_str, clashing_exams in same_day_groups.items():
        if len(clashing_exams) > 1:
            conflicts.append({
                "type": "Same-Day Clash",
                "severity": "🚨 Critical Conflict",
                "date": d_str,
                "exams": [e["title"] for e in clashing_exams],
                "description": f"Multiple exams scheduled on {d_str} ({', '.join([e['title'] for e in clashing_exams])})."
            })

    for cp in consecutive_pairs:
        conflicts.append({
            "type": "Consecutive Days",
            "severity": "⚡ High Stress Conflict",
            "date": f"{cp['date1']} & {cp['date2']}",
            "exams": [cp["exam1"], cp["exam2"]],
            "description": f"Back-to-back exams: '{cp['exam1']}' on {cp['date1']} followed immediately by '{cp['exam2']}' on {cp['date2']}."
        })

    # Generate buffer recommendation plan
    buffer_recommendations = []
    if conflicts:
        buffer_recommendations.append("Begin dual-subject split study blocks at least 5 days prior to the first exam.")
        buffer_recommendations.append("Complete 100% of concept summary notes 48 hours before the exam cluster.")
        buffer_recommendations.append("Reserve the evening between consecutive exams exclusively for quick formula cheat-sheet reviews.")
    else:
        buffer_recommendations.append("No critical exam timetable clashes detected. Standard study allocation applies.")

    return {
        "has_conflicts": len(conflicts) > 0,
        "total_conflicts": len(conflicts),
        "conflict_list": conflicts,
        "buffer_plan": buffer_recommendations,
        "upcoming_exams_count": len(exam_tasks)
    }
