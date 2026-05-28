from __future__ import annotations

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from photoai.infra.db import initialize_database

PROJECT_DIRS = ["input", "previews", "work", "output", "debug"]


def create_project_dirs(project_path: Path, dirs: Iterable[str]) -> None:
    project_path.mkdir(parents=True, exist_ok=True)
    for directory in dirs:
        (project_path / directory).mkdir(parents=True, exist_ok=True)


def create_config_file(project_path: Path) -> None:
    config_path = project_path / "photoai.yaml"
    lines = [
        f"project_name: {project_path.name}",
        "database: project.sqlite",
        "paths:",
    ]
    lines.extend(f"  {directory}: {directory}" for directory in PROJECT_DIRS)
    config_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def init_project(project_path: Path) -> None:
    create_project_dirs(project_path, PROJECT_DIRS)
    initialize_database(project_path / "project.sqlite")
    create_config_file(project_path)
