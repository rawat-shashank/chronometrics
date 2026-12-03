# Stage 1: Build Svelte 5 frontend in root/app/ui
FROM node:22-alpine AS ui-builder

WORKDIR /build

COPY ui/package*.json ./
RUN npm ci

COPY ui/ ./
RUN npm run build

# Stage 2: FastAPI + SQLite runtime
FROM python:3.12-alpine AS runtime
WORKDIR /app

COPY requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY --from=ui-builder /build/dist ./dist
COPY app/ ./app/

EXPOSE 8000

CMD ["uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8888", "--workers", "1", "--proxy-headers", "--timeout-graceful-shutdown", "30"]
