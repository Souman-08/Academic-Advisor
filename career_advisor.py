"""
Career Advisor & Roadmap Engine (PDR Section 9 & 14)
Provides industry skill roadmaps, skill matching, and tailored project ideas.
"""

from utils.helpers import to_dict_item

CAREER_PROFILES = {
    "AI/ML Engineer": {
        "title": "AI/ML Engineer",
        "description": "Design and deploy intelligent machine learning systems, neural networks, and data-driven pipelines.",
        "core_skills": [
            "Python",
            "Mathematics",
            "NumPy",
            "Pandas",
            "Data Visualization",
            "Machine Learning",
            "Deep Learning",
            "Projects",
            "Internship"
        ],
        "visual_roadmap": "Python ➔ Mathematics ➔ NumPy ➔ Pandas ➔ Data Visualization ➔ Machine Learning ➔ Deep Learning ➔ Projects ➔ Internship",
        "relevant_subjects": [
            "Data Structure and Algorithms",
            "Discrete Mathematics",
            "Machine Learning",
            "Python Programming",
            "Deep Learning",
            "Database Management Systems"
        ],
        "roadmap": [
            {"phase": "1. Foundations", "skills": "Python syntax, OOP, Linear Algebra, Multivariable Calculus, Probability & Statistics"},
            {"phase": "2. Data Handling & Math", "skills": "NumPy array operations, Pandas DataFrames, Matplotlib & Seaborn Visualization"},
            {"phase": "3. Machine Learning", "skills": "Supervised & Unsupervised Learning, Scikit-Learn, Feature Engineering, Cross-Validation"},
            {"phase": "4. Deep Learning & LLMs", "skills": "PyTorch / TensorFlow, Neural Networks, CNNs, Transformers, Vector DBs, Prompt Engineering"},
            {"phase": "5. Projects & Internship", "skills": "End-to-End Streamlit/FastAPI AI Web Apps, Kaggle Competitions, Resume Portfolio, Internship"}
        ],
        "project_ideas": [
            {"level": "Beginner", "title": "Exploratory Data Analysis on Real-world Datasets", "desc": "Clean, analyze, and visualize student performance or housing dataset using Pandas and Seaborn."},
            {"level": "Intermediate", "title": "End-to-End Disease or Churn Prediction Web App", "desc": "Train a Random Forest / XGBoost model and deploy an interactive prediction UI using Streamlit."},
            {"level": "Advanced", "title": "Retrieval-Augmented Generation (RAG) Document QA Assistant", "desc": "Build an AI academic assistant using LangChain, Vector Embeddings, and LLM APIs."}
        ]
    },
    "Software Developer": {
        "title": "Software Developer",
        "description": "Build modern, reliable software systems, algorithms, and backend services.",
        "core_skills": [
            "C++",
            "Java/Python",
            "DSA",
            "DBMS",
            "Git"
        ],
        "visual_roadmap": "Programming Language (C++/Java/Python) ➔ DSA ➔ DBMS & SQL ➔ System Design Basics ➔ Full Stack Projects ➔ Git & CI/CD ➔ Internship",
        "relevant_subjects": [
            "Data Structure and Algorithms",
            "Operating Systems",
            "Database Management Systems",
            "Software Engineering",
            "Object Oriented Programming"
        ],
        "roadmap": [
            {"phase": "1. Core Language & DSA", "skills": "Master C++, Java, or Python; solve 150+ LeetCode problems across arrays, trees, and graphs."},
            {"phase": "2. Database & SQL", "skills": "Relational schema design, SQL complex queries, indexing, normalization (DBMS)."},
            {"phase": "3. Low Level & Architecture", "skills": "OOP principles, Design Patterns (Factory, Singleton), Operating Systems fundamentals."},
            {"phase": "4. Project Development", "skills": "Build 2 full-stack CRUD applications with authentication, REST APIs, and SQLite/PostgreSQL."},
            {"phase": "5. Version Control & Placement", "skills": "Git workflow, GitHub collaboration, mock technical interviews, internship preparation."}
        ],
        "project_ideas": [
            {"level": "Beginner", "title": "Student Academic Tracker & CLI Tool", "desc": "Build a CLI or GUI application for calculating CGPA and organizing notes in Python/Java."},
            {"level": "Intermediate", "title": "Real-time Collaborative Task Board", "desc": "Develop a Kanban-style project management tool with RESTful API endpoints."},
            {"level": "Advanced", "title": "Distributed File & Caching Service", "desc": "Build a multi-threaded client-server architecture with in-memory caching and persistence."}
        ]
    },
    "Data Analyst": {
        "title": "Data Analyst",
        "description": "Transform data into actionable business insights through SQL, statistics, and interactive dashboards.",
        "core_skills": [
            "Python",
            "SQL",
            "Excel",
            "Statistics",
            "Power BI"
        ],
        "visual_roadmap": "Excel Advanced ➔ SQL Queries ➔ Statistics ➔ Python (Pandas/NumPy) ➔ Power BI / Tableau ➔ Business Case Studies ➔ Portfolio",
        "relevant_subjects": [
            "Database Management Systems",
            "Probability and Statistics",
            "Data Mining and Data Warehousing",
            "Big Data and Analytics"
        ],
        "roadmap": [
            {"phase": "1. Spreadsheets & Statistics", "skills": "Advanced Excel (VLOOKUP, Pivot Tables), Descriptive & Inferential Statistics."},
            {"phase": "2. Database Querying", "skills": "SQL aggregations, JOINS, window functions, subqueries, and stored procedures."},
            {"phase": "3. Data Wrangling in Python", "skills": "Pandas, NumPy, data cleaning, outlier detection, and automated report generation."},
            {"phase": "4. BI Dashboards", "skills": "Power BI / Tableau dashboard design, KPI tracking, DAX calculations, storytelling."},
            {"phase": "5. Business Capstone", "skills": "End-to-end business case study presentation, GitHub portfolio, internship applications."}
        ],
        "project_ideas": [
            {"level": "Beginner", "title": "Sales Performance Dashboard in Power BI", "desc": "Interactive dashboard tracking revenue, customer churn, and regional sales metrics."},
            {"level": "Intermediate", "title": "Customer Segmentation & RFM Analysis in Python", "desc": "Segment e-commerce customers using RFM scoring and statistical clustering."},
            {"level": "Advanced", "title": "Automated Market Intelligence Pipeline", "desc": "Web scraper collecting price trends, storing in SQL, and updating an executive dashboard."}
        ]
    },
    "Cloud & DevOps Engineer": {
        "title": "Cloud & DevOps Engineer",
        "description": "Automate infrastructure, manage cloud architectures, and optimize CI/CD pipelines.",
        "core_skills": [
            "Linux",
            "Networking",
            "Docker",
            "Kubernetes",
            "AWS / GCP",
            "CI/CD"
        ],
        "visual_roadmap": "Linux & Bash ➔ Computer Networks ➔ Docker Containerization ➔ Cloud Fundamentals (AWS) ➔ CI/CD Automation ➔ Kubernetes",
        "relevant_subjects": [
            "Operating Systems",
            "Computer Networks",
            "Cloud Computing",
            "System Software and Administration"
        ],
        "roadmap": [
            {"phase": "1. Linux & Networking", "skills": "Linux terminal, user management, bash scripts, TCP/IP, DNS, HTTP, SSH protocols."},
            {"phase": "2. Containers & Docker", "skills": "Dockerfiles, multi-stage builds, Docker Compose, networking, volume management."},
            {"phase": "3. Cloud Foundations", "skills": "AWS core services (EC2, S3, RDS, IAM, VPC), IAM policies, serverless Lambda."},
            {"phase": "4. CI/CD & Automation", "skills": "GitHub Actions pipelines, automated test runs, infrastructure as code (Terraform)."},
            {"phase": "5. Orchestration", "skills": "Kubernetes cluster architecture, pods, services, ingress, monitoring with Prometheus."}
        ],
        "project_ideas": [
            {"level": "Beginner", "title": "Dockerized Multi-Container Web App", "desc": "Containerize a web app and database using Docker Compose with automated health checks."},
            {"level": "Intermediate", "title": "Automated CI/CD Pipeline on GitHub Actions", "desc": "Automated linting, testing, and deployment to cloud infrastructure on git push."},
            {"level": "Advanced", "title": "Kubernetes Cluster Provisioning with Terraform", "desc": "Provision an AWS EKS cluster with Terraform and configure Prometheus monitoring."}
        ]
    },
    "Cybersecurity Specialist": {
        "title": "Cybersecurity Specialist",
        "description": "Protect systems, networks, and applications against security vulnerabilities and cyber threats.",
        "core_skills": [
            "Networking",
            "Linux Internals",
            "Cryptography",
            "OWASP Top 10",
            "Security Tools",
            "Python Scripting"
        ],
        "visual_roadmap": "Networking Basics ➔ Linux & OS ➔ Cryptography ➔ Web Security (OWASP) ➔ Penetration Testing Tools ➔ Security Auditing",
        "relevant_subjects": [
            "Computer Networks",
            "Operating Systems",
            "Data and Internet Security",
            "Cyber law and Ethics"
        ],
        "roadmap": [
            {"phase": "1. Networking & OS", "skills": "Deep TCP/IP packet analysis, Wireshark, Linux permissions, process isolation."},
            {"phase": "2. Cryptography & Security Foundations", "skills": "Symmetric/Asymmetric encryption, RSA, hashing (SHA-256), PKI, authentication."},
            {"phase": "3. Web & Application Security", "skills": "OWASP Top 10 vulnerabilities (SQL Injection, XSS, CSRF), Burp Suite testing."},
            {"phase": "4. Ethical Hacking & Labs", "skills": "Nmap network scanning, Metasploit, TryHackMe / HackTheBox challenge labs."},
            {"phase": "5. Security Auditing & Compliance", "skills": "Vulnerability assessment reporting, Cyber laws, incident response playbooks."}
        ],
        "project_ideas": [
            {"level": "Beginner", "title": "Home Lab Network Scanner & Vulnerability Audit", "desc": "Scan local virtual machines for misconfigurations using Nmap and Python scripts."},
            {"level": "Intermediate", "title": "OWASP Top 10 Web App Security Testing Lab", "desc": "Perform SQL injection and XSS penetration tests on DVWA with mitigation patches."},
            {"level": "Advanced", "title": "Network Intrusion Detection System in Python", "desc": "Packet sniffing script that alerts on suspicious network port scans in real time."}
        ]
    }
}


