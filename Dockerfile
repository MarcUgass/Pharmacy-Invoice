# --- Frontend (Node.js) ---
FROM node:18-slim AS builder

WORKDIR /app/PDF_microservice/ts-frontend

COPY ts-frontend/package.json .
COPY ts-frontend/package-lock.json .
RUN npm install

COPY ts-frontend/ .
RUN npm run build

FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

#COPY . .
COPY main.py .

COPY --from=builder /app/PDF_microservice/ts-frontend/dist ./PDF_microservice/ts-frontend/dist

EXPOSE 8080

CMD uvicorn main:app --host 0.0.0.0 --port ${PORT:-8080}