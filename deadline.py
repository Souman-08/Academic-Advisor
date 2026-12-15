from datetime import date
from utils.helpers import to_dict_item


def parse_date_safe(deadline_val):
    """Safely parse a deadline string, date, or timestamp to a datetime.date object."""
    if not deadline_val:
        return None
    if isinstance(deadline_val, date):
        return deadline_val
    clean_str = str(deadline_val).strip()
    low = clean_str.lower()
    today = date.today()
    if "today" in low:
        return today
    if "tomorrow" in low:
        from datetime import timedelta
        return today + timedelta(days=1)

    try:
        return date.fromisoformat(clean_str[:10])
    except (ValueError, TypeError, AttributeError):
        pass

    from datetime import datetime
    for fmt in ("%b %d, %Y", "%B %d, %Y", "%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y"):
        try:
            return datetime.strptime(clean_str, fmt).date()
        except Exception:
            continue
    return None


def days_until_deadline(deadline):
    """Return number of days remaining until deadline (negative if overdue)."""
    deadline_date = parse_date_safe(deadline)
    if not deadline_date:
        return None
    return (deadline_date - date.today()).days


def get_deadline_status(deadline):
    """
    Determine the formatted status badge and description of a task deadline.
    Returns clear human-readable status with emoji indicators.
    """
    if not deadline:
        return "No Deadline"

    deadline_date = parse_date_safe(deadline)
    if not deadline_date:
        clean_str = str(deadline).strip()
        return f"📅 {clean_str}" if clean_str else "Scheduled"

    today = date.today()
    days_remaining = (deadline_date - today).days

    if days_remaining < 0:
        overdue_days = abs(days_remaining)
        return f"🚨 Overdue ({overdue_days}d ago)"
    elif days_remaining == 0:
        return "⚡ Due Today"
    elif days_remaining == 1:
        return "🔴 Due Tomorrow"
    elif days_remaining <= 3:
        return f"🟠 Due in {days_remaining} days"
    elif days_remaining <= 7:
        return f"🟡 Due in {days_remaining} days"
    else:
        return f"🟢 Upcoming ({days_remaining}d)"


def calculate_deadline_weight(deadline):
    """Calculate additional priority weight based on how close the deadline is."""
    days_remaining = days_until_deadline(deadline)
    if days_remaining is None:
        return 0

    if days_remaining < 0:
        return 45  # Overdue
    elif days_remaining == 0:
        return 40  # Due today
    elif days_remaining == 1:
        return 35  # Due tomorrow
    elif days_remaining <= 3:
        return 30  # Due in 2-3 days
    elif days_remaining <= 7:
        return 20  # Due this week
    elif days_remaining <= 14:
        return 10  # Due within 2 weeks

    return 0


def analyze_urgent_deadlines_banner(tasks):
    """
    Smart Deadline Banner Analyzer
    Detects overdue tasks, tasks due today, and tasks due within 7 days.
    Returns a standardized dictionary safely usable in Streamlit, FastAPI, and SPA clients.
    """
    default_empty = {
        "has_urgent": False,
        "banner_text": "",
        "urgent_tasks": [],
        "count": 0,
        "overdue_count": 0,
        "due_today_count": 0,
        "due_soon_count": 0
    }

    if not tasks:
        return default_empty

    clean_tasks = [to_dict_item(t) for t in tasks]
    urgent_tasks = []
    overdue_count = 0
    due_today_count = 0
    due_soon_count = 0

    for t in clean_tasks:
        if t.get("status") == "Completed":
            continue

        days = days_until_deadline(t.get("deadline"))
        if days is not None:
            if days < 0:
                overdue_count += 1
                urgent_tasks.append(t)
            elif days == 0:
                due_today_count += 1
                urgent_tasks.append(t)
            elif days <= 7:
                due_soon_count += 1
                urgent_tasks.append(t)

    total_urgent = len(urgent_tasks)
    if total_urgent == 0:
        return default_empty

    # Build descriptive alert text
    alert_parts = []
    if overdue_count > 0:
        alert_parts.append(f"{overdue_count} overdue task{'s' if overdue_count > 1 else ''}")
    if due_today_count > 0:
        alert_parts.append(f"{due_today_count} due today")
    if due_soon_count > 0:
        alert_parts.append(f"{due_soon_count} due within 7 days")

    banner_text = f"⚠️ Urgent Deadlines: {', '.join(alert_parts)}!"

    return {
        "has_urgent": True,
        "banner_text": banner_text,
        "urgent_tasks": urgent_tasks,
        "count": total_urgent,
        "overdue_count": overdue_count,
        "due_today_count": due_today_count,
        "due_soon_count": due_soon_count
    }