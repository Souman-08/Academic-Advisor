import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SUBJECTS_FILE = BASE_DIR / "data" / "subjects.json"


def load_subject_catalog():
    """Load curated subjects and resources catalog from JSON."""
    if not SUBJECTS_FILE.exists():
        return []
    try:
        with open(SUBJECTS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return []


def get_all_semesters():
    """Return sorted unique list of semesters available in catalog."""
    catalog = load_subject_catalog()
    semesters = sorted(list({item.get("semester", 1) for item in catalog}))
    return semesters if semesters else [1, 2, 3, 4, 5, 6, 7, 8]


def get_subjects_by_semester(semester=None):
    """Filter catalog subjects by semester number (1 to 8)."""
    catalog = load_subject_catalog()
    if semester is None or semester == "All":
        return catalog
    try:
        sem_int = int(semester)
        return [s for s in catalog if s.get("semester") == sem_int]
    except Exception:
        return catalog


def find_subject_details(subject_name):
    """Find catalog details for a subject by matching name or aliases."""
    catalog = load_subject_catalog()
    name_clean = subject_name.strip().lower()

    for item in catalog:
        if item["name"].lower() == name_clean:
            return item
        for alias in item.get("aliases", []):
            if alias.lower() == name_clean or alias.lower() in name_clean or name_clean in alias.lower():
                return item

    # Generic fallback if not explicitly in catalog
    return {
        "semester": 1,
        "name": subject_name,
        "category": "General Academic",
        "credits": 3,
        "topics": [
            f"Core Theoretical Foundations of {subject_name}",
            f"Important Problem Sets and Methodologies in {subject_name}",
            f"Previous Year Exam Questions & Case Studies for {subject_name}",
            f"Comprehensive Revision and Formula/Theorem Summaries"
        ],
        "resources": [
            {"name": "Standard University Recommended Textbook", "type": "Book", "url": "https://google.com"},
            {"name": "NPTEL / MIT OCW Video Lecture Series", "type": "Lectures", "url": "https://nptel.ac.in"},
            {"name": "GeeksforGeeks / Tutorialspoint Reference", "type": "Documentation", "url": "https://geeksforgeeks.org"}
        ]
    }


def get_subject_improvement_guide(subject_name, marks):
    """Generate curated topic recommendations and resources for subject improvement."""
    details = find_subject_details(subject_name)
    topics = details.get("topics", [])
    resources = details.get("resources", [])

    if marks < 50:
        advice_level = "Critical Intervention"
        study_strategy = "Focus on foundational concepts first. Review unit 1 & 2 definitions, solve standard solved examples, and practice high-frequency previous exam questions."
    elif marks < 70:
        advice_level = "Targeted Practice"
        study_strategy = "Solidify intermediate topics, debug difficult problem types, and complete regular timed quizzes."
    else:
        advice_level = "Mastery & Application"
        study_strategy = "Work on advanced problem solving, competitive questions, or hands-on mini-projects implementing this subject's concepts."

    return {
        "subject": subject_name,
        "marks": marks,
        "advice_level": advice_level,
        "strategy": study_strategy,
        "key_topics": topics,
        "recommended_resources": resources
    }
