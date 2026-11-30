# Image commune à l'API et au collecteur
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend backend
COPY collector collector
COPY frontend frontend

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
