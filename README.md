# AI Email Support Agent

An AI-powered email support agent built with LangGraph, LangChain, Gmail API, and Groq's OpenAI-compatible API.

The agent can read incoming emails, understand their intent, retrieve relevant information, generate a response, validate it, and eventually send the response back through Gmail.

## Architecture

```text
                         Gmail
                           │
                           ▼
                      Email Reader
                           │
                           ▼
                       LangGraph
                           │
                    ┌──────┴────────────┐
                    │                   │
                    ▼                   ▼
                 Classify             Tools
                    │                   │
          ┌─────────┼─────────┐         │
          ▼         ▼         ▼         │
         FAQ       Order    General     │
          │         │         │         │
          ▼         ▼         ▼         │
         RAG       Tools      LLM ◄─────┘
          │         │         │
          └─────────┼─────────┘
                    ▼
              Generate Reply
                    │
                    ▼
               Validate Reply
                    │
                    ▼
                Send Email
                    │
                    ▼
                  Gmail
```

> Note: this diagram is the target design. FAQ and Order currently use static/hardcoded
> data instead of real RAG and a real orders database — see [Current Progress](#current-progress).

## Features

### Current

- ✅ Gmail OAuth authentication
- ✅ Groq (OpenAI-compatible) API integration
- ✅ Gmail API integration (read + send)
- ✅ Gmail push notifications via Pub/Sub webhook + history sync (SQLite)
- ✅ LangGraph workflow (classify → route → generate → validate → approve → send)
- ✅ Email intent classification (FAQ / Order / General)
- ✅ AI-generated email replies
- ✅ Reply validation with retry loop (max 2 retries)
- ✅ Human-in-the-loop approval (`interrupt` + `/approval/{thread_id}` endpoint)
- ✅ FastAPI API (`/webhook`, `/approval/{thread_id}`)
- ✅ Dockerization (`compose.yaml`)

### Planned

- Real RAG + Vector DB for FAQ context (currently a hardcoded string)
- Real Order/Customer lookup tools (currently a hardcoded dict)
- Customer memory (episodic — recall previous emails from the same sender)
- Reflection loop (judge gives structured feedback, not just YES/NO)
- Queue + Worker (Celery/Redis) so `/webhook` doesn't process emails synchronously
- UI for approval/notifications
- Attachments (PDF/Image/Audio)
- Real monitoring/observability (beyond basic console/file logging)
- Evaluation pipeline (Ragas/DeepEval)

## Current Progress

The core LangGraph pipeline, Gmail integration, and human-in-the-loop approval flow
are working end-to-end through the FastAPI service. The "intelligence" layer (RAG,
real order data, memory) and the "scale" layer (queue/worker, monitoring) are the
next milestones — see Planned above.

## Tech Stack

- Python
- LangGraph
- LangChain
- Groq API
- Gmail API
- FastAPI
- SQLite (Gmail history sync)

## Project Structure

```text
email-agent/
│
├── app/
│   ├── main.py                    # deprecated CLI entry point (superseded by server.py)
│   ├── server.py                  # FastAPI app + lifespan (actual entry point)
│   │
│   ├── api/
│   │   └── routes.py              # /webhook, /approval/{thread_id}
│   │
│   ├── agent/
│   │   ├── state.py                # EmailState (graph state schema)
│   │   ├── context.py              # AgentContext (runtime deps: llm, gmail_client, settings)
│   │   ├── nodes.py                # all graph nodes (read, classify, faq, order, generate, validate, approve, send)
│   │   ├── graph.py                # builds the LangGraph StateGraph
│   │   └── service.py              # AgentService: wires everything, runs/resumes the graph
│   │
│   ├── integrations/
│   │   └── gmail/
│   │       ├── auth.py             # OAuth flow
│   │       ├── client.py           # Gmail API client
│   │       ├── reader.py           # fetch + parse messages, history
│   │       ├── sender.py           # send replies
│   │       ├── sync.py             # GmailSyncStore (SQLite history_id tracking)
│   │       ├── watcher.py          # start_watch (Pub/Sub subscription)
│   │       └── webhook.py          # decode Pub/Sub notification payload
│   │
│   └── core/
│       ├── config.py               # Settings (pydantic-settings, reads .env)
│       └── logging.py              # console + file logging setup
│
├── data/
│   └── gmail_sync.db               # generated at runtime, git-ignored
│
├── tests/
│
├── .env.example
├── .gitignore
├── .dockerignore
├── compose.yaml
├── requirements.txt
└── README.md
```

## How It Works

The system processes an email through several stages.

### 1. Receive Email

Gmail sends a Pub/Sub push notification to `/webhook` when a new message arrives.

### 2. Classify Email

The LLM determines the type of request: `FAQ`, `ORDER`, or `GENERAL`.

### 3. Retrieve Information

Depending on the intent, the agent currently uses:

- FAQ: a hardcoded context string (real RAG planned)
- Order: a hardcoded in-memory dict lookup (real DB/API planned)
- General: a generic instruction, relying on the LLM directly

### 4. Generate Response

The LLM creates a professional response using the available information.

### 5. Validate Response

A second LLM call checks whether the reply is supported by the provided
information. If not, it retries generation (up to 2 times) before falling
back to an error state.

### 6. Human Approval + Send

The graph pauses (`interrupt`) and waits for a `POST /approval/{thread_id}`
call. If approved, the reply is sent through Gmail; otherwise the graph ends
without sending.

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd email-agent
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it.

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

## Gmail API Setup

1. Create a project in Google Cloud Console and enable the Gmail API.

2. Create OAuth credentials for a Desktop application.

3. Download the credentials file and place it in: `credentials.json`

4. The first time the application runs, Google OAuth authentication will be required.

5. After authentication, a token.json file will be created.

## Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```bash
cp .env.example .env
```

```text
AGENT_NAME=
AGENT_ROLE=
OPENAI_API_KEY=
OPENAI_API_BASE=
LLM_MODEL_NAME=
GMAIL_PUBSUB_TOPIC=
NGROK_AUTH_TOKEN=
```

## Running the Agent

### Locally

```bash
uvicorn app.server:app --reload
```

### With Docker

```bash
docker compose up --build
```

## Development Roadmap

### Phase 1 — Gmail Integration ✅

Read and parse incoming emails.

### Phase 2 — LLM ✅

Generate a draft reply from an email.

### Phase 3 — LangGraph ✅

Classify → Route → Generate → Validate.

### Phase 4 — RAG 🚧 (in progress)

Replace hardcoded FAQ context with real document retrieval.

### Phase 5 — Tools 🚧 (in progress)

Replace hardcoded order lookup with a real orders/customers source.

### Phase 6 — Human-in-the-Loop ✅

Generate → Validate → Human Approval → Send / Stop.

### Phase 7 — Production Architecture ✅ (partial)

Gmail → Webhook → FastAPI → LangGraph → Human Approval → Gmail.
Missing: queue/worker, monitoring, and real RAG + tools (see Planned).