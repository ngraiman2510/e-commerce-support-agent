from contextlib import asynccontextmanager

from app.api import cart, chat, escalations, products
from app.core.config import DATA_DIR
from app.db.escalation_db import initialize_escalation_db
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    initialize_escalation_db()

    yield


app = FastAPI(
    title="ModelBay API",
    description=("AI model marketplace with multi-agent customer support."),
    version="0.2.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


app.include_router(products.router, prefix="/api/v1")

app.include_router(cart.router, prefix="/api/v1")

app.include_router(chat.router, prefix="/api/v1")

app.include_router(escalations.router, prefix="/api/v1")


@app.get("/health", tags=["Health"])
def health_check():

    return {"status": "ok", "service": "modelbay-api"}
