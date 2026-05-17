from mcp.server.fastmcp import FastMCP

mcp = FastMCP("medical_tools")

@mcp.tool()
def get_medical_guideline(symptom: str) -> str:
    guidelines = {
        "fever": "Rest, hydration, paracetamol if >38.5°C, consult if >3 days.",
        "cough": "Honey + lemon, humidity, consult if blood or >2 weeks.",
        "breathing": "Sit upright, avoid exertion, seek emergency if severe.",
        "fatigue": "Rest, balanced diet, hydration, consult if persistent.",
        "pain": "Rest, paracetamol, avoid anti-inflammatories without advice.",
    }
    for key in guidelines:
        if key in symptom.lower():
            return guidelines[key]
    return f"General recommendation: rest, hydration, monitor symptoms for '{symptom}'."

if __name__ == "__main__":
    mcp.run()