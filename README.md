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

## Features

### Current

- ✅ Gmail OAuth authentication
- ✅ Groq API integration
- ✅ Gmail API integration
- ✅ Gmail email reading
- ✅ LangGraph workflow
- ✅ Email intent classification
- ✅ AI-generated email replies
- ✅ Reply validation
- ✅ Human-in-the-loop approval
- ✅ FastAPI API
- ✅ Dockerization

### Planned

- Queue + Worker
- UI for approval/notifications
- RAG + VectorDB
- Customer/Order tools
- Attachments (PDF/Image/Audio)
- monitoring and logging

## Tech Stack

- Python
- LangGraph
- LangChain
- Groq API
- Gmail API
- Chroma / Vector Database
- FastAPI
- SQLite / PostgreSQL

## Project Structure

```text
email-agent/
│
├── app/
│   ├── api/
│   │   ├── routes/
│   │   │   └── gmail.py
│   │   └── main.py
│   │
│   ├── agent/
│   │   ├── state.py
│   │   ├── nodes.py
│   │   ├── routing.py
│   │   └── graph.py
│   │
│   ├── gmail/
│   │   ├── auth.py
│   │   ├── client.py
│   │   ├── reader.py
│   │   └── sender.py
│   │
│   ├── rag/
│   │   └── retriever.py
│   │
│   ├── tools/
│   │   ├── orders.py
│   │   └── customers.py
│   │
│   └── llm/
│       └── model.py
│
├── data/
│   ├── documents/
│   └── chroma/
│
├── tests/
│
├── credentials.json
├── token.json
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## How It Works

The system processes an email through several stages.

### 1. Receive Email

The agent receives an email from Gmail.

```text
Gmail
  ↓
Email
```

### 2. Classify Email

The LLM determines the type of request.

```text
FAQ
ORDER
GENERAL
```

### 3. Retrieve Information

Depending on the intent, the agent can use:

- RAG
- Database
- External tools
- LLM knowledge

### 4. Generate Response

The LLM creates a professional response using the available information.

### 5. Validate Response

The generated response is checked before sending.

### 6. Send Response

After validation (and eventually human approval), the response is sent through Gmail.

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

Copy `.env.example` content to `.env` file:

```bash
cp .env.example .env
```

`.env` content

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

```bash
python -m app.main
```

## Development Roadmap

### Phase 1 — Gmail Integration

```text
Gmail
  ↓
Read Email
  ↓
Print Email
```

### Phase 2 — LLM

```text
Email
  ↓
LLM
  ↓
Draft Reply
```

### Phase 3 — LangGraph

```text
Email
  ↓
Classify
  ↓
Route
  ↓
Generate
  ↓
Validate
```

### Phase 4 — RAG

```text
Email
  ↓
Classify
  ↓
Retrieve Documents
  ↓
Generate
```

### Phase 5 — Tools

```text
Agent
 ├── Search Knowledge Base
 ├── Check Order
 ├── Get Customer
 └── Create Ticket
```

### Phase 6 — Human-in-the-Loop

```text
Generate
   ↓
Validate
   ↓
Human Approval
   ├── Approve → Send
   └── Reject  → Stop
```

### Phase 7 — Production Architecture

```text
Gmail
  ↓
Webhook
  ↓
FastAPI
  ↓
LangGraph
  ↓
RAG + Tools + LLM
  ↓
Human Approval
  ↓
Gmail
```