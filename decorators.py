"""
Декораторы
"""

from __future__ import annotations
import functools
import inspect
import logging
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable
from .exceptions import InvalidAmountError

logger = logging.getLogger(__name__)


def _write(filename: str, message: str) -> None:
    """
    Дописывает строку в файл лога
    """
    try:
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        with open(filename, "a", encoding="utf-8") as f:
            f.write(message + "\n")
    except OSError as e:
        logger.error("Не удалось записать лог в %s: %s", filename, e)


def log_transaction(filename: str) -> Callable:
    """
    Для логирования вызовов функций
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            _write(filename, f"[{ts}] CALL {func.__name__}({args}, {kwargs})")
            error: Exception | None = None
            try:
                result = func(*args, **kwargs)
                return result
            except Exception as e:
                error = e
                raise
            finally:
                ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                if error is not None:
                    _write(filename, f"[{ts}] ERROR: {error}")
                    logger.error("Ошибка в %s: %s", func.__name__, error)
                else:
                    _write(filename, f"[{ts}] DONE")

        return wrapper

    return decorator


def validate_positive(*arg_names: str) -> Callable:
    """
    Проверяет, что указанные аргументы > 0 до вызова функции
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            sig = inspect.signature(func)
            bound = sig.bind_partial(*args, **kwargs)
            bound.apply_defaults()
            for name in arg_names:
                if name not in bound.arguments:
                    raise KeyError(f"Аргумент '{name}' не найден у {func.__name__}")
                value = bound.arguments[name]
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise InvalidAmountError(value)
                if value != value:  # NaN
                    raise InvalidAmountError(value)
                if value <= 0:
                    raise InvalidAmountError(value)
            return func(*args, **kwargs)

        return wrapper

    return decorator


def retry(times: int = 3, delay: float = 0.0, exceptions: tuple[type[BaseException], ...] = (Exception,)) -> Callable:
    """
    Повторяет вызов функции до указанного количества попыток
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)

        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_error: BaseException | None = None
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_error = e
                    logger.warning(
                        "Попытка %d/%d для %s не удалась: %s",
                        attempt, times, func.__name__, e,
                    )
                    if attempt < times and delay > 0:
                        time.sleep(delay)
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator
