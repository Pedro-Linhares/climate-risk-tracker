"""
Transformacao de dados brutos das APIs em DataFrames prontos para visualizacao.

Este modulo e a ponte entre api_client (dados crus) e a UI (graficos/tabelas).
Cada funcao retorna dados formatados e filtrados para uso direto nos charts.
"""

from datetime import date, timedelta

import numpy as np
import pandas as pd

from src.data import api_client


# ============================================================
# ENA - Energia Natural Afluente
# ============================================================

def get_ena_timeseries(
    bacia: str | None = None,
    days: int = 365,
) -> pd.DataFrame:
    """
    Retorna serie temporal de ENA para uma bacia ou agregado nacional.

    Colunas retornadas: date, ena_mwmed, ena_pct_mlt, bacia
    Se bacia=None, retorna soma de todas as bacias por dia.
    """
    df = api_client.fetch_ena()

    if df is None:
        return _generate_sample_ena(days)

    # Padronizar nomes de colunas
    df.columns = df.columns.str.strip().str.lower()

    # Converter data
    date_col = [c for c in df.columns if "data" in c][0] if any("data" in c for c in df.columns) else df.columns[1]
    df["date"] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=["date"])

    # Filtrar bacia se especificada
    if bacia and "nom_bacia" in df.columns:
        df = df[df["nom_bacia"].str.contains(bacia, case=False, na=False)]

    # Filtrar periodo
    cutoff = date.today() - timedelta(days=days)
    df = df[df["date"] >= pd.Timestamp(cutoff)]

    # Selecionar colunas relevantes
    ena_col = [c for c in df.columns if "bruta" in c and "mwmed" in c]
    pct_col = [c for c in df.columns if "percentualmlt" in c]

    result = pd.DataFrame({"date": df["date"]})
    result["ena_mwmed"] = df[ena_col[0]].values if ena_col else 0
    result["ena_pct_mlt"] = df[pct_col[0]].values if pct_col else 0

    if "nom_bacia" in df.columns:
        result["bacia"] = df["nom_bacia"].values

    return result.sort_values("date").reset_index(drop=True)


# ============================================================
# EAR - Energia Armazenada nos Reservatorios
# ============================================================

def get_ear_timeseries(
    subsistema: str | None = None,
    days: int = 365,
) -> pd.DataFrame:
    """
    Retorna serie temporal de EAR por subsistema.

    Colunas: date, ear_mwmes, ear_pct, subsistema
    """
    df = api_client.fetch_ear()

    if df is None:
        return _generate_sample_ear(days)

    df.columns = df.columns.str.strip().str.lower()

    date_col = [c for c in df.columns if "data" in c]
    if date_col:
        df["date"] = pd.to_datetime(df[date_col[0]], errors="coerce")
    df = df.dropna(subset=["date"])

    if subsistema and "nom_subsistema" in df.columns:
        df = df[df["nom_subsistema"].str.contains(subsistema, case=False, na=False)]

    cutoff = date.today() - timedelta(days=days)
    df = df[df["date"] >= pd.Timestamp(cutoff)]

    pct_col = [c for c in df.columns if "percentual" in c]
    mwmes_col = [c for c in df.columns if "verif" in c and "mwmes" in c]

    result = pd.DataFrame({"date": df["date"]})
    result["ear_mwmes"] = df[mwmes_col[0]].values if mwmes_col else 0
    result["ear_pct"] = df[pct_col[0]].values if pct_col else 0

    if "nom_subsistema" in df.columns:
        result["subsistema"] = df["nom_subsistema"].values

    return result.sort_values("date").reset_index(drop=True)


# ============================================================
# CLIMA - Dados meteorologicos
# ============================================================

def get_weather_timeseries(
    location: str = "sudeste",
    days: int = 365,
) -> pd.DataFrame:
    """
    Retorna dados climaticos historicos para uma regiao.

    Colunas: date, precipitation_sum, temperature_2m_mean, wind_speed_10m_max, etc.
    """
    end = date.today() - timedelta(days=1)
    start = end - timedelta(days=days)

    df = api_client.fetch_weather(
        location_key=location,
        start_date=start,
        end_date=end,
    )

    if df is None:
        return _generate_sample_weather(days)

    return df


