"""
Общая логика обработки запросов и форматирования статистики.
"""

import time
from typing import Any, Dict, Optional

from db_logger import DatabaseLogger


def answer_question(
    pipeline,
    logger: DatabaseLogger,
    query: str,
    user_id: Optional[str] = None,
    username: Optional[str] = None,
    source: str = "console",
    use_cache: bool = True,
) -> Dict[str, Any]:
    start_time = time.time()
    result = pipeline.query(query, use_cache=use_cache)
    response_time_ms = int((time.time() - start_time) * 1000)

    logger.log_interaction(
        query=query,
        response=result["answer"],
        source=source,
        user_id=user_id,
        username=username,
        from_cache=result["from_cache"],
        response_time_ms=response_time_ms,
    )

    result["response_time_ms"] = response_time_ms
    return result


def format_stats(logger: DatabaseLogger) -> str:
    stats = logger.get_stats()
    lines = [
        "СТАТИСТИКА RAG-АССИСТЕНТА",
        "",
        f"Всего запросов: {stats['total_interactions']}",
        f"Из кеша: {stats['cache_hits']} ({stats['cache_hit_rate']}%)",
        f"Среднее время ответа: {stats['avg_response_time_ms']} мс",
        f"Уникальных пользователей: {stats['unique_users']}",
        f"Размер БД логов: {stats['db_size_mb']} MB",
    ]

    if stats["by_source"]:
        lines.append("")
        lines.append("По источникам:")
        for src, count in stats["by_source"].items():
            lines.append(f"  {src}: {count}")

    if stats["popular_queries"]:
        lines.append("")
        lines.append("Популярные запросы:")
        for i, item in enumerate(stats["popular_queries"], 1):
            lines.append(f"  {i}. {item['query'][:60]} ({item['count']}x)")

    if stats["oldest_entry"]:
        lines.append("")
        lines.append(f"Период: {stats['oldest_entry']} — {stats['newest_entry']}")

    return "\n".join(lines)