def get_all_career_profiles():
    """Return all available career profiles."""
    return CAREER_PROFILES


def get_career_profile(career_name):
    """Retrieve specific career profile or fallback to Software Developer."""
    if not career_name:
        return CAREER_PROFILES["Software Developer"]

    for key, profile in CAREER_PROFILES.items():
        if key.lower() in career_name.lower() or career_name.lower() in key.lower():
            return profile
    return CAREER_PROFILES["Software Developer"]


def analyze_career_readiness(student, subjects):
    """
    Analyze student readiness for their target career goal by checking
    completed subjects, marks, and interests.
    """
    s_dict = to_dict_item(student)
    career_goal = s_dict.get("career_goal") or "AI/ML Engineer"
    profile = get_career_profile(career_goal)

    clean_subjects = [to_dict_item(s) for s in subjects]
    relevant_subjects = profile.get("relevant_subjects", [])

    matched_subjects = []
    missing_subjects = []

    for rel in relevant_subjects:
        found = False
        for s in clean_subjects:
            s_name = s.get("name", "")
            s_marks = float(s.get("marks", 0.0))
            if rel.lower() in s_name.lower() or s_name.lower() in rel.lower():
                found = True
                matched_subjects.append({
                    "name": s_name,
                    "marks": s_marks,
                    "status": "Completed" if s_marks >= 50 else "Needs Improvement"
                })
                break
        if not found:
            missing_subjects.append(rel)

    # Calculate estimated readiness score
    total_req = len(relevant_subjects)
    completed_good = sum(1 for m in matched_subjects if m["marks"] >= 70)
    completed_pass = sum(1 for m in matched_subjects if 50 <= m["marks"] < 70)

    if total_req > 0:
        readiness_pct = int(((completed_good * 1.0 + completed_pass * 0.6) / total_req) * 100)
    else:
        readiness_pct = 50

    readiness_pct = min(100, max(20, readiness_pct))

    # Next skills to acquire from the roadmap
    core_skills = profile.get("core_skills", [])
    next_skills = core_skills[:3] if len(matched_subjects) < 2 else core_skills[2:5]

    return {
        "career_goal": profile["title"],
        "description": profile["description"],
        "readiness_score": readiness_pct,
        "visual_roadmap": profile.get("visual_roadmap", ""),
        "matched_subjects": matched_subjects,
        "missing_subjects": missing_subjects,
        "next_skills": next_skills,
        "all_core_skills": core_skills,
        "roadmap": profile.get("roadmap", []),
        "project_ideas": profile.get("project_ideas", [])
    }
