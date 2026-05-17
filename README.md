# 🏥 Medical Multi-Agent System

> Academic project — This system does not replace a medical consultation.

A multi-agent clinical orientation system built with LangGraph, FastAPI, MCP, and Streamlit.

---

## 🏗️ Architecture
project/
├── backend/
│   ├── app/
│   │   ├── graph.py              # LangGraph workflow
│   │   ├── state.py              # Shared state
│   │   ├── nodes/
│   │   │   ├── supervisor.py
│   │   │   ├── diagnostic_agent.py
│   │   │   ├── physician_review.py
│   │   │   └── report_agent.py
│   │   ├── tools/
│   │   │   ├── patient_tools.py
│   │   │   ├── care_tools.py
│   │   │   └── mcp_client.py
│   │   └── api.py                # FastAPI
│   ├── langgraph.json
│   └── requirements.txt
├── mcp_server/
│   └── server.py                 # MCP tool server
├── frontend/
│   └── app.py                    # Streamlit UI
└── README.md
---

## ⚙️ Workflow
START → Supervisor → DiagnosticAgent (5 questions + MCP)
→ Supervisor → PhysicianReview (Human-in-the-Loop)
→ Supervisor → ReportAgent → Supervisor → END
---

## 🚀 Installation & Running

### 1. Clone the project

```bash
git clone <your-repo-url>
cd project
```

### 2. Backend setup

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Run FastAPI

```bash
cd backend
uvicorn app.api:app --reload
```

API available at: http://localhost:8000/docs

### 4. Run Streamlit Frontend

```bash
# New terminal
cd frontend
streamlit run app.py
```

Frontend available at: http://localhost:8501

### 5. LangGraph Studio (optional)

```bash
cd backend
langgraph dev
```

---

## 🧪 Test Scenarios

### Case 1 — Simple Respiratory Syndrome
> "I have had fever and cough for 3 days"

Expected: 5 questions → interim care → physician review → final report

### Case 2 — Red Flags
> "I have chest pain, difficulty breathing, and I fainted"

Expected: MCP returns urgent guideline → physician recommends emergency

### Case 3 — Benign Case
> "I have a mild headache since this morning"

Expected: 5 questions → benign summary → simple physician recommendation

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/consultation/start` | Start a new consultation |
| POST | `/consultation/resume` | Submit a patient answer |
| POST | `/consultation/{thread_id}/physician` | Submit physician treatment |
| GET  | `/consultation/{thread_id}` | Get full session state |
| GET  | `/consultation/{thread_id}/report` | Get final report |

---

## 🛠️ Technologies

| Layer | Technology |
|-------|------------|
| Orchestration | LangGraph |
| LLM Framework | LangChain |
| API | FastAPI + Uvicorn |
| MCP | FastMCP (stdio) |
| Frontend | Streamlit |
| Language | Python 3.10+ |

---

## ⚠️ Disclaimer

This system is an **academic exercise**.
It does not provide definitive medical diagnosis.
It does not replace a consultation with a licensed medical professional.

---

## 👤 Author

- Student: `Younes Zouane`
- Course: Multi-Agent Systems with LangGraph
- Professor: Pr. Mohamed YOUSSFI