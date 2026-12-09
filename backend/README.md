# ModelBay FastAPI Backend

## 1. Create and activate a virtual environment

```bash
cd backend
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\\Scripts\\activate    # Windows PowerShell
```

## 2. Install dependencies and run

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API base URL: `http://localhost:8000/api/v1`
Interactive API docs: `http://localhost:8000/docs`

## JSON data files

- `app/data/products.json` — catalogue data. Edit this file to add, update or remove products.
- `app/data/cart.json` — cart data keyed by frontend session ID. FastAPI writes this file after every successful cart mutation.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/products` | List products |
| GET | `/api/v1/products/{product_id}` | Product details |
| GET | `/api/v1/cart/{session_id}` | Read a cart |
| POST | `/api/v1/cart/{session_id}/items` | Add a product / increase quantity |
| PATCH | `/api/v1/cart/{session_id}/items/{product_id}` | Set quantity |
| DELETE | `/api/v1/cart/{session_id}/items/{product_id}` | Remove a product |
| GET | `/health` | Health check |

### Add item request

```json
{ "product_id": "codepilot", "quantity": 1 }
```

### Update quantity request

```json
{ "quantity": 3 }
```

## Important limitations

This JSON-file persistence is for local learning and a single-process demo. A process-level lock protects concurrent writes handled by this one API process, and writes use atomic file replacement. It does not provide multi-process or multi-server transaction safety. Before production or multiple concurrent users at scale, migrate the cart to SQLite/PostgreSQL or another database.
