"""
Сохранение и загрузка банка в JSON, запись логов в файл
"""

from __future__ import annotations
import json
import logging
from datetime import datetime
from pathlib import Path
from .models.bank import Bank

logger = logging.getLogger(__name__)


def save_bank(bank: Bank, filename: str) -> None:
    """
    Сохраняет банк в JSON-файл с try/except/else/finally
    """
    f = None
    try:
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        f = open(filename, "w", encoding="utf-8")
        json.dump(bank.to_dict(), f, ensure_ascii=False, indent=2)
    except OSError as e:
        logger.error("Ошибка ввода/вывода при сохранении в %s: %s", filename, e)
        raise
    except (TypeError, ValueError) as e:
        logger.error("Ошибка сериализации при сохранении: %s", e)
        raise
    else:
        print(
            f"Сохранено {len(bank)} клиентов, {bank.account_count} счетов"
        )
    finally:
        if f is not None:
            f.close()
        logger.info("Сохранение банка завершено")


def load_bank(filename: str) -> Bank:
    """
    Загружает банк из JSON-файла. Явно бросает FileNotFoundError
    """
    path = Path(filename)
    if not path.exists():
        raise FileNotFoundError(f"Файл {filename} не найден")

    try:
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        logger.error("Ошибка чтения JSON из %s: %s", filename, e)
        raise
    else:
        bank = Bank.from_dict(data)
        return bank
    finally:
        logger.info("Загрузка банка из %s завершена", filename)


def append_log(message: str, filename: str = "data/transactions.log") -> None:
    """
    Дописывает строку с временем в лог
    """
    if not Path(filename).is_absolute():
        base_dir = Path(__file__).resolve().parent
        filename = str(base_dir / filename)

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}\n"
    
    f = None
    try:
        Path(filename).parent.mkdir(parents=True, exist_ok=True)
        f = open(filename, "a", encoding="utf-8")
        f.write(line)
    except OSError as e:
        logger.error("Не удалось записать в лог %s: %s", filename, e)
    else:
        logger.debug("Запись в лог выполнена: %s", message)
    finally:
        if f is not None:
            f.close()
