"""
Cache local para dados baixados das APIs.
Evita requisicoes repetidas e permite funcionamento offline.
"""

import json
import os
import time
from pathlib import Path

import pandas as pd

from config.api_sources import CACHE_EXPIRY_HOURS

CACHE_DIR = Path(__file__).parent.parent.parent / "data" / "cache"


def _ensure_cache_dir():
    CACHE_DIR.mkdir(parents=True, exist_ok=True)


def _cache_path(key: str, ext: str = "csv") -> Path:
    """Gera path do cache baseado na chave."""
    safe_key = key.replace("/", "_").replace(":", "_").replace(" ", "_")
    return CACHE_DIR / f"{safe_key}.{ext}"


def is_valid(key: str, ext: str = "csv") -> bool:
    """Verifica se cache existe e nao expirou."""
    path = _cache_path(key, ext)
    if not path.exists():
        return False
    age_hours = (time.time() - path.stat().st_mtime) / 3600
    return age_hours < CACHE_EXPIRY_HOURS


def save_df(key: str, df: pd.DataFrame):
    """Salva DataFrame como CSV no cache."""
    _ensure_cache_dir()
    path = _cache_path(key, "csv")
    df.to_csv(path, index=False)


def load_df(key: str) -> pd.DataFrame | None:
    """Carrega DataFrame do cache. Retorna None se invalido."""
    if not is_valid(key, "csv"):
        return None
    path = _cache_path(key, "csv")
    return pd.read_csv(path)


def save_json(key: str, data: dict | list):
    """Salva dados JSON no cache."""
    _ensure_cache_dir()
    path = _cache_path(key, "json")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(key: str) -> dict | list | None:
    """Carrega JSON do cache. Retorna None se invalido."""
    if not is_valid(key, "json"):
        return None
    path = _cache_path(key, "json")
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def clear_all():
    """Limpa todo o cache."""
    if CACHE_DIR.exists():
        for f in CACHE_DIR.iterdir():
            if f.is_file():
                f.unlink()
