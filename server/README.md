# Armenian Chat Server

Простой бэкенд на Node.js + Express с CORS и эндпоинтом `POST /api/chat`.

## Запуск

```bash
cd server
npm install
cp .env.example .env
# Укажите LLM_API_KEY (и при необходимости LLM_API_URL / LLM_MODEL) в .env
npm start
```

Сервер запустится на `http://0.0.0.0:3000`.

## API

### `POST /api/chat`

Запрос:
```json
{
  "contactId": "anna",
  "history": [
    { "role": "user", "content": "Բարև" },
    { "role": "assistant", "content": "Բարև, ինչպե՞ս ես" }
  ],
  "message": "Լավ եմ, դու՞"
}
```

Ответ:
```json
{
  "reply": "Ես էլ լավ եմ, շնորհակալություն"
}
```

Допустимые `contactId`: `anna`, `ivan`, `maria`.

### `GET /health`

Возвращает `{ "status": "ok" }`.
