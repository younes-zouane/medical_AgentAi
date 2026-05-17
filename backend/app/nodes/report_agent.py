def report_agent(state):

    report = f"""
    ===== FINAL REPORT =====

    Diagnostic Summary:
    {state.get("diagnostic_summary")}

    Interim Recommendation:
    {state.get("interim_care")}

    Physician Recommendation:
    {state.get("physician_treatment")}

    DISCLAIMER:
    This system does not replace medical consultation.
    """

    return {
        "final_report": report,
        "next": "FINISH"
    }