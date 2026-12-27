# One container: the React app is built, then served by the FastAPI backend with the API.

FROM node:24-slim AS web
WORKDIR /app
COPY package.json package-lock.json ./
COPY frontend/package.json frontend/
RUN npm ci --workspace frontend --no-audit --no-fund
COPY shared shared
COPY frontend frontend
RUN npm run build --workspace frontend

FROM python:3.12-slim
WORKDIR /srv
COPY backend/requirements.lock ./
RUN pip install --no-cache-dir -r requirements.lock
COPY backend/app app
COPY --from=web /app/frontend/dist static
ENV STATIC_DIR=/srv/static APP_ENV=production PORT=8080
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT}"]
