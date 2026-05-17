import streamlit as st
import requests

import os
API = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Medical Consultation", page_icon="🏥")
st.title("🏥 Medical Consultation System")
st.caption("This system does not replace a medical consultation.")

# --- Session state init ---
if "thread_id" not in st.session_state:
    st.session_state.thread_id = None
if "screen" not in st.session_state:
    st.session_state.screen = "start"
if "current_question" not in st.session_state:
    st.session_state.current_question = ""
if "question_count" not in st.session_state:
    st.session_state.question_count = 0
if "diagnostic_summary" not in st.session_state:
    st.session_state.diagnostic_summary = ""
if "interim_care" not in st.session_state:
    st.session_state.interim_care = ""
if "final_report" not in st.session_state:
    st.session_state.final_report = ""
# --- Sidebar: Consultation History ---
with st.sidebar:
    st.header("📋 Consultation History")
    if st.button("🔄 Refresh History"):
        pass  # triggers rerun

    try:
        hist = requests.get(f"{API}/consultations")
        if hist.status_code == 200:
            consultations = hist.json().get("consultations", [])
            if not consultations:
                st.info("No consultations yet.")
            for c in consultations:
                status = "✅ Complete" if c["has_report"] else "⏳ In progress"
                with st.expander(f"{status} — {c['thread_id'][:8]}..."):
                    st.write(f"**Questions answered:** {c['question_count']}/5")
                    if c["diagnostic_summary"]:
                        st.write(f"**Summary:** {c['diagnostic_summary']}")
                    if c["has_report"]:
                        if st.button("📄 Load Report", key=c["thread_id"]):
                            rep = requests.get(f"{API}/consultation/{c['thread_id']}/report")
                            if rep.status_code == 200:
                                st.session_state.final_report = rep.json()["final_report"]
                                st.session_state.screen = "report"
                                st.rerun()
    except:
        st.warning("Could not load history.")

# ============================================================
# SCREEN 1 — Patient case input
# ============================================================
if st.session_state.screen == "start":
    st.header("📋 Screen 1 — Patient Case")
    st.write("Describe your initial symptoms or medical concern.")

    patient_case = st.text_area(
        "Describe your case:",
        placeholder="e.g. I have had fever and cough for 3 days..."
    )

    if st.button("Start Consultation", type="primary"):
        if not patient_case.strip():
            st.warning("Please describe your case first.")
        else:
            with st.spinner("Starting consultation..."):
                res = requests.post(f"{API}/consultation/start", json={
                    "patient_case": patient_case
                })
                if res.status_code == 200:
                    data = res.json()
                    st.session_state.thread_id = data["thread_id"]
                    st.session_state.current_question = data["question"]
                    st.session_state.question_count = data["question_count"]
                    st.session_state.screen = "questions"
                    st.rerun()
                else:
                    st.error(f"Error: {res.text}")


# ============================================================
# SCREEN 2 — Patient Q&A (5 questions)
# ============================================================
elif st.session_state.screen == "questions":
    st.header("💬 Screen 2 — Patient Questions")
    st.progress(st.session_state.question_count / 5)
    st.write(f"**Question {st.session_state.question_count}/5**")

    st.info(f"🤖 {st.session_state.current_question}")

    answer = st.text_input("Your answer:", key=f"answer_{st.session_state.question_count}")

    if st.button("Submit Answer", type="primary"):
        if not answer.strip():
            st.warning("Please enter an answer.")
        else:
            with st.spinner("Processing..."):
                res = requests.post(
                    f"{API}/consultation/resume",
                    params={"thread_id": st.session_state.thread_id},
                    json={"patient_answer": answer}
                )
                if res.status_code == 200:
                    data = res.json()
                    next_step = data.get("next")

                    if next_step == "diagnostic_agent":
                        # More questions
                        st.session_state.current_question = data["message"]
                        st.session_state.question_count = data["question_count"]
                        st.rerun()

                    elif next_step == "physician_review":
                        # Move to physician screen
                        st.session_state.diagnostic_summary = data.get("diagnostic_summary", "")
                        st.session_state.interim_care = data.get("interim_care", "")
                        st.session_state.screen = "physician"
                        st.rerun()
                else:
                    st.error(f"Error: {res.text}")


# ============================================================
# SCREEN 3 — Physician Review (Human-in-the-Loop)
# ============================================================
elif st.session_state.screen == "physician":
    st.header("👨‍⚕️ Screen 3 — Physician Review")
    st.success("All patient questions completed.")

    st.subheader("📊 Diagnostic Summary")
    st.write(st.session_state.diagnostic_summary)

    st.subheader("💊 Interim Recommendation")
    st.write(st.session_state.interim_care)

    st.divider()
    st.subheader("🩺 Physician Treatment / Recommendation")
    st.write("As the treating physician, enter your recommendation:")

    treatment = st.text_area(
        "Treatment or conduct to follow:",
        placeholder="e.g. Paracetamol 500mg every 6h, rest 3 days, follow-up if no improvement..."
    )

    if st.button("Submit Physician Review", type="primary"):
        if not treatment.strip():
            st.warning("Please enter a treatment recommendation.")
        else:
            with st.spinner("Generating final report..."):
                res = requests.post(
                    f"{API}/consultation/{st.session_state.thread_id}/physician",
                    json={"treatment": treatment}
                )
                if res.status_code == 200:
                    data = res.json()
                    st.session_state.final_report = data.get("final_report", "")
                    st.session_state.screen = "report"
                    st.rerun()
                else:
                    st.error(f"Error: {res.text}")


# ============================================================
# SCREEN 4 — Final Report
# ============================================================
elif st.session_state.screen == "report":
    st.header("📄 Screen 4 — Final Report")
    st.success("Consultation complete.")

    st.text_area(
        "Final Medical Report:",
        value=st.session_state.final_report,
        height=400
    )

    # PDF Download button
    try:
        pdf_res = requests.get(
            f"{API}/consultation/{st.session_state.thread_id}/report/pdf"
        )
        if pdf_res.status_code == 200:
            st.download_button(
                label="📥 Download PDF Report",
                data=pdf_res.content,
                file_name="medical_report.pdf",
                mime="application/pdf",
                type="primary"
            )
    except Exception as e:
        st.warning(f"PDF not available: {e}")

    st.warning("⚠️ This system does not replace a medical consultation.")

    if st.button("🔄 Start New Consultation"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()