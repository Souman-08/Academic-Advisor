"""
AI Academic Advisor LLM Interface (PDR Section 11 & 15)
Integrates with OpenAI / Gemini LLM APIs with intelligent rule-based fallback.
"""

import os
from dotenv import load_dotenv
from ai.prompts import build_system_prompt
from academic.advisor import answer_question, get_academic_context
from academic.performance import get_performance_summary

load_dotenv()


def get_llm_client():
    """Initialize and return LLM client if configured."""
    # Check OpenAI or Gemini keys
    openai_key = os.getenv("OPENAI_API_KEY") or os.getenv("AI_API_KEY")
    gemini_key = os.getenv("GEMINI_API_KEY")

    api_key = openai_key or gemini_key

    if not api_key or api_key.strip() in ("", "YOUR_REAL_API_KEY", "your_openai_api_key_here", "your_key_here"):
        return None, None

    try:
        from openai import OpenAI
        base_url = os.getenv("OPENAI_BASE_URL")
        # If Gemini key is provided with OpenAI compatibility
        if gemini_key and not openai_key:
            base_url = base_url or "https://generativelanguage.googleapis.com/v1beta/openai/"
            model = os.getenv("AI_MODEL", "gemini-1.5-flash")
            client = OpenAI(api_key=gemini_key.strip(), base_url=base_url)
        else:
            model = os.getenv("AI_MODEL", "gpt-4o-mini")
            client = OpenAI(api_key=api_key.strip(), base_url=base_url) if base_url else OpenAI(api_key=api_key.strip())

        return client, model
    except Exception:
        return None, None


def ask_ai_advisor(question, student, subjects, tasks, chat_history=None):
    """
    Generate an intelligent, personalized academic advisor response (PDR Section 15).
    Attempts LLM API first; falls back gracefully to smart rule-based engine.
    """
    client, model = get_llm_client()
    summary = get_performance_summary(subjects)

    if client:
        try:
            system_prompt = build_system_prompt(student, subjects, tasks, summary)
            messages = [{"role": "system", "content": system_prompt}]

            # Add recent conversation history if provided (last 6 messages)
            if chat_history:
                for msg in chat_history[-6:]:
                    if msg.get("role") in ("user", "assistant") and msg.get("content"):
                        messages.append({"role": msg["role"], "content": msg["content"]})

            # Add current user prompt
            messages.append({"role": "user", "content": question})

            # Call LLM
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.6,
                max_tokens=900
            )

            if response.choices and response.choices[0].message.content:
                return response.choices[0].message.content.strip()

        except Exception as e:
            # If LLM API call fails (rate limit, quota, invalid key, network), fallback
            print(f"[AI Advisor Warning] LLM API call failed: {e}. Using rule-based advisor fallback.")

    # Fallback to local intelligent rule-based engine
    return answer_question(question, student, subjects, tasks)
