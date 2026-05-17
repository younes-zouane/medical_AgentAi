def physician_review(state):

    treatment = state.get(
        "physician_treatment",
        "Paracetamol and rest"
    )

    return {
        "physician_treatment": treatment,
        "next": "report_agent"
    }