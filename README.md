# 🧾 Smart Expense Auditor

> AI-powered multi-agent expense tracking system built with **Google ADK** & **Gemini 2.0 Flash**

A multi-agent system that reads receipts, categorizes spending, audits against budgets, and flags anomalies — featuring a premium dark-themed dashboard.

---

## 🏗️ Architecture

```
User → FastAPI → Manager Agent (SequentialAgent)
                    ├── 👁️ Vision Agent (Receipt Scanner)
                    │       └── Gemini 2.0 Flash (Multimodal)
                    └── 📊 Auditor Agent (Budget Enforcer)
                            └── SQLite Database (query_budget, log_expense)
```

### The Three Agents

| Agent | Role | Powers |
|-------|------|--------|
| **👁️ Vision Agent** | Receipt Scanner | Uses Gemini multimodal to extract vendor, amount, date, category from receipt images |
| **📊 Auditor Agent** | Rule Enforcer | Queries SQLite budget database, makes approval/warning decisions, logs expenses |
| **🧠 Manager Agent** | Coordinator | SequentialAgent that orchestrates Vision → Auditor pipeline automatically |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- A Google API Key from [Google AI Studio](https://aistudio.google.com/apikey) (free)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set Your API Key

Edit `.env` and add your key:
```env
GOOGLE_API_KEY=your_actual_api_key_here
```

### 3. Initialize the Database

```bash
python setup_db.py
```

### 4. Test with ADK Web UI (Optional)

```bash
adk web expense_manager/
```

Opens at `http://localhost:8000` — try: *"I spent $5.50 at Starbucks today on a latte"*

### 5. Start the API Server

```bash
uvicorn app.api_server:app --reload --port 8001
```

### 6. Launch the Dashboard

```bash
streamlit run app/streamlit_app.py
```

Opens at `http://localhost:8501` 🎉

---

## 📸 Features

- **📸 Receipt Scanning** — Upload receipt images for AI-powered data extraction
- **✍️ Text Input** — Describe expenses in natural language
- **💰 Budget Tracking** — Weekly & monthly limits per category
- **🚦 Smart Audit** — APPROVED ✅ / WARNING ⚠️ / OVER_BUDGET 🚫
- **📊 Interactive Dashboard** — Plotly charts, donut charts, timelines
- **📋 Expense History** — Filterable, sortable expense log

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Multi-Agent Framework | Google ADK (Agent Development Kit) |
| AI Model | Gemini 2.0 Flash (Multimodal) |
| Backend API | FastAPI + Uvicorn |
| Frontend | Streamlit + Plotly |
| Database | SQLite |
| Language | Python 3.10+ |

---

## 📁 Project Structure

```
smart-expense-auditor/
├── .env                        # API keys
├── requirements.txt            # Dependencies
├── setup_db.py                 # Database initialization
├── expense_manager/            # ADK Agent Package
│   ├── __init__.py             # Exports root_agent
│   ├── agent.py                # Manager (SequentialAgent)
│   ├── vision_agent.py         # Vision Agent (Scanner)
│   ├── auditor_agent.py        # Auditor Agent (Rule Enforcer)
│   └── tools/
│       ├── db_tools.py         # SQLite database tools
│       └── receipt_tools.py    # Image encoding utilities
├── app/
│   ├── api_server.py           # FastAPI wrapper
│   └── streamlit_app.py        # Dashboard UI
└── sample_receipts/            # Test images
```

---

## 🏆 Why This Wins

- **Multimodal AI** — Receipt image processing via Gemini (wow factor!)
- **Multi-Agent Architecture** — 3 specialized agents with autonomous coordination
- **Integrated Tools** — Database tools as ADK FunctionTools
- **Real-World Value** — Solves "Where did my money go?"
- **Production-Ready** — FastAPI + Streamlit + SQLite

---

## 📝 License

MIT License — Built for the GenAI Hackathon 2026
