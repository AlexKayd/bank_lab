"""
Клиенты и счета
"""

from __future__ import annotations
import logging
from typing import Iterator
from ..exceptions import AccountNotFoundError, BankError, DuplicateAccountError, DuplicateClientError, InvalidAmountError
from .account import Account, BaseAccount, CreditAccount, SavingsAccount
from .client import Client

logger = logging.getLogger(__name__)


class Bank:
    """
    Банк управляющий клиентами и счетами
    """

    def __init__(self, name: str = "Мой банк") -> None:
        self._name: str = name
        self._clients: dict[str, Client] = {}
        self._accounts: dict[str, Account] = {}

    #свойства
    @property
    def name(self) -> str:
        return self._name

    @property
    def account_count(self) -> int:
        return len(self._accounts)

    #статические методы
    @staticmethod
    def is_valid_account_type(account_type: str) -> bool:
        return account_type in ("base", "savings", "credit")

    #операции с клиентами и счетами
    def add_client(self, client: Client) -> None:
        if client.client_id in self._clients:
            raise DuplicateClientError(client.client_id)
        self._clients[client.client_id] = client

    def open_account(self, client_id: str, account_type: str, account_id: str, **kwargs) -> Account:
        client = self.get_client(client_id)

        if account_id in self._accounts:
            raise DuplicateAccountError(account_id)
        
        if not self.is_valid_account_type(account_type):
            raise BankError(f"Неизвестный тип счёта: {account_type}")

        initial = kwargs.get("initial_balance", 0.0)

        if account_type == "base":
            acc = BaseAccount(account_id, client.name, initial)
        elif account_type == "savings":
            acc = SavingsAccount(
                account_id, client.name, initial,
                kwargs.get("withdrawal_limit", 50_000.0),
            )
        else:
            acc = CreditAccount(
                account_id, client.name, initial,
                kwargs.get("credit_limit", 100_000.0),
            )

        self._accounts[account_id] = acc
        client.add_account(acc)
        return acc

    def close_account(self, account_id: str) -> None:
        account = self.get_account(account_id)
        account.close()

    def transfer(self, from_id: str, to_id: str, amount: float) -> None:
        if from_id == to_id:
            raise BankError("Нельзя перевести средства на тот же счёт")

        from_acc = self.get_account(from_id)
        to_acc = self.get_account(to_id)

        if not Account.is_valid_amount(amount):
            raise InvalidAmountError(amount)

        old_balance = from_acc._balance
        old_history_len = len(from_acc._history)

        try:
            from_acc.withdraw(amount)
            to_acc.deposit(amount)
        except BankError as e:
            # откат изменения
            from_acc._balance = old_balance
            del from_acc._history[old_history_len:]
            logger.warning(
                "Откат перевода %s -> %s: %s", from_id, to_id, e
            )
            raise
        else:
            logger.info(
                "Перевод %s -> %s на %.2f успешен", from_id, to_id, amount
            )
        finally:
            logger.debug(
                "transfer(%s, %s, %s) завершён", from_id, to_id, amount
            )

    def get_account(self, account_id: str) -> Account:
        if account_id not in self._accounts:
            raise AccountNotFoundError(account_id)
        return self._accounts[account_id]

    def get_client(self, client_id: str) -> Client:
        if client_id not in self._clients:
            raise BankError(f"Клиент {client_id} не найден")
        return self._clients[client_id]

    def richest_client(self) -> Client:
        if not self._clients:
            raise BankError("В банке нет клиентов")
        return max(self._clients.values(), key=lambda c: c.total_balance())

    #волшебные методы
    def __str__(self) -> str:
        return (
            f"Банк '{self._name}': клиентов {len(self._clients)}, "
            f"счетов {len(self._accounts)}"
        )

    def __repr__(self) -> str:
        return (
            f"Bank(name={self._name!r}, clients={len(self._clients)}, "
            f"accounts={len(self._accounts)})"
        )

    def __len__(self) -> int:
        return len(self._clients)

    def __iter__(self) -> Iterator[Client]:
        return iter(self._clients.values())

    def __contains__(self, item: str) -> bool:
        return item in self._clients or item in self._accounts

    #сериализация
    def to_dict(self) -> dict:
        return {
            "name": self._name,
            "clients": [c.to_dict() for c in self._clients.values()],
            "accounts": [a.to_dict() for a in self._accounts.values()],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Bank":
        bank = cls(data.get("name", "Мой банк"))

        for acc_data in data.get("accounts", []):
            acc = Account.from_dict(acc_data)
            bank._accounts[acc.account_id] = acc

        for client_data in data.get("clients", []):
            client = Client.from_dict(client_data, bank._accounts)
            bank._clients[client.client_id] = client
        return bank


__all__ = ["Bank"]
