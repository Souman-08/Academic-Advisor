import hashlib
import secrets
from datetime import date, timedelta
from database.database import get_connection, initialize_database
from utils.helpers import to_dict_item


# =========================
# SECURITY & AUTH HELPERS
# =========================

def hash_password(password: str) -> str:
    """Hash password using PBKDF2-HMAC-SHA256 with random 16-byte salt."""
    if not password:
        return ""
    salt = secrets.token_hex(16)
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt.encode('utf-8'),
        100000
    )
    return f"{salt}${key.hex()}"


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against stored salt$hash string."""
    if not password or not hashed or "$" not in hashed:
        return False
    try:
        salt, key_hex = hashed.split("$", 1)
        new_key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        return secrets.compare_digest(new_key.hex(), key_hex)
    except Exception:
        return False


def generate_session_token() -> str:
    """Generate a secure 64-character hex session token."""
    return secrets.token_hex(32)


# =========================
# STUDENT FUNCTIONS
# =========================

def create_student(
    name,
    email=None,
    password=None,
    age=None,
    college=None,
    degree=None,
    branch=None,
    year=None,
    semester=None,
    career_goal=None,
    study_hours=3.0,
    interests=None,
    learning_style="Practice-based",
    preferred_time="Evening"
):
    """Create a new student profile and return their ID."""
    connection = get_connection()
    cursor = connection.cursor()

    pwd_hash = hash_password(password) if password else None
    sess_token = generate_session_token()

    cursor.execute("""
        INSERT INTO students (
            name,
            email,
            password_hash,
            session_token,
            age,
            college,
            degree,
            branch,
            year,
            semester,
            career_goal,
            study_hours,
            interests,
            learning_style,
            preferred_time
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        name,
        email.lower().strip() if email else None,
        pwd_hash,
        sess_token,
        age,
        college,
        degree,
        branch,
        year,
        semester,
        career_goal,
        study_hours,
        interests,
        learning_style,
        preferred_time
    ))

    student_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return student_id


def get_student(student_id):
    """Get a student by their ID."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        WHERE id = ?
    """, (student_id,))

    student = cursor.fetchone()
    connection.close()
    return student


def get_student_by_email(email: str):
    """Get a student by their email (case-insensitive)."""
    if not email:
        return None
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        WHERE LOWER(email) = LOWER(?)
    """, (email.strip(),))

    student = cursor.fetchone()
    connection.close()
    return student


def get_student_by_token(token: str):
    """Get a student by active session token."""
    if not token:
        return None
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        WHERE session_token = ?
    """, (token.strip(),))

    student = cursor.fetchone()
    connection.close()
    return student


def register_user(name: str, email: str, password: str, **kwargs):
    """Register a new student with email and password, returning (student_dict, token)."""
    clean_email = email.strip().lower()
    existing = get_student_by_email(clean_email)
    if existing:
        raise ValueError(f"An account with email '{clean_email}' already exists.")

    student_id = create_student(
        name=name.strip(),
        email=clean_email,
        password=password,
        age=kwargs.get("age", 20),
        college=kwargs.get("college", "Engineering Institute"),
        degree=kwargs.get("degree", "B.Tech"),
        branch=kwargs.get("branch", "CSE"),
        year=kwargs.get("year", 2),
        semester=kwargs.get("semester", 4),
        career_goal=kwargs.get("career_goal", "AI/ML Engineer"),
        study_hours=kwargs.get("study_hours", 3.0),
        interests=kwargs.get("interests", "Computer Science"),
        learning_style=kwargs.get("learning_style", "Practice-based"),
        preferred_time=kwargs.get("preferred_time", "Evening")
    )

    student = get_student(student_id)
    return to_dict_item(student), student["session_token"]


