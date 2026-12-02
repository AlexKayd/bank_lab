"""
Иерархия пользовательских исключений
"""

from __future__ import annotations


class BankError(Exception):
    """
    Базовое исключение банка
    """
    def __init__(self, message: str = "Ошибка банка") -> None:
        super().__init__(message)
        self.message = message

    def __str__(self) -> str:
        return self.message


class InvalidAmountError(BankError):
    """
    Неверная сумма
    """
    def __init__(self, amount: object) -> None:
        self.amount = amount
        super().__init__(f"Неверная сумма: {amount}")

    def __str__(self) -> str:
        return f"Неверная сумма: {self.amount}"


class InsufficientFundsError(BankError):
    """
    На счёте недостаточно средств
    """
    def __init__(self, account_id: str, amount: float, balance: float) -> None:
        self.account_id = account_id
        self.amount = amount
        self.balance = balance
        super().__init__(
            f"Недостаточно средств на счёте {account_id}: "
            f"нужно {amount:.2f}, доступно {balance:.2f}"
        )

    def __str__(self) -> str:
        return (
            f"Недостаточно средств на счёте {self.account_id}: "
            f"нужно {self.amount:.2f}, доступно {self.balance:.2f}"
        )


class AccountClosedError(BankError):
    """
    Счёт закрыт
    """
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"Счёт {account_id} закрыт")

    def __str__(self) -> str:
        return f"Счёт {self.account_id} закрыт"


class AccountNotFoundError(BankError):
    """
    Счёт не найден
    """
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"Счёт {account_id} не найден")

    def __str__(self) -> str:
        return f"Счёт {self.account_id} не найден"


class DuplicateAccountError(BankError):
    """
    Счёт уже существует
    """
    def __init__(self, account_id: str) -> None:
        self.account_id = account_id
        super().__init__(f"Счёт {account_id} уже существует")

    def __str__(self) -> str:
        return f"Счёт {self.account_id} уже существует"


class DuplicateClientError(BankError):
    """
    Клиент уже существует
    """
    def __init__(self, client_id: str) -> None:
        self.client_id = client_id
        super().__init__(f"Клиент {client_id} уже существует")

    def __str__(self) -> str:
        return f"Клиент {self.client_id} уже существует"


class LimitExceededError(BankError):
    """
    Превышен лимит снятия
    """
    def __init__(self, account_id: str, amount: float, limit: float) -> None:
        self.account_id = account_id
        self.amount = amount
        self.limit = limit
        super().__init__(
            f"Превышен лимит снятия: {amount:.2f} > {limit:.2f} (счёт {account_id})"
        )

    def __str__(self) -> str:
        return (
            f"Превышен лимит снятия: {self.amount:.2f} > "
            f"{self.limit:.2f} (счёт {self.account_id})"
        )


class CreditLimitExceededError(BankError):
    """
    Превышен кредитный лимит
    """
    def __init__(self, account_id: str, amount: float, limit: float) -> None:
        self.account_id = account_id
        self.amount = amount
        self.limit = limit
        super().__init__(
            f"Превышен кредитный лимит на счёте {account_id}: "
            f"запрос {amount:.2f}, лимит {limit:.2f}"
        )

    def __str__(self) -> str:
        return (
            f"Превышен кредитный лимит на счёте {self.account_id}: "
            f"запрос {self.amount:.2f}, лимит {self.limit:.2f}"
        )
