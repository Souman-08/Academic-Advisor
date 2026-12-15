"""
Prompt engineering system for AI Academic Advisor (PDR Section 7, 15 & Upgrades).
Constructs rich, context-aware prompt templates for the LLM.
"""

from utils.helpers import to_dict_item


def build_student_context_text(student, subjects, tasks, summary=None):
    """Format student academic context into a clean text block for LLM prompts."""
    if not student:
        return "Student profile: None provided."

    s_dict = to_dict_item(student)
    name = s_dict.get("name", "Student")
    age = s_dict.get("age", 20)
    college = s_dict.get("college", "University")
    degree = s_dict.get("degree", "B.Tech") or "B.Tech"
    branch = s_dict.get("branch", "CSE") or "CSE"
    year = s_dict.get("year", 2) or 2
    semester = s_dict.get("semester", 4) or 4
    career_goal = s_dict.get("career_goal", "Software Developer") or "Software Developer"
    study_hours = s_dict.get("study_hours", 3.0) or 3.0
    interests = s_dict.get("interests", "Programming, Technology") or "Programming"
    learning_style = s_dict.get("learning_style", "Practice-based")
    preferred_time = s_dict.get("preferred_time", "Evening")

    # Subject list
    clean_subjects = [to_dict_item(s) for s in subjects]
    subject_lines = []
    for s in clean_subjects:
        marks = float(s.get("marks", 0.0))
        credits = s.get("credits", 3)
        subject_lines.append(f"- {s.get('name', 'Subject')}: {marks:.1f}% ({credits} credits)")
    subjects_text = "\n".join(subject_lines) if subject_lines else "No subjects recorded yet."

    # Tasks
    clean_tasks = [to_dict_item(t) for t in tasks]
    pending_tasks = [t for t in clean_tasks if t.get("status") != "Completed"]
    task_lines = []
    for t in pending_tasks:
        task_lines.append(
            f"- [{t.get('task_type', 'Task')}] {t.get('title', 'Task')} ({t.get('subject', 'Subject')}) — "
            f"Deadline: {t.get('deadline', 'N/A')} | Priority: {t.get('priority', 'Medium')} | Difficulty: {t.get('difficulty', 'Medium')}"
        )
    tasks_text = "\n".join(task_lines) if task_lines else "No pending tasks or deadlines."

    # Performance stats
    avg_str = f"{summary['average']:.1f}%" if summary else "N/A"
    strong_str = f"{summary['strongest']['name']} ({summary['strongest']['marks']:.1f}%)" if summary and summary.get("strongest") else "N/A"
    weak_str = f"{summary['weakest']['name']} ({summary['weakest']['marks']:.1f}%)" if summary and summary.get("weakest") else "N/A"
    progress_score = summary.get("progress_score", 70) if summary else 70

    context = f"""=== STUDENT ACADEMIC PROFILE ===
Name: {name} (Age: {age}, College: {college})
Degree: {degree} {branch} (Year {year}, Semester {semester})
Career Goal: {career_goal}
Available Study Time: {study_hours} hours/day
Learning Style: {learning_style}
Preferred Study Time: {preferred_time}
Interests: {interests}

=== ACADEMIC STANDING & PROGRESS ===
Overall Average: {avg_str}
Holistic Progress Score: {progress_score}/100
Strongest Subject: {strong_str}
Weak Subjects / Needing Immediate Attention: {weak_str}

=== RECORDED SUBJECTS & GRADES ===
{subjects_text}

=== ACTIVE TASKS & DEADLINES ===
{tasks_text}
"""
    return context


def build_system_prompt(student, subjects, tasks, summary=None):
    """Construct full system prompt for AI Academic Advisor."""
    context_text = build_student_context_text(student, subjects, tasks, summary)

    system_prompt = f"""You are the "AI Academic Advisor", a supportive, highly pragmatic, and context-aware academic mentor for college students.

=== ADVISORY INSTRUCTIONS ===
1. Tailor all advice specifically to the student's degree, current semester, weakest courses, and target career goal.
2. If the student specifies a study time budget (e.g. "I have 2 hours today. What should I study?"), provide an exact breakdown into minutes (e.g. OS -> 75 mins, DSA -> 35 mins, Revision -> 10 mins) giving top priority to weak subjects and urgent deadlines.
3. Factor in their learning preferences (e.g., if their learning style is 'Practice-based', emphasize problem-solving and coding; if their preferred time is 'Evening', suggest high-concentration tasks during that window).
4. Provide structured, actionable, and encouraging recommendations with clear bullet points.

{context_text}
"""
    return system_prompt


def get_quick_prompts():
    """Return common quick prompt questions."""
    return [
        "📅 What should I study today?",
        "📉 How can I improve my OS marks?",
        "🐍 Should I learn Python or Java first?",
        "🤖 What skills do I need for AI/ML?",
        "📝 How should I prepare for my semester exams?",
        "⏱️ I have 2 hours today. What should I study?"
    ]
