# AI Email Support Agent

Status: work in progress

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
                    ┌─────┴────────────┐
                    │                  │
                    ▼                  ▼
                 Classify            Tools
                    │                  │
          ┌─────────┼─────────┐        │
          ▼         ▼         ▼        │
         FAQ       Order    General    │
          │         │         │        │
          ▼         ▼         ▼        │
         RAG       Tools      LLM ◄────┘
          │         │         │
          └─────────┼─────────┘
                    │
                    ▼
              Generate Reply
                    │
                    ▼
              Validate Reply
                    │
                    ▼
               Human Approval
                    │
                    ▼
                 Send Email
                    │
                    ▼
                   Gmail
```

> Note: FAQ retrieval is implemented using RAG with embeddings and Qdrant.
> Order requests currently use a hardcoded in-memory lookup and can be replaced with a real database/API integration.
> General emails are handled directly by the LLM.

## Features

### Current

* ✅ Gmail OAuth authentication
* ✅ Groq (OpenAI-compatible) API integration
* ✅ Gmail API integration (read + send)
* ✅ Gmail push notifications via Pub/Sub webhook + history sync (SQLite)
* ✅ LangGraph workflow (classify → route → generate → validate → approve → send)
* ✅ Email intent classification (FAQ / Order / General)
* ✅ FAQ RAG pipeline using document loading, chunking, embeddings, and Qdrant
* ✅ Semantic FAQ retrieval using query embeddings and top-k similarity search
* ✅ Order lookup using a hardcoded in-memory dictionary
* ✅ AI-generated email replies
* ✅ Reply validation with retry loop (max 2 retries)
* ✅ Human-in-the-loop approval (`interrupt` + `/approval/{thread_id}` endpoint)
* ✅ FastAPI API (`/webhook`, `/approval/{thread_id}`)
* ✅ Dockerization (`compose.yaml`)

### Planned

* Real Order/Customer lookup tools using a database or external API
* Customer memory (episodic — recall previous emails from the same sender)
* Reflection loop (judge gives structured feedback, not just YES/NO)
* Queue + Worker (Celery/Redis) so `/webhook` doesn't process emails synchronously
* UI for approval/notifications
* Attachments (PDF/Image/Audio)
* Real monitoring/observability (beyond basic console/file logging)
* Evaluation pipeline (Ragas/DeepEval)
* Reranking for retrieved FAQ results

## Current Progress

The core LangGraph pipeline, Gmail integration, and human-in-the-loop approval flow are working end-to-end through the FastAPI service.

The "intelligence" layer currently includes FAQ RAG and basic order lookup, while customer memory is still planned.

The "scale" layer (queue/worker, monitoring) is also planned.

## Tech Stack

* Python
* LangGraph
* LangChain
* Groq API
* Gmail API
* FastAPI
* Qdrant
* SQLite (Gmail history sync)
* Hugging Face / Sentence Transformers (Embeddings)
* Docker / Docker Compose
* Google Pub/Sub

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
│   │   ├── state.py               # EmailState (graph state schema)
│   │   ├── context.py             # AgentContext (runtime deps: llm, gmail_client, settings)
│   │   ├── nodes.py               # all graph nodes (read, classify, faq, order, generate, validate, approve, send)
│   │   ├── graph.py               # builds the LangGraph StateGraph
│   │   └── service.py              # AgentService: wires everything, runs/resumes the graph
│   │
│   ├── integrations/
│   │   └── gmail/
│   │       ├── auth.py             # OAuth flow
│   │       ├── client.py            # Gmail API client
│   │       ├── reader.py            # fetch + parse messages, history
│   │       ├── sender.py            # send replies
│   │       ├── sync.py              # GmailSyncStore (SQLite history_id tracking)
│   │       ├── watcher.py           # start_watch (Pub/Sub subscription)
│   │       └── webhook.py            # decode Pub/Sub notification payload
│   │
│   ├── services/
│   │   └── rag/
│   │       ├── base.py
│   │       ├── loader.py
│   │       ├── chunker.py
│   │       ├── embedder.py
│   │       ├── vector_store.py
│   │       └── retriever.py
│   │
│   └── core/
│       ├── config.py               # Settings (pydantic-settings, reads .env)
│       └── logging.py              # console + file logging setup
│
├── data/
│   ├── gmail_sync.db               # generated at runtime, git-ignored
│   └── faqs/
│       ├── accounts.md
│       ├── orders.md
│       ├── payments.md
│       ├── products.md
│       ├── refunds.md
│       ├── shipping.md
│       ├── subscriptions.md
│       └── support.md
│
├── tests/
│   ├── test_gmail.py
│   ├── test_reader.py
│   ├── test_sync.py
│   ├── test_webhook.py
│   ├── test_rag_ingest.py
│   └── test_rag_retrieve.py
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

The FastAPI webhook receives the notification, then the Gmail history sync mechanism identifies and retrieves the new message.

### 2. Classify Email

The LLM determines the type of request:

* `FAQ`
* `ORDER`
* `GENERAL`

### 3. Retrieve Information

Depending on the intent, the agent currently uses:

* **FAQ:** semantic retrieval from the FAQ knowledge base using embeddings and Qdrant.
* **Order:** a hardcoded in-memory dictionary lookup.
* **General:** a generic instruction, relying on the LLM directly.

### 4. Generate Response

The LLM creates a professional response using the available information.

For FAQ and Order requests, the retrieved context is provided to the LLM so that the generated response is grounded in the available data.

### 5. Validate Response

A second LLM call checks whether the reply is supported by the provided information.

If the reply is not sufficiently supported, the system retries generation, up to 2 times, before falling back to an error state.

### 6. Human Approval + Send

The graph pauses (`interrupt`) and waits for a `POST /approval/{thread_id}` call.

If approved, the reply is sent through Gmail.

If rejected, the graph ends without sending the email.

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
3. Download the credentials file and place it in `credentials.json`.
4. The first time the application runs, Google OAuth authentication will be required.
5. After authentication, a `token.json` file will be created.

## Environment Variables

Copy `.env.example` to `.env` and fill in the values:

```text
AGENT_NAME=
AGENT_ROLE=

OPENAI_API_KEY=
OPENAI_API_BASE=
LLM_MODEL_NAME=

GMAIL_PUBSUB_TOPIC=
NGROK_AUTH_TOKEN=

LOADER_DIRECTORY=
CHUNKER_HEADERS_TO_SPLIT=

HF_TOKEN=
EMBEDDING_MODEL_NAME=
EMBEDDING_MODEL_SIZE=
EMBEDDING_MODEL_DISTANCE_METRIC=

VECTOR_STORE_COLLECTION_NAME=
QDRANT_HOST=
QDRANT_PORT=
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

Implemented the FAQ RAG pipeline:

Document Loading → Chunking → Embeddings → Qdrant → Semantic Retrieval.

### Phase 5 — Tools 🚧 (in progress)

Currently uses a hardcoded in-memory order lookup.

Next step is replacing it with a real orders/customers database or external API.

### Phase 6 — Human-in-the-Loop ✅

Generate → Validate → Human Approval → Send / Stop.

### Phase 7 — Production Architecture 🚧

Gmail → Webhook → FastAPI → LangGraph → Human Approval → Gmail.

Missing:

* Queue/Worker
* Monitoring/Observability
* Production-ready RAG improvements
* Real Order/Customer tools
* Customer memory
* Evaluation pipeline
