"""
General helper functions and UI utilities.
"""

def format_duration(hours):
    """Format floating point hours to human-readable strings like '1 hr 30 mins' or '45 mins'."""
    total_minutes = int(round(float(hours) * 60))
    h = total_minutes // 60
    m = total_minutes % 60

    if h > 0 and m > 0:
        return f"{h} hr {m} mins"
    elif h > 0:
        return f"{h} hr" if h == 1 else f"{h} hrs"
    else:
        return f"{m} mins"


def get_status_badge(status):
    """Return markdown badge formatted with appropriate emoji and style."""
    if status in ("Strong", "Excellent"):
        return f"🟢 **{status}**"
    elif status == "Good":
        return f"🔵 **{status}**"
    elif status in ("Needs Improvement", "Average"):
        return f"🟡 **{status}**"
    else:
        return f"🔴 **{status}**"


def to_dict_item(item):
    """Safely convert sqlite3.Row or dict-like object to a Python dict."""
    if item is None:
        return {}
    if hasattr(item, "keys"):
        return {k: item[k] for k in item.keys()}
    return item if isinstance(item, dict) else {}


def get_active_student_streamlit():
    """Retrieve currently authenticated student for Streamlit sessions, or default student."""
    try:
        import streamlit as st
        from database.models import get_student, get_or_create_default_student
        if "student_id" in st.session_state and st.session_state["student_id"]:
            s = get_student(st.session_state["student_id"])
            if s:
                return s
        return get_or_create_default_student()
    except Exception:
        from database.models import get_or_create_default_student
        return get_or_create_default_student()

