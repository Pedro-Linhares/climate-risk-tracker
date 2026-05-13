"""
Clientes ONS estendidos para dados de capacidade, geracao e fator de capacidade.

Fontes:
- capacidade-geracao: XLSX unico com capacidade instalada por tipo de usina
- geracao-usina-2: CSV mensal com geracao horaria por usina
- fator-capacidade-2: CSV mensal com fator de capacidade por usina
- ENA: calculo do GSF a partir de dados ja disponiveis

Mapeamento de id_tipousina -> subsetor do app:
  CGH, UHE, PCH  -> hidreletrica
  EOL            -> eolica
  UFV            -> solar
  UTE (gas/oleo) -> termoeletrica
  UTE (biomassa) -> biomassa
  UNE            -> nuclear
"""

import io
from datetime import date

import pandas as pd
import requests

from config.api_sources import ONS_DATASETS, REQUEST_TIMEOUT
from src.data import api_client, cache


# ── Mapeamento tipo ONS -> subsetor interno ───────────────────────────────────
#
# O XLSX de capacidade usa nom_tipousina (sem acento, uppercase):
#   HIDROELÉTRICA, EOLIELÉTRICA, FOTOVOLTAICA, TÉRMICA, NUCLEAR
# Termicas sao subdivididas por nom_combustivel: BIOMASSA vs. demais.
#
# Os CSVs de geracao/fator_capacidade podem usar id_tipousina (siglas):
#   CGH, UHE, PCH, EOL, UFV, UTE, UNE, etc.

# Mapeamento de nom_tipousina (normalizado sem acento, lowercase)
_NOME_TIPOUSINA: dict[str, str] = {
    "hidreletrica":  "hidreletrica",
    "hidroeletrica": "hidreletrica",
    "eolietrica":    "eolica",
    "eolielétrica":  "eolica",
    "fotovoltaica":  "solar",
    "termica":       "termoeletrica",
    "térmica":       "termoeletrica",
    "nuclear":       "nuclear",
}

# Mapeamento de id_tipousina (sigla ONS)
_ID_TIPOUSINA: dict[str, str] = {
    "CGH": "hidreletrica",
    "UHE": "hidreletrica",
    "PCH": "hidreletrica",
    "CGHU": "hidreletrica",
    "EOL": "eolica",
    "UFV": "solar",
    "UTE": "termoeletrica",
    "UTN": "nuclear",
    "UNE": "nuclear",
}

# Palavras-chave em nom_combustivel que indicam biomassa (lowercase check)
_BIOMASSA_COMBUSTIVEIS = {"biomassa", "bagaço", "bagaco", "lenha", "biogás", "biogas", "cana"}


def _classify_row(row: pd.Series) -> str | None:
    """Classifica uma linha do dataset ONS em subsetor do app."""
    # 1. Tenta por id_tipousina (sigla)
    tipo_id = str(row.get("id_tipousina", "")).strip().upper()
    if tipo_id in _ID_TIPOUSINA:
        subsetor = _ID_TIPOUSINA[tipo_id]
        if tipo_id == "UTE":
            # Distinguir biomassa por combustivel
            comb = str(row.get("nom_combustivel", "")).strip().lower()
            if any(kw in comb for kw in _BIOMASSA_COMBUSTIVEIS):
                return "biomassa"
        return subsetor

    # 2. Tenta por nom_tipousina (nome completo)
    tipo_nome = str(row.get("nom_tipousina", "")).strip().lower()
    # Remover acentos simples para comparacao
    tipo_nome_norm = (tipo_nome
                      .replace("é", "e").replace("é", "e")
                      .replace("ó", "o").replace("ê", "e"))
    for key, subsetor in _NOME_TIPOUSINA.items():
        if key in tipo_nome or key in tipo_nome_norm:
            if subsetor == "termoeletrica":
                comb = str(row.get("nom_combustivel", "")).strip().lower()
                if any(kw in comb for kw in _BIOMASSA_COMBUSTIVEIS):
                    return "biomassa"
            return subsetor

    return None


