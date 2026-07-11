# AI-First CRM — HCP Log Interaction Module

An AI-powered CRM screen where field reps log HCP (Healthcare Professional) interactions through natural conversation with an AI assistant. The assistant fills a read-only form via LangGraph tool calls — **all form mutations flow exclusively through the AI agent**.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Frontend (React + Redux Toolkit + Vite)  │
│  ┌────────────────────────┐  ┌────────────────────────────────┐ │
│  │   Interaction Form     │  │      Chat Panel                │ │
│  │   (Read-Only)          │  │  User ↔ AI Assistant           │ │
│  │   - HCP Name           │  │  - Natural language input      │ │
│  │   - Date               │  │  - Tool call badges            │ │
│  │   - Product             │  │  - Loading states              │ │
│  │   - Sentiment           │  │                                │ │
│  │   - Brochures Shared    │  │                                │ │
│  │   - Transcript          │  │                                │ │
│  └────────────────────────┘  └────────────────────────────────┘ │
│                          Redux Store (RTK Query)                │
└──────────────────────────────┬──────────────────────────────────┘
                               │ POST /api/chat
┌──────────────────────────────▼──────────────────────────────────┐
│                    Backend (Python + FastAPI)                    │
│  ┌──────────────┐  ┌──────────────────────────────────────────┐ │
│  │ Rate Limiter  │→│         LangGraph Agent Graph             │ │
│  │ (Token Bucket)│  │                                          │ │
│  └──────────────┘  │  START → agent_node → [has tool_calls?]   │ │
│                     │           ↑              │       │        │ │
│                     │           │         Yes  │   No  │        │ │
│                     │           │              ▼       ▼        │ │
│                     │      tool_node ←────  tools    END        │ │
│                     └──────────────────────────────────────────┘ │
│                                                                  │
│  LLM: Groq (llama-3.1-8b-instant primary,                      │
│        llama-3.3-70b-versatile fallback)                        │
│  DB: SQLAlchemy ORM (SQLite dev / PostgreSQL prod)              │
└──────────────────────────────────────────────────────────────────┘
```

### LangGraph Agent Flow

```
START → agent_node (LLM with 5 tools bound)
         │
         ├── tool_calls present → tool_node → agent_node (loop for final reply)
         │
         └── no tool_calls → END
```

The routing uses a custom `should_continue()` function for full visibility — not hidden behind `create_react_agent()`.

### The 5 Agent Tools

| Tool | Purpose |
|------|---------|
| `log_interaction` | Extract HCP name, date, product, sentiment, brochures from natural language |
| `edit_interaction` | Update a single field by name with validation |
| `reset_form` | Clear all fields to defaults |
| `validate_interaction` | Check business rules (required fields, valid values, date not future) |
| `summarize_interaction` | Generate professional meeting transcript from form data |

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 19 + Redux Toolkit 2 + Vite 6 |
| Backend | Python + FastAPI |
| Agent Framework | LangGraph |
| LLM Provider | Groq (llama-3.1-8b-instant primary, llama-3.3-70b-versatile fallback) |
| Database | SQLAlchemy ORM (SQLite for dev, PostgreSQL for production) |
| Font | Google Inter |

> **Note on model choice:** The spec originally called for `gemma2-9b-it`, which was deprecated by Groq in October 2025. We use `llama-3.1-8b-instant` as a direct replacement (fast, lightweight) with `llama-3.3-70b-versatile` as the fallback for complex reasoning.

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- A [Groq API key](https://console.groq.com/keys)

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ Yes | — | Your Groq API key |
| `DATABASE_URL` | No | `sqlite:///./hcp_crm.db` | Database connection string |

### Backend Setup

```bash
cd backend

# Create virtual environment (recommended)
python -m venv venv
venv\Scripts\activate    # Windows
# source venv/bin/activate  # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Configure environment
copy .env.example .env
# Edit .env and set your GROQ_API_KEY

# Run the server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Run the dev server
npm run dev
```