def authenticate_user(email: str, password: str):
    """Authenticate student with email/password, issue a new session token, and return (student_dict, token)."""
    clean_email = email.strip().lower()
    student = get_student_by_email(clean_email)
    
    # Also support demo shortcuts 'alex@advisor.ai', 'soumojeet@college.edu', 'soumojeet.paul@college.edu', 'demo@advisor.ai'
    if not student and clean_email in ("alex@advisor.ai", "demo@advisor.ai", "alex.sharma@college.edu", "soumojeet@college.edu", "soumojeet.paul@college.edu", "soumojeet@advisor.ai"):
        student = get_or_create_default_student()

    if not student:
        raise ValueError("Invalid email or password.")

    pwd_hash = student["password_hash"]
    # If student didn't have password set (legacy migrated account), set it on matching 'password123'
    if not pwd_hash:
        new_hash = hash_password("password123")
        connection = get_connection()
        connection.execute("UPDATE students SET password_hash = ? WHERE id = ?", (new_hash, student["id"]))
        connection.commit()
        connection.close()
        pwd_hash = new_hash

    is_valid = verify_password(password, pwd_hash)
    if not is_valid:
        # Also allow default password for demo student account
        if password == "password123" and student["id"] == 1:
            is_valid = True
        else:
            raise ValueError("Invalid email or password.")

    new_token = generate_session_token()
    connection = get_connection()
    connection.execute("UPDATE students SET session_token = ? WHERE id = ?", (new_token, student["id"]))
    connection.commit()
    connection.close()

    updated_student = get_student(student["id"])
    return to_dict_item(updated_student), new_token


def logout_user(token: str) -> bool:
    """Invalidate student session token."""
    if not token:
        return False
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("UPDATE students SET session_token = NULL WHERE session_token = ?", (token.strip(),))
    connection.commit()
    success = cursor.rowcount > 0
    connection.close()
    return success


def get_all_students():
    """Get all students sorted by ID."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY id ASC
    """)

    students = cursor.fetchall()
    connection.close()
    return students


def get_or_create_default_student():
    """Get the active student or create a default student if database is empty."""
    initialize_database()
    students = get_all_students()
    if students:
        student = students[0]
        # Ensure default student has password hash and session token initialized
        if not student["password_hash"] or not student["session_token"]:
            connection = get_connection()
            default_hash = hash_password("password123")
            default_token = generate_session_token() if not student["session_token"] else student["session_token"]
            connection.execute(
                "UPDATE students SET password_hash = COALESCE(password_hash, ?), session_token = COALESCE(session_token, ?) WHERE id = ?",
                (default_hash, default_token, student["id"])
            )
            connection.commit()
            connection.close()
            student = get_student(student["id"])
        return student

    student_id = create_student(
        name="Alex Sharma",
        email="alex.sharma@college.edu",
        password="password123",
        age=20,
        college="National Institute of Engineering",
        degree="B.Tech",
        branch="CSE",
        year=2,
        semester=4,
        career_goal="AI/ML Engineer",
        study_hours=3.0,
        interests="Artificial Intelligence, Machine Learning, Data Structures",
        learning_style="Practice-based",
        preferred_time="Evening"
    )

    # Seed initial subjects
    add_subject(student_id, "Data Structure and Algorithms", 85.0, 4)
    add_subject(student_id, "Database Management Systems", 74.0, 4)
    add_subject(student_id, "Discrete Mathematics", 62.0, 4)
    add_subject(student_id, "Operating Systems", 55.0, 4)

    # Seed sample tasks with types & difficulties
    add_task(student_id, "Operating Systems", "Process Scheduling & Deadlocks Unit 3", "2026-09-20", "High", task_type="Assignment", difficulty="Medium")
    add_task(student_id, "Discrete Mathematics", "Graph Theory Problem Set", "2026-09-25", "Medium", task_type="Quiz", difficulty="Easy")

    # Seed a sample completed study session
    add_study_session(student_id, "Operating Systems", 45.0, date.today().isoformat(), "Reviewed Process Scheduling and Semaphores")

    # Seed sample historical test trends
    add_performance_record(student_id, "Operating Systems", "Test 1 (Process Management)", 52.0, "2026-08-10")
    add_performance_record(student_id, "Operating Systems", "Test 2 (CPU Scheduling)", 58.0, "2026-08-28")
    add_performance_record(student_id, "Data Structure and Algorithms", "Test 1 (Arrays & Trees)", 82.0, "2026-08-12")
    add_performance_record(student_id, "Data Structure and Algorithms", "Midterm (Graphs & DP)", 88.0, "2026-08-30")

    return get_student(student_id)


