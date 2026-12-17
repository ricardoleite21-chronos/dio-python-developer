"""Module 1 — procedural simulated wallet, integer cents only."""

MAX_WITHDRAWAL = 50_000
DAILY_WITHDRAWALS = 3


def money_cents(value: object) -> int:
    """Reject bool, float, negative, zero and overflow-like values."""
    if type(value) is not int or not 0 < value <= 1_000_000_000:
        raise ValueError("Informe um inteiro positivo em centavos (máximo de 1 bilhão).")
    return value


def deposit(balance: int, amount: int) -> int:
    return balance + money_cents(amount)


def withdraw(balance: int, amount: int, withdrawals: int) -> int:
    amount = money_cents(amount)
    if amount > MAX_WITHDRAWAL:
        raise ValueError("Limite por saque excedido.")
    if withdrawals >= DAILY_WITHDRAWALS:
        raise ValueError("Limite diário de saques excedido.")
    if amount > balance:
        raise ValueError("Saldo insuficiente.")
    return balance - amount


def normalize_label(text: str) -> str:
    if not isinstance(text, str) or not text.strip() or len(text.strip()) > 80:
        raise ValueError("Nome inválido.")
    return " ".join(text.split())


def demo() -> dict:
    balance = 0
    statement = []
    for action, amount in [("deposit", 200_00), ("withdraw", 55_00), ("deposit", 20_00)]:
        balance = deposit(balance, amount) if action == "deposit" else withdraw(balance, amount, 0)
        statement.append({"operation": action, "amount_cents": amount, "balance_cents": balance})
    return {"balance_cents": balance, "statement": statement}
