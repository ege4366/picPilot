import typer
from pathlib import Path

from photoai.app.init import init_project
from photoai.app.scan import scan_project
from photoai.domain.scoring import calculate_sharpness_score
import json
from pathlib import Path

app = typer.Typer(help="PhotoAI local-first CLI photo assistant")


@app.command()
def init(project_path: Path = typer.Argument(..., help="Path to initialize the photo project")) -> None:
    """Initialize a new photo database in a project directory."""
    init_project(project_path)
    typer.echo(f"Initialized photo project at {project_path}")


@app.command()
def scan(
    project_path: Path = typer.Argument(..., help="Path of the photo project to scan"),
    make_preview: bool = typer.Option(False, "--make-preview", help="Generate previews in previews/")
) -> None:
    """Scan supported image files and add metadata to the local database."""
    scan_project(project_path, make_preview=make_preview)
    typer.echo(f"Scanned photos in {project_path / 'input'}")


@app.command("debug-image")
def debug_image(
    image_path: Path = typer.Argument(..., help="Path to image file to debug"),
    project_path: Path | None = typer.Option(None, "--project", "-p", help="Project path to write debug JSON into debug/"),
) -> None:
    """Debug an image by computing and printing diagnostic scores as JSON."""
    score = calculate_sharpness_score(image_path)
    result = {"file": str(image_path), "sharpness_score": score}
    typer.echo(json.dumps(result))

    if project_path is not None:
        debug_dir = project_path / "debug"
        debug_dir.mkdir(parents=True, exist_ok=True)
        out_file = debug_dir / (image_path.stem + "_scores.json")
        out_file.write_text(json.dumps(result, indent=2), encoding="utf-8")
