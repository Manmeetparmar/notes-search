FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

ENV FASTEMBED_CACHE_PATH=/app/model_cache

COPY . .
RUN python -m src.ingest && python -m src.index && python -m src.embed

ENV HF_HUB_OFFLINE=1

EXPOSE 8000
CMD exec uvicorn src.api:app --host 0.0.0.0 --port ${PORT:-8000}
