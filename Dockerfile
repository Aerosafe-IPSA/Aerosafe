# Image commune à l'API et au collecteur
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend backend
COPY collector collector
COPY frontend frontend
# Données de secours : docker compose exec api python -m collector.donnees_demo charger
COPY data data

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
