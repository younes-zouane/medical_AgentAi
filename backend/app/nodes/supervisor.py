def supervisor(state):

    return {
        "next": state.get("next", "diagnostic_agent")
    }