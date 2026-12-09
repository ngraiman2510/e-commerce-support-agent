# ModelBay Frontend

React + TypeScript + Vite + SCSS frontend for the ModelBay agentic commerce learning project.

## Run

```bash
npm install
cp .env.example .env
npm run dev
```

Run the FastAPI backend separately (see `../backend/README.md`). The frontend expects `http://localhost:8000/api/v1` by default. Set `VITE_API_BASE_URL` in `.env` to override it.

Run `npm run typecheck` to check the TypeScript sources. `npm run build` type-checks and builds the frontend.

## Pages

- `/` — product catalogue loaded from `GET /api/v1/products`
- `/products/:id` — details loaded from `GET /api/v1/products/{product_id}`
- `/setup` — Ollama local setup and API key safety guidance
- `/cart` — cart loaded and persisted through FastAPI

The support chat launcher appears on every route. The chat API will be connected when we build the Manager Agent.

## Cart session

The browser stores only a generated session identifier in localStorage. Cart items and quantities are stored by FastAPI in `backend/app/data/cart.json`.
