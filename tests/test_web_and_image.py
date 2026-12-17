import os
from unittest.mock import Mock

import django
import pytest
from django.test import Client
from PIL import Image

from dataops_lab.cli import demo
from dataops_lab.external import github_repo, x_recent
from dataops_lab.flask_api import create_app
from imageops import transform


def test_full_demo_and_web(tmp_path, monkeypatch):
    db = tmp_path / "db.sqlite"
    result = demo(db, tmp_path / "artifacts")
    assert result["ledger"]["balance_cents"] == 15000
    assert result["imageops"]["histogram_total"] == 480 * 240
    monkeypatch.setenv("RETAILOPS_DB", str(db))
    monkeypatch.setenv("DJANGO_SETTINGS_MODULE", "retail_dashboard.settings")
    if not os.getenv("DJANGO_SETTINGS_MODULE"):
        pytest.fail("Django setting missing")
    django.setup()
    django_client = Client()
    assert django_client.get("/").status_code == 200
    assert b"RetailOps Analytics" in django_client.get("/").content
    assert django_client.get("/api/summary").json() == result["analytics"]
    assert django_client.post("/api/summary").status_code == 405
    client = create_app(db, "test-secret").test_client()
    h = {"X-API-Key": "test-secret"}
    assert client.get("/health").json["status"] == "ok"
    assert client.get("/api/v1/summary").status_code == 401
    assert client.get("/api/v1/summary", headers=h).json == result["analytics"]
    assert client.get("/api/v1/accounts/missing", headers=h).status_code == 404
    assert client.post("/api/v1/accounts", headers=h, json=[]).status_code == 400
    assert (
        client.post("/api/v1/accounts", headers=h, json={"id": "web", "label": "Web"}).status_code
        == 200
    )
    h["Idempotency-Key"] = "web-1"
    data = {"operation": "deposit", "amount_cents": 1000}
    endpoint = "/api/v1/accounts/web/entries"
    assert client.post(endpoint, headers=h, json=data).status_code == 201
    assert client.post(endpoint, headers=h, json=data).status_code == 200
    assert client.post(endpoint, headers=h, json={**data, "amount_cents": 1}).status_code == 409
    assert client.get(endpoint, headers=h).json[0]["amount_cents"] == 1000
    assert client.get("/api/v1/accounts/web", headers=h).json["balance_cents"] == 1000
    with pytest.raises(ValueError):
        create_app(db, "")


def test_image(tmp_path):
    original = tmp_path / "source.png"
    Image.new("RGB", (200, 100), "navy").save(original)
    info = transform(original, tmp_path / "gray.png", 100, True)
    assert info == {"width": 100, "height": 50, "mode": "L", "histogram_total": 5000}
    with pytest.raises(ValueError):
        transform(original, tmp_path / "bad.png", 0)


def test_external_contract(monkeypatch):
    response = Mock()
    response.json.return_value = {
        "full_name": "owner/repo",
        "html_url": "https://github.com/owner/repo",
        "description": "example",
        "language": "Python",
    }
    session = Mock()
    session.get.return_value = response
    assert github_repo("owner", "repo", session)["language"] == "Python"
    assert session.get.call_args.args[0] == "https://api.github.com/repos/owner/repo"
    with pytest.raises(ValueError):
        github_repo("..", "repo", session)
    response.json.return_value = {"data": [{"id": "1", "text": "sample"}]}
    assert x_recent("python", token="fake-token", session=session)["data"][0]["id"] == "1"
    assert session.get.call_args.kwargs["headers"]["Authorization"] == "Bearer fake-token"
    assert session.get.call_args.kwargs["timeout"] == 10
    with pytest.raises(ValueError):
        x_recent("", token="fake-token", session=session)
    monkeypatch.delenv("X_BEARER_TOKEN", raising=False)
    with pytest.raises(ValueError):
        x_recent("python", session=session)
