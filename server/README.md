# Armenian Chat Server (Python + FastAPI)

Простой бэкенд на Python + FastAPI с CORS и эндпоинтом `POST /api/chat`.

## Запуск

```bash
cd server
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env
# Укажите LLM_API_KEY (и при необходимости LLM_API_URL / LLM_MODEL) в .env

uvicorn main:app --host 0.0.0.0 --port 3000 --reload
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
