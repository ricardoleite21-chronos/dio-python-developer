"""Opt-in public GitHub metadata and X API v2 client. No tokens are stored."""

import os
import re

import requests


def github_repo(owner, repository, session=requests):
    if any(
        not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}", s) or s in (".", "..")
        for s in (owner, repository)
    ):
        raise ValueError("Repositório inválido")
    response = session.get(
        f"https://api.github.com/repos/{owner}/{repository}",
        timeout=10,
        headers={"Accept": "application/vnd.github+json"},
    )
    response.raise_for_status()
    data = response.json()
    return {key: data.get(key) for key in ("full_name", "html_url", "description", "language")}


def x_recent(query, token=None, session=requests):
    token = token or os.getenv("X_BEARER_TOKEN")
    if not token:
        raise ValueError("Defina X_BEARER_TOKEN.")
    if not isinstance(query, str) or not query.strip() or len(query) > 512:
        raise ValueError("Consulta inválida")
    response = session.get(
        "https://api.x.com/2/tweets/search/recent",
        params={"query": query, "max_results": 10},
        headers={"Authorization": f"Bearer {token}"},
        timeout=10,
    )
    response.raise_for_status()
    return response.json()
