"""Synthetic retail ETL: validate, quarantine, deduplicate and aggregate."""

import csv
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path
from uuid import uuid4

import pandas as pd
import sqlalchemy as sa

from .security import file_sha256
from .storage import events, now_iso, runs, write_transaction

FIELDS = ["event_id", "day", "store", "kind", "channel", "amount_cents"]
STORES = ("centro", "norte", "sul")
CHANNELS = ("loja", "online")


def generate_csv(path, seed=52):
    rng = random.Random(seed)
    rows = [
        dict(
            event_id=f"EV-{i:04}",
            day=str(date(2025, 1, 1) + timedelta(days=i % 30)),
            store=rng.choice(STORES),
            kind="refund" if i % 9 == 0 else "sale",
            channel=rng.choice(CHANNELS),
            amount_cents=rng.randint(1200, 45000),
        )
        for i in range(200)
    ]
    rows += [dict(r) for r in rows[:5]]
    rows += [
        {**rows[0], "amount_cents": 999},
        {**rows[1], "event_id": "BAD-1", "day": "2025-02-30"},
        {**rows[2], "event_id": "BAD-2", "amount_cents": -30},
        {**rows[3], "event_id": "BAD-3", "kind": "other"},
        {**rows[4], "event_id": "", "channel": "loja"},
    ]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


def canonical(row):
    record = {k: str(row[k]).strip() for k in FIELDS}
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", record["event_id"]):
        raise ValueError("invalid_id")
    try:
        if date.fromisoformat(record["day"]).isoformat() != record["day"]:
            raise ValueError
    except ValueError:
        raise ValueError("invalid_date") from None
    if record["store"] not in STORES or record["channel"] not in CHANNELS:
        raise ValueError("invalid_dimension")
    if record["kind"] not in ("sale", "refund"):
        raise ValueError("invalid_kind")
    value = record["amount_cents"]
    if not re.fullmatch(r"[0-9]{1,10}", value) or not 0 < int(value) <= 1_000_000_000:
        raise ValueError("invalid_amount")
    record["amount_cents"] = int(value)
    return record


def load_csv(engine, input_path, output_dir):
    path = Path(input_path)
    frame = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(frame.columns) != FIELDS:
        raise ValueError("Cabeçalho inesperado")
    stats = dict(
        run_id=str(uuid4()),
        created_at=now_iso(),
        source_sha256=file_sha256(path),
        read_rows=len(frame),
        accepted=0,
        rejected=0,
        duplicate=0,
        inserted=0,
        unchanged=0,
        conflicts=0,
    )
    rejected = []
    seen = {}
    with write_transaction(engine) as conn:
        existing = {r["event_id"]: dict(r) for r in conn.execute(sa.select(events)).mappings()}
        for line, raw in enumerate(frame.to_dict("records"), 2):
            try:
                row = canonical(raw)
            except ValueError as exc:
                rejected.append({"line": line, **raw, "reason": str(exc)})
                stats["rejected"] += 1
                continue
            event_id = row["event_id"]
            if event_id in seen:
                if seen[event_id] == row:
                    stats["duplicate"] += 1
                else:
                    stats["rejected"] += 1
                    stats["conflicts"] += 1
                    rejected.append({"line": line, **raw, "reason": "conflict_in_file"})
                continue
            seen[event_id] = row
            if event_id in existing and existing[event_id] != row:
                stats["rejected"] += 1
                stats["conflicts"] += 1
                rejected.append({"line": line, **raw, "reason": "conflict_in_database"})
                continue
            stats["accepted"] += 1
            if event_id in existing:
                stats["unchanged"] += 1
            else:
                conn.execute(events.insert().values(**row))
                stats["inserted"] += 1
        conn.execute(runs.insert().values(**stats))
    dest = Path(output_dir)
    dest.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rejected, columns=["line", *FIELDS, "reason"]).to_csv(
        dest / "quarantine.csv", index=False
    )
    (dest / "etl_run.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")
    return stats


def rows(engine):
    with engine.connect() as conn:
        return [
            dict(r) for r in conn.execute(sa.select(events).order_by(events.c.event_id)).mappings()
        ]


def summary(engine):
    frame = pd.DataFrame(rows(engine), columns=FIELDS)
    if frame.empty:
        return {
            "events": 0,
            "sales_cents": 0,
            "refunds_cents": 0,
            "net_cents": 0,
            "daily": [],
            "stores": [],
        }
    frame["sales_cents"] = frame.amount_cents.where(frame.kind == "sale", 0)
    frame["refunds_cents"] = frame.amount_cents.where(frame.kind == "refund", 0)
    frame["net_cents"] = frame.sales_cents - frame.refunds_cents
    amounts = ["sales_cents", "refunds_cents", "net_cents"]
    return {
        "events": len(frame),
        **{k: int(frame[k].sum()) for k in amounts},
        "daily": frame.groupby("day")[amounts].sum().reset_index().to_dict("records"),
        "stores": frame.groupby("store")[amounts].sum().reset_index().to_dict("records"),
    }
