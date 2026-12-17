"""Module 2 — functions, collections and customer registry."""

from .fundamentals import deposit, normalize_label, withdraw


def add_customer(registry, customer_id, label):
    if not isinstance(customer_id, str) or not customer_id or customer_id in registry:
        raise ValueError("Identificador inválido ou duplicado.")
    registry[customer_id] = {"label": normalize_label(label), "balance_cents": 0, "entries": []}
    return registry[customer_id]


def post_entry(registry, customer_id, operation, amount):
    if customer_id not in registry:
        raise KeyError(customer_id)
    account = registry[customer_id]
    before = account["balance_cents"]
    if operation == "deposit":
        after = deposit(before, amount)
    elif operation == "withdraw":
        count = sum(1 for e in account["entries"] if e[0] == "withdraw")
        after = withdraw(before, amount, count)
    else:
        raise ValueError("Operação inválida.")
    account["balance_cents"] = after
    account["entries"].append((operation, amount, after))
    return after


def distinct_operations(registry):
    return {entry[0] for a in registry.values() for entry in a["entries"]}


def demo():
    registry = {}
    add_customer(registry, "demo-001", "Loja Exemplo")
    post_entry(registry, "demo-001", "deposit", 20_000)
    post_entry(registry, "demo-001", "withdraw", 5_000)
    return {"customers": registry, "types": sorted(distinct_operations(registry))}
