from app.tools.patient_tools import ask_patient
from app.tools.care_tools import recommend_interim_care


def test_ask_patient_returns_first_question():
    question = ask_patient(0)
    assert isinstance(question, str)
    assert len(question) > 0
    assert "symptom" in question.lower() or "?" in question


def test_ask_patient_returns_all_five():
    for i in range(5):
        q = ask_patient(i)
        assert isinstance(q, str)
        assert len(q) > 0


def test_recommend_interim_care_returns_string():
    result = recommend_interim_care()
    assert isinstance(result, str)
    assert "rest" in result.lower() or "hydration" in result.lower()


def test_recommend_interim_care_not_empty():
    result = recommend_interim_care()
    assert len(result.strip()) > 0