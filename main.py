"""
Интерактивное меню банковской системы
"""

from __future__ import annotations
from .decorators import log_transaction, retry, validate_positive
from .exceptions import BankError, InvalidAmountError
from .models import Bank, Client
from .storage import append_log, load_bank, save_bank
import sys

DATA_FILE = "bank_lab/data/bank_data.json"
LOG_FILE = "bank_lab/data/transactions.log"


#ввод
def read_str(prompt: str) -> str:
    print(prompt, end="", flush=True)
    line = sys.stdin.readline()
    
    if not line:
        raise EOFError
    return line.strip()


def read_float(prompt: str) -> float:
    return float(input(prompt).strip())


#демонстрация декораторов
@log_transaction(LOG_FILE)
@validate_positive("amount")
def do_transfer(bank: Bank, from_id: str, to_id: str, amount: float) -> None:
    """
    Перевод  суммы между счетами с логированием и валидацией суммы 
    """
    bank.transfer(from_id, to_id, amount)
    print(f"Перевод выполнен: {from_id} → {to_id}, {amount:.2f}")


@retry(times=2, delay=0.1, exceptions=(OSError,))
def do_save(bank: Bank, filename: str) -> None:
    """
    Сохранение банка с одной повторной попыткой при OSError
    """
    save_bank(bank, filename)


#пункты меню
def menu_create_client(bank: Bank) -> None:
    """
    Создание клиента
    """
    client_id = read_str("Введите ID клиента: ")
    name = read_str("Введите ФИО: ")

    client = Client(client_id, name)
    bank.add_client(client)
    append_log(f"Создан клиент {client_id} ({name})")
    print(f"Клиент {client_id} создан.")


def menu_open_account(bank: Bank) -> None:
    """
    Открытие счёта
    """
    client_id = read_str("Введите ID клиента: ")
    acc_type = read_str("Тип счёта (base/savings/credit): ")
    account_id = read_str("Введите ID счёта: ")
    balance_str = read_str("Введите начальный баланс: ")

    initial = float(balance_str) if balance_str else 0.0
    acc = bank.open_account(client_id, acc_type, account_id, initial_balance=initial)
    append_log(f"Открыт счёт {acc.account_id} ({acc.get_account_type()})")
    print(
        f"Счёт {acc.account_id} ({acc.get_account_type()}) открыт. "
        f"Баланс: {acc.balance:.2f}"
    )


def menu_deposit(bank: Bank) -> None:
    """
    Пополнение счёта
    """
    account_id = read_str("Введите ID счёта: ")
    amount = read_float("Сумма: ")
    acc = bank.get_account(account_id)
    acc.deposit(amount)
    append_log(f"Пополнение {account_id} на {amount:.2f}")
    print(f"Счёт {account_id} пополнен на {amount:.2f}. Баланс: {acc.balance:.2f}")


def menu_withdraw(bank: Bank) -> None:
    """
    Снятие со счёта
    """
    account_id = read_str("Введите ID счёта: ")
    amount = read_float("Сумма: ")

    acc = bank.get_account(account_id)
    acc.withdraw(amount)
    append_log(f"Снятие с {account_id} на {amount:.2f}")
    print(f"Со счёта {account_id} снято {amount:.2f}. Баланс: {acc.balance:.2f}")


def menu_transfer(bank: Bank) -> None:
    """
    Перевод со счёта на счёт
    """
    from_id = read_str("Откуда: ")
    to_id = read_str("Куда: ")
    amount = read_float("Сумма: ")

    do_transfer(bank, from_id, to_id, amount)


def menu_client_info(bank: Bank) -> None:
    """ 
    Информация о клиенте
    """
    client_id = read_str("Введите ID клиента: ")

    client = bank.get_client(client_id)
    print(client)
    for acc in client:
        print(f"  {acc()}")
    print(f"Суммарный баланс: {client.total_balance():.2f}")


def menu_bank_info(bank: Bank) -> None:
    """ 
    Информация о банке
    """
    print(bank)
    for client in bank:
        print(f"  {client}")
    try:
        richest = bank.richest_client()
        print(
            f"Самый богатый клиент: {richest.name} "
            f"({richest.total_balance():.2f})"
        )
    except BankError as e:
        print(f"  {e}")


