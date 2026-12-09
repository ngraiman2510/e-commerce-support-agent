import hashlib
import json
import os
from functools import lru_cache
from pathlib import Path

from dotenv import load_dotenv
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

BACKEND_DIR = Path(__file__).resolve().parents[2]

FAQ_FILE_PATH = BACKEND_DIR / "app" / "knowledge" / "faq" / "modelbay_faq.md"

load_dotenv(BACKEND_DIR / ".env")

EMBEDDING_MODEL = os.getenv("OPENAI_EMBEDDING_MODEL", "text-embedding-3-small")

CHROMA_PERSIST_DIRECTORY = BACKEND_DIR / os.getenv(
    "CHROMA_PERSIST_DIRECTORY", "app/data/chroma_db"
)

CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "modelbay_faq")

INDEX_METADATA_PATH = (
    CHROMA_PERSIST_DIRECTORY / f"{CHROMA_COLLECTION_NAME}_metadata.json"
)


def load_faq_document() -> str:
    """
    Load the ModelBay FAQ Markdown document.
    """

    if not FAQ_FILE_PATH.is_file():
        raise FileNotFoundError(f"FAQ document not found: {FAQ_FILE_PATH}")

    return FAQ_FILE_PATH.read_text(encoding="utf-8")


def chunk_faq_document(content: str) -> list[Document]:
    """
    Split the FAQ document based on Markdown headings.
    """

    headers_to_split_on = [
        ("#", "title"),
        ("##", "category"),
        ("###", "question"),
    ]

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=headers_to_split_on,
        strip_headers=False,
    )

    chunks = splitter.split_text(content)

    faq_chunks = []

    for chunk in chunks:
        # Ignore introductory content without a FAQ question
        if not chunk.metadata.get("question"):
            continue

        chunk.metadata["source"] = FAQ_FILE_PATH.name

        faq_chunks.append(chunk)

    return faq_chunks


def create_embedding_model() -> OpenAIEmbeddings:

    return OpenAIEmbeddings(model=EMBEDDING_MODEL)


def generate_document_hash(content: str) -> str:

    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def load_index_metadata() -> dict:

    if not INDEX_METADATA_PATH.exists():
        return {}

    return json.loads(INDEX_METADATA_PATH.read_text(encoding="utf-8"))


def save_index_metadata(metadata: dict) -> None:

    CHROMA_PERSIST_DIRECTORY.mkdir(parents=True, exist_ok=True)

    INDEX_METADATA_PATH.write_text(json.dumps(metadata, indent=4), encoding="utf-8")


def initialize_vector_store() -> Chroma:

    content = load_faq_document()
    document_hash = generate_document_hash(content)

    chunks = chunk_faq_document(content)

    if not chunks:
        raise ValueError("No FAQ chunks were found.")

    current_metadata = {
        "document_hash": document_hash,
        "embedding_model": EMBEDDING_MODEL,
        "chunking_version": "1",
        "chunk_count": len(chunks),
    }

    stored_metadata = load_index_metadata()

    embeddings = create_embedding_model()

    vector_store = Chroma(
        collection_name=CHROMA_COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_PERSIST_DIRECTORY),
    )

    existing_ids = vector_store.get(include=[])["ids"]

    # Reuse the existing index if nothing has changed
    if stored_metadata == current_metadata and len(existing_ids) == len(chunks):
        print("Reusing existing FAQ vector store.")
        return vector_store

    print("Building FAQ vector store...")

    # Remove outdated documents
    if existing_ids:
        vector_store.delete(ids=existing_ids)

    document_ids = [f"faq_{index:04d}" for index in range(1, len(chunks) + 1)]

    vector_store.add_documents(documents=chunks, ids=document_ids)

    save_index_metadata(current_metadata)

    print(f"Stored {len(chunks)} FAQ chunks.")

    return vector_store


@lru_cache(maxsize=1)
def get_vector_store() -> Chroma:

    return initialize_vector_store()


def retrieve_faq_context(query: str, k: int = 3) -> list[tuple[Document, float]]:

    query = query.strip()

    if not query:
        raise ValueError("Search query cannot be empty.")

    if k < 1:
        raise ValueError("k must be greater than zero.")

    vector_store = get_vector_store()

    results = vector_store.similarity_search_with_score(query=query, k=k)

    return results
