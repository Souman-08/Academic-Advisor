import sqlite3
from pathlib import Path

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Database file
DATABASE_PATH = BASE_DIR / "academic_advisor.db"


def get_connection():
    """Create and return a thread-safe connection to the SQLite database with WAL mode."""
    connection = sqlite3.connect(DATABASE_PATH, timeout=30.0, check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA journal_mode = WAL")
    connection.execute("PRAGMA synchronous = NORMAL")
    return connection


def initialize_database():
    """Create all required database tables and handle schema migrations."""
    connection = get_connection()
    cursor = connection.cursor()

    # 1. Students table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            password_hash TEXT,
            session_token TEXT,
            age INTEGER,
            college TEXT,
            degree TEXT,
            branch TEXT,
            year INTEGER,
            semester INTEGER,
            career_goal TEXT,
            study_hours REAL DEFAULT 3.0,
            interests TEXT,
            learning_style TEXT DEFAULT 'Practice-based',
            preferred_time TEXT DEFAULT 'Evening',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Schema migration for students
    cursor.execute("PRAGMA table_info(students)")
    student_cols = [col["name"] for col in cursor.fetchall()]
    if "password_hash" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN password_hash TEXT")
    if "session_token" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN session_token TEXT")
    if "created_at" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN created_at TEXT")
    if "age" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN age INTEGER")
    if "college" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN college TEXT")
    if "interests" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN interests TEXT")
    if "learning_style" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN learning_style TEXT DEFAULT 'Practice-based'")
    if "preferred_time" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN preferred_time TEXT DEFAULT 'Evening'")
    if "xp" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN xp INTEGER DEFAULT 150")
    if "level" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN level INTEGER DEFAULT 1")
    if "badges_json" not in student_cols:
        cursor.execute("ALTER TABLE students ADD COLUMN badges_json TEXT DEFAULT '[]'")

    # 2. Subjects table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            marks REAL NOT NULL,
            credits INTEGER DEFAULT 3,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 3. Tasks table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            title TEXT NOT NULL,
            deadline TEXT,
            priority TEXT DEFAULT 'Medium',
            status TEXT DEFAULT 'Pending',
            task_type TEXT DEFAULT 'Assignment',
            difficulty TEXT DEFAULT 'Medium',
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # Schema migration for tasks
    cursor.execute("PRAGMA table_info(tasks)")
    task_cols = [col["name"] for col in cursor.fetchall()]
    if "task_type" not in task_cols:
        cursor.execute("ALTER TABLE tasks ADD COLUMN task_type TEXT DEFAULT 'Assignment'")
    if "difficulty" not in task_cols:
        cursor.execute("ALTER TABLE tasks ADD COLUMN difficulty TEXT DEFAULT 'Medium'")

    # 4. Study Sessions table (Live Study Timer Tracking)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            duration_minutes REAL NOT NULL,
            session_date TEXT NOT NULL,
            notes TEXT,
            completed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 5. Performance History table (Test & Trend Tracking)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS performance_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            assessment_name TEXT NOT NULL,
            score REAL NOT NULL,
            assessment_date TEXT NOT NULL,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 6. Study Plans table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS study_plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            plan_date TEXT NOT NULL,
            subject TEXT NOT NULL,
            duration REAL NOT NULL,
            activity TEXT,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 7. Attendance table (Campus Life & Academic Safety Net)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            total_classes INTEGER NOT NULL DEFAULT 0,
            attended_classes INTEGER NOT NULL DEFAULT 0,
            min_requirement_pct REAL DEFAULT 75.0,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    # 8. Academic Ingestion Documents table (Syllabus, PYQs, Lecture Notes)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS academic_documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            doc_type TEXT NOT NULL,
            title TEXT NOT NULL,
            content_text TEXT,
            analysis_json TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id)
                REFERENCES students(id)
                ON DELETE CASCADE
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":
    initialize_database()
    print("Database initialized successfully with all upgraded schemas!")