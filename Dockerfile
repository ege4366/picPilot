FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends build-essential \
    # system libraries required by OpenCV (headless)
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 libsm6 libxrender1 libxext6 libx11-6 libxcb1 \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml /app/
COPY photoai /app/photoai
COPY tests /app/tests

RUN python -m pip install --upgrade pip setuptools wheel \
    && python -m pip install --no-cache-dir -e .[dev]

ENTRYPOINT ["photoai"]
