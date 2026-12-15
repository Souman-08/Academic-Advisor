"""
AI Study Material & Mini-Quiz Generator (Upgrade #20)
Generates structured concept notes, practice problems, formulas, and interactive quizzes.
"""

import json
from ai.advisor import get_llm_client
from academic.recommendations import find_subject_details


def get_heuristic_study_material(subject_name, topic_name, difficulty="Medium"):
    """
    Fallback generator producing comprehensive curriculum notes and quizzes offline.
    """
    details = find_subject_details(subject_name)
    topic = topic_name or (details["topics"][0] if details.get("topics") else f"Core Foundations of {subject_name}")

    quick_notes = f"""### 📖 Quick Concept Notes: {topic}
**Subject:** {subject_name} | **Difficulty Level:** {difficulty}

1. **Fundamental Definition:**
   {topic} is a critical component in {subject_name}. It establishes the theoretical model and practical algorithms used in modern software and computing architectures.

2. **Core Mechanisms & Principles:**
   - **Operational Flow:** How input states transition to processed outputs within the subsystem.
   - **Resource Management:** Balancing throughput, response latency, and memory footprint.
   - **Edge Cases & Failure Modes:** Handling deadlocks, race conditions, boundary overflows, and exception states.

3. **Key Real-World Application:**
   Used widely across modern operating system kernels, cloud microservices, database storage engines, and high-performance computing pipelines."""

    key_formulas = f"""### 💡 Important Rules & Formulas
- **Efficiency Metric:** $E = \\frac{{\\text{{Useful Work}}}}{{\\text{{Total Execution Time}}}} \\times 100\\%$
- **Amdahl's Scalability:** $S(N) = \\frac{{1}}{{(1 - P) + \\frac{{P}}{{N}}}}$
- **Turnaround Time:** $\\text{{TAT}} = \\text{{Completion Time}} - \\text{{Arrival Time}}$
- **Waiting Time:** $\\text{{WT}} = \\text{{Turnaround Time}} - \\text{{Burst Time}}$"""

    practice_questions = [
        {
            "id": 1,
            "question": f"Explain the primary trade-off encountered when optimizing {topic} for throughput versus latency.",
            "hint": "Consider context switching overhead and queue lengths.",
            "answer": "Maximizing throughput requires larger batch sizes and fewer context switches, which increases the turnaround/latency for individual short requests. Minimizing latency requires frequent preemptive scheduling, increasing overhead."
        },
        {
            "id": 2,
            "question": f"Given a burst requirement of 12ms and an arrival time of 0ms, calculate the waiting time under non-preemptive FCFS if the previous job took 8ms.",
            "hint": "Waiting time is the difference between start time and arrival time.",
            "answer": "Start time is 8ms. Arrival time is 0ms. Therefore, Waiting Time = 8ms - 0ms = 8ms."
        },
        {
            "id": 3,
            "question": f"How does {topic} maintain consistency during concurrent execution?",
            "hint": "Think about mutual exclusion primitives (Semaphores, Mutex, Atomic operations).",
            "answer": "By implementing synchronization locks, atomic compare-and-swap operations, and memory barriers to ensure critical sections are executed sequentially."
        }
    ]

    quiz = [
        {
            "id": 1,
            "question": f"What is the primary objective of {topic} in {subject_name}?",
            "options": [
                "A) Maximize CPU utilization and fair resource sharing",
                "B) Eliminate all hardware interrupts completely",
                "C) Increase program file size on disk",
                "D) Disable caching to save power"
            ],
            "correct": "A",
            "correct_index": 0,
            "explanation": "The core objective of resource and scheduling subsystems is maximizing throughput while ensuring fair resource allocation."
        },
        {
            "id": 2,
            "question": "Which scheduling algorithm is prone to the 'Convoy Effect'?",
            "options": [
                "A) Round Robin (RR)",
                "B) First-Come, First-Served (FCFS)",
                "C) Shortest Job First (SJF)",
                "D) Multi-level Feedback Queue"
            ],
            "correct": "B",
            "correct_index": 1,
            "explanation": "In FCFS, short processes getting stuck behind a long CPU-bound process causes the convoy effect."
        },
        {
            "id": 3,
            "question": "Which condition is NOT strictly required for a deadlock to occur?",
            "options": [
                "A) Mutual Exclusion",
                "B) Hold and Wait",
                "C) Preemption allowed by kernel",
                "D) Circular Wait"
            ],
            "correct": "C",
            "correct_index": 2,
            "explanation": "No preemption is a necessary condition for deadlock. If preemption is allowed, deadlocks cannot occur."
        },
        {
            "id": 4,
            "question": "What is the optimal strategy when preparing for university exams on this topic?",
            "options": [
                "A) Passive reading without solving questions",
                "B) Memorizing only unit 1",
                "C) Solving previous year numericals and practicing architecture diagrams",
                "D) Skipping theory completely"
            ],
            "correct": "C",
            "correct_index": 2,
            "explanation": "Practicing past exam numericals and architectural flowcharts yields the highest grade retention."
        }
    ]

    return {
        "subject": subject_name,
        "topic": topic,
        "difficulty": difficulty,
        "quick_notes": quick_notes,
        "key_formulas": key_formulas,
        "practice_questions": practice_questions,
        "practice_problems": practice_questions,
        "quiz": quiz,
        "mini_quiz": quiz
    }


def generate_study_material_ai(subject_name, topic_name, difficulty="Medium"):
    """
    Generate study material using LLM if available, falling back to heuristic generator.
    """
    client, model = get_llm_client()

    if client:
        try:
            prompt = f"""You are an expert technical professor and tutor.
Create a comprehensive study kit for:
Subject: {subject_name}
Topic: {topic_name}
Difficulty: {difficulty}

Return STRICT JSON format with exactly these keys:
{{
  "quick_notes": "Markdown string containing summary, definitions, core working mechanisms",
  "key_formulas": "Markdown string containing formulas and key rules",
  "practice_questions": [
     {{"id": 1, "question": "...", "hint": "...", "answer": "..."}},
     {{"id": 2, "question": "...", "hint": "...", "answer": "..."}},
     {{"id": 3, "question": "...", "hint": "...", "answer": "..."}}
  ],
  "quiz": [
     {{"id": 1, "question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "A", "correct_index": 0, "explanation": "..."}},
     {{"id": 2, "question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "B", "correct_index": 1, "explanation": "..."}},
     {{"id": 3, "question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "C", "correct_index": 2, "explanation": "..."}},
     {{"id": 4, "question": "...", "options": ["A) ...", "B) ...", "C) ...", "D) ..."], "correct": "D", "correct_index": 3, "explanation": "..."}}
  ]
}}
"""
            response = client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            content = response.choices[0].message.content
            parsed = json.loads(content)
            parsed["subject"] = subject_name
            parsed["topic"] = topic_name
            parsed["difficulty"] = difficulty
            parsed["mini_quiz"] = parsed.get("quiz", [])
            parsed["practice_problems"] = parsed.get("practice_questions", [])
            return parsed
        except Exception as e:
            print(f"[Study Material Gen] LLM call failed: {e}. Using offline generator.")

    return get_heuristic_study_material(subject_name, topic_name, difficulty)
