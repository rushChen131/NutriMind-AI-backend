from __future__ import annotations

import json
from pathlib import Path

import chromadb
from chromadb.config import Settings as ChromaSettings


def main() -> None:
    here = Path(__file__).resolve().parent
    backend_root = here.parent
    seed_path = backend_root / "app" / "data" / "recipes_seed.json"
    if not seed_path.exists():
        raise SystemExit(f"seed file not found: {seed_path}")

    recipes = json.loads(seed_path.read_text(encoding="utf-8"))

    persist_dir = backend_root / ".chroma"
    client = chromadb.PersistentClient(
        path=str(persist_dir),
        settings=ChromaSettings(anonymized_telemetry=False),
    )
    col = client.get_or_create_collection("recipes")

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict] = []

    for r in recipes:
        rid = str(r["id"])
        ids.append(rid)
        documents.append(
            "\n".join(
                [
                    f'菜名:{r.get("name","")}',
                    "食材:" + ",".join(r.get("ingredients") or []),
                    "标签:" + ",".join(r.get("tags") or []),
                    "步骤:" + "；".join(r.get("steps") or []),
                ]
            )
        )
        metadatas.append(
            {
                "name": r.get("name", ""),
                "time": int(r.get("time") or 0),
                "calories": int(r.get("calories") or 0),
                "tags": r.get("tags") or [],
                "ingredients": r.get("ingredients") or [],
            }
        )

    # Upsert by deleting existing ids first (chroma v0.5 safe approach)
    try:
        col.delete(ids=ids)
    except Exception:
        pass

    col.add(ids=ids, documents=documents, metadatas=metadatas)
    print(f"ingested {len(ids)} recipes into {persist_dir}")


if __name__ == "__main__":
    main()

