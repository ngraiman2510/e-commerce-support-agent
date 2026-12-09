# ModelBay

**An AI model marketplace with a chat assistant that can work with your cart and prepare support requests for your approval.**

[Tech stack](#tech-stack) · [Quick start](#quick-start) · [Demos](#try-a-demo-flow) · [Architecture](#how-it-works) · [API](#api-reference) · [Run checks](#run-checks) · [Troubleshooting](#troubleshooting)

![The ModelBay storefront sends chat requests to a Manager agent, which can answer directly or route work to the Order or Support agent. Support emails require customer approval.](docs/modelbay-flow-full.png)

## Tech stack

| Layer | Technologies | What they handle |
| --- | --- | --- |
| Storefront | React 18, TypeScript 5, Vite 6, React Router, Sass/SCSS | Catalogue, product pages, cart, chat, and escalation cards. React Markdown and remark-gfm render assistant replies. |
| API | Python 3.12, FastAPI, Uvicorn, Pydantic | HTTP endpoints, validation, and interactive OpenAPI docs. |
| Agent orchestration | CrewAI and OpenAI | The Manager agent creates a structured routing plan. Order and Support agents use tools for their assigned work. |
| FAQ retrieval | LangChain integrations, OpenAI embeddings, Chroma | Split the Markdown FAQ, index it locally, and retrieve passages for support questions. |
| Persistence | SQLite, JSON files, browser local storage | SQLite stores conversation history and escalations. JSON stores products and carts. The browser keeps a session ID. |
| Email | Python `smtplib` with SMTP STARTTLS | Submit support emails after approval and record the SMTP outcome. |
| Testing and evaluation | `unittest`, FastAPI TestClient, mocks, optional live model checks | Exercise guardrails, session isolation, escalation state, and FAQ behavior. |

Dependency lists are in [`frontend/package.json`](frontend/package.json) and [`backend/requirements.txt`](backend/requirements.txt). The storefront’s `/setup` page includes Ollama guidance for running models locally. The chat backend uses the OpenAI model configured in `backend/.env`.

## Try a demo flow

Once the [storefront is running](#quick-start), open a walkthrough below. Use the chat launcher in the bottom-right corner for the sample prompts.

<details open>
<summary><strong>Compare models and use the cart</strong></summary>

1. Open the catalogue, view a product, and add it to your cart.
2. In chat, ask `Which models are available for coding, and what is in my cart?`
3. Open the cart page and compare it with the reply. Change the quantity there, then ask `What is my current cart quantity?`

The Order agent uses the session cart and product catalogue.

</details>

<details>
<summary><strong>Ask a technical question</strong></summary>

1. Ask `How do I integrate an AI model into my application?`
2. Follow up with `Can I generate a production API key in ModelBay?`

The Support agent searches the FAQ. The FAQ points to the setup guide and provider documentation for integration, and explains that production key generation is unavailable in the demo.

</details>

<details>
<summary><strong>Review a support escalation</strong></summary>

1. Ask `I'd like human help with an API authentication error.`
2. Provide sample contact details and an issue description if prompted. Open the escalation card to review what was prepared.
3. Choose **Cancel** to finish the walkthrough without submitting an email. Use **Approve &amp; send** only when you have configured a test inbox and want to test SMTP.

The escalation card displays the status recorded by the API.

</details>

## Quick start

You’ll need Python 3.12, npm with a Vite-compatible Node.js release such as Node 22, and an OpenAI API key with access to a chat model and an embeddings model. Run each set of commands from the ModelBay project directory in a separate terminal.

### Start the API

```bash
cd backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

<details>
<summary>Activate the virtual environment in Windows PowerShell</summary>

Use `py -3.12 -m venv .venv` to create it, then run `.\.venv\Scripts\Activate.ps1`.

</details>

Create `backend/.env` with your key and a model your account can use. Replace the placeholder values before starting the API.

```dotenv
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=openai/<model-id>
```

Then start FastAPI from the `backend` directory.

```bash
python -m uvicorn app.main:app --reload
```

<details>
<summary>Optional settings for storage, FAQ retrieval, and email</summary>

| Variable | Default or purpose |
| --- | --- |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` |
| `CHROMA_PERSIST_DIRECTORY` | `app/data/chroma_db` |
| `CHROMA_COLLECTION_NAME` | `modelbay_faq` |
| `CONVERSATION_DB_PATH` | `app/data/conversations.db` |
| `ESCALATION_DB_PATH` | `app/data/escalations.db` |
| `SMTP_HOST` | SMTP server that supports STARTTLS |
| `SMTP_PORT` | `587` |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | SMTP credentials |
| `SUPPORT_EMAIL` | Inbox for approved escalation emails |

You can browse, use chat, and prepare or cancel an escalation without configuring SMTP. Approving a request with working SMTP settings can send a real email. Use a test inbox for demos.

</details>

### Start the storefront

```bash
cd frontend
npm ci
npm run dev -- --strictPort
```

Open the [storefront](http://localhost:5173). The frontend uses `http://localhost:8000/api/v1` by default. Set `VITE_API_BASE_URL` in `frontend/.env` if your API runs elsewhere, then restart Vite. Keep credentials in the backend environment file, since Vite exposes `VITE_` variables to the browser.

## How it works

The Manager agent uses recent conversation turns to resolve follow-ups and either answers directly or routes work to a specialist. The [ModelBay FAQ](backend/app/knowledge/faq/modelbay_faq.md) powers the Support agent’s lookup. The [local data map](#local-data) shows where the app stores each record.

<details>
<summary><strong>Expand the service and data map</strong></summary>

```mermaid
flowchart LR
    Browser["React storefront and chat"] --> API["FastAPI"]
    API --> Catalog["Catalogue and cart"]
    API --> Router["Manager agent<br/>Creates a routing plan"]
    API <--> Memory["SQLite<br/>Conversation history"]
    Router -->|Direct response| API
    Router --> Order["Order agent"]
    Router --> Support["Support agent"]
    Order --> Catalog
    Support --> FAQ["FAQ retrieval<br/>Chroma"]
    Support --> Queue["SQLite<br/>Pending escalations"]
    Browser -->|User approves| API
    API <-->|Reads and updates status| Queue
    API -->|Submits approved email| SMTP["Support inbox via SMTP"]

    classDef frontend fill:#302459,stroke:#ab9bff,color:#fff
    classDef services fill:#183746,stroke:#78d8d0,color:#fff
    classDef data fill:#2d3548,stroke:#a5afc5,color:#fff
    class Browser frontend
    class API,Router,Order,Support services
    class Catalog,Memory,FAQ,Queue,SMTP data
```

</details>

<details>
<summary><strong>Expand the escalation state diagram</strong></summary>

```mermaid
stateDiagram-v2
    direction LR
    [*] --> pending_approval
    pending_approval --> cancelled: Cancel
    pending_approval --> approved: Approve
    approved --> sending: Claim execution
    sending --> sent: SMTP accepts message
    sending --> failed: Submission fails
    sending --> unknown: Acceptance is uncertain
```

A `sent` status records SMTP server acceptance. If the status is uncertain, refresh the escalation card to check its recorded state.

</details>

## Run checks

<details>
<summary><strong>Check the API and frontend</strong></summary>

```bash
curl -sS http://localhost:8000/health
curl -sS http://localhost:8000/api/v1/products
```

To check the frontend source, run `npm run typecheck` from `frontend`. Run `npm run build` there to type-check and generate the production bundle.

</details>

<details>
<summary><strong>Run the support chat evaluations</strong></summary>

From `backend`, run the offline suite. It uses temporary databases, FAQ fixtures, and mocked email submission.

```bash
python -m unittest discover -s tests -p test_support_chat.py -v
```

The suite checks FAQ lookup, credential filtering, session isolation, approval, cancellation, and repeated approval. The chat rejects common credential formats before processing and redacts matches in conversation history and responses.

To also evaluate the support agent's answers against two FAQ fixtures, set `RUN_LIVE_SUPPORT_EVAL=1` before running the command. This uses the configured OpenAI key and model and may incur API usage.

</details>

## API reference

Open [Swagger UI](http://localhost:8000/docs) to try requests against your running backend. Chat and escalation calls require the `X-Session-ID` header. Use the same session ID when testing follow-ups or reviewing an escalation.

<details>
<summary><strong>Browse all endpoints</strong></summary>

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Check API availability |
| GET | `/api/v1/products` | List products |
| GET | `/api/v1/products/{product_id}` | Read product details |
| GET | `/api/v1/cart/{session_id}` | Read the session cart |
| POST | `/api/v1/cart/{session_id}/items` | Add an item or increase its quantity |
| PATCH | `/api/v1/cart/{session_id}/items/{product_id}` | Set an item quantity |
| DELETE | `/api/v1/cart/{session_id}/items/{product_id}` | Remove a cart item |
| POST | `/api/v1/chat` | Submit a chat message |
| GET | `/api/v1/escalations/{escalation_id}` | Check a support request and its status |
| POST | `/api/v1/escalations/{escalation_id}/approve` | Approve and execute the email submission |
| POST | `/api/v1/escalations/{escalation_id}/cancel` | Cancel a request pending approval |

</details>

<details>
<summary><strong>Copy a sample chat request</strong></summary>

```bash
curl -sS http://localhost:8000/api/v1/chat \
  -H 'Content-Type: application/json' \
  -H 'X-Session-ID: modelbay-readme-demo' \
  -d '{"message":"Which models are available for coding?"}'
```

Chat responses include the assistant message, execution counts, and IDs of support escalations pending approval for that session.

</details>

## Local data

| Data | Where it lives |
| --- | --- |
| Product catalogue | [`backend/app/data/products.json`](backend/app/data/products.json) |
| Cart contents | `backend/app/data/cart.json` |
| Conversation history | `backend/app/data/conversations.db` |
| Escalation requests and email status | `backend/app/data/escalations.db` |
| FAQ embeddings | `backend/app/data/chroma_db/` |
| Browser session ID | Browser local storage |

The cart uses atomic JSON writes and a process-local lock, so run the demo with one backend worker. The browser session ID identifies local demo data. A production deployment would need authenticated users and persistence designed for concurrent workers.

## Project layout

| Path | What to look for |
| --- | --- |
| [`frontend/src/`](frontend/src/) | Storefront pages, cart context, chat widget, and API clients |
| [`backend/app/api/`](backend/app/api/) | FastAPI routes for catalogue, cart, chat, and escalation |
| [`backend/app/agents/`](backend/app/agents/) and [`backend/app/tools/`](backend/app/tools/) | CrewAI prompts, crews, and specialist tools |
| [`backend/app/services/`](backend/app/services/) | Routing, orchestration, FAQ retrieval, memory, and email |
| [`backend/tests/`](backend/tests/) | Offline support tests and optional live FAQ evaluation |
| [`docs/`](docs/) | Workflow infographic used in this README |

See the [backend guide](backend/README.md) for service entry points and the [frontend guide](frontend/README.md) for routes and session behavior.

## Troubleshooting

| If you see… | Check… |
| --- | --- |
| The API fails to start with a missing-key error | Put `OPENAI_API_KEY` in `backend/.env` and restart the API. |
| The storefront loads but API requests fail | Check [`/health`](http://localhost:8000/health) and confirm the frontend is running on port `5173`. If you change its origin, update the CORS allowlist in [`backend/app/main.py`](backend/app/main.py). |
| Chat returns `503` | Check the backend logs and verify that the configured OpenAI model is available to your key. Run the [offline suite](#run-checks) to isolate local regressions. |
| FAQ lookup fails or content looks stale | Verify access to the configured embeddings model. Restart the backend after editing the FAQ so the cached lookup reloads and checks the index metadata. |
| An escalation shows `failed` or `unknown` | For `failed`, check SMTP settings and the recipient. For `unknown`, refresh the card and check the support inbox before preparing another request. |
