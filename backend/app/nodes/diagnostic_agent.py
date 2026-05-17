from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care
from app.tools.mcp_client import get_guideline_from_mcp

questions = [
    "What symptoms do you have?",
    "How long have you had these symptoms?",
    "Do you have fever?",
    "Do you have breathing difficulties?",
    "Are you taking any medications?"
]

def diagnostic_agent(state):
    question_count = state.get("question_count", 0)

    if question_count < 5:
        question = ask_patient(question_count)
        return {
            "messages": [{"role": "assistant", "content": question}],
            "question_count": question_count + 1,
            "next": "diagnostic_agent"
        }

    # Build structured Q&A
    answers = state.get("patient_answers", [])
    qa_lines = []
    for i, q in enumerate(questions):
        answer = answers[i] if i < len(answers) else "N/A"
        qa_lines.append(f"  • {q} → {answer}")
    qa_text = "\n".join(qa_lines)

    # Use first answer as main symptom for MCP
    main_symptom = answers[0] if answers else "general symptoms"

    try:
        guideline = get_guideline_from_mcp(main_symptom)
    except Exception as e:
        print(f"MCP call failed: {e}")
        guideline = "Rest, hydration, monitor symptoms, consult a doctor if symptoms worsen."

    summary = f"""Preliminary Clinical Orientation
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Patient Interview:
{qa_text}

MCP Clinical Guideline:
  {guideline}

Assessment:
  Patient requires physician review before final recommendation.
"""

    return {
        "diagnostic_summary": summary,
        "interim_care": recommend_interim_care(),
        "next": "physician_review"
    }