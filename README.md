# RAG Assistants (OpenAI API + GigaChat)

Проект содержит два консольных варианта RAG-ассистента:

1. `assistant_api` — embeddings и генерация ответа через OpenAI API.
2. `assistant_giga` — генерация ответа через GigaChat (embeddings тоже через GigaChat).

## Что требуется

1. Python 3.11+
2. Аккаунты/ключи:
   - `OPENAI_API_KEY` (для режима `assistant_api`)
   - `GIGACHAT_AUTH_KEY` и `GIGACHAT_RQUID` (для режима `assistant_giga`)
3. Данные с документами: `docs.txt` внутри каждой директории (`assistant_api/data` и `assistant_giga/data`)

## Установка зависимостей

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка переменных окружения

1. Создай файл `.env` в корне репозитория.
2. Скопируй содержимое из `.env.example` и вставь свои значения.

Файл `.env` добавлен в `.gitignore`, чтобы ключи не попадали на GitHub.

Пример:
```text
OPENAI_API_KEY=...
GIGACHAT_AUTH_KEY=...
GIGACHAT_RQUID=...
```

## Запуск

### OpenAI API mode (`assistant_api`)

```bash
python assistant_api/app.py
```

### GigaChat mode (`assistant_giga`)

```bash
python assistant_giga/app.py
```

После первого запуска будет создана/заполнена локальная векторная база (Chroma) и SQLite-кеш ответов.

## Оценка качества RAG (RAGAS)

Оценка реализована для `assistant_api`:

```bash
python assistant_api/evaluate_ragas.py
```

## Структура данных

- `assistant_api/data/docs.txt`
- `assistant_giga/data/docs.txt`