# Alias mantido para compatibilidade interna
_classify_by_type = _classify_row


# ── Capacidade Instalada ──────────────────────────────────────────────────────

def fetch_installed_capacity() -> dict[str, float]:
    """
    Retorna capacidade instalada (GW) por subsetor.

    Fonte: ONS capacidade-geracao (XLSX atualizado 2x ao dia).
    Fallback: valores estimados com base em dados publicos recentes.
    """
    cache_key = "ons_capacidade_geracao"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached

    dataset = ONS_DATASETS.get("capacidade_geracao", {})
    url = dataset.get("direct_url_template", "")

    df = None
    if url:
        df = _download_xlsx(url)

    # Fallback via CKAN
    if df is None:
        df = _fetch_ckan_xlsx(dataset.get("package_id", "capacidade-geracao"))

    if df is None:
        return _fallback_capacity()

    result = _aggregate_capacity(df)
    if result:
        cache.save_json(cache_key, result)
    return result or _fallback_capacity()


def _download_xlsx(url: str) -> pd.DataFrame | None:
    """Baixa arquivo XLSX da ONS."""
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        return pd.read_excel(io.BytesIO(resp.content), engine="openpyxl")
    except Exception:
        return None


def _fetch_ckan_xlsx(package_id: str) -> pd.DataFrame | None:
    """Busca o XLSX via CKAN package_show."""
    try:
        resp = requests.get(
            "https://dados.ons.org.br/api/3/action/package_show",
            params={"id": package_id},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None
        resources = resp.json().get("result", {}).get("resources", [])
        for r in reversed(resources):
            url = r.get("url", "")
            if url.lower().endswith((".xlsx", ".xls")):
                return _download_xlsx(url)
            if url.lower().endswith(".csv"):
                df = api_client._download_ons_csv(url, ";")
                if df is not None:
                    return df
    except Exception:
        pass
    return None


def _aggregate_capacity(df: pd.DataFrame) -> dict[str, float]:
    """Agrega capacidade instalada (GW) por subsetor."""
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    # Coluna de potencia: val_potenciaefetiva (MW) no XLSX de capacidade
    pot_col = next(
        (c for c in df.columns
         if c in ("val_potenciaefetiva", "val_potenciainstalada")
         or ("potencia" in c and "mw" not in c)),
        None,
    )
    if pot_col is None:
        # Ultima tentativa: qualquer coluna numerica com "potencia"
        pot_col = next((c for c in df.columns if "potencia" in c), None)
    if pot_col is None:
        return {}

    df[pot_col] = pd.to_numeric(df[pot_col], errors="coerce").fillna(0)

    # Classificar cada linha
    df["_subsetor"] = df.apply(_classify_row, axis=1)
    grouped = df.dropna(subset=["_subsetor"]).groupby("_subsetor")[pot_col].sum()

    result: dict[str, float] = {}
    for subsetor, total_mw in grouped.items():
        # val_potenciaefetiva esta sempre em MW → converter para GW
        result[subsetor] = round(float(total_mw) / 1_000, 1)

    return result


def _fallback_capacity() -> dict[str, float]:
    """Valores de capacidade instalada de referencia (ANEEL/BEN 2024)."""
    return {
        "hidreletrica":  109.5,
        "eolica":         32.0,
        "solar":          42.8,
        "termoeletrica":  49.2,
        "biomassa":       15.6,
        "nuclear":         1.99,
    }


# ── Geracao Mensal ────────────────────────────────────────────────────────────

def fetch_monthly_generation(year: int | None = None, month: int | None = None) -> dict[str, float]:
    """
    Retorna geracao mensal (TWh) por subsetor para o mes mais recente disponivel.

    Fonte: ONS geracao-usina-2 (CSV horario por usina).
    """
    today = date.today()
    if year is None:
        year = today.year
    if month is None:
        # Se menos de 15 dias do mes atual passaram, usar mes anterior (dados mais completos)
        if today.day < 15:
            month = today.month - 1 if today.month > 1 else 12
            year = today.year if today.month > 1 else today.year - 1
        else:
            month = today.month

    cache_key = f"ons_geracao_{year}_{month:02d}"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached

    df = _fetch_geracao_file(year, month)

    # Se nao encontrar, tentar mes anterior
    if df is None:
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        df = _fetch_geracao_file(prev_year, prev_month)

    if df is None:
        return _fallback_generation()

    result = _aggregate_generation(df)
    if result:
        cache.save_json(cache_key, result)
    return result or _fallback_generation()


def _fetch_geracao_file(year: int, month: int) -> pd.DataFrame | None:
    """
    Baixa arquivo de geracao do ONS para um ano/mes.
    O ONS disponibiliza em formato Parquet (horario por usina).
    Fallback via CKAN para pegar o recurso mais recente disponivel.
    """
    # Tentar URL direta Parquet (mesmo padrao das URLs CKAN)
    url_parquet = (
        f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
        f"geracao_usina_2_ho/GERACAO_USINA-2_{year}_{month:02d}.parquet"
    )
    df = _download_parquet(url_parquet)
    if df is not None and not df.empty:
        return df

    # Fallback via CKAN — pegar recurso do mes mais proximo
    try:
        resp = requests.get(
            "https://dados.ons.org.br/api/3/action/package_show",
            params={"id": "geracao-usina-2"},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None
        resources = resp.json().get("result", {}).get("resources", [])
        target = f"{year}-{month:02d}"
        # Preferir recurso com mes/ano exato; senao pegar o mais recente
        matches = [r for r in resources if target in r.get("name", "")]
        candidates = matches if matches else resources
        for r in reversed(candidates):
            url = r.get("url", "")
            if url.endswith(".parquet"):
                df = _download_parquet(url)
                if df is not None and not df.empty:
                    return df
    except Exception:
        pass
    return None


def _download_parquet(url: str) -> pd.DataFrame | None:
    """Baixa e parseia arquivo Parquet."""
    try:
        resp = requests.get(url, timeout=REQUEST_TIMEOUT)
        if resp.status_code != 200:
            return None
        return pd.read_parquet(io.BytesIO(resp.content))
    except Exception:
        return None


# Alias legado
_fetch_geracao_csv = _fetch_geracao_file


def _normalize_tipo(tipo: str) -> str:
    """Normaliza string de tipo de usina: uppercase + remove acentos comuns."""
    return (tipo.upper()
            .replace("É", "E").replace("Ê", "E").replace("Ó", "O")
            .replace("Á", "A").replace("Í", "I").replace("Ú", "U")
            .replace("Ã", "A").replace("Â", "A").replace("Õ", "O"))


def _classify_row_geracao(row: pd.Series) -> str | None:
    """
    Classifica linha do dataset de geracao/fator_capacidade.
    Usa nom_tipousina (ex: HIDROELÉTRICA, Eólica, Solar) e combustivel para biomassa.
    Normaliza acentos antes de comparar.
    """
    tipo_raw = str(row.get("nom_tipousina", row.get("id_tipousina", ""))).strip()
    tipo = _normalize_tipo(tipo_raw)
    comb = str(row.get("nom_tipocombustivel", row.get("nom_combustivel", ""))).strip().lower()

    if "HIDRO" in tipo or tipo in ("CGH", "UHE", "PCH", "CGHU"):
        return "hidreletrica"
    if "EOLI" in tipo or tipo == "EOL":
        return "eolica"
    if "FOTOV" in tipo or "SOLAR" in tipo or tipo == "UFV":
        return "solar"
    if "NUCLEAR" in tipo or tipo in ("UNE", "UTN"):
        return "nuclear"
    if "TERM" in tipo or tipo == "UTE":
        if any(kw in comb for kw in _BIOMASSA_COMBUSTIVEIS):
            return "biomassa"
        return "termoeletrica"
    return None


def _aggregate_generation(df: pd.DataFrame) -> dict[str, float]:
    """
    Agrega geracao total (TWh) por subsetor a partir de dados horarios ONS.

    val_geracao esta em MWmed (MWh por hora de integracao).
    Soma total = energia total em MWh para o mes.
    """
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    ger_col = next(
        (c for c in df.columns if c == "val_geracao" or "geracao" in c),
        None,
    )
    if ger_col is None:
        return {}

    df[ger_col] = pd.to_numeric(df[ger_col], errors="coerce").fillna(0)
    df["_subsetor"] = df.apply(_classify_row_geracao, axis=1)
    grouped = df.dropna(subset=["_subsetor"]).groupby("_subsetor")[ger_col].sum()

    result: dict[str, float] = {}
    for subsetor, total_mwh in grouped.items():
        # val_geracao e MWmed/hora; somado sobre todas as horas do mes = MWh total
        # Dividir por 1.000.000 para obter TWh
        result[subsetor] = round(float(total_mwh) / 1_000_000, 2)

    return result


def _fallback_generation() -> dict[str, float]:
    """Valores de geracao mensal de referencia (ONS/EPE media recente)."""
    return {
        "hidreletrica":  34.2,
        "eolica":         8.7,
        "solar":          5.1,
        "termoeletrica": 12.4,
        "biomassa":       3.2,
        "nuclear":        1.35,
    }


# ── Fator de Capacidade ───────────────────────────────────────────────────────

def fetch_capacity_factors(year: int | None = None, month: int | None = None) -> dict[str, float]:
    """
    Retorna fator de capacidade (%) por subsetor para o mes mais recente.

    Fonte: ONS fator-capacidade-2.
    """
    today = date.today()
    if year is None:
        year = today.year
    if month is None:
        if today.day < 15:
            month = today.month - 1 if today.month > 1 else 12
            year = today.year if today.month > 1 else today.year - 1
        else:
            month = today.month

    cache_key = f"ons_fatorcap_{year}_{month:02d}"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached

    df = _fetch_fatorcap_csv(year, month)
    if df is None:
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        df = _fetch_fatorcap_csv(prev_year, prev_month)

    if df is None:
        return _fallback_capacity_factors()

    result = _aggregate_cf(df)
    if result:
        cache.save_json(cache_key, result)
    return result or _fallback_capacity_factors()


def _fetch_fatorcap_csv(year: int, month: int) -> pd.DataFrame | None:
    """Baixa CSV de fator de capacidade para um ano/mes."""
    dataset = ONS_DATASETS.get("fator_capacidade", {})
    template = dataset.get("direct_url_template", "")
    if not template:
        return None

    # Tentar Parquet direto
    try:
        url_parquet = (
            f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            f"fator_capacidade_2_di/FATOR_CAPACIDADE-2_{year}_{month:02d}.parquet"
        )
        df = _download_parquet(url_parquet)
        if df is not None and not df.empty:
            return df
    except Exception:
        pass

    # Tentar CSV direto
    try:
        url = template.format(year=year, month=month)
        df = api_client._download_ons_csv(url, ";")
        if df is not None and not df.empty:
            return df
    except Exception:
        pass

    # Fallback CKAN
    package_id = dataset.get("package_id", "fator-capacidade-2")
    try:
        resp = requests.get(
            "https://dados.ons.org.br/api/3/action/package_show",
            params={"id": package_id},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None
        resources = resp.json().get("result", {}).get("resources", [])
        for r in reversed(resources):
            url = r.get("url", "")
            if url.endswith(".parquet"):
                df = _download_parquet(url)
                if df is not None and not df.empty:
                    return df
            elif url.endswith(".csv"):
                df = api_client._download_ons_csv(url, ";")
                if df is not None:
                    return df
    except Exception:
        pass
    return None


def _aggregate_cf(df: pd.DataFrame) -> dict[str, float]:
    """Calcula fator de capacidade medio por subsetor."""
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()

    fc_col = next(
        (c for c in df.columns if "fatorcapacidade" in c or "fator_capacidade" in c
         or ("fator" in c and "capacidade" in c)),
        None,
    )
    if fc_col is None:
        fc_col = next((c for c in df.columns if "fator" in c), None)
    if fc_col is None:
        return {}

    df[fc_col] = pd.to_numeric(df[fc_col], errors="coerce").fillna(0)
    df["_subsetor"] = df.apply(_classify_row_geracao, axis=1)
    grouped = df.dropna(subset=["_subsetor"]).groupby("_subsetor")[fc_col].mean()

    result: dict[str, float] = {}
    for subsetor, fc in grouped.items():
        # ONS reporta 0-1 ou 0-100; normalizar para 0-100
        if fc <= 1.0:
            fc = fc * 100
        result[subsetor] = round(fc, 1)

    return result


def _fallback_capacity_factors() -> dict[str, float]:
    """Fatores de capacidade de referencia (% medios recentes)."""
    return {
        "hidreletrica":  55.0,
        "eolica":         38.2,
        "solar":          22.5,
        "termoeletrica":  40.0,
        "biomassa":       55.0,
        "nuclear":         92.0,
    }


# ── GSF ──────────────────────────────────────────────────────────────────────

def fetch_gsf() -> float:
    """
    Calcula GSF (Geracao de Safra de Energia) atual.

    GSF = ENA verificada / ENA garantia fisica (% MLT)
    Usa dados ENA ja disponiveis no api_client.
    Retorna valor entre 0 e 1 (ex: 0.921 = 92,1%).
    """
    cache_key = "ons_gsf_latest"
    cached = cache.load_json(cache_key)
    if cached is not None and isinstance(cached, dict):
        return cached.get("gsf", 0.921)

    try:
        from src.data import data_loader
        ena_df = data_loader.get_ena_timeseries(days=30)
        if ena_df.empty or "ena_pct_mlt" not in ena_df.columns:
            return 0.921

        # GSF ≈ média da ENA% nos últimos 30 dias / 100
        recent = ena_df["ena_pct_mlt"].tail(30)
        gsf = float(recent.mean()) / 100.0
        gsf = max(0.1, min(1.5, gsf))  # clamp a valores razoaveis

        cache.save_json(cache_key, {"gsf": gsf})
        return gsf
    except Exception:
        return 0.921


# ── Vertimento ───────────────────────────────────────────────────────────────

def fetch_vertimento_pct() -> float | None:
    """
    Calcula vertimento como % da geracao hidraulica total.

    Fonte: ONS energia-vertida-turbinavel (Parquet mensal).
    Metrica: sum(val_energiavertida) / sum(val_geracao) * 100

    Retorna percentual (ex: 8.3 = 8,3%).
    """
    cache_key = f"ons_vertimento_{date.today().strftime('%Y_%m')}"
    cached = cache.load_json(cache_key)
    if cached is not None:
        return cached.get("pct")

    today = date.today()
    # Usar mes anterior se menos de 15 dias passaram
    if today.day < 15:
        month = today.month - 1 if today.month > 1 else 12
        year = today.year if today.month > 1 else today.year - 1
    else:
        month, year = today.month, today.year

    df = _fetch_vert_file(year, month)
    if df is None:
        prev_month = month - 1 if month > 1 else 12
        prev_year = year if month > 1 else year - 1
        df = _fetch_vert_file(prev_year, prev_month)

    if df is None:
        return None

    try:
        df.columns = df.columns.str.strip().str.lower()
        vert_col = next((c for c in df.columns if "energiavertida" in c and "turbinavel" not in c), None)
        ger_col = next((c for c in df.columns if c == "val_geracao"), None)
        if vert_col is None or ger_col is None:
            return None

        total_vert = pd.to_numeric(df[vert_col], errors="coerce").sum()
        total_ger = pd.to_numeric(df[ger_col], errors="coerce").sum()
        if total_ger <= 0:
            return None

        pct = float(total_vert / total_ger * 100)
        pct = round(max(0.0, min(100.0, pct)), 1)
        cache.save_json(cache_key, {"pct": pct})
        return pct
    except Exception:
        return None


def _fetch_vert_file(year: int, month: int) -> "pd.DataFrame | None":
    """Baixa Parquet de energia vertida do ONS."""
    try:
        url = (
            f"https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            f"energia_vertida_turbinavel_ho/"
            f"ENERGIA_VERTIDA_TURBINAVEL_{year}_{month:02d}.parquet"
        )
        df = _download_parquet(url)
        if df is not None and not df.empty:
            return df
    except Exception:
        pass

    # Fallback via CKAN
    try:
        resp = requests.get(
            "https://dados.ons.org.br/api/3/action/package_show",
            params={"id": "energia-vertida-turbinavel"},
            timeout=REQUEST_TIMEOUT,
        )
        if resp.status_code != 200:
            return None
        resources = resp.json().get("result", {}).get("resources", [])
        target = f"{year}-{month:02d}"
        matches = [r for r in resources if target in r.get("name", "")]
        candidates = matches if matches else resources
        for r in reversed(candidates):
            url = r.get("url", "")
            if url.endswith(".parquet"):
                df = _download_parquet(url)
                if df is not None and not df.empty:
                    return df
    except Exception:
        pass
    return None


# ── Funcao unificada para subsector_page ─────────────────────────────────────

def get_all_ons_metrics() -> dict:
    """
    Busca todas as metricas ONS de uma vez e retorna dict unificado.
    Usado por subsector_page._fetch_data() para popular os cards operacionais.

    Chaves retornadas (correspondentes a data_key nos operational_cards):
      hydro_capacity, wind_capacity, solar_capacity,
      thermal_capacity, biomass_capacity, nuclear_capacity,
      hydro_generation, wind_generation, solar_generation,
      thermal_generation, biomass_generation, nuclear_generation,
      wind_cf, solar_cf, nuclear_cf,
      gsf (float, ex: 0.921)
    """
    capacity = fetch_installed_capacity()
    generation = fetch_monthly_generation()
    cf = fetch_capacity_factors()
    gsf = fetch_gsf()

    def _fmt(val: float) -> str:
        """Formata numero para exibicao no card (1 casa decimal, virgula BR)."""
        return f"{val:.1f}".replace(".", ",")

    result: dict = {}

    # Capacidade instalada
    for sub, key in [
        ("hidreletrica", "hydro_capacity"),
        ("eolica",       "wind_capacity"),
        ("solar",        "solar_capacity"),
        ("termoeletrica","thermal_capacity"),
        ("biomassa",     "biomass_capacity"),
        ("nuclear",      "nuclear_capacity"),
    ]:
        if sub in capacity:
            result[key] = _fmt(capacity[sub])

    # Geracao mensal
    for sub, key in [
        ("hidreletrica", "hydro_generation"),
        ("eolica",       "wind_generation"),
        ("solar",        "solar_generation"),
        ("termoeletrica","thermal_generation"),
        ("biomassa",     "biomass_generation"),
        ("nuclear",      "nuclear_generation"),
    ]:
        if sub in generation:
            result[key] = _fmt(generation[sub])

    # Fator de capacidade
    for sub, key in [
        ("eolica",  "wind_cf"),
        ("solar",   "solar_cf"),
        ("nuclear", "nuclear_cf"),
    ]:
        if sub in cf:
            result[key] = _fmt(cf[sub])

    # GSF (hidreletrica)
    result["gsf"] = f"{gsf * 100:.1f}".replace(".", ",")

    return result
