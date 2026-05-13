"""
Cliente de APIs para coleta de dados reais.

Fontes:
- ONS (CKAN + S3 direto): ENA, EAR, Disponibilidade, Vertimento, Geracao
- Open-Meteo: Precipitacao, temperatura, vento, irradiacao
- CCEE: Fallback CSV (API bloqueada)
"""

import io
from datetime import date, timedelta

import pandas as pd
import requests

from config.api_sources import (
    CCEE,
    CURRENT_YEAR,
    ONS_CKAN_API,
    ONS_DATASETS,
    OPEN_METEO,
    REQUEST_TIMEOUT,
)
from src.data import cache


# ============================================================
# ONS - Operador Nacional do Sistema
# ============================================================

def fetch_ons_csv(dataset_key: str, year: int | None = None) -> pd.DataFrame | None:
    """
    Baixa CSV do ONS via link direto S3 ou CKAN fallback.

    Args:
        dataset_key: chave em ONS_DATASETS (ena, ear, vertimento, etc.)
        year: ano dos dados (default: ano atual)

    Returns:
        DataFrame com os dados ou None se falhar.
    """
    if year is None:
        year = CURRENT_YEAR

    cache_key = f"ons_{dataset_key}_{year}"

    # Tentar cache primeiro
    cached = cache.load_df(cache_key)
    if cached is not None:
        return cached

    dataset = ONS_DATASETS.get(dataset_key)
    if not dataset:
        return None

    df = None

    # Tentar link direto S3
    if dataset["direct_url_template"]:
        url = dataset["direct_url_template"].format(year=year)
        df = _download_ons_csv(url, dataset["separator"])

        # Se ano atual nao existe, tentar ano anterior
        if df is None and year == CURRENT_YEAR:
            url = dataset["direct_url_template"].format(year=year - 1)
            df = _download_ons_csv(url, dataset["separator"])

    # Fallback: CKAN API para descobrir URL do resource mais recente
    if df is None:
        df = _fetch_via_ckan(dataset["package_id"], dataset["separator"])

    if df is not None:
        cache.save_df(cache_key, df)

    return df


def _download_ons_csv(url: str, separator: str) -> pd.DataFrame | None:
    """Baixa e parseia CSV do S3 da ONS."""
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        df = pd.read_csv(
            io.StringIO(resp.text),
            sep=separator,
            encoding="utf-8",
        )
        return df
    except Exception:
        return None


def _fetch_via_ckan(package_id: str, separator: str) -> pd.DataFrame | None:
    """Usa CKAN package_show para encontrar o resource mais recente."""
    try:
        resp = requests.get(
            ONS_CKAN_API,
            params={"id": package_id},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None

        data = resp.json()
        resources = data.get("result", {}).get("resources", [])
        if not resources:
            return None

        # Pegar o resource mais recente (ultimo da lista)
        latest = resources[-1]
        url = latest.get("url")
        if not url:
            return None

        return _download_ons_csv(url, separator)
    except Exception:
        return None


# ============================================================
# OPEN-METEO - Dados Climaticos
# ============================================================

def fetch_weather(
    location_key: str = "sudeste",
    start_date: date | None = None,
    end_date: date | None = None,
    variables: list[str] | None = None,
) -> pd.DataFrame | None:
    """
    Busca dados climaticos historicos do Open-Meteo.

    Args:
        location_key: chave em OPEN_METEO["locations"] (sudeste, sul, nordeste, norte)
        start_date: inicio do periodo (default: 1 ano atras)
        end_date: fim do periodo (default: ontem)
        variables: lista de variaveis (default: todas configuradas)

    Returns:
        DataFrame com colunas: date + variaveis solicitadas
    """
    if end_date is None:
        end_date = date.today() - timedelta(days=1)
    if start_date is None:
        start_date = end_date - timedelta(days=OPEN_METEO["default_period_days"])
    if variables is None:
        variables = OPEN_METEO["variables"]

    cache_key = f"weather_{location_key}_{start_date}_{end_date}"
    cached = cache.load_df(cache_key)
    if cached is not None:
        return cached

    location = OPEN_METEO["locations"].get(location_key)
    if not location:
        return None

    params = {
        "latitude": location["latitude"],
        "longitude": location["longitude"],
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
        "daily": ",".join(variables),
        "timezone": "America/Sao_Paulo",
    }

    try:
        resp = requests.get(
            OPEN_METEO["base_url"],
            params=params,
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None

        data = resp.json()
        daily = data.get("daily", {})

        if not daily or "time" not in daily:
            return None

        df = pd.DataFrame({"date": daily["time"]})
        for var in variables:
            if var in daily:
                df[var] = daily[var]

        df["date"] = pd.to_datetime(df["date"])
        cache.save_df(cache_key, df)
        return df
    except Exception:
        return None


# ============================================================
# CCEE - PLD (Fallback CSV)
# ============================================================

def fetch_pld() -> pd.DataFrame | None:
    """
    Carrega PLD do cache/CSV local.
    API da CCEE esta bloqueada (403), entao usamos fallback.
    """
    from pathlib import Path

    fallback_path = Path(__file__).parent.parent.parent / CCEE["fallback"]
    if fallback_path.exists():
        return pd.read_csv(fallback_path)
    return None


# ============================================================
# Funcoes de conveniencia
# ============================================================

def fetch_ena(year: int | None = None) -> pd.DataFrame | None:
    """Atalho para buscar ENA diaria por bacia."""
    return fetch_ons_csv("ena", year)


def fetch_ear(year: int | None = None) -> pd.DataFrame | None:
    """Atalho para buscar EAR diaria por subsistema."""
    return fetch_ons_csv("ear", year)


def fetch_geracao(year: int | None = None) -> pd.DataFrame | None:
    """Atalho para buscar geracao por usina."""
    return fetch_ons_csv("geracao", year)


def fetch_vertimento(year: int | None = None) -> pd.DataFrame | None:
    """Atalho para buscar vertimento."""
    return fetch_ons_csv("vertimento", year)
