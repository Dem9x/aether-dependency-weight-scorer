from __future__ import annotations

import re


def clamp(value: float, low: float = 0.0, high: float = 1.0) -> float:
    return max(low, min(high, float(value)))


def normalize_repo_slug(value: str) -> str:
    value = str(value).strip()
    value = value.replace("https://github.com/", "")
    value = value.replace("http://github.com/", "")
    value = value.strip("/")
    return value.lower()


def tokens_from_slug(slug: str) -> set[str]:
    slug = normalize_repo_slug(slug)
    parts = re.split(r"[^a-zA-Z0-9]+", slug)
    return {p.lower() for p in parts if p}
