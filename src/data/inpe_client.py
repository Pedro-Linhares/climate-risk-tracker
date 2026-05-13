"""
Cliente INPE BDQueimadas — Focos de Queimada.

Fonte: TerraMA WFS (GeoServer publico do INPE)
URL: https://terrabrasilis.dpi.inpe.br/queimadas/geoserver/ows

Layer usado: dados_abertos:focos_mesatual_br_satref
  - Focos do mes atual detectados pelo satelite de referencia (AQUA_M-T)
  - Menos falso-positivos que 'todosats'
  - Campos uteis: bioma, estado, data_hora_gmt, risco_fogo, numero_dias_sem_chuva

Biomas relevantes para biomassa sucroenergética:
  - Cerrado (principal — cana-de-acucar GO/MG/MS)
  - Mata Atlantica (SP/PR — maior producao)
  - Caatinga (NE — acucar de cana do NE)
  - Pantanal (influencia logistica)
"""

from datetime import date, timedelta

import re

import requests

from src.data import cache

_WFS_URL = "https://terrabrasilis.dpi.inpe.br/queimadas/geoserver/ows"
_LAYER_MONTH = "dados_abertos:focos_mesatual_br_satref"
_LAYER_HIST   = "dados_abertos:focos_{year}_br_satref"  # historico por ano
_TIMEOUT = 20

# Biomas associados a biomassa sucroenergética no Brasil
_BIOMAS_CANA = {"Cerrado", "Mata Atlântica", "Caatinga", "Pantanal"}
# Estados produtores de cana (proxy para risco à biomassa)
_ESTADOS_CANA = {
    "SAO PAULO", "MINAS GERAIS", "GOIAS", "MATO GROSSO DO SUL",
    "PARANA", "MATO GROSSO", "ALAGOAS", "PERNAMBUCO",
}


def fetch_fire_spots(days: int = 30) -> dict | None:
    """
    Busca focos de queimada do mes atual via INPE WFS.

    Returns dict com:
        total_br: total no Brasil
        total_cana: total nos biomas/estados de cana
        avg_fire_risk: media do risco_fogo (0-1) nos focos de cana
        avg_days_no_rain: media de dias sem chuva nos focos de cana
        reference_date: data de referencia dos dados
    Retorna None se a API falhar.
    """
    cache_key = f"inpe_focos_{date.today().strftime('%Y_%m')}"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached

    result = _fetch_wfs_count()
    if result is not None:
        cache.save_json(cache_key, result)
    return result


def _wfs_hits_count(params: dict) -> int | None:
    """
    Faz query WFS com resultType=hits e extrai numberMatched do XML retornado.
    O GeoServer retorna XML mesmo quando outputFormat=json para resultType=hits.
    """
    try:
        p = dict(params)
        p["resultType"] = "hits"
        p.pop("count", None)
        r = requests.get(_WFS_URL, params=p, timeout=_TIMEOUT)
        if r.status_code != 200:
            return None
        m = re.search(r'numberMatched="(\d+)"', r.text)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def _fetch_wfs_count() -> dict | None:
    """Faz a query WFS e agrega contagens por bioma/estado."""
    try:
        base_params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeName": _LAYER_MONTH,
            "outputFormat": "application/json",
        }

        # Total no Brasil
        total_br = _wfs_hits_count(base_params)
        if total_br is None:
            return None

        # Total nos biomas de cana (com hits)
        cql_biomas = " OR ".join(f"bioma='{b}'" for b in _BIOMAS_CANA)
        params_cana = dict(base_params)
        params_cana["CQL_FILTER"] = f"({cql_biomas})"
        total_cana = _wfs_hits_count(params_cana)

        # Buscar amostra de features para calcular métricas de risco
        params_cana_feat = dict(params_cana)
        params_cana_feat["count"] = "1000"
        r_feat = requests.get(_WFS_URL, params=params_cana_feat, timeout=_TIMEOUT)
        features = []
        if r_feat.status_code == 200:
            try:
                features = r_feat.json().get("features", [])
            except Exception:
                pass

        risks, days_no_rain = [], []
        for f in features:
            props = f.get("properties", {})
            risco = props.get("risco_fogo")
            dias = props.get("numero_dias_sem_chuva")
            if risco is not None:
                try:
                    v = float(risco)
                    if 0.0 <= v <= 1.0:  # sanity check: risco deve estar entre 0 e 1
                        risks.append(v)
                except (ValueError, TypeError):
                    pass
            if dias is not None:
                try:
                    v = float(dias)
                    if 0 <= v <= 365:
                        days_no_rain.append(v)
                except (ValueError, TypeError):
                    pass

        return {
            "total_br": total_br,
            "total_cana": total_cana,
            "avg_fire_risk": round(sum(risks) / len(risks), 3) if risks else None,
            "avg_days_no_rain": round(sum(days_no_rain) / len(days_no_rain), 1) if days_no_rain else None,
            "reference_date": date.today().isoformat(),
        }

    except Exception:
        return None


def fetch_fire_spots_historical(year: int) -> int | None:
    """
    Busca total de focos em um ano historico (para comparacao).
    Usa layer dados_abertos:focos_{year}_br_satref.
    """
    cache_key = f"inpe_focos_hist_{year}"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached.get("total")

    layer = _LAYER_HIST.format(year=year)
    try:
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typeName": layer,
            "outputFormat": "application/json",
        }
        total = _wfs_hits_count(params)
        if total is not None:
            cache.save_json(cache_key, {"total": total, "year": year})
        return total
    except Exception:
        return None
