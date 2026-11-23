"""Agent調査ログ"""

import asyncio
import json
import logging
import os
import traceback
import uuid
from datetime import datetime, timezone
from functools import wraps
from logging.handlers import RotatingFileHandler
from pathlib import Path
from time import perf_counter


LOGGER = logging.getLogger("smart_ops.agent")


def setup_logger() -> logging.Logger:
    # 再読み込み時の重複登録を防ぐ
    if LOGGER.handlers:
        return LOGGER

    LOGGER.setLevel(logging.INFO)
    LOGGER.propagate = False

    formatter = logging.Formatter("%(message)s")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    LOGGER.addHandler(console)

    # ローカルだけにファイルを保存
    if not os.getenv("VERCEL"):
        try:
            log_directory = Path(__file__).resolve().parent / "logs"
            log_directory.mkdir(parents=True, exist_ok=True)

            file_handler = RotatingFileHandler(
                log_directory / "agent.log",
                maxBytes=2 * 1024 * 1024,
                backupCount=3,
                encoding="utf-8",
            )
            file_handler.setFormatter(formatter)
            LOGGER.addHandler(file_handler)
        except OSError:
            # ファイル出力不可でもアプリを継続
            LOGGER.warning(
                '{"event":"log_file_unavailable","fallback":"console"}'
            )

    return LOGGER


def write_log(level: int, event: str, **fields) -> None:
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "event": event,
        **fields,
    }
    setup_logger().log(
        level,
        json.dumps(record, ensure_ascii=False, default=str),
    )


def describe_error(error: BaseException) -> list[dict]:
    # ラップされた元例外も確認する
    chain = []
    seen = set()

    while error is not None and id(error) not in seen and len(chain) < 5:
        seen.add(id(error))

        code = getattr(error, "code", None)
        status_code = getattr(error, "status_code", None)

        # 任意のレスポンス本文は記録しない
        numeric_code = code if isinstance(code, int) else None
        numeric_status = status_code if isinstance(status_code, int) else None

        frames = traceback.extract_tb(error.__traceback__)

        chain.append(
            {
                "type": type(error).__name__,
                "module": type(error).__module__,
                "code": numeric_code,
                "status_code": numeric_status,
                # ソース本文や変数値を含めない
                "frames": [
                    {
                        "file": Path(frame.filename).name,
                        "line": frame.lineno,
                        "function": frame.name,
                    }
                    for frame in frames
                ],
            }
        )

        error = error.__cause__ or (
            None if error.__suppress_context__ else error.__context__
        )

    return chain


def trace_agent(function):
    @wraps(function)
    async def wrapper(request, *args, **kwargs):
        request_id = uuid.uuid4().hex[:12]
        started = perf_counter()

        common = {
            "request_id": request_id,
            "model": os.getenv("GEMINIAPI_MODEL", "gemini-3.8-flash"),
            "message_length": len(request.message),
            "has_previous_order": bool(request.previous_order_id),
        }

        # 質問本文・APIキー・注文内容は記録しない
        write_log(logging.INFO, "agent_started", **common)

        try:
            result = await function(request, *args, **kwargs)

            write_log(
                logging.INFO,
                "agent_succeeded",
                **common,
                elapsed_ms=round((perf_counter() - started) * 1000),
                answer_length=len(result.answer),
                tools=[
                    {"name": item.name, "status": item.status}
                    for item in result.tool_calls
                ],
            )
            return result

        except asyncio.CancelledError:
            # キャンセルを記録し、そのまま伝播
            write_log(
                logging.WARNING,
                "agent_cancelled",
                **common,
                elapsed_ms=round((perf_counter() - started) * 1000),
            )
            raise

        except Exception as error:
            write_log(
                logging.ERROR,
                "agent_failed",
                **common,
                elapsed_ms=round((perf_counter() - started) * 1000),
                errors=describe_error(error),
            )
            raise

    return wrapper
