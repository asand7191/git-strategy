FROM node:22.21.1-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/index.html frontend/tsconfig.json ./
COPY frontend/src ./src
RUN npm run build

FROM python:3.13.8-slim-bookworm AS backend
WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/*.py backend/
COPY --from=frontend /build/dist frontend/dist
COPY scripts/smoke.py scripts/smoke.py
CMD ["python", "-m", "uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "8000"]

FROM backend AS tests
COPY database/001_init.sql database/001_init.sql
COPY tests/ tests/
RUN pip install --no-cache-dir -r tests/requirements.txt
CMD ["python", "-m", "pytest", "-q"]
