from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from app.nodes.diagnostic_agent import diagnostic_agent
from app.nodes.physician_review import physician_review
from app.nodes.report_agent import report_agent
from app.nodes.supervisor import supervisor
from fastapi.responses import Response
from app.utils.pdf_generator import generate_report_pdf
import uuid

app = FastAPI(title="Medical Multi-Agent API")

sessions = {}

class StartRequest(BaseModel):
    patient_case: str

class ResumeRequest(BaseModel):
    patient_answer: str

class PhysicianRequest(BaseModel):
    treatment: str


@app.post("/consultation/start")
def start_consultation(body: StartRequest):
    thread_id = str(uuid.uuid4())

    state = {
        "messages": [{"role": "user", "content": body.patient_case}],
        "question_count": 0,
        "patient_answers": [],
        "next": "diagnostic_agent"
    }

    # Run diagnostic_agent for first question
    result = diagnostic_agent(state)
    state.update(result)
    sessions[thread_id] = state

    # Get the question from messages
    messages = state.get("messages", [])
    last_message = ""
    if messages:
        last = messages[-1]
        if isinstance(last, dict):
            last_message = last.get("content", "")
        elif hasattr(last, "content"):
            last_message = last.content

    return {
        "thread_id": thread_id,
        "question": last_message,
        "question_count": state.get("question_count", 0)
    }


@app.post("/consultation/resume")
def resume_consultation(thread_id: str, body: ResumeRequest):
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        state = sessions[thread_id]

        # Add patient answer
        state["patient_answers"] = state.get("patient_answers", []) + [body.patient_answer]
        state["messages"] = state.get("messages", []) + [
            {"role": "user", "content": body.patient_answer}
        ]

        # Run diagnostic_agent
        result = diagnostic_agent(state)
        state.update(result)
        sessions[thread_id] = state

        next_step = state.get("next")

        if next_step == "diagnostic_agent":
            # More questions
            messages = state.get("messages", [])
            last_message = ""
            if messages:
                last = messages[-1]
                if isinstance(last, dict):
                    last_message = last.get("content", "")
                elif hasattr(last, "content"):
                    last_message = last.content

            return {
                "thread_id": thread_id,
                "next": "diagnostic_agent",
                "message": last_message,
                "question_count": state.get("question_count", 0),
                "diagnostic_summary": None,
                "interim_care": None,
            }

        elif next_step == "physician_review":
            # All questions done — ready for physician
            return {
                "thread_id": thread_id,
                "next": "physician_review",
                "message": "All questions completed.",
                "question_count": state.get("question_count", 0),
                "diagnostic_summary": state.get("diagnostic_summary"),
                "interim_care": state.get("interim_care"),
            }

    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/consultation/{thread_id}/physician")
def physician_review_endpoint(thread_id: str, body: PhysicianRequest):
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        state = sessions[thread_id]
        state["physician_treatment"] = body.treatment
        state["next"] = "report_agent"

        # Run report agent directly
        result = report_agent(state)
        state.update(result)
        sessions[thread_id] = state

        return {
            "thread_id": thread_id,
            "final_report": state.get("final_report")
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/consultation/{thread_id}")
def get_consultation(thread_id: str):
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    return sessions[thread_id]


@app.get("/consultation/{thread_id}/report")
def get_report(thread_id: str):
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    report = sessions[thread_id].get("final_report")
    if not report:
        raise HTTPException(status_code=404, detail="Report not ready yet")
    return {"final_report": report}


@app.get("/consultations")
def list_consultations():
    history = []
    for thread_id, state in sessions.items():
        history.append({
            "thread_id": thread_id,
            "question_count": state.get("question_count", 0),
            "next": state.get("next", "unknown"),
            "has_report": bool(state.get("final_report")),
            "diagnostic_summary": state.get("diagnostic_summary", "")[:100] + "..." if state.get("diagnostic_summary") else None,
        })
    return {"consultations": history}


@app.get("/consultation/{thread_id}/report/pdf")
def get_report_pdf(thread_id: str):
    if thread_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = sessions[thread_id]
    if not state.get("final_report"):
        raise HTTPException(status_code=404, detail="Report not ready yet")

    try:
        pdf_bytes = generate_report_pdf(state)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=medical_report_{thread_id[:8]}.pdf"
            }
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))