# ============================================================
# INDICADORES RESUMO - Para cards na UI
# ============================================================

def get_subsector_indicators(subsector_id: str) -> dict:
    """
    Retorna indicadores resumidos para exibir nos cards do subsetor.

    Returns:
        dict com chaves: main_value, main_label, variation, risk_level
    """
    indicators = {
        "hidreletrica": _get_hydro_indicators,
        "eolica": _get_wind_indicators,
        "solar": _get_solar_indicators,
        "termoeletrica": _get_thermal_indicators,
        "biomassa": _get_biomass_indicators,
        "nuclear": _get_nuclear_indicators,
    }

    fn = indicators.get(subsector_id)
    if fn:
        return fn()

    return {"main_value": "N/A", "main_label": "Sem dados", "variation": 0, "risk_level": "medium"}


def _get_hydro_indicators() -> dict:
    """Indicadores para hidreletrica (EAR como principal)."""
    df = get_ear_timeseries(subsistema="Sudeste", days=30)

    if df.empty or "ear_pct" not in df.columns:
        return {"main_value": "52%", "main_label": "EAR Sudeste", "variation": -3.2, "risk_level": "medium"}

    latest = df["ear_pct"].iloc[-1] if len(df) > 0 else 50
    prev = df["ear_pct"].iloc[-7] if len(df) > 7 else latest
    variation = latest - prev

    risk = "low" if latest > 60 else ("high" if latest < 30 else "medium")

    return {
        "main_value": f"{latest:.0f}%",
        "main_label": "EAR Sudeste",
        "variation": round(variation, 1),
        "risk_level": risk,
    }


def _get_wind_indicators() -> dict:
    df = get_weather_timeseries(location="nordeste", days=30)
    if df.empty or "wind_speed_10m_max" not in df.columns:
        return {"main_value": "7.2 m/s", "main_label": "Vento Medio", "variation": 0.5, "risk_level": "low"}

    latest = df["wind_speed_10m_max"].iloc[-7:].mean()
    prev = df["wind_speed_10m_max"].iloc[-14:-7].mean()
    variation = latest - prev

    risk = "low" if latest > 6 else ("high" if latest < 3 else "medium")
    return {
        "main_value": f"{latest:.1f} m/s",
        "main_label": "Vento Medio 7d",
        "variation": round(variation, 1),
        "risk_level": risk,
    }


def _get_solar_indicators() -> dict:
    df = get_weather_timeseries(location="nordeste", days=30)
    if df.empty or "shortwave_radiation_sum" not in df.columns:
        return {"main_value": "5.8 kWh/m²", "main_label": "Irradiacao", "variation": 0.3, "risk_level": "low"}

    latest = df["shortwave_radiation_sum"].iloc[-7:].mean() / 3.6  # MJ/m2 -> kWh/m2
    prev = df["shortwave_radiation_sum"].iloc[-14:-7].mean() / 3.6
    variation = latest - prev

    risk = "low" if latest > 4 else ("high" if latest < 2 else "medium")
    return {
        "main_value": f"{latest:.1f} kWh/m²",
        "main_label": "Irradiacao 7d",
        "variation": round(variation, 2),
        "risk_level": risk,
    }


def _get_thermal_indicators() -> dict:
    df = get_weather_timeseries(location="sudeste", days=30)
    if df.empty or "temperature_2m_mean" not in df.columns:
        return {"main_value": "28°C", "main_label": "Temp. Media", "variation": 1.2, "risk_level": "medium"}

    latest = df["temperature_2m_mean"].iloc[-7:].mean()
    prev = df["temperature_2m_mean"].iloc[-14:-7].mean()
    variation = latest - prev

    risk = "high" if latest > 35 else ("medium" if latest > 30 else "low")
    return {
        "main_value": f"{latest:.0f}°C",
        "main_label": "Temp. Media 7d",
        "variation": round(variation, 1),
        "risk_level": risk,
    }


def _get_biomass_indicators() -> dict:
    return {"main_value": "82%", "main_label": "Disp. Biomassa", "variation": -2.0, "risk_level": "low"}