def update_student(student_id, **kwargs):
    """Update student information."""
    allowed_fields = {
        "name",
        "email",
        "age",
        "college",
        "degree",
        "branch",
        "year",
        "semester",
        "career_goal",
        "study_hours",
        "interests",
        "learning_style",
        "preferred_time"
    }

    fields = []
    values = []

    for key, value in kwargs.items():
        if key in allowed_fields:
            fields.append(f"{key} = ?")
            values.append(value)

    if not fields:
        return False

    values.append(student_id)

    connection = get_connection()
    cursor = connection.cursor()

    query = f"""
        UPDATE students
        SET {", ".join(fields)}
        WHERE id = ?
    """

    cursor.execute(query, values)
    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_student(student_id):
    """Delete a student and cascade delete associated records."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM students
        WHERE id = ?
    """, (student_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


# =========================
# SUBJECT FUNCTIONS
# =========================

def add_subject(student_id, name, marks, credits=3):
    """Add a subject for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO subjects (
            student_id,
            name,
            marks,
            credits
        )
        VALUES (?, ?, ?, ?)
    """, (
        student_id,
        name,
        marks,
        credits
    ))

    subject_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return subject_id


def get_student_subjects(student_id):
    """Get all subjects for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM subjects
        WHERE student_id = ?
        ORDER BY marks ASC
    """, (student_id,))

    subjects = cursor.fetchall()
    connection.close()
    return subjects


def update_subject(subject_id, **kwargs):
    """Update subject details (marks, credits, name)."""
    allowed_fields = {"name", "marks", "credits"}
    fields = []
    values = []

    for key, value in kwargs.items():
        if key in allowed_fields:
            fields.append(f"{key} = ?")
            values.append(value)

    if not fields:
        return False

    values.append(subject_id)
    connection = get_connection()
    cursor = connection.cursor()

    query = f"UPDATE subjects SET {', '.join(fields)} WHERE id = ?"
    cursor.execute(query, values)
    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_subject(subject_id):
    """Delete a subject."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM subjects
        WHERE id = ?
    """, (subject_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


# =========================
# TASK FUNCTIONS
# =========================

def add_task(
    student_id,
    subject,
    title,
    deadline=None,
    priority="Medium",
    status="Pending",
    task_type="Assignment",
    difficulty="Medium"
):
    """Add a new task for a student with type and difficulty."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tasks (
            student_id,
            subject,
            title,
            deadline,
            priority,
            status,
            task_type,
            difficulty
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        student_id,
        subject,
        title,
        deadline,
        priority,
        status,
        task_type,
        difficulty
    ))

    task_id = cursor.lastrowid
    connection.commit()
    connection.close()

    return task_id


def get_student_tasks(student_id):
    """Get all tasks for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE student_id = ?
        ORDER BY
            CASE
                WHEN deadline IS NULL THEN 1
                ELSE 0
            END,
            deadline ASC
    """, (student_id,))

    tasks = cursor.fetchall()
    connection.close()
    return tasks


def get_task(task_id):
    """Get one task by ID."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM tasks
        WHERE id = ?
    """, (task_id,))

    task = cursor.fetchone()
    connection.close()
    return task


def update_task_status(task_id, status):
    """Update task status."""
    allowed_statuses = {"Pending", "In Progress", "Completed"}

    status_str = status.strip().title() if isinstance(status, str) else status
    if status_str not in allowed_statuses:
        if isinstance(status, str) and "comp" in status.lower():
            status_str = "Completed"
        elif isinstance(status, str) and "prog" in status.lower():
            status_str = "In Progress"
        elif isinstance(status, str) and "pend" in status.lower():
            status_str = "Pending"
        else:
            return False

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE tasks
        SET status = ?
        WHERE id = ?
    """, (status_str, task_id))

    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def update_task(task_id, **kwargs):
    """Update task information."""
    allowed_fields = {"subject", "title", "deadline", "priority", "status", "task_type", "difficulty"}
    fields = []
    values = []

    for key, value in kwargs.items():
        if key in allowed_fields:
            fields.append(f"{key} = ?")
            values.append(value)

    if not fields:
        return False

    values.append(task_id)

    connection = get_connection()
    cursor = connection.cursor()

    query = f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?"
    cursor.execute(query, values)
    connection.commit()
    updated = cursor.rowcount > 0
    connection.close()

    return updated


def delete_task(task_id):
    """Delete a task."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM tasks
        WHERE id = ?
    """, (task_id,))

    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()

    return deleted


