import json
from pathlib import Path

from PIL import Image
from typer.testing import CliRunner

from photoai.cli.main import app


def create_image(path: Path, size=(64, 64)):
    img = Image.new("RGB", size, color=(128, 64, 32))
    img.save(path)


def test_debug_image_cli_prints_json_and_writes_project(tmp_path: Path) -> None:
    img_path = tmp_path / "img.jpg"
    create_image(img_path)
    project = tmp_path / "project"

    runner = CliRunner()
    result = runner.invoke(app, ["debug-image", str(img_path)])
    assert result.exit_code == 0
    data = json.loads(result.output.strip())
    assert "file" in data and "sharpness_score" in data

    # test writing into project debug folder
    result2 = runner.invoke(app, ["debug-image", str(img_path), "--project", str(project)])
    assert result2.exit_code == 0
    debug_file = project / "debug" / (img_path.stem + "_scores.json")
    assert debug_file.exists()
    loaded = json.loads(debug_file.read_text(encoding="utf-8"))
    assert loaded["file"] == str(img_path)
