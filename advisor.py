from database.models import (
    get_student,
    get_student_subjects,
    get_student_tasks
)
from academic.performance import get_performance_summary
from academic.study_planner import generate_daily_plan
from utils.helpers import to_dict_item, format_duration


def get_academic_context(student_id):
    """
    Collect all academic information for the student:
    profile, subjects, tasks, performance summary, and study schedule.
    """
    student = get_student(student_id)
    subjects = get_student_subjects(student_id)
    tasks = get_student_tasks(student_id)
    summary = get_performance_summary(subjects)
    s_dict = to_dict_item(student)
    daily_hours = float(s_dict.get("study_hours", 3.0) or 3.0)
    study_plan = generate_daily_plan(subjects, daily_hours, tasks)

    return {
        "student": student,
        "subjects": subjects,
        "tasks": tasks,
        "summary": summary,
        "study_plan": study_plan
    }


def generate_basic_advice(student, subjects, tasks):
    """Generate a comprehensive rule-based academic advisory overview."""
    if not subjects:
        return "You don't have any subjects recorded yet. Please add your subjects and current marks to get personalized academic advice."

    s_dict = to_dict_item(student)
    summary = get_performance_summary(subjects)
    weakest = summary["strongest"] if not summary["weakest"] else summary["weakest"]
    strongest = summary["strongest"]
    clean_tasks = [to_dict_item(t) for t in tasks]
    pending_tasks = [t for t in clean_tasks if t.get("status") != "Completed"]
    study_hours = float(s_dict.get("study_hours", 3.0) or 3.0)

    lines = [
        f"### 📋 Academic Summary for {s_dict.get('name', 'Student')}",
        f"- **Program:** {s_dict.get('degree', 'B.Tech')} ({s_dict.get('branch', 'CSE')}) — Year {s_dict.get('year', 2)}, Semester {s_dict.get('semester', 4)}",
        f"- **Academic Average:** **{summary['average']:.1f}%** (Estimated GPA: **{summary['estimated_gpa']:.2f}/10.0**)",
        f"- **🟢 Strongest Subject:** **{strongest['name']}** ({strongest['marks']:.0f}%)",
        f"- **🔴 Subject Needing Attention:** **{weakest['name']}** ({weakest['marks']:.0f}%)",
        f"- **🎯 Target Career Goal:** **{s_dict.get('career_goal', 'Software Developer')}**",
        f"- **⏱️ Daily Study Time:** **{study_hours:.1f} hours/day**",
        f"- **📌 Active Tasks:** **{len(pending_tasks)} pending deadlines**"
    ]

    if summary["weak_subjects"]:
        weak_names = ", ".join([f"{s['name']} ({s['marks']:.0f}%)" for s in summary["weak_subjects"]])
        lines.append(f"\n💡 **Immediate Priority:** {weak_names} should receive the highest priority because of current score.")

    return "\n".join(lines)