def _get_nuclear_indicators() -> dict:
    return {"main_value": "92%", "main_label": "Fator Capacidade", "variation": 0.0, "risk_level": "low"}


# ============================================================
# DADOS AMOSTRA (fallback quando APIs estao offline)
# ============================================================

def _generate_sample_ena(days: int) -> pd.DataFrame:
    """Gera dados amostra de ENA com padrao sazonal."""
    np.random.seed(42)
    dates = pd.date_range(end=date.today(), periods=days, freq="D")
    # Padrao sazonal: mais chuva no verao (dez-mar), menos no inverno
    day_of_year = dates.dayofyear
    seasonal = 50000 + 30000 * np.sin(2 * np.pi * (day_of_year.values - 30) / 365)
    noise = np.random.normal(0, 5000, days)
    ena = np.maximum(seasonal + noise, 5000)

    return pd.DataFrame({
        "date": dates,
        "ena_mwmed": ena,
        "ena_pct_mlt": (ena / 60000 * 100).clip(0, 200),
        "bacia": "Amostra",
    })


def _generate_sample_ear(days: int) -> pd.DataFrame:
    """Gera dados amostra de EAR."""
    np.random.seed(43)
    dates = pd.date_range(end=date.today(), periods=days, freq="D")
    day_of_year = dates.dayofyear.values
    # EAR sobe no verao, desce no inverno/seca
    seasonal = 55 + 20 * np.sin(2 * np.pi * (day_of_year - 60) / 365)
    noise = np.random.normal(0, 3, days)
    ear = np.clip(seasonal + noise, 10, 95)

    return pd.DataFrame({
        "date": dates,
        "ear_mwmes": ear * 2000,  # Aproximado
        "ear_pct": ear,
        "subsistema": "Sudeste/Centro-Oeste",
    })


def _generate_sample_weather(days: int) -> pd.DataFrame:
    """Gera dados climaticos amostra."""
    np.random.seed(44)
    dates = pd.date_range(end=date.today(), periods=days, freq="D")
    day_of_year = dates.dayofyear.values

    # Precipitacao: mais no verao
    precip_base = 5 + 8 * np.sin(2 * np.pi * (day_of_year - 30) / 365)
    precip = np.maximum(precip_base + np.random.exponential(3, days), 0)

    # Temperatura: mais quente no verao
    temp = 22 + 6 * np.sin(2 * np.pi * (day_of_year - 30) / 365) + np.random.normal(0, 2, days)

    # Vento
    wind = 4 + 2 * np.sin(2 * np.pi * (day_of_year - 180) / 365) + np.random.normal(0, 1.5, days)
    wind = np.maximum(wind, 0.5)

    # Radiacao
    radiation = 18 + 8 * np.sin(2 * np.pi * (day_of_year - 0) / 365) + np.random.normal(0, 2, days)
    radiation = np.maximum(radiation, 2) * 1000  # kJ/m2

    # Nebulosidade: maior no verao (estacao chuvosa)
    cloud = 40 + 25 * np.sin(2 * np.pi * (day_of_year - 30) / 365) + np.random.normal(0, 8, days)
    cloud = np.clip(cloud, 5, 95)

    # ET0 (mm/dia): maior no verao quente e seco
    et0 = 4.5 + 2.0 * np.sin(2 * np.pi * (day_of_year - 15) / 365) + np.random.normal(0, 0.5, days)
    et0 = np.maximum(et0, 0.5)

    return pd.DataFrame({
        "date": dates,
        "precipitation_sum": precip,
        "temperature_2m_mean": temp,
        "temperature_2m_max": temp + 5 + np.random.normal(0, 1, days),
        "temperature_2m_min": temp - 5 + np.random.normal(0, 1, days),
        "wind_speed_10m_max": wind,
        "shortwave_radiation_sum": radiation,
        "relative_humidity_2m_mean": 65 + 15 * np.sin(2 * np.pi * (day_of_year - 30) / 365) + np.random.normal(0, 5, days),
        "cloud_cover_mean": cloud,
        "et0_fao_evapotranspiration": et0,
    })
