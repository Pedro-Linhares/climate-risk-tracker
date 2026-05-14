"""
Configuracao do dashboard por subsetor/segmento.

Define quais variaveis, graficos e insights aparecem em cada quadrante
da pagina de analise. O layout e fixo; o conteudo muda por segmento.

Estrutura por subsetor:
- operational_cards: 4 metricas operacionais/comerciais (quadrante sup. esq.)
- main_risk_charts: 2 graficos de risco climatico principal (sup. centro + dir.)
- secondary_risk_cards: 4 cards de risco complementar (inf. centro)
- climate_summary: resumo executivo de sensibilidade climatica (inf. esq.)
- news_keywords: palavras-chave para filtrar noticias (inf. dir.)
- alert_rules: regras para geracao automatica de alertas
"""

DASHBOARD_CONFIG = {
    # ================================================================
    # HIDRELETRICA
    # ================================================================
    "hidreletrica": {
        "title": "Hidreletrica",
        "icon": "\U0001F4A7",
        "accent_color": "#4FC3F7",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "hydro_capacity",
                "fallback_value": "109,5",
                "fallback_variation": "0,00%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "hydro_generation",
                "fallback_value": "34,2",
                "fallback_variation": "\u25BC 2,35%",
            },
            {
                "id": "nivel_reserv",
                "label": "Nivel dos Reservatorios",
                "icon": "\U0001F4A7",
                "unit": "%",
                "data_key": "ear_pct",
                "fallback_value": "68,4",
                "fallback_variation": "\u25BC 5,12 p.p.",
            },
            {
                "id": "gsf",
                "label": "GSF",
                "icon": "\U0001F4A7",
                "unit": "%",
                "data_key": "gsf",
                "fallback_value": "92,1",
                "fallback_variation": "\u25BC 3,21 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao",
                "title": "Precipitacao",
                "subtitle": "Anomalia (%) \u2022 Acumulado 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#4FC3F7",
                "days": 180,
            },
            {
                "id": "afluencia_ena",
                "title": "Afluencia / ENA",
                "subtitle": "% da MLT \u2022 Mensal",
                "data_source": "ena",
                "chart_type": "bar_with_line",
                "color": "#F5A623",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "vazao_natural",
                "label": "Vazao Natural",
                "sublabel": "m\u00B3/s (media 7 dias)",
                "data_key": "ena_mwmed",
                "fallback_value": "15.842",
                "fallback_variation": "\u25BC 14,6%",
                "variation_label": "vs media historica",
            },
            {
                "id": "vertimento",
                "label": "Vertimento",
                "sublabel": "% da capacidade vertida",
                "data_key": "vertimento_pct",
                "fallback_value": "8,3%",
                "fallback_variation": "\u25B2 21,3%",
                "variation_label": "vs media historica",
            },
            {
                "id": "temperatura",
                "label": "Temperatura",
                "sublabel": "\u00B0C (media 7 dias)",
                "data_key": "temperature",
                "fallback_value": "27,6",
                "fallback_variation": "\u25B2 1,8 \u00B0C",
                "variation_label": "vs media historica",
            },
            {
                "id": "sazonalidade",
                "label": "Sazonalidade das Chuvas",
                "sublabel": "Indice (0 a 1)",
                "data_key": "seasonality",
                "fallback_value": "0,42",
                "fallback_variation": "\u25BC 8,7%",
                "variation_label": "vs media historica",
            },
        ],

        "climate_summary": {
            "exposure_level": "Alta",
            "insights": [
                "Chuvas abaixo da media nas principais bacias reduzem a afluencia e pressionam a geracao.",
                "Reservatorios em queda aumentam o risco de restricao operativa no periodo seco.",
                "Temperaturas acima da media elevam a evaporacao e a demanda por energia.",
            ],
        },

        "news_keywords": ["hidreletrica", "reservatorio", "ENA", "EAR", "chuva", "seca", "ONS", "nivel reserv"],

        "alert_rules": [
            {"metric": "ear_pct", "threshold_low": 40, "threshold_mid": 55, "label": "Nivel dos reservatorios"},
            {"metric": "ena_pct_mlt", "threshold_low": 70, "threshold_mid": 90, "label": "Afluencia (ENA)"},
            {"metric": "precipitation_anomaly", "threshold_low": -20, "threshold_mid": -10, "label": "Precipitacao"},
        ],
    },

    # ================================================================
    # EOLICA
    # ================================================================
    "eolica": {
        "title": "Eolica",
        "icon": "\U0001F32C\uFE0F",
        "accent_color": "#26C6DA",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "wind_capacity",
                "fallback_value": "30,2",
                "fallback_variation": "\u25B2 2,1%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "wind_generation",
                "fallback_value": "8,7",
                "fallback_variation": "\u25B2 5,4%",
            },
            {
                "id": "fator_capacidade",
                "label": "Fator de Capacidade",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "wind_cf",
                "fallback_value": "38,2",
                "fallback_variation": "\u25B2 1,8 p.p.",
            },
            {
                "id": "curtailment",
                "label": "Curtailment",
                "icon": "\u26A0",
                "unit": "%",
                "data_key": "wind_curtailment",
                "fallback_value": "3,1",
                "fallback_variation": "\u25BC 0,5 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "velocidade_vento",
                "title": "Velocidade do Vento",
                "subtitle": "m/s \u2022 Media diaria \u2022 Nordeste",
                "data_source": "weather",
                "weather_var": "wind_speed_10m_max",
                "location": "nordeste",
                "chart_type": "line_with_mean",
                "color": "#26C6DA",
                "days": 180,
            },
            {
                "id": "variabilidade_vento",
                "title": "Variabilidade / Eventos Extremos",
                "subtitle": "Desvio-padrao movel 7d \u2022 m/s",
                "data_source": "weather",
                "weather_var": "wind_speed_10m_max",
                "location": "nordeste",
                "chart_type": "volatility",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "rajada_max",
                "label": "Rajada Maxima",
                "sublabel": "m/s (max 7 dias)",
                "data_key": "wind_gust",
                "fallback_value": "18,4",
                "fallback_variation": "\u25B2 12%",
                "variation_label": "vs media",
            },
            {
                "id": "direcao_vento",
                "label": "Direcao Predominante",
                "sublabel": "graus (media 7 dias)",
                "data_key": "wind_dir",
                "fallback_value": "SE",
                "fallback_variation": "Estavel",
                "variation_label": "",
            },
            {
                "id": "umidade",
                "label": "Umidade Relativa",
                "sublabel": "% (media 7 dias)",
                "data_key": "humidity",
                "fallback_value": "72%",
                "fallback_variation": "\u25B2 3%",
                "variation_label": "vs media",
            },
            {
                "id": "temp_nordeste",
                "label": "Temperatura",
                "sublabel": "\u00B0C (media 7 dias)",
                "data_key": "temperature",
                "fallback_value": "28,3",
                "fallback_variation": "\u25B2 1,2 \u00B0C",
                "variation_label": "vs media",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Ventos dentro da faixa operacional no Nordeste, com leve alta na variabilidade.",
                "Sazonalidade favoravel para o periodo; fator de capacidade acima da media.",
                "Monitorar eventos de rajada extrema que podem causar desligamentos preventivos.",
            ],
        },

        "news_keywords": ["eolica", "vento", "parque eolico", "turbina", "Nordeste", "PROINFA"],

        "alert_rules": [
            {"metric": "wind_speed", "threshold_low": 3, "threshold_mid": 5, "label": "Velocidade do vento"},
            {"metric": "wind_gust", "threshold_high": 25, "label": "Rajada extrema"},
        ],
    },

    # ================================================================
    # SOLAR
    # ================================================================
    "solar": {
        "title": "Solar",
        "icon": "\u2600\uFE0F",
        "accent_color": "#FFCA28",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "solar_capacity",
                "fallback_value": "42,8",
                "fallback_variation": "\u25B2 8,5%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "solar_generation",
                "fallback_value": "5,1",
                "fallback_variation": "\u25BC 3,2%",
            },
            {
                "id": "fator_capacidade",
                "label": "Fator de Capacidade",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "solar_cf",
                "fallback_value": "22,5",
                "fallback_variation": "\u25BC 1,3 p.p.",
            },
            {
                "id": "performance_ratio",
                "label": "Performance Ratio",
                "icon": "\u2600\uFE0F",
                "unit": "%",
                "data_key": "solar_pr",
                "fallback_value": "81,2",
                "fallback_variation": "\u25BC 0,8 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "irradiacao",
                "title": "Irradiacao Solar",
                "subtitle": "kWh/m\u00B2/dia \u2022 Diaria \u2022 Nordeste",
                "data_source": "weather",
                "weather_var": "shortwave_radiation_sum",
                "location": "nordeste",
                "chart_type": "line_with_mean",
                "color": "#FFCA28",
                "days": 180,
                "transform": "div_3.6",
            },
            {
                "id": "temperatura_painel",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C \u2022 Media diaria \u2022 Nordeste",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "nordeste",
                "chart_type": "line_with_mean",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "nebulosidade",
                "label": "Nebulosidade",
                "sublabel": "% (estimativa 7 dias)",
                "data_key": "cloud_cover",
                "fallback_value": "35%",
                "fallback_variation": "\u25B2 15%",
                "variation_label": "vs media",
            },
            {
                "id": "umidade_solar",
                "label": "Umidade Relativa",
                "sublabel": "% (media 7 dias)",
                "data_key": "humidity",
                "fallback_value": "58%",
                "fallback_variation": "\u25BC 3%",
                "variation_label": "vs media",
            },
            {
                "id": "degradacao",
                "label": "Degradacao Anual",
                "sublabel": "% perda/ano (estimativa)",
                "data_key": "degradation",
                "fallback_value": "0,5%",
                "fallback_variation": "Estavel",
                "variation_label": "",
            },
            {
                "id": "soiling",
                "label": "Soiling / Sujidade",
                "sublabel": "% perda (estimativa)",
                "data_key": "soiling",
                "fallback_value": "2,1%",
                "fallback_variation": "\u25B2 0,3%",
                "variation_label": "vs periodo anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Irradiacao dentro da media para o periodo, com leve reducao por nebulosidade.",
                "Temperaturas acima de 35\u00B0C reduzem eficiencia dos paineis (coef. termico).",
                "Periodo chuvoso pode impactar soiling e performance ratio temporariamente.",
            ],
        },

        "news_keywords": ["solar", "fotovoltaica", "irradiacao", "painel solar", "GD", "geracao distribuida"],

        "alert_rules": [
            {"metric": "irradiation", "threshold_low": 3.5, "threshold_mid": 4.5, "label": "Irradiacao solar"},
            {"metric": "temperature", "threshold_high": 35, "label": "Temperatura elevada"},
        ],
    },

    # ================================================================
    # TERMOELETRICA
    # ================================================================
    "termoeletrica": {
        "title": "Termoeletrica",
        "icon": "\U0001F525",
        "accent_color": "#FF7043",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "thermal_capacity",
                "fallback_value": "27,3",
                "fallback_variation": "\u2014 0,00%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "thermal_generation",
                "fallback_value": "4,8",
                "fallback_variation": "\u25B2 18,5%",
            },
            {
                "id": "cvu_medio",
                "label": "CVU Medio",
                "icon": "\U0001F4B0",
                "unit": "R$/MWh",
                "data_key": "cvu",
                "fallback_value": "280",
                "fallback_variation": "\u25B2 12,3%",
            },
            {
                "id": "fator_despacho",
                "label": "Fator de Despacho",
                "icon": "\U0001F525",
                "unit": "%",
                "data_key": "dispatch_factor",
                "fallback_value": "45,2",
                "fallback_variation": "\u25B2 8,7 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "temperatura_amb",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C \u2022 Media diaria \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "sudeste",
                "chart_type": "line_with_mean",
                "color": "#FF7043",
                "days": 180,
            },
            {
                "id": "disponibilidade_agua",
                "title": "Disponibilidade Hidrica",
                "subtitle": "Precipitacao acumulada \u2022 mm \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "cumulative",
                "color": "#4FC3F7",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "heat_rate",
                "label": "Heat Rate",
                "sublabel": "BTU/kWh (media)",
                "data_key": "heat_rate",
                "fallback_value": "8.420",
                "fallback_variation": "\u25B2 2,1%",
                "variation_label": "vs baseline",
            },
            {
                "id": "preco_gas",
                "label": "Preco Gas Natural",
                "sublabel": "US$/MMBtu",
                "data_key": "gas_price",
                "fallback_value": "12,80",
                "fallback_variation": "\u25B2 8,3%",
                "variation_label": "vs mes anterior",
            },
            {
                "id": "emissoes",
                "label": "Emissoes CO\u2082",
                "sublabel": "tCO\u2082/MWh",
                "data_key": "co2_emission",
                "fallback_value": "0,45",
                "fallback_variation": "Estavel",
                "variation_label": "",
            },
            {
                "id": "eficiencia",
                "label": "Eficiencia Termica",
                "sublabel": "% (media mensal)",
                "data_key": "thermal_eff",
                "fallback_value": "38,5%",
                "fallback_variation": "\u25BC 1,2 p.p.",
                "variation_label": "vs media",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media-Alta",
            "insights": [
                "Temperaturas elevadas reduzem eficiencia termica e aumentam consumo de agua de resfriamento.",
                "Maior despacho termico em periodos de baixa hidraulicidade eleva custos e emissoes.",
                "Risco de transicao energetica: preco de carbono pode impactar margem de usinas a gas/carvao.",
            ],
        },

        "news_keywords": ["termoeletrica", "termica", "gas natural", "carvao", "despacho", "CVU", "PLD"],

        "alert_rules": [
            {"metric": "temperature", "threshold_high": 35, "label": "Temperatura elevada"},
            {"metric": "dispatch_factor", "threshold_high": 60, "label": "Despacho termico elevado"},
        ],
    },

    # ================================================================
    # BIOMASSA
    # ================================================================
    "biomassa": {
        "title": "Biomassa",
        "icon": "\U0001F33F",
        "accent_color": "#66BB6A",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "bio_capacity",
                "fallback_value": "16,8",
                "fallback_variation": "\u25B2 1,2%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "bio_generation",
                "fallback_value": "3,2",
                "fallback_variation": "\u25BC 5,8%",
            },
            {
                "id": "disp_biomassa",
                "label": "Disp. Biomassa",
                "icon": "\U0001F33F",
                "unit": "%",
                "data_key": "biomass_avail",
                "fallback_value": "82",
                "fallback_variation": "\u25BC 2,0%",
            },
            {
                "id": "safra_status",
                "label": "Status Safra Cana",
                "icon": "\U0001F33E",
                "unit": "",
                "data_key": "safra_status",
                "fallback_value": "Normal",
                "fallback_variation": "Em andamento",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao_bio",
                "title": "Precipitacao",
                "subtitle": "mm/dia \u2022 Diaria \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "line_with_mean",
                "color": "#66BB6A",
                "days": 180,
            },
            {
                "id": "temperatura_bio",
                "title": "Temperatura / Risco Queimadas",
                "subtitle": "\u00B0C max \u2022 Diaria \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#FF7043",
                "threshold": 35,
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "umidade_bio",
                "label": "Umidade do Bagaco",
                "sublabel": "% (estimativa)",
                "data_key": "bagasse_moisture",
                "fallback_value": "50%",
                "fallback_variation": "\u25B2 2%",
                "variation_label": "vs media",
            },
            {
                "id": "queimadas",
                "label": "Focos de Queimada",
                "sublabel": "# (acumulado 30d)",
                "data_key": "fire_spots",
                "fallback_value": "342",
                "fallback_variation": "\u25B2 45%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "stress_hidrico",
                "label": "Stress Hidrico",
                "sublabel": "Indice (0-1)",
                "data_key": "water_stress",
                "fallback_value": "0,65",
                "fallback_variation": "\u25B2 12%",
                "variation_label": "vs media",
            },
            {
                "id": "efic_caldeira",
                "label": "Eficiencia Caldeira",
                "sublabel": "% (media mensal)",
                "data_key": "boiler_eff",
                "fallback_value": "67%",
                "fallback_variation": "\u25BC 1,5%",
                "variation_label": "vs referencia",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Safra de cana-de-acucar em andamento; disponibilidade de bagaco dentro do esperado.",
                "Risco de seca prolongada pode afetar produtividade agricola e suprimento de biomassa.",
                "Focos de queimada acima da media historica; monitorar impacto logistico.",
            ],
        },

        "news_keywords": ["biomassa", "bagaco", "cana", "safra", "cogeracao", "queimada"],

        "alert_rules": [
            {"metric": "fire_spots", "threshold_high": 500, "label": "Queimadas elevadas"},
            {"metric": "biomass_avail", "threshold_low": 60, "threshold_mid": 75, "label": "Disponibilidade biomassa"},
        ],
    },

    # ================================================================
    # NUCLEAR
    # ================================================================
    "nuclear": {
        "title": "Nuclear",
        "icon": "\u2622\uFE0F",
        "accent_color": "#AB47BC",

        "operational_cards": [
            {
                "id": "cap_instalada",
                "label": "Capacidade Instalada",
                "icon": "\u26A1",
                "unit": "GW",
                "data_key": "nuclear_capacity",
                "fallback_value": "1,99",
                "fallback_variation": "\u2014 0,00%",
            },
            {
                "id": "geracao_mes",
                "label": "Geracao (Mes)",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "nuclear_generation",
                "fallback_value": "1,3",
                "fallback_variation": "\u25B2 0,5%",
            },
            {
                "id": "fator_capacidade",
                "label": "Fator de Capacidade",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "nuclear_cf",
                "fallback_value": "92",
                "fallback_variation": "Estavel",
            },
            {
                "id": "prox_parada",
                "label": "Prox. Parada Programada",
                "icon": "\U0001F527",
                "unit": "",
                "data_key": "nuclear_outage",
                "fallback_value": "3 meses",
                "fallback_variation": "Programada",
            },
        ],

        "main_risk_charts": [
            {
                "id": "temp_agua",
                "title": "Temperatura da Agua",
                "subtitle": "\u00B0C \u2022 Agua de resfriamento \u2022 Angra",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#AB47BC",
                "threshold": 32,
                "days": 180,
            },
            {
                "id": "nivel_mar",
                "title": "Risco Costeiro / Nivel do Mar",
                "subtitle": "Anomalia precipitacao \u2022 mm \u2022 Costa RJ",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "line_with_mean",
                "color": "#4FC3F7",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "seguranca_op",
                "label": "Seguranca Operacional",
                "sublabel": "INES (escala 0-7)",
                "data_key": "ines_level",
                "fallback_value": "0",
                "fallback_variation": "Normal",
                "variation_label": "",
            },
            {
                "id": "emissoes_nuc",
                "label": "Emissoes CO\u2082",
                "sublabel": "tCO\u2082/MWh (ciclo vida)",
                "data_key": "nuclear_co2",
                "fallback_value": "0,01",
                "fallback_variation": "Estavel",
                "variation_label": "",
            },
            {
                "id": "custo_comb",
                "label": "Custo Combustivel",
                "sublabel": "US$/lb U\u2083O\u2088",
                "data_key": "uranium_price",
                "fallback_value": "85,2",
                "fallback_variation": "\u25B2 12%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "vento_costa",
                "label": "Vento Costeiro",
                "sublabel": "m/s (max 7 dias)",
                "data_key": "coastal_wind",
                "fallback_value": "8,4",
                "fallback_variation": "Estavel",
                "variation_label": "",
            },
        ],

        "climate_summary": {
            "exposure_level": "Baixa",
            "insights": [
                "Operacao nuclear estavel com alto fator de capacidade e baixa exposicao climatica direta.",
                "Risco costeiro monitorado: elevacao do nivel do mar e ressacas podem afetar Angra a longo prazo.",
                "Temperatura da agua de resfriamento dentro dos limites regulatorios.",
            ],
        },

        "news_keywords": ["nuclear", "Angra", "uranio", "CNEN", "INB", "Eletronuclear"],

        "alert_rules": [
            {"metric": "temperature", "threshold_high": 32, "label": "Temp. agua resfriamento"},
        ],
    },

    # ================================================================
    # TRANSMISSAO — LINHAS AT
    # ================================================================
    "linhas_at": {
        "title": "Linhas de Alta Tensao",
        "icon": "\U0001F50C",
        "accent_color": "#5C6BC0",

        "operational_cards": [
            {
                "id": "disp_ft",
                "label": "Disponibilidade FT",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "disp_ft",
                "fallback_value": "98,6",
                "fallback_variation": "\u25BC 0,4 p.p.",
            },
            {
                "id": "extensao_km",
                "label": "Extensao da Rede",
                "icon": "\U0001F50C",
                "unit": "mil km",
                "data_key": "extensao_km",
                "fallback_value": "184,3",
                "fallback_variation": "\u25B2 1,2%",
            },
            {
                "id": "indisp_forcada",
                "label": "Indisponibilidade Forcada",
                "icon": "\u26A0\uFE0F",
                "unit": "h",
                "data_key": "indisp_forcada",
                "fallback_value": "312",
                "fallback_variation": "\u25B2 8,3%",
            },
            {
                "id": "parcela_variavel",
                "label": "Parcela Variavel",
                "icon": "\U0001F4B0",
                "unit": "%RAP",
                "data_key": "parcela_variavel",
                "fallback_value": "1,8",
                "fallback_variation": "\u25B2 0,3 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "vento_temp",
                "title": "Ventos / Tempestades",
                "subtitle": "m/s \u2022 Rajada maxima diaria \u2022 Nordeste",
                "data_source": "weather",
                "weather_var": "wind_speed_10m_max",
                "location": "nordeste",
                "chart_type": "line_with_threshold",
                "color": "#5C6BC0",
                "threshold": 25,
                "days": 180,
            },
            {
                "id": "precipitacao_linhas",
                "title": "Chuva Extrema / Alagamento",
                "subtitle": "Anomalia (%) \u2022 Acumulado 30 dias \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#29B6F6",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "raios_descargas",
                "label": "Descargas Atmosfericas",
                "sublabel": "eventos (30d estimado)",
                "data_key": "lightning_events",
                "fallback_value": "1.240",
                "fallback_variation": "\u25B2 18%",
                "variation_label": "vs media historica",
            },
            {
                "id": "chuva_extrema",
                "label": "Dias com Chuva Extrema",
                "sublabel": "> 50 mm/dia (30d)",
                "data_key": "heavy_rain_days",
                "fallback_value": "7",
                "fallback_variation": "\u25B2 40%",
                "variation_label": "vs media historica",
            },
            {
                "id": "temperatura_max_linhas",
                "label": "Temperatura Maxima",
                "sublabel": "\u00B0C (media 7 dias)",
                "data_key": "temp_max_7d",
                "fallback_value": "36,2",
                "fallback_variation": "\u25B2 2,1\u00B0C",
                "variation_label": "vs media historica",
            },
            {
                "id": "restricoes_op",
                "label": "Restricoes Operativas",
                "sublabel": "# eventos (30d)",
                "data_key": "op_restrictions",
                "fallback_value": "14",
                "fallback_variation": "\u25B2 27%",
                "variation_label": "vs mes anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Eventos de vento extremo e descargas atmosfericas sao os principais vetores de desligamento forçado em linhas AT.",
                "Chuvas intensas aumentam risco de inundacao em subestacoes e corredores de linha proximos a rios.",
                "Temperaturas elevadas aumentam a resistividade dos cabos e podem causar sobreaquecimento.",
            ],
        },

        "news_keywords": ["transmissao", "linha de transmissao", "ONS", "desligamento", "ANEEL", "RAP", "tempestade"],

        "alert_rules": [
            {"metric": "wind_speed", "threshold_high": 25, "label": "Vento critico em linhas"},
            {"metric": "temperature", "threshold_high": 38, "label": "Temperatura elevada"},
        ],
    },

    # ================================================================
    # TRANSMISSAO — SUBESTACOES
    # ================================================================
    "subestacoes": {
        "title": "Subestacoes",
        "icon": "\U0001F3ED",
        "accent_color": "#7986CB",

        "operational_cards": [
            {
                "id": "mva_total",
                "label": "Capacidade Total",
                "icon": "\u26A1",
                "unit": "mil MVA",
                "data_key": "mva_total",
                "fallback_value": "624",
                "fallback_variation": "\u25B2 2,4%",
            },
            {
                "id": "disp_se",
                "label": "Disponibilidade SE",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "disp_se",
                "fallback_value": "99,1",
                "fallback_variation": "\u25BC 0,2 p.p.",
            },
            {
                "id": "indisp_forcada_se",
                "label": "Indisponibilidade Forcada",
                "icon": "\u26A0\uFE0F",
                "unit": "h",
                "data_key": "indisp_se",
                "fallback_value": "87",
                "fallback_variation": "\u25B2 5,1%",
            },
            {
                "id": "risco_alagamento",
                "label": "SEs em Zona de Risco",
                "icon": "\U0001F30A",
                "unit": "%",
                "data_key": "se_flood_risk",
                "fallback_value": "12,4",
                "fallback_variation": "Monitorado",
            },
        ],

        "main_risk_charts": [
            {
                "id": "chuva_se",
                "title": "Precipitacao / Risco Alagamento",
                "subtitle": "Anomalia (%) \u2022 Acumulado 30 dias \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#7986CB",
                "days": 180,
            },
            {
                "id": "temperatura_se",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C max \u2022 Diaria \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#FF7043",
                "threshold": 40,
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "descargas_se",
                "label": "Descargas Atmosfericas",
                "sublabel": "eventos proximos (30d)",
                "data_key": "lightning_se",
                "fallback_value": "842",
                "fallback_variation": "\u25B2 22%",
                "variation_label": "vs media historica",
            },
            {
                "id": "umidade_se",
                "label": "Umidade Relativa",
                "sublabel": "% (media 7 dias)",
                "data_key": "humidity_7d",
                "fallback_value": "68",
                "fallback_variation": "\u25B2 3%",
                "variation_label": "vs media",
            },
            {
                "id": "vento_se",
                "label": "Rajada Maxima",
                "sublabel": "m/s (max 7 dias)",
                "data_key": "wind_gust_7d",
                "fallback_value": "22,4",
                "fallback_variation": "\u25B2 9%",
                "variation_label": "vs media",
            },
            {
                "id": "queimadas_se",
                "label": "Focos de Queimada",
                "sublabel": "# proximos (30d)",
                "data_key": "fire_se",
                "fallback_value": "186",
                "fallback_variation": "\u25B2 34%",
                "variation_label": "vs ano anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Subestacoes em areas de varzea ou prox. a cursos dagua tem alto risco de alagamento em eventos de chuva extrema.",
                "Temperaturas acima de 40\u00B0C aumentam estresse termico em transformadores e reduzem vida util dos equipamentos.",
                "Descargas atmosfericas sao causa frequente de falhas em equipamentos de protecao e controle.",
            ],
        },

        "news_keywords": ["subestacao", "transformador", "transmissao", "ONS", "ANEEL", "alagamento", "queda de energia"],

        "alert_rules": [
            {"metric": "temperature", "threshold_high": 40, "label": "Temperatura critica equipamentos"},
            {"metric": "precipitation_anomaly", "threshold_low": -25, "label": "Chuva extrema — risco alagamento"},
        ],
    },

    # ================================================================
    # TRANSMISSAO — INTERLIGACOES
    # ================================================================
    "interligacoes": {
        "title": "Interligacoes Regionais",
        "icon": "\U0001F517",
        "accent_color": "#29B6F6",

        "operational_cards": [
            {
                "id": "cap_intercambio",
                "label": "Cap. Intercambio",
                "icon": "\U0001F517",
                "unit": "GW",
                "data_key": "interchange_cap",
                "fallback_value": "23,8",
                "fallback_variation": "Estavel",
            },
            {
                "id": "restricao_escoamento",
                "label": "Restricao Escoamento",
                "icon": "\u26A0\uFE0F",
                "unit": "GW",
                "data_key": "flow_restriction",
                "fallback_value": "3,2",
                "fallback_variation": "\u25B2 12%",
            },
            {
                "id": "gargalos",
                "label": "Gargalos de Conexao",
                "icon": "\U0001F6A7",
                "unit": "#",
                "data_key": "connection_bottlenecks",
                "fallback_value": "7",
                "fallback_variation": "\u25B2 2",
            },
            {
                "id": "cap_remanescente",
                "label": "Cap. Remanescente",
                "icon": "\U0001F4CA",
                "unit": "GW",
                "data_key": "remaining_cap",
                "fallback_value": "8,6",
                "fallback_variation": "\u25BC 15%",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao_inter",
                "title": "Precipitacao Regional",
                "subtitle": "Anomalia (%) \u2022 Acumulado 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#29B6F6",
                "days": 180,
            },
            {
                "id": "temperatura_inter",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C media \u2022 Diaria \u2022 Sudeste",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "sudeste",
                "chart_type": "line_with_mean",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "expansao_renovavel",
                "label": "Expansao Renovavel",
                "sublabel": "GW em fila de acesso",
                "data_key": "renewable_queue",
                "fallback_value": "42,5",
                "fallback_variation": "\u25B2 18%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "novos_projetos",
                "label": "Novos Projetos Conectados",
                "sublabel": "# (ultimos 12 meses)",
                "data_key": "new_connections",
                "fallback_value": "312",
                "fallback_variation": "\u25B2 28%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "rap_revisao",
                "label": "RAP Medio",
                "sublabel": "R$ bi (estimativa SIN)",
                "data_key": "rap_total",
                "fallback_value": "22,4",
                "fallback_variation": "\u25B2 5,2%",
                "variation_label": "vs ciclo anterior",
            },
            {
                "id": "atraso_obras",
                "label": "Obras com Atraso",
                "sublabel": "% do portfolio",
                "data_key": "delayed_works",
                "fallback_value": "18,5",
                "fallback_variation": "\u25B2 3,1 p.p.",
                "variation_label": "vs trimestre anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Restricoes de escoamento crescem com a expansao renovavel, exigindo reforcos na malha de transmissao.",
                "Gargalos de conexao no Nordeste e Centro-Oeste limitam o aproveitamento do potencial eolico e solar.",
                "Eventos climaticos extremos podem afetar multiplas interligacoes simultaneamente, ampliando risco sistemico.",
            ],
        },

        "news_keywords": ["intercambio", "interligacao", "transmissao", "gargalo", "conexao", "fila de acesso", "ONS"],

        "alert_rules": [
            {"metric": "flow_restriction", "threshold_high": 5, "label": "Restricao critica escoamento"},
        ],
    },

    # ================================================================
    # TRANSMISSAO — OBRAS E RAP
    # ================================================================
    "obras_rap": {
        "title": "Obras e RAP",
        "icon": "\U0001F3D7\uFE0F",
        "accent_color": "#26A69A",

        "operational_cards": [
            {
                "id": "rap_total",
                "label": "RAP Total",
                "icon": "\U0001F4B0",
                "unit": "R$ bi",
                "data_key": "rap_total_obras",
                "fallback_value": "22,4",
                "fallback_variation": "\u25B2 5,2%",
            },
            {
                "id": "desagio_leilao",
                "label": "Desagio em Leiloes",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "auction_discount",
                "fallback_value": "31,7",
                "fallback_variation": "\u25B2 2,4 p.p.",
            },
            {
                "id": "capex_previsto",
                "label": "Capex Previsto",
                "icon": "\U0001F3D7\uFE0F",
                "unit": "R$ bi",
                "data_key": "capex_planned",
                "fallback_value": "8,9",
                "fallback_variation": "\u25B2 12%",
            },
            {
                "id": "atrasos_lic",
                "label": "Atrasos Licenciamento",
                "icon": "\U0001F4CB",
                "unit": "meses (media)",
                "data_key": "license_delay",
                "fallback_value": "14,3",
                "fallback_variation": "\u25B2 1,8 meses",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao_obras",
                "title": "Precipitacao / Impacto em Obras",
                "subtitle": "Anomalia (%) \u2022 Chuva acumulada 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#26A69A",
                "days": 180,
            },
            {
                "id": "temperatura_obras",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C media \u2022 Condicoes de campo",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "sudeste",
                "chart_type": "line_with_mean",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "novos_lotes",
                "label": "Novos Lotes Leiloados",
                "sublabel": "# (ultimos 12 meses)",
                "data_key": "new_lots",
                "fallback_value": "42",
                "fallback_variation": "\u25B2 10%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "extensao_obras",
                "label": "Extensao em Obras",
                "sublabel": "km em implantacao",
                "data_key": "km_under_construction",
                "fallback_value": "9.840",
                "fallback_variation": "\u25B2 8%",
                "variation_label": "vs trimestre anterior",
            },
            {
                "id": "obras_atraso",
                "label": "Obras com Atraso",
                "sublabel": "% do portfolio",
                "data_key": "delayed_pct",
                "fallback_value": "18,5",
                "fallback_variation": "\u25B2 3,1 p.p.",
                "variation_label": "vs trimestre anterior",
            },
            {
                "id": "revisao_tarifaria",
                "label": "Proxima Revisao RAP",
                "sublabel": "ciclo ANEEL",
                "data_key": "next_rap_review",
                "fallback_value": "2026",
                "fallback_variation": "Planejada",
                "variation_label": "",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Chuvas excessivas atrasam obras de implantacao e elevam custos de campo, impactando o RAP efetivo.",
                "Desagios elevados em leiloes comprimem margens e aumentam risco de inadimplencia contratual.",
                "Atrasos de licenciamento ambiental sao o principal vetor de risco de execucao no portfolio de obras.",
            ],
        },

        "news_keywords": ["leilao transmissao", "RAP", "ANEEL", "licenciamento", "obras transmissao", "capex"],

        "alert_rules": [
            {"metric": "license_delay", "threshold_high": 18, "label": "Atraso critico licenciamento"},
        ],
    },

    # ================================================================
    # DISTRIBUICAO — QUALIDADE (DEC/FEC)
    # ================================================================
    "qualidade_op": {
        "title": "Qualidade Operacional",
        "icon": "\U0001F4CA",
        "accent_color": "#EF5350",

        "operational_cards": [
            {
                "id": "dec",
                "label": "DEC",
                "icon": "\u23F1",
                "unit": "h/UC",
                "data_key": "dec",
                "fallback_value": "9,8",
                "fallback_variation": "\u25B2 0,6 h",
            },
            {
                "id": "fec",
                "label": "FEC",
                "icon": "\U0001F501",
                "unit": "int/UC",
                "data_key": "fec",
                "fallback_value": "5,2",
                "fallback_variation": "\u25B2 0,4",
            },
            {
                "id": "tmae",
                "label": "TMAE",
                "icon": "\U0001F691",
                "unit": "min",
                "data_key": "tmae",
                "fallback_value": "134",
                "fallback_variation": "\u25B2 12 min",
            },
            {
                "id": "ocorrencias",
                "label": "Ocorrencias Emergenciais",
                "icon": "\u26A0\uFE0F",
                "unit": "#",
                "data_key": "emergency_events",
                "fallback_value": "2.847",
                "fallback_variation": "\u25B2 18%",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao_dist",
                "title": "Precipitacao Intensa",
                "subtitle": "Anomalia (%) \u2022 Principal vetor de interrupcoes",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#EF5350",
                "days": 180,
            },
            {
                "id": "temperatura_demanda",
                "title": "Temperatura / Pressao na Demanda",
                "subtitle": "\u00B0C max \u2022 Ondas de calor elevam DEC/FEC",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#FF7043",
                "threshold": 35,
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "drp",
                "label": "DRP (Tensao Precaria)",
                "sublabel": "% do tempo",
                "data_key": "drp",
                "fallback_value": "2,4",
                "fallback_variation": "\u25B2 0,3 p.p.",
                "variation_label": "vs meta regulatoria",
            },
            {
                "id": "drc",
                "label": "DRC (Tensao Critica)",
                "sublabel": "% do tempo",
                "data_key": "drc",
                "fallback_value": "0,8",
                "fallback_variation": "\u25B2 0,1 p.p.",
                "variation_label": "vs meta regulatoria",
            },
            {
                "id": "compensacoes",
                "label": "Compensacoes Pagas",
                "sublabel": "R$ mi (acum. ano)",
                "data_key": "compensations",
                "fallback_value": "48,6",
                "fallback_variation": "\u25B2 22%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "vento_dist",
                "label": "Vento / Tempestades",
                "sublabel": "m/s (rajada max 7d)",
                "data_key": "wind_dist",
                "fallback_value": "19,8",
                "fallback_variation": "\u25B2 8%",
                "variation_label": "vs media historica",
            },
        ],

        "climate_summary": {
            "exposure_level": "Alta",
            "insights": [
                "Eventos de precipitacao intensa sao a principal causa de DEC elevado, por queda de arvores e alagamentos.",
                "Ondas de calor aumentam a demanda e o estresse termico em transformadores, elevando o FEC.",
                "TMAE alto em areas rurais reflete dificuldade logistica de acesso pos-evento climatico extremo.",
            ],
        },

        "news_keywords": ["distribuidora", "DEC", "FEC", "interrupcao", "blecaute", "ANEEL", "tempestade"],

        "alert_rules": [
            {"metric": "temperature", "threshold_high": 38, "label": "Onda de calor — risco DEC/FEC"},
            {"metric": "precipitation_anomaly", "threshold_low": -25, "label": "Chuva extrema — interrupcoes"},
        ],
    },

    # ================================================================
    # DISTRIBUICAO — PERDAS TECNICAS
    # ================================================================
    "perdas": {
        "title": "Perdas Tecnicas",
        "icon": "\u26A1",
        "accent_color": "#FFA726",

        "operational_cards": [
            {
                "id": "perdas_totais",
                "label": "Perdas Totais",
                "icon": "\U0001F4C9",
                "unit": "%",
                "data_key": "total_losses",
                "fallback_value": "14,2",
                "fallback_variation": "\u25B2 0,8 p.p.",
            },
            {
                "id": "consumo_total",
                "label": "Consumo Total",
                "icon": "\u26A1",
                "unit": "TWh",
                "data_key": "total_consumption",
                "fallback_value": "52,4",
                "fallback_variation": "\u25B2 3,1%",
            },
            {
                "id": "inadimplencia",
                "label": "Inadimplencia",
                "icon": "\U0001F4B8",
                "unit": "%",
                "data_key": "default_rate",
                "fallback_value": "3,8",
                "fallback_variation": "\u25B2 0,4 p.p.",
            },
            {
                "id": "energia_faturada",
                "label": "Energia Faturada",
                "icon": "\U0001F4CB",
                "unit": "TWh",
                "data_key": "billed_energy",
                "fallback_value": "44,9",
                "fallback_variation": "\u25B2 2,8%",
            },
        ],

        "main_risk_charts": [
            {
                "id": "temperatura_perdas",
                "title": "Temperatura / Demanda de Ponta",
                "subtitle": "\u00B0C max \u2022 Calor eleva consumo e perdas termicas",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#FFA726",
                "threshold": 35,
                "days": 180,
            },
            {
                "id": "precipitacao_perdas",
                "title": "Precipitacao",
                "subtitle": "Anomalia (%) \u2022 Chuvas afetam perdas comerciais",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#29B6F6",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "perdas_tecnicas",
                "label": "Perdas Tecnicas",
                "sublabel": "% (regulatorio: ~6,5%)",
                "data_key": "technical_losses",
                "fallback_value": "7,1",
                "fallback_variation": "\u25B2 0,3 p.p.",
                "variation_label": "vs meta regulatoria",
            },
            {
                "id": "perdas_comerciais",
                "label": "Perdas Comerciais",
                "sublabel": "% (furto + medicao)",
                "data_key": "commercial_losses",
                "fallback_value": "7,1",
                "fallback_variation": "Estavel",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "smart_meters",
                "label": "Smart Meters",
                "sublabel": "% UCs com medicao inteligente",
                "data_key": "smart_meter_pct",
                "fallback_value": "24,3",
                "fallback_variation": "\u25B2 6,8 p.p.",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "automacao",
                "label": "Automacao da Rede",
                "sublabel": "% alimentadores com telecomando",
                "data_key": "automation_pct",
                "fallback_value": "31,5",
                "fallback_variation": "\u25B2 4,2 p.p.",
                "variation_label": "vs ano anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media",
            "insights": [
                "Temperaturas elevadas aumentam perdas tecnicas por efeito Joule e eleva demanda de ponta, pressionando a rede.",
                "Perdas comerciais concentradas em areas vulneraveis tem correlacao com eventos de desigualdade e inadimplencia.",
                "Expansao de smart meters reduz perdas comerciais e melhora a visibilidade operacional da rede.",
            ],
        },

        "news_keywords": ["perdas", "distribuidora", "smart meter", "furto de energia", "ANEEL", "tarifa"],

        "alert_rules": [
            {"metric": "temperature", "threshold_high": 38, "label": "Onda de calor — pico de demanda"},
        ],
    },

    # ================================================================
    # DISTRIBUICAO — REDES E GEOGRAFIA
    # ================================================================
    "redes_geo": {
        "title": "Redes e Geografia",
        "icon": "\U0001F5FA\uFE0F",
        "accent_color": "#66BB6A",

        "operational_cards": [
            {
                "id": "extensao_rede",
                "label": "Extensao da Rede",
                "icon": "\U0001F5FA\uFE0F",
                "unit": "mil km",
                "data_key": "network_extension",
                "fallback_value": "1.340",
                "fallback_variation": "\u25B2 2,1%",
            },
            {
                "id": "rede_aerea_pct",
                "label": "Rede Aerea",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "overhead_pct",
                "fallback_value": "82,4",
                "fallback_variation": "\u25BC 0,8 p.p.",
            },
            {
                "id": "ativos_alagaveis",
                "label": "Ativos em Area Alagavel",
                "icon": "\U0001F30A",
                "unit": "%",
                "data_key": "flood_zone_assets",
                "fallback_value": "8,6",
                "fallback_variation": "Monitorado",
            },
            {
                "id": "rede_rural",
                "label": "Rede Rural",
                "icon": "\U0001F33E",
                "unit": "%",
                "data_key": "rural_network_pct",
                "fallback_value": "34,2",
                "fallback_variation": "Estavel",
            },
        ],

        "main_risk_charts": [
            {
                "id": "chuva_rede",
                "title": "Chuva / Risco de Alagamento",
                "subtitle": "Anomalia (%) \u2022 Impacto em ativos em zonas de risco",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#66BB6A",
                "days": 180,
            },
            {
                "id": "queimadas_rede",
                "title": "Temperatura / Risco de Queimadas",
                "subtitle": "\u00B0C max \u2022 Rede rural exposta a fogo",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "line_with_threshold",
                "color": "#FF7043",
                "threshold": 35,
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "focos_queimada_rede",
                "label": "Focos de Queimada",
                "sublabel": "# prox. a rede rural (30d)",
                "data_key": "fire_network",
                "fallback_value": "1.840",
                "fallback_variation": "\u25B2 52%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "ativos_risco_fogo",
                "label": "Ativos em Risco de Fogo",
                "sublabel": "% da rede rural",
                "data_key": "fire_risk_assets",
                "fallback_value": "21,3",
                "fallback_variation": "\u25B2 4,2 p.p.",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "deslizamentos",
                "label": "Risco de Deslizamento",
                "sublabel": "# alertas CEMADEN (30d)",
                "data_key": "landslide_alerts",
                "fallback_value": "38",
                "fallback_variation": "\u25B2 62%",
                "variation_label": "vs media historica",
            },
            {
                "id": "vegetacao",
                "label": "Vegetacao Proxima",
                "sublabel": "% da rede com risco queda",
                "data_key": "vegetation_risk",
                "fallback_value": "28,7",
                "fallback_variation": "Monitorado",
                "variation_label": "",
            },
        ],

        "climate_summary": {
            "exposure_level": "Media-Alta",
            "insights": [
                "Rede aerea representa 82% da extensao total, com alta exposicao a vento, arvores e tempestades.",
                "Ativos em areas alagaveis e areas de queimada concentram o maior risco de interrupcao por evento climatico.",
                "Redes rurais tem TMAE mais alto pela dificuldade de acesso em campo durante e apos eventos extremos.",
            ],
        },

        "news_keywords": ["distribuidora", "queimada", "alagamento", "rede rural", "CEMADEN", "deslizamento"],

        "alert_rules": [
            {"metric": "fire_spots", "threshold_high": 1000, "label": "Queimadas criticas na rede rural"},
            {"metric": "precipitation_anomaly", "threshold_low": -30, "label": "Chuva extrema — ativos em risco"},
        ],
    },

    # ================================================================
    # DISTRIBUICAO — MMGD
    # ================================================================
    "mmgd": {
        "title": "MMGD (Geracao Distribuida)",
        "icon": "\U0001F331",
        "accent_color": "#D4E157",

        "operational_cards": [
            {
                "id": "potencia_mmgd",
                "label": "Potencia Instalada",
                "icon": "\u2600\uFE0F",
                "unit": "GW",
                "data_key": "mmgd_power",
                "fallback_value": "38,2",
                "fallback_variation": "\u25B2 42%",
            },
            {
                "id": "conexoes_mmgd",
                "label": "Conexoes MMGD",
                "icon": "\U0001F4CA",
                "unit": "mil UC",
                "data_key": "mmgd_connections",
                "fallback_value": "5.840",
                "fallback_variation": "\u25B2 38%",
            },
            {
                "id": "insercao_mmgd",
                "label": "Insercao MMGD",
                "icon": "\U0001F4C8",
                "unit": "%",
                "data_key": "mmgd_share",
                "fallback_value": "12,4",
                "fallback_variation": "\u25B2 3,8 p.p.",
            },
            {
                "id": "migracao_livre",
                "label": "Migracao Mercado Livre",
                "icon": "\U0001F4CB",
                "unit": "%",
                "data_key": "free_market_pct",
                "fallback_value": "28,6",
                "fallback_variation": "\u25B2 6,4 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "irradiacao_mmgd",
                "title": "Irradiacao Solar",
                "subtitle": "kWh/m\u00B2/dia \u2022 Nordeste \u2022 Principal recurso MMGD",
                "data_source": "weather",
                "weather_var": "shortwave_radiation_sum",
                "location": "nordeste",
                "chart_type": "line_with_mean",
                "color": "#D4E157",
                "transform": "div_3.6",
                "days": 180,
            },
            {
                "id": "temperatura_mmgd",
                "title": "Temperatura Ambiente",
                "subtitle": "\u00B0C media \u2022 Afeta eficiencia dos paineis",
                "data_source": "weather",
                "weather_var": "temperature_2m_mean",
                "location": "nordeste",
                "chart_type": "line_with_mean",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "veiculos_eletricos",
                "label": "Veiculos Eletricos",
                "sublabel": "mil unidades (estimativa)",
                "data_key": "ev_count",
                "fallback_value": "284",
                "fallback_variation": "\u25B2 78%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "armazenamento",
                "label": "Armazenamento Distribuido",
                "sublabel": "MWh instalados",
                "data_key": "storage_mwh",
                "fallback_value": "1.240",
                "fallback_variation": "\u25B2 120%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "smart_meters_mmgd",
                "label": "Smart Meters MMGD",
                "sublabel": "% com medicao bidirecional",
                "data_key": "bidirectional_meters",
                "fallback_value": "42,8",
                "fallback_variation": "\u25B2 12 p.p.",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "eficiencia_energetica",
                "label": "Eficiencia Energetica",
                "sublabel": "TWh evitados (acum. ano)",
                "data_key": "ee_avoided",
                "fallback_value": "8,4",
                "fallback_variation": "\u25B2 15%",
                "variation_label": "vs ano anterior",
            },
        ],

        "climate_summary": {
            "exposure_level": "Baixa",
            "insights": [
                "A MMGD solar cresceu 42% em 2025; irradiacao acima da media no Nordeste favorece a geracao distribuida.",
                "Veiculos eletricos concentram carga em horarios de pico, exigindo reforcos na rede de distribuicao.",
                "Alta insercao de MMGD altera o fluxo de potencia na rede de baixa tensao, aumentando o risco de sobretensao.",
            ],
        },

        "news_keywords": ["geracao distribuida", "MMGD", "fotovoltaica", "veiculo eletrico", "smart meter", "prosumidor"],

        "alert_rules": [
            {"metric": "irradiation", "threshold_low": 3.5, "label": "Irradiacao baixa — impacto MMGD"},
        ],
    },

    "residencial": {
        "title": "Residencial",
        "icon": "\U0001F3E0",
        "accent_color": "#66BB6A",

        "operational_cards": [
            {
                "id": "cub_m2",
                "label": "CUB Nacional",
                "icon": "\U0001F4CF",
                "unit": "R$/m²",
                "data_key": "cub_m2",
                "fallback_value": "2.847",
                "fallback_variation": "▲ 0,8%",
            },
            {
                "id": "vso",
                "label": "VSO",
                "icon": "\U0001F3E0",
                "unit": "%",
                "data_key": "vso",
                "fallback_value": "62,4",
                "fallback_variation": "▼ 3,1 p.p.",
            },
            {
                "id": "inadimplencia_imob",
                "label": "Inadimplência Imob.",
                "icon": "⚠",
                "unit": "%",
                "data_key": "inadimplencia_imob",
                "fallback_value": "1,8",
                "fallback_variation": "▲ 0,2 p.p.",
            },
            {
                "id": "taxa_juros_imob",
                "label": "Taxa Juros SBPE",
                "icon": "\U0001F4B0",
                "unit": "% a.a.",
                "data_key": "taxa_juros_imob",
                "fallback_value": "11,2",
                "fallback_variation": "▼ 0,1 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao",
                "title": "Precipitação",
                "subtitle": "Anomalia (%) • Acumulado 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#66BB6A",
                "days": 180,
            },
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • Máxima diária — ondas de calor",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "temp_maxima",
                "label": "Temperatura Máxima",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "32,4",
                "fallback_variation": "▲ 2,1 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "chuva_acumulada",
                "label": "Chuva Acumulada",
                "sublabel": "mm (30 dias)",
                "data_key": "precip_30d",
                "fallback_value": "87",
                "fallback_variation": "▼ 18%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "incc_acumulado",
                "label": "INCC Acumulado",
                "sublabel": "% 12 meses",
                "data_key": "incc_12m",
                "fallback_value": "7,3",
                "fallback_variation": "▲ 0,4 p.p.",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "ltv_medio",
                "label": "LTV Médio",
                "sublabel": "Financiamento / Valor",
                "data_key": "ltv_medio",
                "fallback_value": "62%",
                "fallback_variation": "▲ 1,2 p.p.",
                "variation_label": "vs trimestre anterior",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Residencial",
            "items": [
                {"label": "Evento crítico",   "value": "Precipitação > P95 → dano ao colateral → LTV rompido"},
                {"label": "Crônico (2040)",   "value": "ΔT +2°C → custo seguro +15-30% e deságio em zonas de risco"},
                {"label": "Regulatório",      "value": "BCB Res. 4.943 exige divulgação TCFD — risco de transição"},
                {"label": "Índices chave",    "value": "CUB, INCC, VSO, LTV, Inadimplência SFH (BCB 21083)"},
            ],
        },

        "news_keywords": [
            "residencial", "habitação", "incorporadora", "construtora", "loteamento",
            "sbpe", "fgts", "minha casa minha vida", "incc", "cub", "distrato",
            "enchente", "inundação", "deslizamento", "onda de calor", "risco climático imóvel",
        ],

        "alert_rules": [
            {
                "id": "precipitacao_alta",
                "condition": "precipitation_sum_anomaly < -20",
                "severity": "high",
                "title": "Precipitação extrema detectada",
                "description": "Chuvas acima de P95 histórico — risco elevado de danos a colaterais residenciais.",
            },
            {
                "id": "onda_de_calor",
                "condition": "temperature_2m_max > 38",
                "severity": "medium",
                "title": "Onda de calor ativa",
                "description": "Temperatura máxima > 38°C — aumento de demanda energética e risco de sinistros.",
            },
        ],
    },

    # ================================================================
    # COMERCIAL
    # ================================================================
    "comercial": {
        "title": "Comercial",
        "icon": "\U0001F3E2",
        "accent_color": "#F5A623",

        "operational_cards": [
            {
                "id": "vacancia",
                "label": "Taxa de Vacância",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "vacancia_pct",
                "fallback_value": "21,3",
                "fallback_variation": "▼ 0,8 p.p.",
            },
            {
                "id": "absorcao_abl",
                "label": "Absorção Líq. ABL",
                "icon": "\U0001F3E2",
                "unit": "m²",
                "data_key": "absorcao_abl",
                "fallback_value": "142k",
                "fallback_variation": "▲ 12%",
            },
            {
                "id": "cap_rate",
                "label": "Cap Rate",
                "icon": "\U0001F4B0",
                "unit": "%",
                "data_key": "cap_rate",
                "fallback_value": "8,4",
                "fallback_variation": "▲ 0,3 p.p.",
            },
            {
                "id": "custo_retrofit",
                "label": "Custo de Retrofit",
                "icon": "\U0001F527",
                "unit": "R$/m²",
                "data_key": "custo_retrofit",
                "fallback_value": "380",
                "fallback_variation": "▲ 5%",
            },
        ],

        "main_risk_charts": [
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • UHI — ilha de calor urbano",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#F5A623",
                "days": 180,
            },
            {
                "id": "precipitacao",
                "title": "Precipitação / Alagamentos",
                "subtitle": "Anomalia (%) • Acumulado 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#4FC3F7",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "temp_max",
                "label": "Temperatura Máxima",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "33,1",
                "fallback_variation": "▲ 1,8 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "chuva_30d",
                "label": "Chuva Acumulada",
                "sublabel": "mm (30 dias)",
                "data_key": "precip_30d",
                "fallback_value": "95",
                "fallback_variation": "▲ 14%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "custo_energia",
                "label": "Eficiência Energética",
                "sublabel": "kWh/m²/ano (benchmark)",
                "data_key": "eficiencia_energetica",
                "fallback_value": "280",
                "fallback_variation": "▼ 3%",
                "variation_label": "vs ano anterior",
            },
            {
                "id": "spread_cri",
                "label": "Spread CRI vs. NTN-B",
                "sublabel": "bps",
                "data_key": "spread_cri",
                "fallback_value": "145",
                "fallback_variation": "▲ 12 bps",
                "variation_label": "vs mês anterior",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Comercial",
            "items": [
                {"label": "Evento crítico",   "value": "Alagamento → interrupção operações → queda de receita de locação"},
                {"label": "Crônico (2040)",   "value": "Calor urbano → custo AVAC +20% → pressão sobre cap rate"},
                {"label": "Regulatório",      "value": "LEED/BREEAM → desconto de 10-20% em ativos sem certificação"},
                {"label": "Índices chave",    "value": "Vacância, Absorção ABL, Cap Rate, Custo retrofit (R$/m²)"},
            ],
        },

        "news_keywords": [
            "comercial", "laje corporativa", "escritório", "vacância", "absorção", "cap rate",
            "leed", "certificação verde", "esg imobiliário", "cri", "fii", "retrofit",
            "alagamento", "calor urbano", "ilha de calor",
        ],

        "alert_rules": [
            {
                "id": "onda_calor_urbano",
                "condition": "temperature_2m_max > 37",
                "severity": "medium",
                "title": "Ilha de calor urbano elevada",
                "description": "Temperatura > 37°C — pressão sobre eficiência energética e custo AVAC em lajes.",
            },
        ],
    },

    # ================================================================
    # INDUSTRIAL
    # ================================================================
    "industrial": {
        "title": "Industrial",
        "icon": "\U0001F3ED",
        "accent_color": "#FF7043",

        "operational_cards": [
            {
                "id": "ocupacao_galpoes",
                "label": "Ocup. Galpões Logísticos",
                "icon": "\U0001F4E6",
                "unit": "%",
                "data_key": "ocupacao_galpoes",
                "fallback_value": "94,2",
                "fallback_variation": "▲ 1,3 p.p.",
            },
            {
                "id": "absorcao_industrial",
                "label": "Absorção ABL Industrial",
                "icon": "\U0001F3ED",
                "unit": "m²",
                "data_key": "absorcao_industrial",
                "fallback_value": "980k",
                "fallback_variation": "▲ 8%",
            },
            {
                "id": "custo_energia_ind",
                "label": "Custo de Energia",
                "icon": "⚡",
                "unit": "R$/MWh",
                "data_key": "custo_energia_ind",
                "fallback_value": "412",
                "fallback_variation": "▲ 3,2%",
            },
            {
                "id": "stress_hidrico",
                "label": "Stress Hídrico (WRI)",
                "icon": "\U0001F4A7",
                "unit": "score",
                "data_key": "stress_hidrico",
                "fallback_value": "2,8",
                "fallback_variation": "▲ 0,2",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao",
                "title": "Precipitação — Risco Inundação",
                "subtitle": "Anomalia (%) • Acumulado 30 dias",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#FF7043",
                "days": 180,
            },
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • Stress operacional por calor",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#FFCA28",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "temp_max",
                "label": "Temperatura Máxima",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "31,8",
                "fallback_variation": "▲ 1,4 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "chuva_30d",
                "label": "Chuva Acumulada",
                "sublabel": "mm (30 dias)",
                "data_key": "precip_30d",
                "fallback_value": "102",
                "fallback_variation": "▲ 22%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "evapotranspiracao",
                "label": "Evapotranspiração",
                "sublabel": "mm (indicador de seca)",
                "data_key": "et0",
                "fallback_value": "4,3",
                "fallback_variation": "▲ 0,6",
                "variation_label": "vs média histórica",
            },
            {
                "id": "dscr_ajustado",
                "label": "DSCR Ajustado",
                "sublabel": "Cobertura da dívida",
                "data_key": "dscr",
                "fallback_value": "1,42",
                "fallback_variation": "▼ 0,05",
                "variation_label": "vs trimestre anterior",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Industrial",
            "items": [
                {"label": "Evento crítico",   "value": "Inundação → interrupção cadeia logística → inadimplência"},
                {"label": "Hídrico",          "value": "Stress hídrico WRI > 3 → risco produção e licenciamento"},
                {"label": "Regulatório",      "value": "GEE Scope 1+2 → risco carbono e custo compliance"},
                {"label": "Índices chave",    "value": "Ocupação galpões, WRI Aqueduct, DSCR, CVaR"},
            ],
        },

        "news_keywords": [
            "industrial", "logístico", "galpão", "condomínio logístico", "supply chain",
            "stress hídrico", "aqueduct", "inundação industrial", "emissões", "escopo 1",
            "licenciamento ambiental", "dscr", "cvar",
        ],

        "alert_rules": [
            {
                "id": "inundacao_industrial",
                "condition": "precipitation_sum_anomaly > 50",
                "severity": "high",
                "title": "Risco de inundação em parques industriais",
                "description": "Chuva > 50% acima da média — risco de interrupção logística.",
            },
        ],
    },

    # ================================================================
    # INFRAESTRUTURA URBANA
    # ================================================================
    "infraestrutura_urbana": {
        "title": "Infra. Urbana",
        "icon": "\U0001F306",
        "accent_color": "#26C6DA",

        "operational_cards": [
            {
                "id": "precipitacao_acum",
                "label": "Precipitação Acumulada",
                "icon": "\U0001F327",
                "unit": "mm/30d",
                "data_key": "precip_30d",
                "fallback_value": "134",
                "fallback_variation": "▲ 31%",
            },
            {
                "id": "temp_maxima",
                "label": "Temperatura Máxima",
                "icon": "\U0001F321",
                "unit": "°C",
                "data_key": "temperature_max",
                "fallback_value": "34,5",
                "fallback_variation": "▲ 2,4 °C",
            },
            {
                "id": "qualidade_ar",
                "label": "Índice de Qualidade Ar",
                "icon": "\U0001F4A8",
                "unit": "IQAr",
                "data_key": "iqar",
                "fallback_value": "82",
                "fallback_variation": "▲ 8 pts",
            },
            {
                "id": "cobertura_vegetal",
                "label": "Cobertura Vegetal",
                "icon": "\U0001F333",
                "unit": "%",
                "data_key": "cobertura_vegetal",
                "fallback_value": "18,3",
                "fallback_variation": "▼ 0,5 p.p.",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao",
                "title": "Precipitação Urbana",
                "subtitle": "Anomalia (%) • Risco de alagamentos",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#26C6DA",
                "days": 180,
            },
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • Ilha de calor urbano",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "chuva_7d",
                "label": "Chuva Acumulada",
                "sublabel": "mm (7 dias)",
                "data_key": "precip_7d",
                "fallback_value": "48",
                "fallback_variation": "▲ 35%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "temp_max_7d",
                "label": "Temperatura Máx.",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "34,5",
                "fallback_variation": "▲ 2,4 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "evap",
                "label": "Evapotranspiração",
                "sublabel": "mm (déficit hídrico)",
                "data_key": "et0",
                "fallback_value": "5,1",
                "fallback_variation": "▲ 0,8",
                "variation_label": "vs média histórica",
            },
            {
                "id": "umidade_relativa",
                "label": "Umidade Relativa",
                "sublabel": "% (média 7 dias)",
                "data_key": "humidity",
                "fallback_value": "68",
                "fallback_variation": "▼ 5 p.p.",
                "variation_label": "vs média histórica",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Infra. Urbana",
            "items": [
                {"label": "Evento crítico",   "value": "Inundação urbana → dano a infra. crítica → custo fiscal"},
                {"label": "Crônico",          "value": "Ilha de calor + urbanização → pressão sobre drenagem e saúde"},
                {"label": "Regulatório",      "value": "Sendai Framework → municípios precisam de planos aprovados"},
                {"label": "Fontes chave",     "value": "CEMADEN alertas, INMET estações, ANA HidroWeb, IBGE urbano"},
            ],
        },

        "news_keywords": [
            "infraestrutura urbana", "saneamento", "drenagem", "alagamento", "desabamento",
            "defesa civil", "cemaden", "plano diretor", "ilha de calor", "qualidade do ar",
            "sendai", "resiliência urbana", "enchente",
        ],

        "alert_rules": [
            {
                "id": "inundacao_urbana",
                "condition": "precipitation_sum_anomaly > 40",
                "severity": "high",
                "title": "Risco de inundação urbana",
                "description": "Precipitação extrema — risco de danos a infraestrutura crítica e desabamentos.",
            },
            {
                "id": "onda_calor_urbano",
                "condition": "temperature_2m_max > 39",
                "severity": "high",
                "title": "Onda de calor urbano",
                "description": "Temperatura > 39°C — pressão sobre sistemas de energia e saúde pública.",
            },
        ],
    },

    # ================================================================
    # HOTELARIA
    # ================================================================
    "hotelaria": {
        "title": "Hotelaria",
        "icon": "\U0001F3E8",
        "accent_color": "#AB47BC",

        "operational_cards": [
            {
                "id": "revpar",
                "label": "RevPAR",
                "icon": "\U0001F3E8",
                "unit": "R$/quarto",
                "data_key": "revpar",
                "fallback_value": "284",
                "fallback_variation": "▲ 6,2%",
            },
            {
                "id": "ocupacao_hotel",
                "label": "Taxa de Ocupação",
                "icon": "\U0001F4CA",
                "unit": "%",
                "data_key": "ocupacao_hotel",
                "fallback_value": "71,4",
                "fallback_variation": "▲ 3,1 p.p.",
            },
            {
                "id": "custo_energia_hotel",
                "label": "Custo de Energia",
                "icon": "⚡",
                "unit": "R$/hóspede",
                "data_key": "custo_energia_hotel",
                "fallback_value": "18,4",
                "fallback_variation": "▲ 4%",
            },
            {
                "id": "dscr_hotel",
                "label": "DSCR Hoteleiro",
                "icon": "\U0001F4B0",
                "unit": "x",
                "data_key": "dscr_hotel",
                "fallback_value": "1,38",
                "fallback_variation": "▼ 0,04",
            },
        ],

        "main_risk_charts": [
            {
                "id": "precipitacao",
                "title": "Precipitação no Destino",
                "subtitle": "Anomalia (%) • Risco de fechamento",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "nordeste",
                "chart_type": "bar_anomaly",
                "color": "#AB47BC",
                "days": 180,
            },
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • Sazonalidade e conforto térmico",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "nordeste",
                "chart_type": "bar_anomaly",
                "color": "#FF7043",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "temp_max",
                "label": "Temperatura Máxima",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "33,8",
                "fallback_variation": "▲ 1,9 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "chuva_30d",
                "label": "Chuva Acumulada",
                "sublabel": "mm (30 dias)",
                "data_key": "precip_30d",
                "fallback_value": "58",
                "fallback_variation": "▼ 12%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "umidade",
                "label": "Umidade Relativa",
                "sublabel": "% (conforto hóspedes)",
                "data_key": "humidity",
                "fallback_value": "72",
                "fallback_variation": "▼ 3 p.p.",
                "variation_label": "vs média histórica",
            },
            {
                "id": "spread_cri_hotel",
                "label": "Spread CRI/Debênture",
                "sublabel": "bps vs. NTN-B",
                "data_key": "spread_cri_hotel",
                "fallback_value": "178",
                "fallback_variation": "▲ 15 bps",
                "variation_label": "vs mês anterior",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Hotelaria",
            "items": [
                {"label": "Evento crítico",   "value": "Ciclone/chuva extrema → fechamento destino → queda RevPAR"},
                {"label": "Crônico (2040)",   "value": "Erosão costeira + ΔT → degradação atrativos → desvalorização"},
                {"label": "Sazonalidade",     "value": "Destinos tropicais: El Niño piora estação chuvosa — ENSO key"},
                {"label": "Índices chave",    "value": "RevPAR, ocupação, DSCR, cobertura seguro, ONI/ENSO"},
            ],
        },

        "news_keywords": [
            "hotelaria", "hotel", "resort", "revpar", "ocupação hoteleira", "turismo",
            "destino turístico", "enchente litoral", "erosão costeira", "coral branqueamento",
            "cri hoteleiro", "fundo hoteleiro", "dscr hotel",
        ],

        "alert_rules": [
            {
                "id": "evento_destino",
                "condition": "precipitation_sum_anomaly > 60",
                "severity": "high",
                "title": "Evento climático no destino",
                "description": "Precipitação extrema no destino — risco de fechamento e queda de RevPAR.",
            },
        ],
    },

    # ================================================================
    # SAÚDE
    # ================================================================
    "saude": {
        "title": "Saúde",
        "icon": "\U0001F3E5",
        "accent_color": "#EF5350",

        "operational_cards": [
            {
                "id": "ocupacao_hosp",
                "label": "Ocupação Hospitalar",
                "icon": "\U0001F3E5",
                "unit": "%",
                "data_key": "ocupacao_hosp",
                "fallback_value": "78,4",
                "fallback_variation": "▲ 4,2 p.p.",
            },
            {
                "id": "custo_energia_hosp",
                "label": "Custo Energia (UTI)",
                "icon": "⚡",
                "unit": "kWh/m²/ano",
                "data_key": "custo_energia_hosp",
                "fallback_value": "420",
                "fallback_variation": "▲ 2,8%",
            },
            {
                "id": "redundancia",
                "label": "Redundância Sistemas",
                "icon": "\U0001F50B",
                "unit": "horas",
                "data_key": "redundancia_horas",
                "fallback_value": "72",
                "fallback_variation": "—",
            },
            {
                "id": "dscr_saude",
                "label": "DSCR Hospitalar",
                "icon": "\U0001F4B0",
                "unit": "x",
                "data_key": "dscr_saude",
                "fallback_value": "1,51",
                "fallback_variation": "▼ 0,06",
            },
        ],

        "main_risk_charts": [
            {
                "id": "temperatura_max",
                "title": "Temperatura Máxima",
                "subtitle": "°C • Ondas de calor e demanda UTI",
                "data_source": "weather",
                "weather_var": "temperature_2m_max",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#EF5350",
                "days": 180,
            },
            {
                "id": "precipitacao",
                "title": "Precipitação",
                "subtitle": "Anomalia (%) • Surtos vetoriais pós-evento",
                "data_source": "weather",
                "weather_var": "precipitation_sum",
                "location": "sudeste",
                "chart_type": "bar_anomaly",
                "color": "#26C6DA",
                "days": 180,
            },
        ],

        "secondary_risk_cards": [
            {
                "id": "temp_max",
                "label": "Temperatura Máxima",
                "sublabel": "°C (média 7 dias)",
                "data_key": "temperature_max",
                "fallback_value": "33,6",
                "fallback_variation": "▲ 2,0 °C",
                "variation_label": "vs média histórica",
            },
            {
                "id": "chuva_30d",
                "label": "Chuva Acumulada",
                "sublabel": "mm (30 dias)",
                "data_key": "precip_30d",
                "fallback_value": "112",
                "fallback_variation": "▲ 28%",
                "variation_label": "vs média histórica",
            },
            {
                "id": "umidade",
                "label": "Umidade Relativa",
                "sublabel": "% (vetores de doença)",
                "data_key": "humidity",
                "fallback_value": "75",
                "fallback_variation": "▲ 4 p.p.",
                "variation_label": "vs média histórica",
            },
            {
                "id": "spread_cri_saude",
                "label": "Spread CRI/Debênture",
                "sublabel": "bps vs. NTN-B",
                "data_key": "spread_cri_saude",
                "fallback_value": "162",
                "fallback_variation": "▲ 10 bps",
                "variation_label": "vs mês anterior",
            },
        ],

        "climate_summary": {
            "title": "Sensibilidade Climática — Saúde",
            "items": [
                {"label": "Evento crítico",   "value": "Inundação → falha de energia/água → risco operacional UTI"},
                {"label": "Saúde pública",    "value": "Calor extremo → pico de internações → sobrecarga hospitalar"},
                {"label": "Vetorial",         "value": "Chuvas + calor → dengue/leptospirose → demanda extra"},
                {"label": "Índices chave",    "value": "Ocupação, redundância, DSCR, acreditação ONA/JCI"},
            ],
        },

        "news_keywords": [
            "saúde", "hospital", "clínica", "uti", "internação", "dengue", "leptospirose",
            "onda de calor saúde", "anvisa", "ona", "jci", "credito hospitalar",
            "cri saúde", "enchente hospital", "inundação hospital",
        ],

        "alert_rules": [
            {
                "id": "calor_saude",
                "condition": "temperature_2m_max > 38",
                "severity": "high",
                "title": "Onda de calor — risco hospitalar",
                "description": "Calor extremo → aumento de internações por heat stroke e colapso de demanda.",
            },
            {
                "id": "vetorial_pos_chuva",
                "condition": "precipitation_sum_anomaly > 40",
                "severity": "medium",
                "title": "Risco de surto vetorial pós-chuva",
                "description": "Precipitação extrema favorece proliferação de dengue e leptospirose.",
            },
        ],
    },
}


def get_dashboard_config(subsector_id: str) -> dict | None:
    """Retorna a configuracao do dashboard para um subsetor."""
    return DASHBOARD_CONFIG.get(subsector_id)
