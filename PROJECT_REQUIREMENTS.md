# Project 1: LLM Gateway (Backend Only)

## Instructions for the AI Tutor (read first)
- Follow `TUTOR_RULES.md` strictly. Never write project code for me.
- Start by explaining the project structure below: why each folder/file exists, in simple words. Do NOT create the files. I will create them myself.
- Then give me Layer 1, Step 1 only. Tiny steps, one at a time.
- We grow the structure layer by layer. In Layer 1 I only need the files marked [L1].
- After each layer, review my code and ask me the "other ways / when would this break" questions before moving on.

## What I am building
A backend API server that sits between clients and LLM providers (Gemini, OpenAI).
Clients never call the LLM directly. They call my gateway, and my gateway handles
validation, logging, rate limits, retries, fallback and caching.

```
[Postman / curl / Swagger /docs] ---> [My Gateway (FastAPI)] ---> [Gemini / OpenAI API]
```

No frontend. Testing is done through Postman, curl, or FastAPI's built-in `/docs` page.

## Tech stack
- Python 3.11+
- FastAPI + Uvicorn
- Pydantic (request/response validation) + pydantic-settings / python-dotenv (config)
- Official Gemini SDK (or httpx) for the primary provider
- pytest for tests (Layer 7)
- Git from day one, small commits per step

## Target structure (final, built gradually)
```
llm-gateway/
├── app/
│   ├── main.py              [L1] FastAPI app + route registration
│   ├── config.py            [L1] settings loaded from .env (API keys, model name)
│   ├── schemas.py           [L1] Pydantic request/response models
│   ├── routes/
│   │   └── ask.py           [L1] POST /ask, GET /health (can start inside main.py, move here later)
│   ├── providers/
│   │   ├── base.py          [L5] common provider interface
│   │   ├── gemini.py        [L1] Gemini call
│   │   └── openai.py        [L5] fallback provider
│   ├── services/
│   │   └── gateway.py       [L4] retry + fallback logic
│   └── middleware/
│       ├── logging.py       [L2]
│       └── rate_limit.py    [L3]
├── tests/                   [L7]
├── .env                     [L1] real keys (never commit)
├── .env.example             [L1] key names only
├── .gitignore               [L1]
├── requirements.txt         [L1]
├── TUTOR_RULES.md
└── README.md                [L7]
```

## Layers and acceptance criteria

### Layer 1: Basic proxy
- `GET /health` returns `{"status": "ok"}`.
- `POST /ask` accepts JSON `{"prompt": "..."}` and returns `{"answer": "...", "model": "..."}`.
- Validation: empty or missing prompt returns 422; prompt over a max length (e.g. 4000 chars) is rejected.
- API key comes from `.env`, never hard-coded.
- If the provider call fails, return a clean error (502) with a message, not a crash/stack trace.
- Done when: works from `/docs` and Postman; `.env` is not in git.

### Layer 2: Logging
- Every request gets a unique request ID (returned in a response header).
- Log: request ID, timestamp, endpoint, latency (ms), status code, model used.
- Never log API keys. Decide whether prompts are logged (and why).
- Done when: I can find any request in the logs by its ID.

### Layer 3: Rate limiting
- Limit each client (by IP or a client API key header) to N requests per minute.
- Over the limit returns 429 with a `Retry-After` header.
- Start in-memory; note what breaks with multiple server instances.

### Layer 4: Timeouts and retries
- Timeout on every provider call.
- Retry on timeouts and 5xx/429 from the provider with exponential backoff (max 3 tries).
- Do NOT retry on 4xx errors caused by bad input.

### Layer 5: Fallback provider
- Define a common provider interface; Gemini and OpenAI (or a second Gemini model) implement it.
- If the primary fails after retries, use the fallback; the response shows which model answered.

### Layer 6: Caching and streaming
- Cache identical prompts for a set time (in-memory first, Redis optional).
- Add a streaming endpoint (`POST /ask/stream`) using Server-Sent Events.

### Layer 7: Production polish
- pytest tests for validation, rate limit, retry, and fallback (mock the provider).
- Dockerfile, README with setup + architecture diagram, deploy to a free host.

## Out of scope
- Any frontend/chat UI, user accounts/login, payments.
