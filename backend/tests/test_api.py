from fastapi.testclient import TestClient
from app.api import app

client = TestClient(app)


def test_start_consultation():
    res = client.post("/consultation/start", json={
        "patient_case": "I have a fever and cough"
    })
    assert res.status_code == 200
    data = res.json()
    assert "thread_id" in data
    assert "question" in data
    assert data["question_count"] == 1


def test_resume_consultation():
    # Start first
    start = client.post("/consultation/start", json={
        "patient_case": "headache and fatigue"
    })
    thread_id = start.json()["thread_id"]

    # Resume with answer
    res = client.post(
        f"/consultation/resume?thread_id={thread_id}",
        json={"patient_answer": "since yesterday"}
    )
    assert res.status_code == 200
    data = res.json()
    assert "next" in data
    assert data["question_count"] == 2


def test_full_consultation_flow():
    # Start
    start = client.post("/consultation/start", json={
        "patient_case": "I feel cold and tired"
    })
    thread_id = start.json()["thread_id"]

    # Answer all 5 questions
    answers = ["sneezing", "2 days", "no", "no", "none"]
    for answer in answers:
        res = client.post(
            f"/consultation/resume?thread_id={thread_id}",
            json={"patient_answer": answer}
        )
        assert res.status_code == 200

    # Physician review
    res = client.post(
        f"/consultation/{thread_id}/physician",
        json={"treatment": "Rest and paracetamol"}
    )
    assert res.status_code == 200
    data = res.json()
    assert "final_report" in data
    assert data["final_report"] is not None


def test_get_report():
    # Full flow first
    start = client.post("/consultation/start", json={
        "patient_case": "mild headache"
    })
    thread_id = start.json()["thread_id"]

    answers = ["headache", "1 day", "no", "no", "ibuprofen"]
    for answer in answers:
        client.post(
            f"/consultation/resume?thread_id={thread_id}",
            json={"patient_answer": answer}
        )

    client.post(
        f"/consultation/{thread_id}/physician",
        json={"treatment": "Rest"}
    )

    res = client.get(f"/consultation/{thread_id}/report")
    assert res.status_code == 200
    assert "final_report" in res.json()


def test_session_not_found():
    res = client.post(
        "/consultation/resume?thread_id=fake-id",
        json={"patient_answer": "test"}
    )
    assert res.status_code == 404


def test_list_consultations():
    res = client.get("/consultations")
    assert res.status_code == 200
    assert "consultations" in res.json()


def test_pdf_report():
    # Full flow
    start = client.post("/consultation/start", json={
        "patient_case": "sore throat"
    })
    thread_id = start.json()["thread_id"]

    answers = ["throat pain", "3 days", "low fever", "no", "none"]
    for answer in answers:
        client.post(
            f"/consultation/resume?thread_id={thread_id}",
            json={"patient_answer": answer}
        )

    client.post(
        f"/consultation/{thread_id}/physician",
        json={"treatment": "Antibiotics"}
    )

    res = client.get(f"/consultation/{thread_id}/report/pdf")
    assert res.status_code == 200
    assert res.headers["content-type"] == "application/pdf"