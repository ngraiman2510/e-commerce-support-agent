# ModelBay Frontend

React, TypeScript, Vite, and SCSS power the storefront, cart, and support chat. See the [project guide](../README.md#tech-stack) for the full stack.

## Run

```bash
npm ci
npm run dev -- --strictPort
```

Run these commands from `frontend` and [start the FastAPI backend separately](../README.md#start-the-api). Open [the storefront](http://localhost:5173). The frontend uses `http://localhost:8000/api/v1` by default. To override it, create `frontend/.env` with `VITE_API_BASE_URL` and restart Vite.

Run `npm run typecheck` to check the TypeScript sources. `npm run build` type-checks and builds the frontend.

## Pages

- `/` — product catalogue loaded from `GET /api/v1/products`
- `/products/:id` — details loaded from `GET /api/v1/products/{product_id}`
- `/setup` — Ollama local setup and API key safety guidance
- `/cart` — cart loaded and persisted through FastAPI

The chat launcher appears on every route. It sends requests to the Manager agent through `POST /api/v1/chat`. The escalation card reads its status from the backend and provides approval, cancellation, and refresh actions when appropriate.

## Cart session

The browser stores the generated session identifier in local storage. The frontend uses it in cart URLs and sends it as `X-Session-ID` for chat and escalation calls. FastAPI stores carts, conversation history, and escalation records. The visible chat transcript is held in React state.
