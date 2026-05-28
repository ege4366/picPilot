from pathlib import Path

from PIL import Image
from typer.testing import CliRunner
import json

from photoai.cli.main import app
from photoai.infra.db import get_connection


def create_sample_image(path: Path, size: tuple[int, int] = (64, 64)) -> None:
    image = Image.new("RGB", size, color=(255, 0, 0))
    image.save(path)


def test_scan_reads_supported_images_and_writes_json(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    input_path = project_path / "input"
    input_path.mkdir(parents=True)
    create_sample_image(input_path / "image1.jpg")
    create_sample_image(input_path / "image2.png")
    (input_path / "ignore.txt").write_text("not an image", encoding="utf-8")

    runner = CliRunner()
    result = runner.invoke(app, ["scan", str(project_path)])
    assert result.exit_code == 0

    work_path = project_path / "work"
    assert (work_path / "scan_result.json").is_file()

    with get_connection(project_path / "project.sqlite") as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM photos")
        row_count = cursor.fetchone()[0]
    assert row_count == 2


def test_scan_with_preview_creates_preview_and_includes_path(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    input_path = project_path / "input"
    input_path.mkdir(parents=True)
    create_sample_image(input_path / "image1.jpg", size=(2000, 1000))

    runner = CliRunner()
    result = runner.invoke(app, ["scan", str(project_path), "--make-preview"])
    assert result.exit_code == 0

    work_path = project_path / "work"
    assert (work_path / "scan_result.json").is_file()

    data = json.loads((work_path / "scan_result.json").read_text(encoding="utf-8"))
    assert len(data) == 1
    entry = data[0]
    assert "preview_path" in entry and entry["preview_path"] is not None
    preview_file = project_path / entry["preview_path"]
    assert preview_file.is_file()
    # preview should be JPEG and not exceed max edge 1600
    with Image.open(preview_file) as p:
        w, h = p.size
    assert max(w, h) <= 1600


def test_scan_updates_existing_photo_rows(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    input_path = project_path / "input"
    input_path.mkdir(parents=True)
    create_sample_image(input_path / "image1.jpg", size=(32, 32))

    runner = CliRunner()
    first = runner.invoke(app, ["scan", str(project_path)])
    assert first.exit_code == 0

    create_sample_image(input_path / "image1.jpg", size=(64, 64))
    second = runner.invoke(app, ["scan", str(project_path)])
    assert second.exit_code == 0

    with get_connection(project_path / "project.sqlite") as connection:
        cursor = connection.cursor()
        cursor.execute("SELECT width, height FROM photos WHERE file_name = ?", ("image1.jpg",))
        row = cursor.fetchone()

    assert row == (64, 64)
