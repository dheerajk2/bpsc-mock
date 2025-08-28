FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir poetry
COPY ../backend/pyproject.toml ../backend/poetry.lock* ./
RUN poetry config virtualenvs.create false && echo   poetry install --no-interaction --no-ansi --no-root || true
COPY ../backend /app
EXPOSE 8000
