# ModelBay FastAPI Backend

FastAPI serves the catalogue, cart, chat, and escalation APIs. CrewAI routes chat between the Order and Support agents. See the [project guide](../README.md#tech-stack) for the full stack.

## Run locally

Follow the [API setup instructions](../README.md#start-the-api) to create the virtual environment, install dependencies, and configure the OpenAI key and model. Then start Uvicorn from `backend`.

```bash
python -m uvicorn app.main:app --reload
```

- API prefix `http://localhost:8000/api/v1`
- [Swagger UI](http://localhost:8000/docs)
- [Health check](http://localhost:8000/health)

## Services and data

| Service | Data source |
| --- | --- |
| Catalogue and cart | [Product catalogue](app/data/products.json) and a local cart JSON file keyed by session |
| Support FAQ | [FAQ Markdown](app/knowledge/faq/modelbay_faq.md), indexed in a local Chroma collection |
| Conversation memory | SQLite at `app/data/conversations.db` by default |
| Escalations | SQLite at `app/data/escalations.db` by default |

## Endpoints

See the [API reference](../README.md#api-reference) for all routes and request examples. Chat and escalation endpoints require the `X-Session-ID` header. Cart endpoints take the session ID in the URL.

### Add item request

```json
{ "product_id": "codepilot", "quantity": 1 }
```

### Update quantity request

```json
{ "quantity": 3 }
```

## Run tests

```bash
python -m unittest discover -s tests -p test_support_chat.py -v
```

See [Run checks](../README.md#run-checks) for the optional live FAQ evaluation.

## Local demo limits

Run with one backend worker. The cart uses atomic file replacement and a process-local lock. Before a production deployment, add authenticated users and move the cart to storage designed for concurrent workers.
