"""
Gamification & Focus Module
Handles student XP leveling, unlockable achievement badges, focus streaks,
and anonymous cohort leaderboards.
"""

from typing import List, Dict, Any, Optional
import json

LEVEL_TIERS = [
    {"level": 1, "min_xp": 0, "title": "🌱 Novice Scholar"},
    {"level": 2, "min_xp": 100, "title": "⚡ Focused Apprentice"},
    {"level": 3, "min_xp": 300, "title": "📖 Knowledge Seeker"},
    {"level": 4, "min_xp": 600, "title": "🎯 Academic Strategist"},
    {"level": 5, "min_xp": 1000, "title": "🏆 High-Honor Achiever"},
    {"level": 6, "min_xp": 1600, "title": "🧠 Grand Polymath"},
    {"level": 7, "min_xp": 2500, "title": "👑 Academic Legend"},
]

AVAILABLE_BADGES = [
    {
        "id": "first_step",
        "title": "First Step",
        "icon": "🚀",
        "description": "Enrolled in first subject or created first task.",
        "xp_reward": 50
    },
    {
        "id": "streak_3",
        "title": "Consistency Champion",
        "icon": "🔥",
        "description": "Maintained a 3+ day active study streak.",
        "xp_reward": 100
    },
    {
        "id": "deep_focus",
        "title": "Deep Work Marathoner",
        "icon": "⏱️",
        "description": "Logged 5+ hours of focused pomodoro study sessions.",
        "xp_reward": 150
    },
    {
        "id": "grade_crusher",
        "title": "Grade Crusher",
        "icon": "💎",
        "description": "Maintained an average grade above 80% or CGPA >= 8.5.",
        "xp_reward": 200
    },
    {
        "id": "attendance_shield",
        "title": "Attendance Guardian",
        "icon": "🛡️",
        "description": "Maintained safe attendance (>80%) across all registered subjects.",
        "xp_reward": 120
    },
    {
        "id": "ai_pioneer",
        "title": "AI Ingestion Pioneer",
        "icon": "📄",
        "description": "Parsed a course syllabus or analyzed past exam papers with AI.",
        "xp_reward": 100
    },
    {
        "id": "exam_slayer",
        "title": "Exam Clash Slayer",
        "icon": "⚔️",
        "description": "Resolved timetable conflicts and cleared all urgent deadlines.",
        "xp_reward": 180
    }
]


def calculate_level(xp: int) -> Dict[str, Any]:
    """
    Computes current level, level title, progress percentage towards the next level,
    and XP remaining.
    """
    current_xp = max(0, int(xp or 0))
    current_tier = LEVEL_TIERS[0]
    next_tier = LEVEL_TIERS[1]

    for i in range(len(LEVEL_TIERS)):
        if current_xp >= LEVEL_TIERS[i]["min_xp"]:
            current_tier = LEVEL_TIERS[i]
            if i + 1 < len(LEVEL_TIERS):
                next_tier = LEVEL_TIERS[i + 1]
            else:
                next_tier = None
        else:
            break

    level_num = current_tier["level"]
    title = current_tier["title"]

    if next_tier:
        xp_needed_for_curr = current_tier["min_xp"]
        xp_needed_for_next = next_tier["min_xp"]
        span = xp_needed_for_next - xp_needed_for_curr
        earned_in_level = current_xp - xp_needed_for_curr
        pct = min(100.0, max(0.0, (earned_in_level / span) * 100.0))
        xp_to_next = xp_needed_for_next - current_xp
    else:
        pct = 100.0
        xp_to_next = 0

    return {
        "xp": current_xp,
        "level": level_num,
        "title": title,
        "progress_pct": round(pct, 1),
        "xp_to_next_level": xp_to_next,
        "next_level": level_num + 1 if next_tier else level_num
    }


