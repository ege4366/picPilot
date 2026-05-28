# Agents

This repository is a local-first CLI photo assistant inspired by Evoto and Imagen AI, designed to stay simple and maintainable.

## Purpose

- No server, no cloud, no paid API.
- No Lightroom, XMP, RAW, GUI, login, or cloud gallery in MVP.
- Target scale is hundreds of photos, not thousands.
- MVP supports only `jpg`, `jpeg`, `png`, `tif`, and `tiff`.
- CLI first.
- Keep architecture modular and maintainable.
- Prefer simple deterministic image algorithms before deep learning.
- If deep learning is needed later, use free local models only and hide them behind adapter interfaces.
- Never modify original images.
- Every command must produce inspectable files such as JSON, CSV, or JPEG.
- Keep changes small.
- Do not implement future phases unless explicitly requested.

## Tech stack

- Python
- Typer for CLI
- SQLite for local DB
- Pillow and OpenCV for image processing
- pytest for tests
- YAML for config if needed

## Architecture

The project is organized into these main packages:

- `photoai/`
  - `cli/`
  - `app/`
  - `domain/`
  - `infra/`
  - `ml/`
  - `export/`
- `tests/`

## MVP commands

- `photoai init`
- `photoai scan`
- `photoai cull`
- `photoai export`
- `photoai debug image`
- `photoai test pipeline`

## Definition of done

For each task:

- Code is small and readable.
- Existing tests pass.
- New behavior has tests when practical.
- Print changed files and commands run.

## Docker workflow

- All development and tests should run inside Docker when possible.
- Do not assume dependencies are installed on the host machine.
- Use `docker compose run --rm photoai-dev <command>`.
- The app is CLI-only; do not expose server ports.
- Do not add cloud services, databases, or external APIs.

## Git workflow

- Work in small commits.
- One commit should represent one logical change.
- Before committing, run the smallest relevant test.
- Use conventional commit messages.
- Do not commit generated outputs, debug files, caches, virtualenvs, or sample exports.
- Never commit original user photos.
- Always check `git status` before committing.
- Summarize commit hash after committing.
