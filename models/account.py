"""
Иерархия банковских счетов
"""

from __future__ import annotations
import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Iterator
from ..exceptions import AccountClosedError, BankError, CreditLimitExceededError, InsufficientFundsError, InvalidAmountError, LimitExceededError

logger = logging.getLogger(__name__)

DEFAULT_WITHDRAWAL_LIMIT = 50000.0
DEFAULT_CREDIT_LIMIT = 100000.0


class Account(ABC):
    """
    Абстрактный базовый банковский счёт
    """

    def __init__(self, account_id: str, owner: str, initial_balance: float = 0.0) -> None:
        if initial_balance != 0 and not Account.is_valid_amount(initial_balance):
            raise InvalidAmountError(initial_balance)
        
        self._account_id: str = account_id
        self._owner: str = owner
        self._balance: float = float(initial_balance)
        self._history: list[tuple] = []
        self._is_closed: bool = False
        self._created_at: datetime = datetime.now()

        if initial_balance > 0:
            self._history.append(("deposit", float(initial_balance), self._balance))

    #свойства
    @property
    def balance(self) -> float:
        return self._balance

    @property
    def account_id(self) -> str:
        return self._account_id

    @property
    def owner(self) -> str:
        return self._owner

    @property
    def is_closed(self) -> bool:
        return self._is_closed

    @property
    def history(self) -> list[tuple]:
        return list(self._history)

    @property
    def created_at(self) -> datetime:
        return self._created_at

    #статические методы
    @staticmethod
    def is_valid_amount(amount: Any) -> bool:
        if isinstance(amount, bool):
            return False
        if not isinstance(amount, (int, float)):
            return False
        if amount != amount:  # NaN
            return False
        if amount <= 0:
            return False
        return True

    #операции
    def deposit(self, amount: float) -> None:
        if self._is_closed:
            raise AccountClosedError(self._account_id)
        
        if not self.is_valid_amount(amount):
            raise InvalidAmountError(amount)
        self._balance += float(amount)
        self._history.append(("deposit", float(amount), self._balance))

    def withdraw(self, amount: float) -> None:
        if self._is_closed:
            raise AccountClosedError(self._account_id)
        
        if not self.is_valid_amount(amount):
            raise InvalidAmountError(amount)
        
        if amount > self._balance:
            raise InsufficientFundsError(
                self._account_id, float(amount), self._balance
            )
        self._balance -= float(amount)
        self._history.append(("withdraw", float(amount), self._balance))

    def close(self) -> None:
        if self._is_closed:
            raise BankError(f"Счёт {self._account_id} уже закрыт")
        
        if self._balance != 0:
            raise BankError(
                f"Нельзя закрыть счёт {self._account_id} "
                f"с ненулевым балансом: {self._balance:.2f}"
            )
        self._is_closed = True

    #волшебные методы
    def __str__(self) -> str:
        status = "закрыт" if self._is_closed else "активен"
        return (
            f"{self.get_account_type().capitalize()} счёт {self._account_id} "
            f"({self._owner}): {self._balance:.2f} руб., {status}"
        )

    def __repr__(self) -> str:
        return (
            f"{self.__class__.__name__}(account_id={self._account_id!r}, "
            f"owner={self._owner!r}, balance={self._balance!r}, "
            f"is_closed={self._is_closed!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Account):
            return NotImplemented
        return self._account_id == other._account_id

    def __hash__(self) -> int:
        return hash(self._account_id)

    def __lt__(self, other: "Account") -> bool:
        if not isinstance(other, Account):
            return NotImplemented
        return self._balance < other._balance

    def __add__(self, other: "Account") -> float:
        if not isinstance(other, Account):
            raise TypeError("Складывать можно только счета")
        return self._balance + other._balance

    def __iadd__(self, amount: float) -> "Account":
        self.deposit(amount)
        return self

    def __len__(self) -> int:
        return len(self._history)

    def __iter__(self) -> Iterator[tuple]:
        return iter(self._history)

    def __getitem__(self, index: int | slice) -> tuple | list[tuple]:
        return self._history[index]

    def __contains__(self, item: str) -> bool:
        return any(t[0] == item for t in self._history)

    def __call__(self) -> str:
        return f"{self._account_id}: {self._balance:.2f} руб."

    def __enter__(self) -> "Account":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        if exc_type is not None:
            logger.error(
                "Исключение при работе со счётом %s: %s",
                self._account_id, exc_val,
            )

    #сериализация
    def to_dict(self) -> dict:
        return {
            "account_id": self._account_id,
            "type": self.get_account_type(),
            "owner": self._owner,
            "balance": self._balance,
            "history": self._history,
            "is_closed": self._is_closed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Account":
        acc_type = data.get("type", "base")

        if cls is Account:
            mapping = {
                "base": BaseAccount,
                "savings": SavingsAccount,
                "credit": CreditAccount,
            }
            target_cls = mapping.get(acc_type, BaseAccount)
        else:
            target_cls = cls

        obj = target_cls.__new__(target_cls)
        obj._account_id = data["account_id"]
        obj._owner = data["owner"]
        obj._balance = float(data.get("balance", 0.0))
        obj._history = [tuple(t) for t in data.get("history", [])]
        obj._is_closed = bool(data.get("is_closed", False))
        obj._created_at = datetime.now()

        if target_cls is SavingsAccount:
            obj._withdrawal_limit = float(
                data.get("withdrawal_limit", DEFAULT_WITHDRAWAL_LIMIT)
            )
        elif target_cls is CreditAccount:
            obj._credit_limit = float(
                data.get("credit_limit", DEFAULT_CREDIT_LIMIT)
            )
        return obj

    @abstractmethod
    def get_account_type(self) -> str:
        """
        Возвращает строковое название типа счёта
        """
        pass


class BaseAccount(Account):
    """
    Базовый счёт
    """

    def get_account_type(self) -> str:
        return "base"

    def __str__(self) -> str:
        status = "закрыт" if self._is_closed else "активен"
        return (
            f"Базовый счёт {self._account_id} "
            f"({self._owner}): {self._balance:.2f} руб., {status}"
        )


class SavingsAccount(Account):
    """
    Сберегательный счёт
    """

    def __init__(self, account_id: str, owner: str, initial_balance: float = 0.0, withdrawal_limit: float = DEFAULT_WITHDRAWAL_LIMIT) -> None:
        super().__init__(account_id, owner, initial_balance)
        self._withdrawal_limit: float = float(withdrawal_limit)

    @property
    def withdrawal_limit(self) -> float:
        return self._withdrawal_limit

    def withdraw(self, amount: float) -> None:
        if not self.is_valid_amount(amount):
            raise InvalidAmountError(amount)
        if amount > self._withdrawal_limit:
            raise LimitExceededError(
                self._account_id, float(amount), self._withdrawal_limit
            )
        super().withdraw(amount)

    def accrue_interest(self, rate: float) -> None:
        if not self.is_valid_amount(rate):
            raise InvalidAmountError(rate)
        interest = self._balance * float(rate)
        if interest <= 0:
            return
        self.deposit(interest)

    def get_account_type(self) -> str:
        return "savings"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["withdrawal_limit"] = self._withdrawal_limit
        return data


class CreditAccount(Account):
    """
    Кредитный счёт
    """

    def __init__(self, account_id: str, owner: str, initial_balance: float = 0.0, credit_limit: float = DEFAULT_CREDIT_LIMIT) -> None:
        super().__init__(account_id, owner, initial_balance)
        self._credit_limit: float = float(credit_limit)

    @property
    def credit_limit(self) -> float:
        return self._credit_limit

    def withdraw(self, amount: float) -> None:
        if self._is_closed:
            raise AccountClosedError(self._account_id)
        
        if not self.is_valid_amount(amount):
            raise InvalidAmountError(amount)
        new_balance = self._balance - float(amount)

        if new_balance < -self._credit_limit:
            raise CreditLimitExceededError(
                self._account_id, float(amount), self._credit_limit
            )
        self._balance = new_balance
        self._history.append(("withdraw", float(amount), self._balance))

    def accrue_interest(self, rate: float) -> None:
        if not self.is_valid_amount(rate):
            raise InvalidAmountError(rate)
        
        if self._balance >= 0:
            return
        interest = abs(self._balance) * float(rate)
        self._balance -= interest
        self._history.append(("interest", interest, self._balance))

    def get_account_type(self) -> str:
        return "credit"

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["credit_limit"] = self._credit_limit
        return data


__all__ = [
    "Account",
    "BaseAccount",
    "SavingsAccount",
    "CreditAccount"
]