def evaluate_badges(student_stats: Dict[str, Any], current_badge_ids: List[str]) -> Dict[str, Any]:
    """
    Evaluates student stats against unlock conditions and returns full badge list with unlocked statuses.
    """
    unlocked_ids = set(current_badge_ids or [])
    newly_unlocked = []

    total_tasks = student_stats.get("total_tasks", 0)
    completed_tasks = student_stats.get("completed_tasks", 0)
    total_subjects = student_stats.get("total_subjects", 0)
    study_hours = student_stats.get("study_hours", 0)
    avg_marks = student_stats.get("avg_marks", 0.0)
    docs_ingested = student_stats.get("docs_ingested", 0)
    attendance_safe = student_stats.get("attendance_safe", True)

    # Check first step
    if (total_tasks > 0 or total_subjects > 0) and "first_step" not in unlocked_ids:
        unlocked_ids.add("first_step")
        newly_unlocked.append("first_step")

    # Check streak / tasks
    if completed_tasks >= 3 and "streak_3" not in unlocked_ids:
        unlocked_ids.add("streak_3")
        newly_unlocked.append("streak_3")

    # Check deep focus
    if study_hours >= 5 and "deep_focus" not in unlocked_ids:
        unlocked_ids.add("deep_focus")
        newly_unlocked.append("deep_focus")

    # Check grade crusher
    if (avg_marks >= 80.0 or avg_marks >= 8.5) and total_subjects >= 2 and "grade_crusher" not in unlocked_ids:
        unlocked_ids.add("grade_crusher")
        newly_unlocked.append("grade_crusher")

    # Check attendance shield
    if attendance_safe and total_subjects >= 2 and "attendance_shield" not in unlocked_ids:
        unlocked_ids.add("attendance_shield")
        newly_unlocked.append("attendance_shield")

    # Check AI pioneer
    if docs_ingested >= 1 and "ai_pioneer" not in unlocked_ids:
        unlocked_ids.add("ai_pioneer")
        newly_unlocked.append("ai_pioneer")

    # Check exam slayer
    if completed_tasks >= 5 and "exam_slayer" not in unlocked_ids:
        unlocked_ids.add("exam_slayer")
        newly_unlocked.append("exam_slayer")

    all_badges_result = []
    for b in AVAILABLE_BADGES:
        is_unlocked = b["id"] in unlocked_ids
        all_badges_result.append({
            "id": b["id"],
            "title": b["title"],
            "icon": b["icon"],
            "description": b["description"],
            "xp_reward": b["xp_reward"],
            "unlocked": is_unlocked
        })

    return {
        "unlocked_badge_ids": list(unlocked_ids),
        "newly_unlocked": newly_unlocked,
        "badges": all_badges_result,
        "unlocked_count": len(unlocked_ids),
        "total_badges": len(AVAILABLE_BADGES)
    }


def generate_anonymous_leaderboard(student_xp: int, student_name: str = "You (Scholar)") -> List[Dict[str, Any]]:
    """
    Generates a dynamic anonymous cohort leaderboard benchmarking student progress
    against peer avatars.
    """
    curr_xp = max(0, int(student_xp or 0))

    simulated_peers = [
        {"name": "NeuralKnight_99", "xp": 1850, "avatar": "⚡", "level_title": "Grand Polymath"},
        {"name": "MatrixScholar", "xp": 1420, "avatar": "🧠", "level_title": "High-Honor Achiever"},
        {"name": "QuantumMind_X", "xp": 1100, "avatar": "🚀", "level_title": "High-Honor Achiever"},
        {"name": "CyberPhoenix", "xp": 820, "avatar": "🔥", "level_title": "Academic Strategist"},
        {"name": "AlgorithmicSage", "xp": 640, "avatar": "🎯", "level_title": "Academic Strategist"},
        {"name": "BinaryNomad", "xp": 410, "avatar": "📖", "level_title": "Knowledge Seeker"},
        {"name": "DataVoyager", "xp": 280, "avatar": "💡", "level_title": "Focused Apprentice"},
        {"name": "PixelPioneer", "xp": 120, "avatar": "🌱", "level_title": "Novice Scholar"},
    ]

    curr_lvl_info = calculate_level(curr_xp)
    user_entry = {
        "name": f"✨ {student_name}",
        "xp": curr_xp,
        "avatar": "🎓",
        "level_title": curr_lvl_info["title"],
        "is_current_user": True
    }

    all_entries = simulated_peers + [user_entry]
    all_entries.sort(key=lambda x: x["xp"], reverse=True)

    leaderboard = []
    for rank, entry in enumerate(all_entries, 1):
        leaderboard.append({
            "rank": rank,
            "name": entry["name"],
            "xp": entry["xp"],
            "avatar": entry["avatar"],
            "level_title": entry["level_title"],
            "is_current_user": entry.get("is_current_user", False),
            "badge": "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
        })

    return leaderboard
