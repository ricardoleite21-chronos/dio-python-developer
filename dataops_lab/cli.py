"""Reproducible end-to-end demo and separate ingestion command."""

import argparse
import json
import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from imageops import transform

from .domain import Wallet
from .etl import generate_csv, load_csv, summary
from .fundamentals import demo as procedural
from .mongo_sync import sync
from .service import LedgerService
from .storage import engine_for
from .structures import demo as structured


def dump(data, path):
    Path(path).write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def demo(db, out, mongo_uri=None):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    engine = engine_for(db)
    sample = generate_csv(out / "retail_events.csv")
    first = load_csv(engine, sample, out / "first_run")
    second = load_csv(engine, sample, out / "second_run")
    metrics = summary(engine)
    wallet = Wallet()
    wallet.post("d", "deposit", 20000)
    wallet.post("w", "withdraw", 5000)
    service = LedgerService(engine)
    service.create_account("sample-store", "Loja Exemplo")
    service.post("sample-store", "demo-deposit-1", "deposit", 20000)
    service.post("sample-store", "demo-withdraw-1", "withdraw", 5000)
    canvas = Image.new("RGB", (960, 480), "#173344")
    draw = ImageDraw.Draw(canvas)
    maximum = max((r["sales_cents"] for r in metrics["daily"]), default=1) or 1
    title = ImageFont.load_default(size=24)
    small = ImageFont.load_default(size=13)
    draw.text((32, 20), "RetailOps | Vendas diarias", font=title, fill="white")
    draw.text((32, 58), "Jan/2025 · dados sinteticos · valores em R$", font=small, fill="#c0dae1")
    baseline, top, left, right = 389, 100, 92, 930
    for tick in range(5):
        y = baseline - (baseline - top) * tick // 4
        draw.line((left, y, right, y), fill="#345166")
        label = f"{maximum * tick / 400:,.0f}".replace(",", ".")
        draw.text((left - 10, y), label, font=small, fill="#bad4de", anchor="rm")
    daily = metrics["daily"]
    step = (right - left) / max(len(daily), 1)
    for i, row in enumerate(daily):
        height = int((baseline - top) * row["sales_cents"] / maximum)
        x = left + i * step + step * 0.15
        draw.rectangle((x, baseline - height, x + step * 0.7, baseline), fill="#35d4be")
        if len(daily) <= 31 or i % max(1, len(daily) // 20) == 0:
            draw.text(
                (x + step * 0.35, baseline + 10),
                row["day"][-2:],
                fill="#bad4de",
                font=small,
                anchor="mt",
            )
    net_brl = (
        f"{metrics['net_cents'] / 100:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    )
    draw.text(
        (32, 443),
        f"Receita liquida: R$ {net_brl}  |  {metrics['events']} eventos validos",
        font=small,
        fill="#ffffff",
    )
    canvas.save(out / "daily-performance.png")
    image = transform(out / "daily-performance.png", out / "daily-performance-gray.png", 480, True)
    evidence = {
        "dataset": "synthetic",
        "first": first,
        "rerun": second,
        "analytics": metrics,
        "procedural": procedural(),
        "collections": structured(),
        "oop_balance_cents": wallet.balance,
        "ledger": service.account("sample-store"),
        "imageops": image,
    }
    if mongo_uri:
        evidence["mongo"] = {"first": sync(engine, mongo_uri), "rerun": sync(engine, mongo_uri)}
    dump(evidence, out / "demo.json")
    engine.dispose()
    return evidence


def main():
    parser = argparse.ArgumentParser(description="RetailOps Python Developer Lab")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("demo")
    run.add_argument("--db", default="outputs/retailops.sqlite")
    run.add_argument("--out", default="outputs")
    run.add_argument("--mongo-uri", default=os.getenv("MONGO_URI"))
    ingest = sub.add_parser("ingest")
    ingest.add_argument("input")
    ingest.add_argument("--db", default="outputs/retailops.sqlite")
    ingest.add_argument("--out", default="outputs/ingest")
    args = parser.parse_args()
    if args.command == "demo":
        result = demo(args.db, args.out, args.mongo_uri)
    else:
        result = load_csv(engine_for(args.db), args.input, args.out)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
