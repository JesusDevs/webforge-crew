"""
Memoria vectorial compartida — ChromaDB local (gratis).
Todos los agentes pueden guardar y consultar contexto aquí.
"""
from __future__ import annotations

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from config.settings import CHROMA_PERSIST_DIR, CHROMA_COLLECTION


# Embeddings locales (sin API, sin costo)
_EMBEDDER = None
_CLIENT   = None
_COL      = None


def _get_embedder() -> SentenceTransformer:
    global _EMBEDDER
    if _EMBEDDER is None:
        _EMBEDDER = SentenceTransformer("all-MiniLM-L6-v2")
    return _EMBEDDER


def _get_collection():
    global _CLIENT, _COL
    if _COL is None:
        _CLIENT = chromadb.PersistentClient(
            path=CHROMA_PERSIST_DIR,
            settings=Settings(anonymized_telemetry=False),
        )
        _COL = _CLIENT.get_or_create_collection(
            name=CHROMA_COLLECTION,
            metadata={"hnsw:space": "cosine"},
        )
    return _COL


def save(agent: str, content: str, doc_id: str | None = None) -> str:
    """
    Guarda texto en la memoria vectorial.

    Args:
        agent:   Nombre del agente que guarda ("po", "ux", etc.)
        content: Texto a almacenar
        doc_id:  ID único (auto-generado si no se provee)

    Returns:
        ID del documento guardado.
    """
    import uuid
    col      = _get_collection()
    embedder = _get_embedder()

    _id       = doc_id or f"{agent}_{uuid.uuid4().hex[:8]}"
    embedding = embedder.encode(content).tolist()

    col.upsert(
        ids=[_id],
        embeddings=[embedding],
        documents=[content],
        metadatas=[{"agent": agent}],
    )
    return _id


def search(query: str, agent_filter: str | None = None, n_results: int = 5) -> list[str]:
    """
    Busca documentos relevantes en la memoria vectorial.

    Args:
        query:         Texto de consulta
        agent_filter:  Filtra por agente origen (opcional)
        n_results:     Número máximo de resultados

    Returns:
        Lista de textos relevantes encontrados.
    """
    col      = _get_collection()
    embedder = _get_embedder()

    if col.count() == 0:
        return []

    embedding = embedder.encode(query).tolist()
    where     = {"agent": agent_filter} if agent_filter else None

    results = col.query(
        query_embeddings=[embedding],
        n_results=min(n_results, col.count()),
        where=where,
    )
    return results["documents"][0] if results["documents"] else []


def clear_project() -> None:
    """Limpia toda la memoria del proyecto actual."""
    col = _get_collection()
    if col.count() > 0:
        all_ids = col.get()["ids"]
        if all_ids:
            col.delete(ids=all_ids)
