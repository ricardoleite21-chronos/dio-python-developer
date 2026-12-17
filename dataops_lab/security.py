"""Defensive validation helpers; no network scanning or offensive tooling."""

import hashlib
import hmac
from pathlib import Path


def file_sha256(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sign_payload(payload: bytes, secret: str) -> str:
    if not secret:
        raise ValueError("Segredo ausente.")
    return hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()


def verify_payload(payload: bytes, signature: str, secret: str) -> bool:
    if not isinstance(signature, str) or not signature.isascii():
        return False
    return hmac.compare_digest(sign_payload(payload, secret), signature)


def verify_api_key(expected, supplied):
    return (
        isinstance(expected, str)
        and bool(expected)
        and isinstance(supplied, str)
        and hmac.compare_digest(expected.encode("utf-8"), supplied.encode("utf-8"))
    )
