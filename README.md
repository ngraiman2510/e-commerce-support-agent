# ModelBay

ModelBay is a local AI model marketplace demo. Browse models, manage a session-based cart, and use the chat assistant for product questions, cart changes, and technical support. When chat prepares a support escalation, you can review it in the storefront before approving an email.

[Quick start](#quick-start) · [How it works](#how-it-works) · [Try a demo flow](#try-a-demo-flow) · [API reference](#api-reference) · [Local data](#local-data)

## Quick start

You’ll need Python 3.12, a Node.js version supported by the bundled Vite release (Node 22 works), and an OpenAI API key with access to a chat model and an embeddings model. Run these commands from the ModelBay project directory in separate terminals.

### Backend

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
<summary>Optional backend settings for FAQ retrieval and email</summary>

| Variable | Default or purpose |
| --- | --- |
| `OPENAI_EMBEDDING_MODEL` | `text-embedding-3-small` |
| `CHROMA_PERSIST_DIRECTORY` | `app/data/chroma_db` |
| `CHROMA_COLLECTION_NAME` | `modelbay_faq` |
| `SMTP_HOST` | SMTP server that supports STARTTLS |
| `SMTP_PORT` | `587` |
| `SMTP_USERNAME`, `SMTP_PASSWORD` | SMTP credentials |
| `SUPPORT_EMAIL` | Inbox for approved escalation emails |

You can browse, use chat, and prepare or cancel an escalation without configuring SMTP. Approving a request with working SMTP settings can send a real email. Use a test inbox for demos.

</details>

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

Open the [storefront](http://localhost:5173). The frontend uses `http://localhost:8000/api/v1` by default. Set `VITE_API_BASE_URL` in `frontend/.env` if your API runs elsewhere, then restart Vite. Keep credentials in the backend environment file, since Vite exposes `VITE_` variables to the browser.

## How it works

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

Chat uses recent conversation turns to resolve follow-ups. The manager can answer directly or route work to the Order and Support agents. The Order agent uses catalogue and cart tools. The Support agent searches the [ModelBay FAQ](backend/app/knowledge/faq/modelbay_faq.md) and can prepare an escalation for review.

<details>
<summary>See how an escalation moves from preparation to email</summary>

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

## Try a demo flow

- **Shop.** Open the catalogue, view a product, add it to your cart, and adjust its quantity on the cart page.
- **Chat with context.** Ask “Which models are available for coding?” Then ask “How do I integrate the API?” to try the support route.
- **Review an escalation.** Ask for human help with a test issue and provide sample contact details if prompted. Open the escalation card and cancel the request to exercise the review flow without sending email.

<details>
<summary>Run a health and catalogue check from your terminal</summary>

```bash
curl -sS http://localhost:8000/health
curl -sS http://localhost:8000/api/v1/products
```

To check the frontend source, run `npm run typecheck` from `frontend`. Run `npm run build` there to type-check and generate the production bundle.

</details>

## API reference

Use [Swagger UI](http://localhost:8000/docs) to inspect request schemas and try endpoints against your running backend. Chat and escalation calls require the `X-Session-ID` header. Use the same session ID across calls when testing follow-ups or reviewing an escalation.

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

<details>
<summary>Try a chat request with curl</summary>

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
