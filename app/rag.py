import json
from typing import AsyncIterator

import httpx
import requests

from app.config import (
    CHAT_MODEL,
    CHROMA_COLLECTION,
    CHROMA_DB_DIR,
    EMBED_MODEL,
    OLLAMA_BASE_URL,
    TOP_K,
)
from app.ingest import _get_collection, _embed

SYSTEM_PROMPT = (
    "You are a helpful assistant. Answer the user's question based solely on the "
    "provided context excerpts from their documents. If the context does not contain "
    "enough information to answer, say so honestly. Be concise and accurate."
)


def _retrieve(question: str, top_k: int = TOP_K) -> list[str]:
    """Embed the question and retrieve top-k chunks from ChromaDB."""
    col = _get_collection()
    if col.count() == 0:
        return []
    embedding = _embed(question)
    results = col.query(
        query_embeddings=[embedding],
        n_results=min(top_k, col.count()),
        include=["documents", "metadatas"],
    )
    chunks = results["documents"][0] if results["documents"] else []
    return chunks


def _build_prompt(question: str, context_chunks: list[str]) -> list[dict]:
    if context_chunks:
        context = "\n\n---\n\n".join(
            f"[Excerpt {i+1}]\n{chunk}" for i, chunk in enumerate(context_chunks)
        )
        user_content = f"Context:\n{context}\n\nQuestion: {question}"
    else:
        user_content = (
            f"Question: {question}\n\n"
            "(No documents have been indexed yet. Please add files to the documents "
            "folder and click 'Re-index documents'.)"
        )
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_content},
    ]


async def stream_answer(question: str) -> AsyncIterator[str]:
    """Retrieve context, then stream the LLM answer token by token."""
    context_chunks = _retrieve(question)
    messages = _build_prompt(question, context_chunks)

    payload = {
        "model": CHAT_MODEL,
        "messages": messages,
        "stream": True,
        "options": {"num_ctx": 2048},
    }

    async with httpx.AsyncClient(timeout=300) as client:
        async with client.stream(
            "POST",
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.strip():
                    continue
                try:
                    data = json.loads(line)
                except json.JSONDecodeError:
                    continue
                token = data.get("message", {}).get("content", "")
                if token:
                    yield token
                if data.get("done"):
                    break
