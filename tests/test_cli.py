import json
import sys

from dataops_lab.cli import main
from dataops_lab.etl import generate_csv
from imageops.cli import main as image_main


def test_cli_commands(tmp_path, monkeypatch, capsys):
    db = tmp_path / "cli.sqlite"
    out = tmp_path / "output"
    monkeypatch.delenv("MONGO_URI", raising=False)
    monkeypatch.setattr(sys, "argv", ["retailops", "demo", "--db", str(db), "--out", str(out)])
    main()
    assert json.loads(capsys.readouterr().out)["first"]["inserted"] == 200
    path = generate_csv(tmp_path / "records.csv")
    monkeypatch.setattr(
        sys,
        "argv",
        ["retailops", "ingest", str(path), "--db", str(db), "--out", str(out / "ingest")],
    )
    main()
    assert json.loads(capsys.readouterr().out)["unchanged"] == 200
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "dio-imageops",
            str(out / "daily-performance.png"),
            str(out / "thumb.png"),
            "--size",
            "180",
            "--grayscale",
        ],
    )
    image_main()
    assert json.loads(capsys.readouterr().out)["width"] == 180
