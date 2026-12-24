FROM node:20-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt backend-req.txt
COPY telegram_bot/requirements.txt bot-req.txt
RUN pip install --no-cache-dir -r backend-req.txt -r bot-req.txt
COPY backend/ backend/
COPY telegram_bot/ telegram_bot/
COPY --from=web /web/dist frontend/dist
COPY start.sh .
RUN cd backend && python manage.py collectstatic --noinput
CMD ["sh", "start.sh"]