def menu_accrue(bank: Bank) -> None:
    """
    Начисление процентов
    """
    account_id = read_str("Введите ID счёта: ")
    rate = read_float("Ставка (например, 0.05): ")

    acc = bank.get_account(account_id)
    method = getattr(acc, "accrue_interest", None)
    if method is None:
        print(
            f"Для счёта типа {acc.get_account_type()} "
            f"начисление процентов недоступно"
        )
        return
    
    method(rate)
    append_log(f"Начислены проценты на {account_id}, ставка {rate}")
    print(f"Проценты начислены. Новый баланс: {acc.balance:.2f}")


def menu_history(bank: Bank) -> None:
    """
    Вывод истории транзакций счёта
    """
    account_id = read_str("Введите ID счёта: ")

    acc = bank.get_account(account_id)
    print(f"История счёта {account_id}:")
    if len(acc) == 0:
        print("  (пусто)")
        return
    for i, (op, amount, balance_after) in enumerate(acc, 1):
        print(f"  {i}. {op}: {amount:.2f} -> баланс {balance_after:.2f}")


#демонстрация @retry
_retry_demo_counter = {"n": 0}


@retry(times=3, delay=0.05)
def _flaky_demo() -> str:
    """
    Падает при первом вызове, успешно при втором - для демонстрации @retry
    """
    _retry_demo_counter["n"] += 1
    if _retry_demo_counter["n"] < 2:
        raise RuntimeError("Искусственный сбой (демонстрация)")
    return "Успех"


def menu_demo_retry() -> None:
    print("Демонстрация декоратора @retry (упадёт 1 раз, потом успех)...")
    _retry_demo_counter["n"] = 0
    try:
        result = _flaky_demo()
        print(f"  Результат: {result} (попыток: {_retry_demo_counter['n']})")
    except Exception as e:
        print(f"  Ошибка после всех попыток: {e}")


#меню
def print_menu() -> None:
    print("\n=== Банковская система ===")
    print("1. Создать клиента")
    print("2. Открыть счёт")
    print("3. Пополнить счёт")
    print("4. Снять со счёта")
    print("5. Перевести между счетами")
    print("6. Показать информацию о клиенте")
    print("7. Показать информацию о банке")
    print("8. Начислить проценты (только для savings/credit)")
    print("9. Сохранить банк в файл")
    print("10. Загрузить банк из файла")
    print("11. Вывести историю транзакций счёта")
    print("12. Демонстрация @retry")
    print("0. Выход")


def run() -> None:
    """
    Главная функция
    """
    try:
        bank = load_bank(DATA_FILE)
        print(f"Загружен банк: {bank}")
    except FileNotFoundError:
        bank = Bank("Мой банк")
        print("Файл не найден, создан пустой банк.")
    except Exception as e:
        bank = Bank("Мой банк")
        print(f"Ошибка загрузки ({e}), создан пустой банк.")

    try:
        while True:
            print_menu()
            try:
                choice = read_str("Выберите пункт: ")
            except EOFError:
                print("\nВвод завершён.")
                break

            if choice == "0":
                print("До свидания!")
                break

            try:
                if choice == "1":
                    menu_create_client(bank)
                elif choice == "2":
                    menu_open_account(bank)
                elif choice == "3":
                    menu_deposit(bank)
                elif choice == "4":
                    menu_withdraw(bank)
                elif choice == "5":
                    menu_transfer(bank)
                elif choice == "6":
                    menu_client_info(bank)
                elif choice == "7":
                    menu_bank_info(bank)
                elif choice == "8":
                    menu_accrue(bank)
                elif choice == "9":
                    do_save(bank, DATA_FILE)
                elif choice == "10":
                    bank = load_bank(DATA_FILE)
                    print(f"Банк загружен: {bank}")
                elif choice == "11":
                    menu_history(bank)
                elif choice == "12":
                    menu_demo_retry()
                else:
                    print("Неверный пункт меню")
            except (ValueError, InvalidAmountError) as e:
                print(f"Ошибка ввода: {e}")
            except FileNotFoundError as e:
                print(f"Файл не найден: {e}")
            except BankError as e:
                print(f"Ошибка банка: {e}")
            except Exception as e:
                print(f"Неожиданная ошибка: {e}")
    except KeyboardInterrupt:
        print("\nПрервано пользователем.")
    finally:
        try:
            save_bank(bank, DATA_FILE)
            append_log("Программа завершена, состояние сохранено")
            print("Состояние сохранено.")
        except Exception as e:
            print(f"Не удалось сохранить состояние: {e}")


if __name__ == "__main__":
    run()
