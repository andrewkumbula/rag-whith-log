"""
Главная точка входа: RAG-ассистент с логированием.

Режимы:
1. Демо (консоль) — для отладки
2. Telegram-бот — для пользователей
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "assistant_api"))

load_dotenv(ROOT / ".env")

from db_logger import DatabaseLogger
from rag_pipeline import RAGPipeline
from service import answer_question, format_stats


def print_response(result: dict) -> None:
    print(f"\n{'─' * 60}")
    print(f"Вопрос: {result['query']}")
    if result["from_cache"]:
        print("Источник: КЕШ")
    else:
        print(f"Источник: OpenAI API ({result.get('model', 'LLM')})")
    print(f"Время ответа: {result.get('response_time_ms', '—')} мс")
    print(f"\nОтвет:\n{result['answer']}")
    print(f"{'─' * 60}\n")


def run_demo_mode(pipeline: RAGPipeline, logger: DatabaseLogger) -> None:
    print("\nДемо-режим (консоль)")
    print("Команды: stats, export, clear, exit\n")

    while True:
        try:
            user_input = input("Ваш вопрос: ").strip()

            if user_input.lower() in ("exit", "quit", "q"):
                print("До свидания!")
                break

            if user_input.lower() == "stats":
                print(format_stats(logger))
                continue

            if user_input.lower() == "export":
                path = logger.export_to_csv()
                print(f"Логи экспортированы: {path}")
                continue

            if user_input.lower() == "clear":
                confirm = input("Очистить логи? (yes/no): ")
                if confirm.lower() in ("yes", "y", "да"):
                    logger.clear()
                    print("Логи очищены")
                continue

            if not user_input:
                continue

            result = answer_question(
                pipeline=pipeline,
                logger=logger,
                query=user_input,
                source="console",
            )
            print_response(result)

        except KeyboardInterrupt:
            print("\nПрервано. До свидания!")
            break
        except Exception as e:
            print(f"Ошибка: {e}\n")


def init_pipeline() -> RAGPipeline:
    if not os.getenv("OPENAI_API_KEY"):
        raise ValueError("OPENAI_API_KEY не установлен в .env")

    data_file = ROOT / "assistant_api" / "data" / "docs.txt"
    return RAGPipeline(
        collection_name="api_rag_collection",
        cache_db_path=str(ROOT / "api_rag_cache.db"),
        data_file=str(data_file),
        model="gpt-4o-mini",
        persist_directory=str(ROOT / "chroma_db"),
    )


def main() -> None:
    print("=" * 60)
    print("RAG-ассистент с логированием (OpenAI API)")
    print("=" * 60)

    try:
        print("\nИнициализация...")
        pipeline = init_pipeline()
        db_logger = DatabaseLogger(db_path=str(ROOT / "logs.db"))
        print("Готово!\n")
    except Exception as e:
        print(f"Ошибка инициализации: {e}")
        sys.exit(1)

    print("Выберите режим:")
    print("  1 — Демо (консоль)")
    print("  2 — Telegram-бот")
    choice = input("\nРежим [1/2]: ").strip()

    if choice == "2":
        from telegram_bot import run_telegram_bot
        run_telegram_bot(pipeline, db_logger)
    else:
        run_demo_mode(pipeline, db_logger)


if __name__ == "__main__":
    main()
