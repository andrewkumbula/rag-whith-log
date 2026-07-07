# RAG Assistants (OpenAI API + GigaChat)

Проект содержит RAG-ассистентов с кешированием, логированием и Telegram-ботом.

## Структура

| Компонент | Описание |
|-----------|----------|
| `main.py` | Точка входа: демо-режим (консоль) или Telegram-бот |
| `db_logger.py` | Логирование взаимодействий в SQLite (`logs.db`) |
| `service.py` | Обработка запросов с записью метрик |
| `telegram_bot.py` | Telegram-обёртка с командами `/stats` и `/export` |
| `assistant_api/` | RAG на OpenAI API (embeddings + gpt-4o-mini) |
| `assistant_giga/` | RAG на GigaChat |

## Метрики логирования

Каждый запрос записывается в `logs.db`:

- вопрос и ответ
- источник (`console` / `telegram`)
- `user_id` и `username` (для Telegram)
- из кеша или новый запрос
- время ответа (`response_time_ms`)

Команда `/stats` (или `stats` в консоли) показывает:

- всего запросов и долю попаданий в кеш
- среднее время ответа
- уникальных пользователей
- популярные запросы
- разбивку по источникам

Экспорт в CSV: команда `export` (консоль) или `/export` (Telegram).

## Требования

1. Python 3.11+
2. Ключи в `.env`:
   - `OPENAI_API_KEY` — для RAG (режим `main.py` и `assistant_api`)
   - `TELEGRAM_BOT_TOKEN` — для Telegram-бота (получить у [@BotFather](https://t.me/BotFather))
   - `GIGACHAT_AUTH_KEY`, `GIGACHAT_RQUID` — для `assistant_giga`

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# заполните .env своими ключами
```

## Запуск

### RAG с логированием (рекомендуется для задания PEcf09)

```bash
python main.py
```

Выберите режим:
- `1` — демо в консоли (отладка)
- `2` — Telegram-бот

### Консольные ассистенты (модуль 5)

```bash
python assistant_api/app.py
python assistant_giga/app.py
```

### Оценка качества RAG (RAGAS)

```bash
python assistant_api/evaluate_ragas.py
```

## Деплой на VPS

```bash
git clone <your-repo-url>
cd 5-8-final
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
nano .env          # OPENAI_API_KEY + TELEGRAM_BOT_TOKEN
screen -S ragbot
python main.py     # выбрать режим 2
# Ctrl+A, D — отсоединиться от screen
```

## Данные

- База знаний: `assistant_api/data/docs.txt`
- Векторное хранилище: `chroma_db/` (создаётся автоматически)
- Кеш ответов: `api_rag_cache.db`
- Логи взаимодействий: `logs.db`
