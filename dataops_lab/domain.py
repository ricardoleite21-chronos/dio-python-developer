"""Module 3 — OOP: immutable entries, encapsulation, inheritance & polymorphism."""

from abc import ABC, abstractmethod
from dataclasses import dataclass

from .fundamentals import deposit, withdraw


@dataclass(frozen=True)
class Entry:
    key: str
    operation: str
    amount_cents: int
    balance_cents: int


class Operation(ABC):
    @abstractmethod
    def apply(self, balance, amount, withdrawal_count): ...


class Deposit(Operation):
    def apply(self, balance, amount, withdrawal_count):
        return deposit(balance, amount)


class Withdrawal(Operation):
    def apply(self, balance, amount, withdrawal_count):
        return withdraw(balance, amount, withdrawal_count)


OPERATIONS = {"deposit": Deposit(), "withdraw": Withdrawal()}


class Wallet:
    def __init__(self):
        self._balance = 0
        self._entries = []

    @property
    def balance(self):
        return self._balance

    @property
    def entries(self):
        return tuple(self._entries)

    def post(self, key, operation, amount):
        if not key or operation not in OPERATIONS:
            raise ValueError("Operação ou chave inválida.")
        for prior in self._entries:
            if prior.key == key:
                if (prior.operation, prior.amount_cents) != (operation, amount):
                    raise ValueError("Chave já utilizada com outros dados.")
                return prior
        count = sum(e.operation == "withdraw" for e in self._entries)
        new_balance = OPERATIONS[operation].apply(self._balance, amount, count)
        entry = Entry(key, operation, amount, new_balance)
        self._entries.append(entry)
        self._balance = new_balance
        return entry
