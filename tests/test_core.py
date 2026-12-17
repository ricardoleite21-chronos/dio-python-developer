from concurrent.futures import ThreadPoolExecutor
from dataclasses import FrozenInstanceError

import pytest

from dataops_lab.domain import Wallet
from dataops_lab.fundamentals import demo, deposit, money_cents, normalize_label, withdraw
from dataops_lab.security import file_sha256, sign_payload, verify_api_key, verify_payload
from dataops_lab.service import Conflict, LedgerService, NotFound
from dataops_lab.storage import engine_for
from dataops_lab.structures import add_customer, distinct_operations, post_entry
from dataops_lab.structures import demo as structure_demo


@pytest.mark.parametrize("value", [True, 1.0, "1", None, 0, -1, 1_000_000_001])
def test_money_invalid(value):
    with pytest.raises(ValueError):
        money_cents(value)


def test_procedural():
    assert deposit(0, 3000) == 3000
    assert withdraw(3000, 1000, 0) == 2000
    assert demo()["balance_cents"] == 16500
    assert normalize_label("  Loja  Norte ") == "Loja Norte"
    for args in [(100, 101, 0), (90000, 50001, 0), (90000, 100, 3)]:
        with pytest.raises(ValueError):
            withdraw(*args)
    with pytest.raises(ValueError):
        normalize_label(" ")


def test_structures():
    registry = {}
    add_customer(registry, "s", "Store")
    post_entry(registry, "s", "deposit", 5000)
    post_entry(registry, "s", "withdraw", 1000)
    assert distinct_operations(registry) == {"deposit", "withdraw"}
    assert structure_demo()["customers"]["demo-001"]["balance_cents"] == 15000
    with pytest.raises(ValueError):
        add_customer(registry, "s", "Other")
    with pytest.raises(KeyError):
        post_entry(registry, "missing", "deposit", 1)
    with pytest.raises(ValueError):
        post_entry(registry, "s", "other", 1)


def test_wallet():
    w = Wallet()
    entry = w.post("deposit", "deposit", 5000)
    assert w.post("deposit", "deposit", 5000) == entry
    assert w.post("withdraw", "withdraw", 2000).balance_cents == 3000
    assert len(w.entries) == 2 and w.balance == 3000
    with pytest.raises(FrozenInstanceError):
        entry.balance_cents = 0
    with pytest.raises(ValueError):
        w.post("deposit", "deposit", 1)
    with pytest.raises(ValueError):
        w.post("", "no", 1)


def test_service_and_concurrent_replay(tmp_path):
    engine = engine_for(tmp_path / "test.db")
    service = LedgerService(engine)
    service.create_account("a", "Store")
    assert service.create_account("a", "Store")["balance_cents"] == 0
    with pytest.raises(Conflict):
        service.create_account("a", "Other")
    with ThreadPoolExecutor(max_workers=6) as pool:
        result = list(pool.map(lambda _: service.post("a", "idem-1", "deposit", 3000), range(6)))
    assert sum(not r["replayed"] for r in result) == 1
    assert service.account("a")["balance_cents"] == 3000
    with pytest.raises(Conflict):
        service.post("a", "idem-1", "deposit", 2)
    with pytest.raises(ValueError):
        service.post("a", "bad", "withdraw", 4000)
    assert service.account("a")["balance_cents"] == 3000
    for i in range(3):
        service.post("a", f"w-{i}", "withdraw", 100)
    with pytest.raises(ValueError):
        service.post("a", "w-4", "withdraw", 100)
    assert len(service.statement("a")) == 4
    with pytest.raises(NotFound):
        service.account("missing")
    with pytest.raises(NotFound):
        service.post("missing", "x", "deposit", 10)
    with pytest.raises(ValueError):
        service.account("../")
    with pytest.raises(ValueError):
        service.post("a", "", "deposit", 1)
    with pytest.raises(ValueError):
        service.post("a", "key", "other", 1)
    engine.dispose()


def test_integrity_and_security(tmp_path):
    path = tmp_path / "file"
    path.write_bytes(b"hello")
    assert len(file_sha256(path)) == 64
    signature = sign_payload(b"data", "secret")
    assert verify_payload(b"data", signature, "secret")
    assert not verify_payload(b"tampered", signature, "secret")
    assert not verify_payload(b"data", "á", "secret")
    assert verify_api_key("abc", "abc")
    assert not verify_api_key("abc", "bad")
    assert not verify_api_key("", "")
    with pytest.raises(ValueError):
        sign_payload(b"data", "")
