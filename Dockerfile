FROM node:24-bookworm-slim AS ui
WORKDIR /ui
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim-bookworm
WORKDIR /app
ENV MALLOC_ARENA_MAX=2 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 KRISHIMITRA_DB_PATH=/tmp/krishi/app.db
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 ca-certificates && rm -rf /var/lib/apt/lists/*
COPY requirements-linux-py312.lock requirements-ai.txt ./
RUN pip install --no-cache-dir --require-hashes -r requirements-linux-py312.lock && pip install --no-cache-dir -r requirements-ai.txt
COPY setup_leaf.py ./
COPY models/leaf/ models/leaf/
RUN python setup_leaf.py
COPY models/ models/
COPY setup_voice.py voice-manifest.json ./
RUN python setup_voice.py
COPY data/raw/ data/raw/
COPY data/processed/ data/processed/
COPY src/ src/
COPY backend/ backend/
COPY --from=ui /ui/dist frontend/dist
RUN mkdir -p /tmp/krishi && chown 10001:10001 /tmp/krishi
USER 10001:10001
EXPOSE 10000
CMD ["sh","-c","exec python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-10000} --no-access-log"]
