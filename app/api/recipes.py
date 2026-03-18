from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.models.chat import Recipe

router = APIRouter(prefix="/recipes", tags=["recipes"])


def _seed_path() -> Path:
    return Path(__file__).resolve().parents[1] / "data" / "recipes_seed.json"


@router.get("/{recipe_id}", response_model=Recipe)
async def get_recipe(recipe_id: str) -> Recipe:
    seed = json.loads(_seed_path().read_text(encoding="utf-8"))
    for r in seed:
        if str(r.get("id")) == recipe_id:
            return Recipe(
                id=str(r["id"]),
                name=r["name"],
                time=int(r.get("time") or 0),
                calories=int(r.get("calories") or 0),
                tags=list(r.get("tags") or []),
            )
    raise HTTPException(status_code=404, detail="recipe not found")