# =========================
# STUDY SESSIONS & TIMER (Upgrade #4)
# =========================

def add_study_session(student_id, subject, duration_minutes, session_date=None, notes=None):
    """Log a completed timer study session."""
    connection = get_connection()
    cursor = connection.cursor()
    if not session_date:
        session_date = date.today().isoformat()

    cursor.execute("""
        INSERT INTO study_sessions (
            student_id,
            subject,
            duration_minutes,
            session_date,
            notes
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        student_id,
        subject,
        duration_minutes,
        session_date,
        notes
    ))

    session_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return session_id


def get_student_study_sessions(student_id, limit=30):
    """Retrieve logged study sessions for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM study_sessions
        WHERE student_id = ?
        ORDER BY id DESC
        LIMIT ?
    """, (student_id, limit))

    sessions = cursor.fetchall()
    connection.close()
    return sessions


def get_today_studied_minutes(student_id):
    """Calculate total minutes studied today."""
    connection = get_connection()
    cursor = connection.cursor()
    today_str = date.today().isoformat()

    cursor.execute("""
        SELECT SUM(duration_minutes) as total_mins
        FROM study_sessions
        WHERE student_id = ? AND session_date = ?
    """, (student_id, today_str))

    row = cursor.fetchone()
    connection.close()
    return float(row["total_mins"] or 0.0) if row else 0.0


def get_study_streak_days(student_id):
    """Calculate consecutive daily study streak."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT DISTINCT session_date
        FROM study_sessions
        WHERE student_id = ?
        ORDER BY session_date DESC
    """, (student_id,))

    rows = cursor.fetchall()
    connection.close()

    if not rows:
        return 0

    dates_set = {r["session_date"] for r in rows}
    curr = date.today()
    streak = 0

    # If studied today or yesterday, count backward
    if curr.isoformat() in dates_set:
        streak += 1
        curr -= timedelta(days=1)
    elif (curr - timedelta(days=1)).isoformat() in dates_set:
        curr -= timedelta(days=1)

    while curr.isoformat() in dates_set:
        streak += 1
        curr -= timedelta(days=1)

    return streak


# =========================
# PERFORMANCE HISTORY (Upgrade #7)
# =========================

def add_performance_record(student_id, subject, assessment_name, score, assessment_date=None):
    """Add a test / assessment score for historical trend analysis."""
    connection = get_connection()
    cursor = connection.cursor()
    if not assessment_date:
        assessment_date = date.today().isoformat()

    cursor.execute("""
        INSERT INTO performance_history (
            student_id,
            subject,
            assessment_name,
            score,
            assessment_date
        )
        VALUES (?, ?, ?, ?, ?)
    """, (
        student_id,
        subject,
        assessment_name,
        score,
        assessment_date
    ))

    rec_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return rec_id


def get_student_performance_history(student_id, subject=None):
    """Retrieve historical assessment scores."""
    connection = get_connection()
    cursor = connection.cursor()

    if subject:
        cursor.execute("""
            SELECT *
            FROM performance_history
            WHERE student_id = ? AND LOWER(subject) = LOWER(?)
            ORDER BY assessment_date ASC
        """, (student_id, subject))
    else:
        cursor.execute("""
            SELECT *
            FROM performance_history
            WHERE student_id = ?
            ORDER BY assessment_date ASC
        """, (student_id,))

    rows = cursor.fetchall()
    connection.close()
    return rows


# =========================
# STUDY PLAN LOGGING
# =========================

def save_study_plan_entry(student_id, plan_date, subject, duration, activity=None):
    """Save a study plan item."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO study_plans (student_id, plan_date, subject, duration, activity)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, plan_date, subject, duration, activity))

    plan_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return plan_id


def get_student_study_plans(student_id):
    """Get study plans for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT *
        FROM study_plans
        WHERE student_id = ?
        ORDER BY plan_date DESC
    """, (student_id,))

    plans = cursor.fetchall()
    connection.close()
    return plans


# =========================
# ATTENDANCE TRACKING (CAMPUS SAFETY)
# =========================

