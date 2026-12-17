import csv
import os
from uuid import uuid4

import mongomock
import pytest
from pymongo import MongoClient

from dataops_lab import mongo_sync
from dataops_lab.etl import FIELDS, generate_csv, load_csv, rows, summary
from dataops_lab.storage import engine_for


def load(engine, tmp_path):
    return load_csv(engine, generate_csv(tmp_path / "input.csv"), tmp_path / "result")


def test_etl_reconciliation(tmp_path):
    engine = engine_for(tmp_path / "db.sqlite")
    assert summary(engine)["events"] == 0
    first = load(engine, tmp_path)
    second = load(engine, tmp_path)
    assert first["read_rows"] == 210
    assert first["read_rows"] == first["accepted"] + first["duplicate"] + first["rejected"]
    assert first["inserted"] == 200 and first["duplicate"] == first["rejected"] == 5
    assert first["conflicts"] == 1
    assert second["inserted"] == 0 and second["unchanged"] == 200
    stats = summary(engine)
    assert stats["events"] == 200
    assert stats["sales_cents"] - stats["refunds_cents"] == stats["net_cents"]
    assert sum(r["net_cents"] for r in stats["daily"]) == stats["net_cents"]
    assert sum(r["net_cents"] for r in stats["stores"]) == stats["net_cents"]
    assert len(list(csv.DictReader((tmp_path / "result/quarantine.csv").open()))) == 5
    engine.dispose()


def test_persisted_conflict_and_header(tmp_path):
    engine = engine_for(tmp_path / "db.sqlite")
    load(engine, tmp_path)
    event = {**rows(engine)[0], "amount_cents": 1}
    with (tmp_path / "conflict.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerow(event)
        writer.writerow({**event, "event_id": "invalid-dimension", "store": "unknown"})
    result = load_csv(engine, tmp_path / "conflict.csv", tmp_path / "result")
    assert result["conflicts"] == 1 and result["rejected"] == 2
    assert rows(engine)[0]["amount_cents"] != 1
    (tmp_path / "bad.csv").write_text("x\n1\n")
    with pytest.raises(ValueError):
        load_csv(engine, tmp_path / "bad.csv", tmp_path / "result")
    engine.dispose()


def check_projection(engine, uri, db):
    a = mongo_sync.sync(engine, uri, db)
    b = mongo_sync.sync(engine, uri, db)
    assert a["upserted"] == 200 and a["equal"]
    assert b["upserted"] == 0 and b["modified"] == 0 and b["equal"] and b["matched"] == 200


def test_mongo_emulated(tmp_path, monkeypatch):
    engine = engine_for(tmp_path / "db.sqlite")
    load(engine, tmp_path)
    client = mongomock.MongoClient()
    monkeypatch.setattr(mongo_sync, "MongoClient", lambda *a, **kw: client)
    check_projection(engine, "mongodb://mock", "lab")
    with pytest.raises(ValueError):
        mongo_sync.sync(engine, "mongodb://mock", "../")
    engine.dispose()


@pytest.mark.mongo
def test_mongo_native(tmp_path):
    uri = os.getenv("MONGO_TEST_URI")
    if not uri:
        pytest.skip("MONGO_TEST_URI not configured")
    engine = engine_for(tmp_path / "db.sqlite")
    load(engine, tmp_path)
    db = "retailops_test_" + uuid4().hex[:12]
    try:
        check_projection(engine, uri, db)
    finally:
        with MongoClient(uri) as client:
            client.drop_database(db)
        engine.dispose()
