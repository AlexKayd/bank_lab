"""
Клиент банка
"""

from __future__ import annotations
from typing import Iterator
from ..exceptions import AccountNotFoundError, DuplicateAccountError
from .account import Account


class Client:
    """
    Клиент банка со списком своих счетов
    """

    def __init__(self, client_id: str, name: str) -> None:
        self._client_id: str = client_id
        self._name: str = name
        self._accounts: list[Account] = []

    #свойства
    @property
    def client_id(self) -> str:
        return self._client_id

    @property
    def name(self) -> str:
        return self._name

    @property
    def accounts(self) -> list[Account]:
        return list(self._accounts)

    #операции
    def add_account(self, account: Account) -> None:
        for acc in self._accounts:
            if acc.account_id == account.account_id:
                raise DuplicateAccountError(account.account_id)
        self._accounts.append(account)

    def get_account(self, account_id: str) -> Account:
        for acc in self._accounts:
            if acc.account_id == account_id:
                return acc
        raise AccountNotFoundError(account_id)

    def total_balance(self) -> float:
        return sum(acc.balance for acc in self._accounts)

    #волшебные методы
    def __str__(self) -> str:
        return (
            f"Клиент {self._client_id} ({self._name}): "
            f"счетов {len(self._accounts)}, "
            f"баланс {self.total_balance():.2f} руб."
        )

    def __repr__(self) -> str:
        return (
            f"Client(client_id={self._client_id!r}, name={self._name!r}, "
            f"accounts={len(self._accounts)})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Client):
            return NotImplemented
        return self._client_id == other._client_id

    def __hash__(self) -> int:
        return hash(self._client_id)

    def __len__(self) -> int:
        return len(self._accounts)

    def __iter__(self) -> Iterator[Account]:
        return iter(self._accounts)

    def __getitem__(self, index: int | slice):
        return self._accounts[index]

    #сериализация
    def to_dict(self) -> dict:
        return {
            "client_id": self._client_id,
            "name": self._name,
            "accounts": [acc.account_id for acc in self._accounts],
        }

    @classmethod
    def from_dict(cls, data: dict, accounts: dict[str, Account] | None = None) -> "Client":
        client = cls(data["client_id"], data["name"])
        if accounts is not None:
            for acc_id in data.get("accounts", []):
                if acc_id in accounts:
                    client._accounts.append(accounts[acc_id])
        return client


__all__ = ["Client"]
