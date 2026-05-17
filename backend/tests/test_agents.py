from app.nodes.diagnostic_agent import diagnostic_agent
from app.nodes.physician_review import physician_review
from app.nodes.report_agent import report_agent
from app.nodes.supervisor import supervisor


# --- Supervisor ---
def test_supervisor_returns_next():
    state = {"next": "diagnostic_agent"}
    result = supervisor(state)
    assert result["next"] == "diagnostic_agent"


def test_supervisor_defaults_to_diagnostic():
    state = {}
    result = supervisor(state)
    assert result["next"] == "diagnostic_agent"


# --- Diagnostic Agent ---
def test_diagnostic_agent_asks_first_question():
    state = {"question_count": 0, "messages": [], "patient_answers": []}
    result = diagnostic_agent(state)
    assert result["question_count"] == 1
    assert result["next"] == "diagnostic_agent"
    assert len(result["messages"]) > 0


def test_diagnostic_agent_increments_count():
    for i in range(4):
        state = {"question_count": i, "messages": [], "patient_answers": []}
        result = diagnostic_agent(state)
        assert result["question_count"] == i + 1
        assert result["next"] == "diagnostic_agent"


def test_diagnostic_agent_completes_after_five():
    state = {
        "question_count": 5,
        "messages": [],
        "patient_answers": ["fever", "2 days", "yes", "no", "none"]
    }
    result = diagnostic_agent(state)
    assert result["next"] == "physician_review"
    assert "diagnostic_summary" in result
    assert "interim_care" in result


def test_diagnostic_agent_summary_not_empty():
    state = {
        "question_count": 5,
        "messages": [],
        "patient_answers": ["cough", "3 days", "yes", "kinda", "paracetamol"]
    }
    result = diagnostic_agent(state)
    assert len(result["diagnostic_summary"].strip()) > 0


# --- Physician Review ---
def test_physician_review_uses_default_treatment():
    state = {}
    result = physician_review(state)
    assert "physician_treatment" in result
    assert result["next"] == "report_agent"


def test_physician_review_uses_provided_treatment():
    state = {"physician_treatment": "Amoxicillin 500mg"}
    result = physician_review(state)
    assert result["physician_treatment"] == "Amoxicillin 500mg"
    assert result["next"] == "report_agent"


# --- Report Agent ---
def test_report_agent_generates_report():
    state = {
        "diagnostic_summary": "Patient has fever.",
        "interim_care": "Rest and hydration.",
        "physician_treatment": "Paracetamol 500mg."
    }
    result = report_agent(state)
    assert "final_report" in result
    assert result["next"] == "FINISH"


def test_report_agent_includes_disclaimer():
    state = {
        "diagnostic_summary": "test summary",
        "interim_care": "test care",
        "physician_treatment": "test treatment"
    }
    result = report_agent(state)
    assert "does not replace" in result["final_report"].lower()


def test_report_agent_includes_all_sections():
    state = {
        "diagnostic_summary": "Fever detected.",
        "interim_care": "Drink water.",
        "physician_treatment": "Rest 3 days."
    }
    result = report_agent(state)
    report = result["final_report"]
    assert "Fever detected." in report
    assert "Drink water." in report
    assert "Rest 3 days." in report