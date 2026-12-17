"""Authenticated local REST API for ledger and analytics."""

import os

from flask import Flask, jsonify, request

from .etl import summary
from .security import verify_api_key
from .service import Conflict, LedgerService, NotFound
from .storage import engine_for


def create_app(db_path=None, api_key=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 64 * 1024
    secret = api_key if api_key is not None else os.getenv("RETAILOPS_API_KEY")
    if not secret:
        raise ValueError("Defina RETAILOPS_API_KEY antes de iniciar a API.")
    engine = engine_for(db_path or os.getenv("RETAILOPS_DB", "outputs/retailops.sqlite"))
    service = LedgerService(engine)

    @app.before_request
    def authorize():
        if request.path != "/health" and not verify_api_key(
            secret, request.headers.get("X-API-Key")
        ):
            return jsonify(error="unauthorized"), 401

    @app.errorhandler(Conflict)
    def conflict(exc):
        return jsonify(error=str(exc)), 409

    @app.errorhandler(NotFound)
    def missing(exc):
        return jsonify(error=str(exc)), 404

    @app.errorhandler(ValueError)
    def bad_request(exc):
        return jsonify(error=str(exc)), 400

    def body():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            raise ValueError("Envie um objeto JSON.")
        return data

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/api/v1/accounts")
    def create_account():
        data = body()
        return jsonify(service.create_account(data.get("id"), data.get("label"))), 200

    @app.get("/api/v1/accounts/<account_id>")
    def get_account(account_id):
        return jsonify(service.account(account_id))

    @app.post("/api/v1/accounts/<account_id>/entries")
    def post_entry(account_id):
        data = body()
        result = service.post(
            account_id,
            request.headers.get("Idempotency-Key"),
            data.get("operation"),
            data.get("amount_cents"),
        )
        return jsonify(result), 200 if result["replayed"] else 201

    @app.get("/api/v1/accounts/<account_id>/entries")
    def statement(account_id):
        return jsonify(service.statement(account_id))

    @app.get("/api/v1/summary")
    def stats():
        return jsonify(summary(engine))

    return app


if __name__ == "__main__":
    create_app().run(host=os.getenv("RETAILOPS_HOST", "127.0.0.1"), port=5000, debug=False)