def answer_question(question, student, subjects, tasks):
    """
    Intelligent rule-based fallback QA engine for when LLM API keys are unavailable.
    Accurately handles all questions from PDR Section 7.
    """
    q = question.lower().strip()
    s_dict = to_dict_item(student)
    summary = get_performance_summary(subjects)
    weakest = summary["weakest"]
    strongest = summary["strongest"]
    clean_tasks = [to_dict_item(t) for t in tasks]
    pending_tasks = [t for t in clean_tasks if t.get("status") != "Completed"]
    study_hours = float(s_dict.get("study_hours", 3.0) or 3.0)

    if not subjects:
        return "Please add your subjects and marks first so I can provide customized academic guidance."

    # Concept Explanations (PDR Section 15 & Mockup UI)
    if any(k in q for k in ["process and thread", "process vs thread", "difference between process", "thread vs process", "process or thread"]):
        return (
            "Sure! Here's a simple explanation:\n\n"
            "**Process:**\n"
            "- Independent program in execution.\n"
            "- Has its own memory space.\n"
            "- Heavier to create and manage.\n\n"
            "**Thread:**\n"
            "- Lightweight part of a process.\n"
            "- Shares memory with other threads of the same process.\n"
            "- Faster to create and switch.\n\n"
            "💡 *Key takeaway: Use multithreading for I/O bound tasks and multiprocessing for isolated CPU-heavy workloads.*"
        )

    if any(k in q for k in ["virtual memory", "paging", "page replacement", "page fault", "tlb"]):
        return (
            "### 💾 Virtual Memory & Paging Explained\n\n"
            "**Virtual Memory** gives the illusion of a very large memory space by mapping virtual addresses to physical RAM and secondary disk storage.\n\n"
            "1. **Pages vs Frames:** Virtual memory is divided into fixed-size **Pages**; physical RAM is divided into matching **Frames** (typically 4 KB).\n"
            "2. **Page Table & TLB:** Hardware translates addresses using a Page Table, accelerated by the **TLB (Translation Lookaside Buffer)** for single-cycle lookups.\n"
            "3. **Page Fault:** When a referenced page is not in physical RAM, the CPU triggers an interrupt, fetches the page from swap disk, and updates the table.\n"
            "4. **Replacement Algorithms:** **LRU (Least Recently Used)**, **FIFO**, and **Optimal** (Belady's theoretical benchmark)."
        )

    if any(k in q for k in ["deadlock", "banker", "coffman"]):
        return (
            "### 🔒 Deadlock & Prevention in Operating Systems\n\n"
            "A **Deadlock** occurs when a set of concurrent processes are permanently blocked because each holds a resource while waiting for another.\n\n"
            "**4 Necessary Coffman Conditions:**\n"
            "1. **Mutual Exclusion:** Resources cannot be shared simultaneously.\n"
            "2. **Hold and Wait:** A process holds resources while requesting new ones.\n"
            "3. **No Preemption:** Resources cannot be forcibly revoked.\n"
            "4. **Circular Wait:** Closed chain of processes where each waits for resource held by the next.\n\n"
            "**Resolution:** Break any of the 4 conditions, or use **Banker's Algorithm** for safe-state avoidance."
        )

    if any(k in q for k in ["tcp vs udp", "tcp or udp", "osi layer", "transport layer"]):
        return (
            "### 🌐 TCP vs UDP: Key Differences\n\n"
            "- **TCP (Transmission Control Protocol):** Connection-oriented (3-way handshake: SYN, SYN-ACK, ACK), reliable with guaranteed delivery, in-order packets, flow control & congestion control. Used for **HTTP/HTTPS, Email, File Transfers**.\n"
            "- **UDP (User Datagram Protocol):** Connectionless, lightweight (8-byte header), best-effort delivery without retransmissions, zero connection setup latency. Used for **Video Streaming, VoIP, Online Gaming, DNS**.\n\n"
            "💡 *Rule of thumb: Choose TCP for data accuracy; choose UDP for speed and real-time responsiveness.*"
        )

    if any(k in q for k in ["acid", "normalization", "1nf", "2nf", "3nf", "bcnf", "database transaction"]):
        return (
            "### 🗄️ Database ACID Properties & Normalization\n\n"
            "**ACID Guarantees:**\n"
            "- **Atomicity:** All operations in a transaction succeed, or the entire transaction is rolled back.\n"
            "- **Consistency:** Transitions the database only between valid states conforming to schema constraints.\n"
            "- **Isolation:** Concurrent transactions execute without interfering with one another.\n"
            "- **Durability:** Committed transactions permanently persist even during system power loss.\n\n"
            "**Normalization Levels:**\n"
            "- **1NF:** Atomic cell values, unique column names, no repeating groups.\n"
            "- **2NF:** 1NF + No partial dependencies (every non-key attribute fully dependent on primary key).\n"
            "- **3NF:** 2NF + No transitive dependencies ($A \\rightarrow B \\rightarrow C$).\n"
            "- **BCNF:** Boyce-Codd Normal Form: for every functional dependency $X \\rightarrow Y$, $X$ must be a superkey."
        )

    if any(k in q for k in ["summarize notes", "summarize", "how to summarize"]):
        return (
            "### 📝 AI High-Yield Notes Summarization Framework\n\n"
            "Here is the proven 3-step technical notes summarization method:\n\n"
            "1. **Identify the Core 20%:** Scan the unit for fundamental definitions, boundary conditions, and repeated exam questions.\n"
            "2. **Formula & Architecture Cheat Sheet:** Draw block diagrams (e.g. CPU architecture, OSI layers, B-Trees) and write key formulas on one page.\n"
            "3. **Active Recall Testing:** Turn headings into questions and test yourself before looking at the answers."
        )

    if any(k in q for k in ["solve a doubt", "solve doubt", "doubt", "help me understand"]):
        return (
            "### 💡 AI Doubt Solving Assistant\n\n"
            "I'm ready to solve your doubt! Please tell me:\n"
            "1. Which subject or concept are you working on? (e.g., DSA graphs, OS scheduling, DBMS queries)\n"
            "2. What question or problem are you trying to solve?\n"
            "3. Where are you getting stuck?\n\n"
            "Type your exact question and I will break it down step-by-step!"
        )

    if any(k in q for k in ["create a quiz", "quiz me", "quick quiz", "practice quiz"]):
        return (
            "### 🎯 Quick Assessment Quiz\n\n"
            "**Q1 (OS):** Which condition is NOT necessary for a deadlock?\n"
            "A) Mutual Exclusion  B) Circular Wait  C) Preemption  D) Hold & Wait\n\n"
            "**Q2 (DSA):** What is the worst-case search time complexity of a balanced AVL tree?\n"
            "A) $O(1)$  B) $O(\\log n)$  C) $O(n)$  D) $O(n \\log n)$\n\n"
            "**Q3 (Networks):** Which protocol is connectionless and lightweight?\n"
            "A) TCP  B) UDP  C) FTP  D) SSH\n\n"
            "---\n"
            "💡 *Answers: 1: C (Preemption breaks deadlock), 2: B ($O(\\log n)$), 3: B (UDP is connectionless).*"
        )

    if any(k in q for k in ["my cgpa", "my gpa", "my average", "my marks", "current standing", "how am i doing"]):
        avg = summary['average']
        gpa = summary['estimated_gpa']
        return (
            f"### 📊 Your Current Academic Standing\n\n"
            f"- **Student:** **{s_dict.get('name', 'Student')}** ({s_dict.get('degree', 'B.Tech')} {s_dict.get('branch', 'CSE')})\n"
            f"- **Academic Average:** **{avg:.1f}%**\n"
            f"- **Estimated CGPA:** **{gpa:.2f} / 10.0**\n"
            f"- **Strongest Subject:** **{strongest['name'] if strongest else 'N/A'}** ({strongest['marks']:.0f}%)\n"
            f"- **Needs Attention:** **{weakest['name'] if weakest else 'N/A'}** ({weakest['marks']:.0f}%)\n"
            f"- **Active Deadlines:** **{len(pending_tasks)} tasks pending**\n\n"
            f"Keep consistent study hours to boost your score to the next grade tier! 🚀"
        )

    if any(k in q for k in ["explain a concept", "explain concept"]):
        return (
            "### 💡 Computer Science Concept Explainer\n\n"
            "I can explain any concept across your engineering curriculum! Some popular topics:\n\n"
            "- **Operating Systems:** Process vs Thread, Virtual Memory, Deadlocks, CPU Scheduling\n"
            "- **Data Structures:** Big-O Complexity, BST vs AVL, Hash Tables, Dynamic Programming\n"
            "- **Databases:** ACID Properties, BCNF Normalization, Indexing (B+ Trees)\n"
            "- **Computer Networks:** TCP vs UDP, 3-Way Handshake, OSI Layers, Subnetting\n\n"
            "Ask me about any of these topics or type your own concept!"
        )

    # 1. Study Plan / "What should I study today?" / "Which subject should I study?"
    if any(k in q for k in ["what should i study", "which subject should i study", "which subject", "what to study", "where should i start", "study today", "study plan", "today's plan", "schedule", "routine", "hours today"]):
        plan = generate_daily_plan(subjects, study_hours, tasks)
        if not plan:
            return "Unable to generate study plan. Please verify your subjects."

        res = [
            f"### 📚 Personalized Study Plan for Today ({study_hours:.1f} Hours Budget)\n",
            f"Based on your profile ({s_dict.get('degree', 'B.Tech')} Sem {s_dict.get('semester', 4)}) and weak areas, here is your prioritized plan:\n"
        ]
        for idx, item in enumerate(plan, 1):
            prio_badge = "🔴 High Priority" if item["marks"] < 65 else ("🟡 Medium Priority" if item["marks"] < 80 else "🟢 Revision")
            res.append(f"**{idx}. {item['subject']} — {item['duration_formatted']}** ({prio_badge})")
            res.append(f"   - *Action:* {item['activity']}")
            if item.get("urgent_task"):
                res.append(f"   - *🚨 Deadline Task:* {item['urgent_task']}")
            res.append("")
        res.append("💡 *Guidance: Start with your highest priority weak subject while your focus is highest.*")
        return "\n".join(res)

    # 1b. Pending Tasks & Deadlines
    if any(k in q for k in ["pending task", "pending tasks", "my tasks", "deadlines", "assignments", "upcoming deadlines", "due date"]):
        if not pending_tasks:
            return "🎉 You currently have **no pending tasks or deadlines**! All your coursework assignments are up to date."
        res = [f"### 📌 Pending Tasks & Deadlines ({len(pending_tasks)} Active)\n"]
        for idx, t in enumerate(pending_tasks, 1):
            prio = t.get('priority', 'Medium')
            badge = "🔴 High" if prio == "High" else ("🟡 Medium" if prio == "Medium" else "🟢 Low")
            res.append(f"**{idx}. {t.get('title', 'Task')}** ({t.get('subject', 'General')}) — Priority: {badge}")
            res.append(f"   - *Due:* {t.get('due_date', 'Upcoming')} | *Est. Time:* {t.get('estimated_hours', 2)} hrs")
        return "\n".join(res)

    # 1c. Available Study Hours
    if any(k in q for k in ["study hour", "study hours", "hours do i have", "how many hours", "daily hours", "available time"]):
        return (
            f"### ⏱️ Your Daily Study Budget: **{study_hours:.1f} Hours/Day**\n\n"
            f"Recommended allocation based on your current performance:\n"
            f"- **🔴 High Priority Focus ({weakest['name'] if weakest else 'Weak Subjects'}):** ~{(study_hours * 0.5):.1f} hours\n"
            f"- **🟡 Practice & Assignments (Active Tasks):** ~{(study_hours * 0.3):.1f} hours\n"
            f"- **🟢 Revision & Core Concepts ({strongest['name'] if strongest else 'Review'}):** ~{(study_hours * 0.2):.1f} hours\n\n"
            f"You can adjust your daily study hours in your Profile settings anytime."
        )

    # 1d. Attendance Advice
    if any(k in q for k in ["attendance", "bunk", "attendance calculator"]):
        return (
            "### 📊 Attendance Advice & Tracker\n\n"
            "University regulations require maintaining at least **75% attendance** in each enrolled course.\n\n"
            "- Always prioritize attending courses with scores below 70% or low credit margins.\n"
            "- Use the **Attendance Calculator** in Career & Campus Tools to simulate how many classes you can safely miss or must attend!"
        )

    # 1e. CGPA Booster Advice
    if any(k in q for k in ["cgpa planner", "target cgpa", "get 9 cgpa", "improve cgpa", "reach 8.5", "target gpa"]):
        curr_gpa = summary['estimated_gpa']
        return (
            f"### 🎯 CGPA Booster Strategy (Current Estimated: {curr_gpa:.2f})\n\n"
            f"To maximize your CGPA:\n"
            f"1. **Prioritize 4-Credit Courses:** High-credit courses like Data Structures & Algorithms and Operating Systems have the largest statistical impact on your SGPA.\n"
            f"2. **Ace Internal Assessments (CIE):** Internal assignments, quizzes, and lab evaluations make up 40-50% of your grade and are highly controllable.\n"
            f"3. Use the **CGPA Planner** tool to map target grades across all remaining semesters."
        )

    # 2. Subject Improvement / "How can I improve my OS marks?"
    if any(k in q for k in ["improve", "os marks", "operating system", "weakest", "weak subject", "low mark", "fail", "score better", "boost"]):
        target_subj = "Operating Systems" if "os" in q or "operating" in q else (weakest['name'] if weakest else "your courses")
        curr_score = f"{weakest['marks']:.0f}%" if weakest else "current score"
        return (
            f"### 📈 Strategy to Improve Marks in {target_subj} (Current: {curr_score})\n\n"
            f"1. **Allocate Dedicated Daily Blocks:** Dedicate at least **1 to 1.5 hours** of your {study_hours:.1f}h daily budget to {target_subj}.\n"
            f"2. **Master Core High-Weight Units:**\n"
            f"   - CPU Scheduling Algorithms (FCFS, SJF, Round Robin calculations)\n"
            f"   - Process Synchronization (Producer-Consumer, Reader-Writer semaphores)\n"
            f"   - Deadlock Prevention & Banker's Avoidance Algorithm\n"
            f"   - Paging, Virtual Memory & Page Replacement (FIFO, LRU, Optimal)\n"
            f"3. **Solve Previous Year Exam Questions:** 60-70% of university exam patterns repeat around standard numericals and architecture diagrams.\n"
            f"4. **Active Recall Practice:** Explain scheduling algorithms on paper without looking at solutions.\n"
            f"5. **Refer to Curated Resources:** Check OSTEP (Operating Systems: Three Easy Pieces) and NPTEL lecture series."
        )

    # 3. Python vs Java / "Should I learn Python or Java first?"
    if any(k in q for k in ["python or java", "learn first", "java or python", "which language"]):
        goal = s_dict.get("career_goal", "Software Developer")
        if "ai" in goal.lower() or "machine" in goal.lower() or "data" in goal.lower():
            rec_lang = "Python"
            reason = f"Since your career goal is **{goal}**, **Python** is the industry standard for NumPy, Pandas, Scikit-Learn, PyTorch, and AI development."
        else:
            rec_lang = "Java or C++"
            reason = f"For core Software Development and mastering Object-Oriented principles & Data Structures, **Java/C++** will build very strong fundamentals, followed by Python."

        return (
            f"### 🐍 Python vs ☕ Java: Recommendation for You\n\n"
            f"**Recommendation:** Learn **{rec_lang}** first!\n\n"
            f"**Rationale:**\n"
            f"- {reason}\n"
            f"- **Python Advantages:** Clean syntax, fast prototyping, unmatched ecosystem for Machine Learning, Data Science, and Scripting.\n"
            f"- **Java Advantages:** Strict static typing, enterprise backend dominance (Spring Boot), Android development, and deep OOP concepts.\n\n"
            f"💡 *Actionable Advice:* Master core DSA and syntax in one language for 2-3 months before switching to the other."
        )

    # 4. Career Skills / "What skills do I need for AI/ML?"
    if any(k in q for k in ["skills do i need", "ai/ml", "machine learning skills", "career skill", "roadmap for ai"]):
        return (
            f"### 🤖 Skills Roadmap for AI/ML Engineer (PDR Section 9)\n\n"
            f"To achieve your goal as an **AI/ML Engineer**, follow this progressive skill roadmap:\n\n"
            f"1. **Python Programming:** OOP, list comprehensions, data structures, scripting\n"
            f"2. **Mathematics & Foundations:** Linear Algebra (Matrix ops, Eigenvalues), Multivariate Calculus, Probability & Statistics\n"
            f"3. **Data Handling:** NumPy (array math), Pandas (data manipulation & cleaning)\n"
            f"4. **Data Visualization:** Matplotlib, Seaborn, exploratory data analysis (EDA)\n"
            f"5. **Machine Learning:** Scikit-Learn (Linear/Logistic Regression, Random Forests, SVM, XGBoost), Cross-Validation\n"
            f"6. **Deep Learning:** PyTorch / TensorFlow, CNNs (Computer Vision), Transformers, LLMs & Vector Databases\n"
            f"7. **Portfolio Projects & Internship:** Deploy 2-3 end-to-end applications on Streamlit/FastAPI to showcase to recruiters.\n\n"
            f"*Check the **🎯 Career** tab for your current readiness score and semester projects!*"
        )

    # 5. Exam Preparation / "How should I prepare for my semester exams?"
    if any(k in q for k in ["prepare for my semester exams", "semester exam", "exam preparation", "exam prep"]):
        return (
            f"### 📝 Semester Exam Preparation Strategy\n\n"
            f"Here is a structured 4-step preparation framework for Semester {s_dict.get('semester', 4)}:\n\n"
            f"1. **Triage by Priority:** Start immediately with **{weakest['name'] if weakest else 'your lowest-scoring course'}** to prevent backlogs.\n"
            f"2. **The 80/20 Rule for Syllabus:** Analyze past 3 years' question papers; identify the 20% high-frequency topics that generate 80% of exam marks.\n"
            f"3. **Create Formula & Theorem Cheat Sheets:** Summarize definitions, time complexities, and key circuit/block diagrams for rapid revision.\n"
            f"4. **Timed Mock Solves:** Practice solving 1 full previous exam paper in 3 hours under test conditions.\n"
            f"5. **Integrate Deadlines:** Ensure all pending submissions ({len(pending_tasks)} active) are submitted at least 3 days before exams begin."
        )

    # 6. Strongest & Weakest Subjects
    if any(k in q for k in ["strongest", "best subject", "highest mark"]):
        return f"Your strongest subject is **{strongest['name']}** with **{strongest['marks']:.0f}%**! Keep maintaining this strength with light weekly revision."

    if any(k in q for k in ["weakest", "worst subject", "lowest"]):
        return f"Your weakest subject is **{weakest['name']}** with **{weakest['marks']:.0f}%**. Allocate at least 50% of your daily study time to this subject."

    # Default contextual overview
    return (
        f"Hello {s_dict.get('name', 'Student')}! I am your AI Academic Advisor. "
        f"I am tracking your {s_dict.get('degree', 'B.Tech')} {s_dict.get('branch', 'CSE')} coursework (Current Average: {summary['average']:.1f}%). "
        f"You can ask me:\n"
        f"- 📅 *'What should I study today?'*\n"
        f"- 📉 *'How can I improve my OS marks?'*\n"
        f"- 🐍 *'Should I learn Python or Java first?'*\n"
        f"- 🤖 *'What skills do I need for AI/ML?'*\n"
        f"- 📝 *'How should I prepare for my semester exams?'*\n"
        f"- ⏱️ *'I have 3 hours today. What should I study?'*"
    )