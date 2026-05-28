from photoai.cli.main import app


def test_cli_app_imports() -> None:
    assert app is not None
