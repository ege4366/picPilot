from pathlib import Path

from typer.testing import CliRunner

from photoai.cli.main import app


PROJECT_DIRS = ["input", "previews", "work", "output", "debug"]


def test_init_creates_directories(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    runner = CliRunner()

    result = runner.invoke(app, ["init", str(project_path)])
    assert result.exit_code == 0

    for directory in PROJECT_DIRS:
        assert (project_path / directory).is_dir()


def test_init_creates_sqlite_and_config(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    runner = CliRunner()

    result = runner.invoke(app, ["init", str(project_path)])
    assert result.exit_code == 0

    assert (project_path / "project.sqlite").is_file()
    assert (project_path / "photoai.yaml").is_file()


def test_init_twice_does_not_crash(tmp_path: Path) -> None:
    project_path = tmp_path / "project"
    runner = CliRunner()

    first = runner.invoke(app, ["init", str(project_path)])
    second = runner.invoke(app, ["init", str(project_path)])

    assert first.exit_code == 0
    assert second.exit_code == 0
    assert (project_path / "project.sqlite").is_file()
    assert (project_path / "photoai.yaml").is_file()