def record_attendance(student_id, subject, total_classes, attended_classes, min_requirement_pct=75.0):
    """Create or update attendance for a subject."""
    connection = get_connection()
    cursor = connection.cursor()

    # Check if record exists for this subject
    cursor.execute("""
        SELECT id FROM attendance WHERE student_id = ? AND LOWER(subject) = LOWER(?)
    """, (student_id, subject.strip()))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("""
            UPDATE attendance
            SET total_classes = ?, attended_classes = ?, min_requirement_pct = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        """, (int(total_classes), int(attended_classes), float(min_requirement_pct), existing["id"]))
        rec_id = existing["id"]
    else:
        cursor.execute("""
            INSERT INTO attendance (student_id, subject, total_classes, attended_classes, min_requirement_pct)
            VALUES (?, ?, ?, ?, ?)
        """, (student_id, subject.strip(), int(total_classes), int(attended_classes), float(min_requirement_pct)))
        rec_id = cursor.lastrowid

    connection.commit()
    connection.close()
    return rec_id


def get_student_attendance(student_id):
    """Retrieve all attendance records for a student."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM attendance WHERE student_id = ? ORDER BY subject ASC
    """, (student_id,))
    rows = cursor.fetchall()
    connection.close()
    return rows


def delete_attendance_record(attendance_id):
    """Delete an attendance record."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM attendance WHERE id = ?", (attendance_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted


# =========================
# GAMIFICATION & XP
# =========================

def get_student_gamification(student_id):
    """Get XP, level, and badge collection for student."""
    import json
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT xp, level, badges_json FROM students WHERE id = ?", (student_id,))
    row = cursor.fetchone()
    connection.close()

    if not row:
        return {"xp": 150, "level": 1, "badges": []}

    badges = []
    try:
        badges = json.loads(row["badges_json"] or "[]")
    except Exception:
        badges = []

    xp = int(row["xp"] or 150)
    level = int(row["level"] or 1)
    return {"xp": xp, "level": level, "badges": badges}


def award_student_xp(student_id, xp_gain, badge_id=None, badge_name=None, badge_icon="🏅", badge_desc=""):
    """Award XP, update level, and optionally unlock a badge."""
    import json
    import math

    current = get_student_gamification(student_id)
    new_xp = current["xp"] + int(xp_gain)
    new_level = max(1, int(math.floor(math.sqrt(new_xp / 50.0))) + 1)
    badges = current["badges"]

    badge_unlocked = None
    if badge_id and not any(b.get("id") == badge_id for b in badges):
        new_badge = {
            "id": badge_id,
            "name": badge_name or badge_id,
            "icon": badge_icon,
            "description": badge_desc,
            "unlocked_at": date.today().isoformat()
        }
        badges.append(new_badge)
        badge_unlocked = new_badge

    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("""
        UPDATE students
        SET xp = ?, level = ?, badges_json = ?
        WHERE id = ?
    """, (new_xp, new_level, json.dumps(badges), student_id))
    connection.commit()
    connection.close()

    return {
        "xp": new_xp,
        "level": new_level,
        "xp_gained": xp_gain,
        "badges": badges,
        "badge_unlocked": badge_unlocked
    }


# =========================
# ACADEMIC INGESTION DOCUMENTS
# =========================

def save_academic_doc(student_id, doc_type, title, content_text, analysis_json=None):
    """Save parsed syllabus, PYQ, or lecture note."""
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO academic_documents (student_id, doc_type, title, content_text, analysis_json)
        VALUES (?, ?, ?, ?, ?)
    """, (student_id, doc_type, title.strip(), content_text, analysis_json))

    doc_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return doc_id


def get_academic_docs(student_id, doc_type=None):
    """Retrieve saved academic ingestion records."""
    connection = get_connection()
    cursor = connection.cursor()

    if doc_type:
        cursor.execute("""
            SELECT * FROM academic_documents
            WHERE student_id = ? AND doc_type = ?
            ORDER BY created_at DESC
        """, (student_id, doc_type))
    else:
        cursor.execute("""
            SELECT * FROM academic_documents
            WHERE student_id = ?
            ORDER BY created_at DESC
        """, (student_id,))

    rows = cursor.fetchall()
    connection.close()
    return rows


def delete_academic_doc(doc_id):
    """Delete an academic document record."""
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute("DELETE FROM academic_documents WHERE id = ?", (doc_id,))
    connection.commit()
    deleted = cursor.rowcount > 0
    connection.close()
    return deleted