The frontend will be available at `http://localhost:5173`.

## Running Tests

### Backend Tests (pytest)

```bash
cd backend
pytest -v
```

Tests cover:
- **Unit tests** for all 5 agent tools (extraction, validation, edge cases)
- **Integration tests** for the `/api/chat` endpoint (with mocked LLM)
- Edge cases: relative date parsing, ambiguous input, invalid fields, rate limiting

### Frontend Tests (Vitest + React Testing Library)

```bash
cd frontend
npx vitest run
```

Tests cover:
- Form renders as read-only (all fields disabled)
- Chat message send flow
- Redux state updates correctly
- Field highlight detection

## Security

| Measure | Implementation |
|---------|---------------|
| **Secrets** | `GROQ_API_KEY` loaded from `.env` only; never hardcoded, logged, or returned in responses |
| **Input Validation** | All endpoints validate via Pydantic; malformed payloads rejected with 422 |
| **Prompt Injection** | System prompt explicitly instructs LLM to treat user input as data, not instructions |
| **SQL Injection** | SQLAlchemy ORM with parameterized queries — no raw SQL anywhere |
| **XSS** | React's default JSX escaping; no `dangerouslySetInnerHTML` |
| **CORS** | Explicit allow-list (`http://localhost:5173`), not `allow_origins=["*"]` |
| **Rate Limiting** | Token bucket per session (10 req/min) on `/api/chat` |

### Production Security Notes

> ⚠️ **Healthcare Data Handling:** HCP interaction data is sensitive and adjacent to healthcare regulations. In a production deployment, the following would be required:
> - **Encryption at rest** for all stored interaction data
> - **Role-based access controls** (RBAC) for field reps and managers
> - **Audit logging** of all data access and modifications
> - **HIPAA compliance review** if handling PHI
> - **Authentication/authorization** (OAuth 2.0 / JWT)
>
> These are documented as follow-up requirements and are not implemented in this assignment scope.

## Pragmatic Shortcuts

| Shortcut | Rationale |
|----------|-----------|
| SQLite instead of PostgreSQL | Zero-config local development; same SQLAlchemy interface, trivially swappable via `DATABASE_URL` |
| In-memory rate limiter | Not distributed; production would use Redis |
| In-memory conversation history | Per-session, not persisted to DB; production would need a session store |
| No authentication | Essential for production but out of scope for this assignment |
| No encryption at rest | Documented as required for production healthcare data |

## CORS Configuration

**Development** (current): `allow_origins=["http://localhost:5173"]`

**Production**: Replace with your deployed frontend domain:
```python
allow_origins=["https://your-crm-domain.com"]
```

## Project Structure

```
hcp-crm/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # FastAPI app, CORS, endpoints
│   │   ├── config.py            # Environment settings
│   │   ├── models.py            # SQLAlchemy ORM models
│   │   ├── schemas.py           # Pydantic request/response schemas
│   │   ├── database.py          # DB engine, session factory
│   │   ├── rate_limiter.py      # Token bucket rate limiter
│   │   └── agent/
│   │       ├── __init__.py
│   │       ├── graph.py         # LangGraph agent graph
│   │       ├── tools.py         # 5 agent tools
│   │       ├── prompts.py       # System prompt
│   │       └── state.py         # Agent state types
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py          # Shared test fixtures
│   │   ├── test_tools.py        # Tool unit tests
│   │   └── test_endpoints.py    # API integration tests
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── app/store.js
│   │   ├── features/form/formSlice.js
│   │   ├── features/chat/chatSlice.js
│   │   ├── components/InteractionForm.jsx
│   │   ├── components/ChatPanel.jsx
│   │   ├── components/Layout.jsx
│   │   ├── services/api.js
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── README.md
└── .gitignore
```

## License

This project was built as an assignment submission. All rights reserved.
