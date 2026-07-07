"""
Telegram-бот как обёртка для RAG-ассистента с логированием.
"""

import os
from typing import TYPE_CHECKING

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

if TYPE_CHECKING:
    from db_logger import DatabaseLogger
    from assistant_api.rag_pipeline import RAGPipeline

from service import answer_question, format_stats


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Привет! Я RAG-ассистент — отвечаю на вопросы по базе знаний.\n\n"
        "Просто напиши вопрос.\n"
        "Команды:\n"
        "/stats — статистика\n"
        "/export — экспорт логов в CSV"
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger: "DatabaseLogger" = context.bot_data["db_logger"]
    await update.message.reply_text(format_stats(logger))


async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger: "DatabaseLogger" = context.bot_data["db_logger"]
    csv_path = logger.export_to_csv("logs_export.csv")
    await update.message.reply_text(f"Логи экспортированы в файл:\n{csv_path}")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.message.text:
        return

    pipeline: "RAGPipeline" = context.bot_data["pipeline"]
    logger: "DatabaseLogger" = context.bot_data["db_logger"]

    user = update.effective_user
    user_id = str(user.id) if user else None
    username = user.username if user and user.username else None

    await update.message.reply_chat_action("typing")

    try:
        result = answer_question(
            pipeline=pipeline,
            logger=logger,
            query=update.message.text.strip(),
            user_id=user_id,
            username=username,
            source="telegram",
        )
        cache_suffix = "\n\n(из кеша)" if result["from_cache"] else ""
        await update.message.reply_text(f"{result['answer']}{cache_suffix}")
    except Exception as e:
        await update.message.reply_text(f"Ошибка при обработке запроса: {e}")


def run_telegram_bot(pipeline: "RAGPipeline", db_logger: "DatabaseLogger") -> None:
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise ValueError("TELEGRAM_BOT_TOKEN не установлен в .env")

    app = Application.builder().token(token).build()
    app.bot_data["pipeline"] = pipeline
    app.bot_data["db_logger"] = db_logger

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("export", export_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Telegram-бот запущен. Нажмите Ctrl+C для остановки.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)
