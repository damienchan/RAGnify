import hashlib
import json
import os
import re
from pathlib import Path
from typing import Optional

import chromadb
import requests

from app.config import (
    CHROMA_COLLECTION,
    CHROMA_DB_DIR,
    CHUNK_OVERLAP,
    CHUNK_SIZE,
    DOCUMENTS_DIR,
    EMBED_MODEL,
    OLLAMA_BASE_URL,
    SUPPORTED_EXTENSIONS,
)

# --------------------------------------------------------------------------- #
# ChromaDB client (persistent)
# --------------------------------------------------------------------------- #

_client: Optional[chromadb.PersistentClient] = None
_collection = None


def _get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=str(CHROMA_DB_DIR))
        _collection = _client.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
    return _collection


# --------------------------------------------------------------------------- #
# Text chunking (no LangChain)
# --------------------------------------------------------------------------- #

def _split_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into chunks of approximately chunk_size words with overlap."""
    words = text.split()
    if not words:
        return []
    chunks = []
    start = 0
    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunk = " ".join(words[start:end])
        chunks.append(chunk)
        if end == len(words):
            break
        start += chunk_size - overlap
    return chunks


# --------------------------------------------------------------------------- #
# Embedding via Ollama
# --------------------------------------------------------------------------- #

def _embed(text: str) -> list[float]:
    resp = requests.post(
        f"{OLLAMA_BASE_URL}/api/embed",
        json={"model": EMBED_MODEL, "input": text},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["embeddings"][0]


# --------------------------------------------------------------------------- #
# File tracking (fingerprint = filename + mtime)
# --------------------------------------------------------------------------- #

def _file_id(path: Path) -> str:
    mtime = os.path.getmtime(path)
    return hashlib.md5(f"{path.name}:{mtime}".encode()).hexdigest()


def _already_ingested(file_id: str) -> bool:
    col = _get_collection()
    results = col.get(where={"file_id": {"$eq": file_id}}, limit=1)
    return len(results["ids"]) > 0


# --------------------------------------------------------------------------- #
# Processor dispatch
# --------------------------------------------------------------------------- #

def _extract_text(path: Path) -> str:
    ext = path.suffix.lower()
    try:
        if ext == ".pdf":
            from app.processors.pdf import extract
        elif ext == ".docx":
            from app.processors.docx import extract
        elif ext in (".pptx",):
            from app.processors.pptx import extract
        elif ext == ".xlsx":
            from app.processors.xlsx import extract
        elif ext in (".txt", ".md"):
            from app.processors.text import extract
        elif ext in (".jpg", ".jpeg", ".png"):
            from app.processors.image import extract
        elif ext in (".mp3", ".mpeg", ".mpg"):
            from app.processors.audio import extract
        elif ext in (".mp4", ".avi", ".mov", ".mkv"):
            from app.processors.video import extract
        else:
            return ""
        return extract(path)
    except Exception as e:
        print(f"[WARN] Failed to extract {path.name}: {e}")
        return ""


# --------------------------------------------------------------------------- #
# Main ingestion
# --------------------------------------------------------------------------- #

def _cleanup_deleted_files(col) -> int:
    """Remove chunks for files no longer present in documents/."""
    count = col.count()
    if count == 0:
        return 0
    data = col.get(include=["metadatas"])
    present_files = {p.name for p in DOCUMENTS_DIR.rglob("*") if p.is_file()}
    ids_to_delete = [
        doc_id for doc_id, meta in zip(data["ids"], data["metadatas"])
        if meta["filename"] not in present_files
    ]
    if ids_to_delete:
        col.delete(ids=ids_to_delete)
        print(f"[INGEST] Cleaned up {len(ids_to_delete)} chunks from deleted files.")
    return len(ids_to_delete)


def run_ingest() -> dict:
    col = _get_collection()
    _cleanup_deleted_files(col)
    results = {
        "processed": 0,
        "skipped": 0,
        "failed": 0,
        "files": [],
    }

    all_files = [
        p for p in DOCUMENTS_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS
    ]

    for path in all_files:
        file_id = _file_id(path)
        if _already_ingested(file_id):
            results["skipped"] += 1
            continue

        print(f"[INGEST] Processing: {path.name}")
        text = _extract_text(path)
        if not text.strip():
            print(f"[INGEST] No text extracted from {path.name}, skipping.")
            results["failed"] += 1
            results["files"].append({"file": path.name, "status": "no_text"})
            continue

        chunks = _split_text(text)
        if not chunks:
            results["failed"] += 1
            continue

        ids = []
        embeddings = []
        documents = []
        metadatas = []

        for i, chunk in enumerate(chunks):
            chunk_id = f"{file_id}_{i}"
            try:
                emb = _embed(chunk)
            except Exception as e:
                print(f"[WARN] Embedding failed for chunk {i} of {path.name}: {e}")
                continue
            ids.append(chunk_id)
            embeddings.append(emb)
            documents.append(chunk)
            metadatas.append({
                "file_id": file_id,
                "filename": path.name,
                "chunk_index": i,
            })

        if ids:
            col.add(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
            results["processed"] += 1
            results["files"].append({"file": path.name, "status": "ok", "chunks": len(ids)})
            print(f"[INGEST] {path.name}: {len(ids)} chunks ingested.")
        else:
            results["failed"] += 1

    return results


def get_status() -> dict:
    col = _get_collection()
    count = col.count()
    # Get unique filenames
    if count > 0:
        data = col.get(include=["metadatas"])
        filenames = list({m["filename"] for m in data["metadatas"]})
    else:
        filenames = []
    return {
        "total_chunks": count,
        "total_files": len(filenames),
        "files": sorted(filenames),
    }
