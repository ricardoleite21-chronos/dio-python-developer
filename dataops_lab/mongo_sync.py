"""Idempotent MongoDB projection. SQLite remains the canonical source."""

import re

from pymongo import MongoClient

from .etl import rows


def sync(engine, uri, database="retailops_lab"):
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,40}", database):
        raise ValueError("Nome de banco inválido")
    data = rows(engine)
    projected = [{"_id": r["event_id"], **r} for r in data]
    with MongoClient(uri, serverSelectionTimeoutMS=4000, connectTimeoutMS=4000) as client:
        client.admin.command("ping")
        collection = client[database]["events"]
        upserted = modified = 0
        for row in projected:
            result = collection.replace_one({"_id": row["_id"]}, row, upsert=True)
            upserted += int(result.upserted_id is not None)
            modified += result.modified_count
        actual = {
            r["_id"]: r for r in collection.find({"_id": {"$in": [r["_id"] for r in projected]}})
        }
        expected = {r["_id"]: r for r in projected}
        return {
            "expected": len(expected),
            "matched": len(actual),
            "equal": expected == actual,
            "upserted": upserted,
            "modified": modified,
        }
