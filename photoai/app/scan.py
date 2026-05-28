from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

from PIL import Image

from photoai.infra.db import get_connection, initialize_database, upsert_photo

SUPPORTED_EXTENSIONS = {"jpg", "jpeg", "png", "tif", "tiff"}


def is_supported_image(path: Path) -> bool:
    return path.is_file() and path.suffix.lower().lstrip(".") in SUPPORTED_EXTENSIONS


def list_image_files(input_path: Path) -> Iterable[Path]:
    if not input_path.exists():
        return []
    return sorted(
        [path for path in input_path.iterdir() if is_supported_image(path)],
        key=lambda p: p.name,
    )


def compute_file_hash(path: Path) -> str:
    hash_obj = hashlib.sha256()
    with path.open("rb") as handle:
        while chunk := handle.read(8192):
            hash_obj.update(chunk)
    return hash_obj.hexdigest()


def read_image_size(path: Path) -> tuple[int, int]:
    with Image.open(path) as image:
        return image.width, image.height


def scan_project(project_path: Path, make_preview: bool = False) -> list[dict[str, str | int | None]]:
    input_path = project_path / "input"
    work_path = project_path / "work"
    scan_results: list[dict[str, str | int | None]] = []
    work_path.mkdir(parents=True, exist_ok=True)
    previews_path = project_path / "previews"
    if make_preview:
        previews_path.mkdir(parents=True, exist_ok=True)

    db_path = project_path / "project.sqlite"
    initialize_database(db_path)
    with get_connection(db_path) as connection:
        for image_path in list_image_files(input_path):
            width, height = read_image_size(image_path)
            file_hash = compute_file_hash(image_path)
            created_at = datetime.now(timezone.utc).isoformat()
            rel_path = str(image_path.relative_to(project_path))
            preview_rel = None
            if make_preview:
                # create preview jpeg in previews/ with same stem
                preview_file = previews_path / (image_path.stem + ".jpg")
                with Image.open(image_path) as img:
                    img_fmt = img.mode
                    img_copy = img.copy()
                    # preserve aspect ratio, max long edge 1600
                    max_edge = 1600
                    w, h = img_copy.size
                    if max(w, h) > max_edge:
                        if w >= h:
                            new_w = max_edge
                            new_h = int(h * (max_edge / w))
                        else:
                            new_h = max_edge
                            new_w = int(w * (max_edge / h))
                        img_copy = img_copy.resize((new_w, new_h), Image.LANCZOS)
                    img_copy.save(preview_file, format="JPEG", quality=85)
                preview_rel = str(preview_file.relative_to(project_path))

            photo_id = upsert_photo(
                connection,
                file_path=rel_path,
                file_name=image_path.name,
                file_hash=file_hash,
                width=width,
                height=height,
                status="scanned",
                created_at=created_at,
                preview_path=preview_rel,
            )
            scan_results.append(
                {
                    "id": photo_id,
                    "file_path": rel_path,
                    "file_name": image_path.name,
                    "file_hash": file_hash,
                    "width": width,
                    "height": height,
                    "status": "scanned",
                    "created_at": created_at,
                    "preview_path": preview_rel,
                }
            )

    output_path = work_path / "scan_result.json"
    output_path.write_text(json.dumps(scan_results, indent=2), encoding="utf-8")
    return scan_results
