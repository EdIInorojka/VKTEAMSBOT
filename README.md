# LUK Team Bot Stub

Минимальная версия проекта без базы данных.  
Нужна для проверки API, команд бота и отправки сообщений через LUK Team/VK Teams Bot API.

## Установка

```bash
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Запуск

```bash
copy .env.example .env
uvicorn app.main:app --reload
```

Документация API:

```text
http://127.0.0.1:8000/docs
```

## Проверка

```bash
curl http://127.0.0.1:8000/health
```

## Тест входящего сообщения от пользователя

```bash
curl -X POST http://127.0.0.1:8000/api/bot/message ^
  -H "Content-Type: application/json" ^
  -d "{\"user\":{\"user_id\":\"u1\",\"full_name\":\"Иван Иванов\",\"email\":\"ivan@example.com\"},\"chat_id\":\"ivan@example.com\",\"text\":\"/menu\"}"
```

## Тест специалиста

```bash
curl -X POST http://127.0.0.1:8000/api/bot/message ^
  -H "Content-Type: application/json" ^
  -d "{\"user\":{\"user_id\":\"s1\",\"full_name\":\"Специалист\",\"email\":\"support@example.com\",\"role\":\"support\"},\"chat_id\":\"support@example.com\",\"text\":\"/assigned_requests\"}"
```

## Ручная отправка сообщения

По умолчанию `LUK_TEAM_DRY_RUN=true`, поэтому реальная отправка не выполняется.

```bash
curl -X POST http://127.0.0.1:8000/api/bot/send ^
  -H "Content-Type: application/json" ^
  -d "{\"chat_id\":\"user@example.com\",\"text\":\"Проверка отправки\"}"
```

Чтобы отправлять реально:
1. Получи токен у Metabot.
2. Укажи `LUK_TEAM_BOT_TOKEN`.
3. Укажи правильный `LUK_TEAM_API_URL`.
4. Поставь `LUK_TEAM_DRY_RUN=false`.
