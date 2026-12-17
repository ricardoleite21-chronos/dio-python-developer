"""Validated, idempotent simulation service shared by the CLI and Flask."""

import re

import sqlalchemy as sa

from .domain import OPERATIONS
from .fundamentals import money_cents, normalize_label
from .storage import accounts, entries, now_iso, write_transaction

_ID = re.compile(r"^[a-zA-Z0-9_-]{1,64}$")
_KEY = re.compile(r"^[a-zA-Z0-9_.:-]{1,80}$")


class Conflict(ValueError):
    pass


class NotFound(LookupError):
    pass


def valid_id(value):
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise ValueError("Identificador inválido.")
    return value


class LedgerService:
    def __init__(self, engine):
        self.engine = engine

    def create_account(self, account_id, label):
        account_id = valid_id(account_id)
        label = normalize_label(label)
        with write_transaction(self.engine) as conn:
            existing = (
                conn.execute(sa.select(accounts).where(accounts.c.id == account_id))
                .mappings()
                .first()
            )
            if existing:
                if existing["label"] != label:
                    raise Conflict("Conta já cadastrada com outro nome.")
                return dict(existing)
            conn.execute(accounts.insert().values(id=account_id, label=label, balance_cents=0))
            return {"id": account_id, "label": label, "balance_cents": 0}

    def account(self, account_id):
        valid_id(account_id)
        with self.engine.connect() as conn:
            row = (
                conn.execute(sa.select(accounts).where(accounts.c.id == account_id))
                .mappings()
                .first()
            )
            if row is None:
                raise NotFound("Conta não encontrada.")
            return dict(row)

    def post(self, account_id, key, operation, amount):
        valid_id(account_id)
        if not isinstance(key, str) or not _KEY.fullmatch(key):
            raise ValueError("Chave de idempotência inválida.")
        if not isinstance(operation, str) or operation not in OPERATIONS:
            raise ValueError("Operação inválida.")
        amount = money_cents(amount)
        with write_transaction(self.engine) as conn:
            timestamp = now_iso()
            prior = conn.execute(sa.select(entries).where(entries.c.key == key)).mappings().first()
            if prior:
                if (prior["account_id"], prior["operation"], prior["amount_cents"]) != (
                    account_id,
                    operation,
                    amount,
                ):
                    raise Conflict("Chave já utilizada com outros parâmetros.")
                return {**dict(prior), "replayed": True}
            account = (
                conn.execute(sa.select(accounts).where(accounts.c.id == account_id))
                .mappings()
                .first()
            )
            if account is None:
                raise NotFound("Conta não encontrada.")
            count = conn.scalar(
                sa.select(sa.func.count())
                .select_from(entries)
                .where(
                    entries.c.account_id == account_id,
                    entries.c.operation == "withdraw",
                    sa.func.substr(entries.c.created_at, 1, 10) == timestamp[:10],
                )
            )
            after = OPERATIONS[operation].apply(account["balance_cents"], amount, count)
            row = {
                "key": key,
                "account_id": account_id,
                "operation": operation,
                "amount_cents": amount,
                "balance_cents": after,
                "created_at": timestamp,
            }
            conn.execute(entries.insert().values(**row))
            conn.execute(
                accounts.update().where(accounts.c.id == account_id).values(balance_cents=after)
            )
            return {**row, "replayed": False}

    def statement(self, account_id):
        self.account(account_id)
        with self.engine.connect() as conn:
            query = (
                sa.select(entries)
                .where(entries.c.account_id == account_id)
                .order_by(entries.c.created_at, entries.c.key)
            )
            return [dict(x) for x in conn.execute(query).mappings()]
