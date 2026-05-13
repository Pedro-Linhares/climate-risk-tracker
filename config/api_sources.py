"""
Configuracao das fontes de dados e APIs.

Fontes testadas e validadas:
- ONS: API CKAN (package_show) + links diretos S3 para CSVs
- Open-Meteo: API REST com parametros lat/lon/periodo
- CCEE: API bloqueada (403) - usar CSV pre-baixado como fallback
- SNIRH: referencia historica apenas
"""

from datetime import date

# ============================================================
# ONS - Operador Nacional do Sistema Eletrico
# Formato: CSV separado por ponto-e-virgula (;)
# Encoding: UTF-8
# ============================================================

ONS_BASE = "https://dados.ons.org.br"
ONS_CKAN_API = f"{ONS_BASE}/api/3/action/package_show"

ONS_DATASETS = {
    "ena": {
        "package_id": "ena-diario-por-bacia",
        "description": "Energia Natural Afluente diaria por bacia",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "ena_bacia_di/ENA_DIARIO_BACIAS_{year}.csv"
        ),
        "separator": ";",
        "key_columns": [
            "nom_bacia", "ena_data", "ena_bruta_bacia_mwmed",
            "ena_bruta_bacia_percentualmlt", "ena_armazenavel_bacia_mwmed",
            "ena_armazenavel_bacia_percentualmlt",
        ],
    },
    "ear": {
        "package_id": "ear-diario-por-subsistema",
        "description": "Energia Armazenada nos Reservatorios",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "ear_subsistema_di/EAR_DIARIO_SUBSISTEMA_{year}.csv"
        ),
        "separator": ";",
        "key_columns": [
            "ear_data", "nom_subsistema", "ear_max_subsistema_mwmes",
            "ear_verif_subsistema_mwmes", "ear_verif_subsistema_percentual",
        ],
    },
    "disponibilidade": {
        "package_id": "disponibilidade-usina",
        "description": "Disponibilidade de usinas por hora",
        "direct_url_template": None,  # Precisa consultar CKAN para URL atual
        "separator": ";",
        "key_columns": [
            "din_instante", "nom_usina", "val_dispoperacional",
            "val_geracaoprogramada", "id_tipousina",
        ],
    },
    "vertimento": {
        "package_id": "dados-hidrologicos-vertimento",
        "description": "Vertimento em usinas hidreletricas",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "dados_hidrologicos_vertimento/VERTIMENTO_{year}.csv"
        ),
        "separator": ";",
        "key_columns": [
            "din_instante", "nom_usina", "val_vertimento",
        ],
    },
    "geracao": {
        "package_id": "geracao-usina-2",
        "description": "Geracao por usina (horaria)",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "geracao_usina_2_ho/GERACAO_USINA-2_{year}_{month:02d}.csv"
        ),
        "separator": ";",
        "key_columns": [
            "din_instante", "nom_usina", "val_geracao", "id_tipousina",
        ],
    },
    "capacidade_geracao": {
        "package_id": "capacidade-geracao",
        "description": "Capacidade instalada por usina (GW)",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "capacidade-geracao/CAPACIDADE_GERACAO.xlsx"
        ),
        "separator": ";",
        "key_columns": [
            "id_tipousina", "nom_tipousina", "val_potenciainstalada",
        ],
    },
    "fator_capacidade": {
        "package_id": "fator-capacidade-2",
        "description": "Fator de capacidade por usina (mensal)",
        "direct_url_template": (
            "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/"
            "fator_capacidade_2_di/FATOR_CAPACIDADE-2_{year}_{month:02d}.csv"
        ),
        "separator": ";",
        "key_columns": [
            "din_instante", "id_tipousina", "nom_tipousina", "val_fatorcapacidade",
        ],
    },
}

# ============================================================
# OPEN-METEO - Dados climaticos historicos
# Formato: JSON
# Documentacao: https://open-meteo.com/en/docs/historical-weather-api
# ============================================================

OPEN_METEO = {
    "base_url": "https://archive-api.open-meteo.com/v1/archive",
    "variables": [
        "precipitation_sum",
        "temperature_2m_mean",
        "temperature_2m_max",
        "temperature_2m_min",
        "wind_speed_10m_max",
        "shortwave_radiation_sum",
        "relative_humidity_2m_mean",
        "cloud_cover_mean",
        "et0_fao_evapotranspiration",
    ],
    # Localizacoes de referencia para bacias hidrograficas
    "locations": {
        "sudeste": {"latitude": -21.5, "longitude": -45.0, "name": "Bacia Sudeste (Grande/Paranaiba)"},
        "sul": {"latitude": -26.5, "longitude": -51.0, "name": "Bacia Sul (Iguacu/Uruguai)"},
        "nordeste": {"latitude": -9.5, "longitude": -38.0, "name": "Bacia Nordeste (Sao Francisco)"},
        "norte": {"latitude": -3.5, "longitude": -52.0, "name": "Bacia Norte (Tocantins/Amazonas)"},
    },
    "default_period_days": 365,
}

# ============================================================
# CCEE - Camara de Comercializacao de Energia Eletrica
# Status: API bloqueada (HTTP 403). Usar CSV pre-baixado.
# ============================================================

CCEE = {
    "base_url": "https://www.ccee.org.br",
    "status": "blocked",  # API retorna 403
    "fallback": "data/cache/pld_historico.csv",
    "description": "PLD - Preco de Liquidacao das Diferencas",
}

# ============================================================
# SNIRH - Sistema Nacional de Informacoes sobre Recursos Hidricos
# Status: Referencia historica (dados consolidados, nao real-time)
# ============================================================

SNIRH = {
    "base_url": "https://www.snirh.gov.br/hidroweb",
    "status": "historical_only",
    "description": "Vazao e precipitacao historicas por estacao",
}

# ============================================================
# RSS FEEDS - Noticias do setor energetico
# ============================================================

RSS_FEEDS = [
    {
        "name": "Canal Energia",
        "url": "https://www.canalenergia.com.br/feed",
        "category": "energia",
    },
    {
        "name": "InfoMoney",
        "url": "https://www.infomoney.com.br/feed/",
        "category": "mercado",
    },
    {
        "name": "G1 Economia",
        "url": "https://g1.globo.com/rss/g1/economia/",
        "category": "economia",
    },
    {
        "name": "Agencia Brasil",
        "url": "https://agenciabrasil.ebc.gov.br/rss/ultimasnoticias/feed.xml",
        "category": "geral",
    },
]

# Palavras-chave gerais de energia (fallback quando nenhum artigo especifico e encontrado)
ENERGY_KEYWORDS_FALLBACK = [
    "energia", "eletric", "eletrica", "setor eletrico", "ons ", "aneel",
    "pld", "usina", "geracao", "geração", "renovavel", "renovável",
    "hidro", "eolica", "solar", "termica", "biomassa", "nuclear",
    "mwh", "gwh", "twh", "megawatt",
]

# ============================================================
# CONFIGURACOES GERAIS
# ============================================================

CACHE_EXPIRY_HOURS = 6
CURRENT_YEAR = date.today().year
REQUEST_TIMEOUT = 30  # segundos
