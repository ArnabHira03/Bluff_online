from __future__ import annotations

import logging
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse

logger = logging.getLogger("bluff")

INDEX_CACHE = "no-cache"
ASSET_CACHE = "public, max-age=31536000, immutable"


def default_web_dist() -> str:
    return os.environ.get("BLUFF_WEB_DIST", "web/dist")


def find_file(root: Path, path: str) -> Path | None:
    try:
        candidate = (root / path).resolve()
    except (OSError, ValueError):
        return None
    if not candidate.is_relative_to(root) or not candidate.is_file():
        return None
    return candidate


def cache_control(root: Path, file: Path) -> str | None:
    relative = file.relative_to(root).parts
    if relative == ("index.html",):
        return INDEX_CACHE
    if relative[0] == "assets":
        return ASSET_CACHE
    return None


def register_static(app: FastAPI, web_dist: str | os.PathLike[str]) -> None:
    root = Path(web_dist).resolve()
    if not (root / "index.html").is_file():
        logger.warning("web build not found at %s; only the API is served", root)

    @app.api_route("/{path:path}", methods=["GET", "HEAD"], include_in_schema=False)
    def static(path: str) -> FileResponse:
        index = root / "index.html"
        if path == "api" or path.startswith("api/") or not index.is_file():
            raise HTTPException(status_code=404, detail="Not Found")
        file = find_file(root, path)
        header = INDEX_CACHE if file is None else cache_control(root, file)
        headers = {} if header is None else {"Cache-Control": header}
        return FileResponse(file or index, headers=headers)
