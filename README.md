# Interview Simulator Backend (Python + FastAPI)

REST API сервер для Android-приложения «Симулятор собеседования».

## Требования
- Python 3.10+

## Установка и запуск

1. Перейдите в папку `server`:
   ```bash
   cd server
   ```

2. Создайте и активируйте виртуальное окружение:
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - Linux / macOS:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```

4. Создайте файл `.env` на основе `.env.example` и укажите свой `LLM_API_KEY`:
   ```bash
   cp .env.example .env
   ```

5. Запустите сервер:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
   ```
   *(Для деплоя на Render: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`)*

## Проверка через curl

1. Проверка работоспособности:
   ```bash
   curl http://localhost:8080/health
   ```

2. Старт собеседования:
   ```bash
   curl -X POST http://localhost:8080/api/start-interview \
     -H "Content-Type: application/json" \
     -d '{"language":"Java","level":"Junior"}'
   ```

3. Завершение собеседования (подставьте `sessionId` из предыдущего ответа):
   ```bash
   curl -X POST http://localhost:8080/api/finish-interview \
     -H "Content-Type: application/json" \
     -d '{"sessionId":"<SESSION_ID>","answers":[{"question":"Как устроен HashMap?","answer":"Хранит пары ключ-значение в массиве бакетов по хэшу ключа."},{"question":"Что такое final?","answer":"[Ответ не дан — время вышло]"}]}'
   ```
