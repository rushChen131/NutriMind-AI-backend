from __future__ import annotations

from dataclasses import dataclass

import chromadb
from chromadb.config import Settings as ChromaSettings

from app.core.settings import settings


@dataclass(frozen=True)
class RetrievedRecipe:
    id: str
    name: str
    time: int
    calories: int
    tags: list[str]
    doc: str


class RAGService:
    def __init__(self) -> None:
        self._client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=ChromaSettings(anonymized_telemetry=False),
        )
        self._collection = self._client.get_or_create_collection(name="recipes")

    def retrieve(self, query: str, top_k: int = 8) -> list[RetrievedRecipe]:
        res = self._collection.query(query_texts=[query], n_results=top_k)
        ids = res.get("ids", [[]])[0]
        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]

        out: list[RetrievedRecipe] = []
        for i, rid in enumerate(ids):
            meta = metas[i] or {}
            out.append(
                RetrievedRecipe(
                    id=str(rid),
                    name=str(meta.get("name") or meta.get("title") or rid),
                    time=int(meta.get("time") or 0),
                    calories=int(meta.get("calories") or 0),
                    tags=list(meta.get("tags") or []),
                    doc=str(docs[i] or ""),
                )
            )
        return out


rag_service = RAGService()

