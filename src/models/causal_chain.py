"""
Definicoes das cadeias causais por subsetor.
Cada cadeia segue o fluxo: Clima -> Recurso/Operacao -> Comercial -> Financeiro -> Credito

Cada link tem uma elasticidade estimada para uso no simulador de stress.
"""

CAUSAL_CHAINS = {
    "hidreletrica": {
        "name": "Hidreletrica",
        "stages": [
            {
                "id": "clima",
                "name": "Clima",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Precipitacao", "unit": "mm", "key_metric": "Chuva acumulada"},
                    {"name": "Sazonalidade", "unit": "%", "key_metric": "Desvio da media historica"},
                ],
            },
            {
                "id": "recurso",
                "name": "Recurso Hidrico",
                "color": "#29B6F6",
                "variables": [
                    {"name": "ENA", "unit": "MWmed", "key_metric": "Energia Natural Afluente"},
                    {"name": "Reservatorios (EAR)", "unit": "%", "key_metric": "Energia Armazenada"},
                    {"name": "Vazao natural", "unit": "m3/s", "key_metric": "Vazao afluente"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao",
                "color": "#FF9800",
                "variables": [
                    {"name": "Geracao hidraulica", "unit": "MWh", "key_metric": "Geracao bruta/liquida"},
                    {"name": "Fator de capacidade", "unit": "%", "key_metric": "Geracao efetiva / maxima"},
                    {"name": "Vertimento", "unit": "m3/s", "key_metric": "Agua nao aproveitada"},
                    {"name": "GSF", "unit": "%", "key_metric": "Generation Scaling Factor"},
                ],
            },
            {
                "id": "comercial",
                "name": "Comercial",
                "color": "#AB47BC",
                "variables": [
                    {"name": "PLD", "unit": "R$/MWh", "key_metric": "Preco de Liquidacao"},
                    {"name": "Exposicao spot", "unit": "%", "key_metric": "Energia descontratada"},
                    {"name": "MRE", "unit": "R$", "key_metric": "Mecanismo Realocacao"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita", "unit": "R$", "key_metric": "Receita de geracao"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                    {"name": "Opex/MWh", "unit": "R$/MWh", "key_metric": "Custo operacional"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "recurso"): 0.80,
            ("recurso", "operacao"): 0.75,
            ("operacao", "comercial"): 0.60,
            ("comercial", "financeiro"): 0.70,
            ("financeiro", "credito"): 0.85,
        },
    },
    "eolica": {
        "name": "Eolica",
        "stages": [
            {
                "id": "clima",
                "name": "Clima / Vento",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Velocidade do vento", "unit": "m/s", "key_metric": "Vento medio"},
                    {"name": "Sazonalidade eolica", "unit": "%", "key_metric": "Variacao mensal/sazonal"},
                    {"name": "Turbulencia", "unit": "%", "key_metric": "Intensidade de turbulencia"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao",
                "color": "#FF9800",
                "variables": [
                    {"name": "Fator de capacidade", "unit": "%", "key_metric": "Geracao efetiva / maxima"},
                    {"name": "Wake effect", "unit": "%", "key_metric": "Perda por interferencia"},
                    {"name": "Disponibilidade", "unit": "%", "key_metric": "Horas disponiveis / total"},
                ],
            },
            {
                "id": "comercial",
                "name": "Comercial",
                "color": "#AB47BC",
                "variables": [
                    {"name": "PLD", "unit": "R$/MWh", "key_metric": "Preco de Liquidacao"},
                    {"name": "Energia contratada", "unit": "MWmed", "key_metric": "Volume vendido"},
                    {"name": "Preco medio contratado", "unit": "R$/MWh", "key_metric": "Receita/energia"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita/MWh", "unit": "R$/MWh", "key_metric": "Monetizacao"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "operacao"): 0.90,
            ("operacao", "comercial"): 0.65,
            ("comercial", "financeiro"): 0.70,
            ("financeiro", "credito"): 0.85,
        },
    },
    "solar": {
        "name": "Solar",
        "stages": [
            {
                "id": "clima",
                "name": "Clima / Radiacao",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Irradiacao solar (GHI)", "unit": "kWh/m2/dia", "key_metric": "Irradiacao global"},
                    {"name": "Nebulosidade", "unit": "%", "key_metric": "Cobertura de nuvens"},
                    {"name": "Temperatura", "unit": "C", "key_metric": "Temperatura do modulo"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao",
                "color": "#FF9800",
                "variables": [
                    {"name": "Performance Ratio", "unit": "%", "key_metric": "Energia real / teorica"},
                    {"name": "Degradacao modulos", "unit": "%/ano", "key_metric": "Perda anual eficiencia"},
                    {"name": "Soiling loss", "unit": "%", "key_metric": "Perda por sujeira"},
                ],
            },
            {
                "id": "comercial",
                "name": "Comercial",
                "color": "#AB47BC",
                "variables": [
                    {"name": "PLD", "unit": "R$/MWh", "key_metric": "Preco de Liquidacao"},
                    {"name": "Energia contratada", "unit": "MWmed", "key_metric": "Volume vendido"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita/MWh", "unit": "R$/MWh", "key_metric": "Monetizacao"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "operacao"): 0.85,
            ("operacao", "comercial"): 0.65,
            ("comercial", "financeiro"): 0.70,
            ("financeiro", "credito"): 0.85,
        },
    },
    "termoeletrica": {
        "name": "Termoeletrica",
        "stages": [
            {
                "id": "clima",
                "name": "Clima / Ambiente",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Temperatura ambiente", "unit": "C", "key_metric": "Temperatura media/extrema"},
                    {"name": "Agua para resfriamento", "unit": "m3/MWh", "key_metric": "Captacao de agua"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao",
                "color": "#FF9800",
                "variables": [
                    {"name": "CVU", "unit": "R$/MWh", "key_metric": "Custo Variavel Unitario"},
                    {"name": "Heat rate", "unit": "MMBtu/MWh", "key_metric": "Consumo termico"},
                    {"name": "Eficiencia termica", "unit": "%", "key_metric": "Conversao energia"},
                    {"name": "Fator de despacho", "unit": "%", "key_metric": "Geracao real / capacidade"},
                ],
            },
            {
                "id": "comercial",
                "name": "Comercial",
                "color": "#AB47BC",
                "variables": [
                    {"name": "PLD", "unit": "R$/MWh", "key_metric": "Preco de Liquidacao"},
                    {"name": "Preco combustivel", "unit": "R$/MMBtu", "key_metric": "Custo do gas/carvao"},
                    {"name": "Preco de carbono", "unit": "R$/tCO2e", "key_metric": "Custo potencial emissoes"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita", "unit": "R$", "key_metric": "Receita de geracao"},
                    {"name": "Custo combustivel/MWh", "unit": "R$/MWh", "key_metric": "Gasto com combustivel"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "operacao"): 0.50,
            ("operacao", "comercial"): 0.70,
            ("comercial", "financeiro"): 0.75,
            ("financeiro", "credito"): 0.85,
        },
    },
    "biomassa": {
        "name": "Biomassa",
        "stages": [
            {
                "id": "clima",
                "name": "Clima / Agricola",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Risco agricola", "unit": "% perda", "key_metric": "Quebra de safra"},
                    {"name": "Queimadas", "unit": "eventos/ano", "key_metric": "Eventos em areas de biomassa"},
                ],
            },
            {
                "id": "recurso",
                "name": "Recurso / Insumo",
                "color": "#8BC34A",
                "variables": [
                    {"name": "Disponibilidade biomassa", "unit": "t/ano", "key_metric": "Volume disponivel"},
                    {"name": "Safra de cana", "unit": "t/ano", "key_metric": "Producao cana-de-acucar"},
                    {"name": "Poder calorifico", "unit": "MJ/kg", "key_metric": "PCI/PCS"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao",
                "color": "#FF9800",
                "variables": [
                    {"name": "Eficiencia caldeira", "unit": "%", "key_metric": "Energia util / combustivel"},
                    {"name": "Exportacao rede", "unit": "MWh", "key_metric": "Energia excedente"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita", "unit": "R$", "key_metric": "Receita de geracao"},
                    {"name": "Custo biomassa", "unit": "R$/t", "key_metric": "Custo do combustivel"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "recurso"): 0.70,
            ("recurso", "operacao"): 0.75,
            ("operacao", "financeiro"): 0.65,
            ("financeiro", "credito"): 0.85,
        },
    },
    "nuclear": {
        "name": "Nuclear",
        "stages": [
            {
                "id": "clima",
                "name": "Clima / Ambiente",
                "color": "#4FC3F7",
                "variables": [
                    {"name": "Temp. agua resfriamento", "unit": "C", "key_metric": "Temperatura captada"},
                    {"name": "Risco costeiro", "unit": "cm/eventos", "key_metric": "Elevacao nivel do mar"},
                ],
            },
            {
                "id": "operacao",
                "name": "Operacao / Seguranca",
                "color": "#FF9800",
                "variables": [
                    {"name": "Seguranca operacional", "unit": "eventos/ano", "key_metric": "Eventos reportaveis"},
                    {"name": "Ciclo reabastecimento", "unit": "meses", "key_metric": "Intervalo entre recargas"},
                ],
            },
            {
                "id": "financeiro",
                "name": "Financeiro",
                "color": "#66BB6A",
                "variables": [
                    {"name": "Receita", "unit": "R$", "key_metric": "Receita de geracao"},
                    {"name": "Custo combustivel nuclear", "unit": "R$/MWh", "key_metric": "Uranio + enriquecimento"},
                    {"name": "Margem EBITDA", "unit": "%", "key_metric": "EBITDA / Receita"},
                ],
            },
            {
                "id": "credito",
                "name": "Risco de Credito",
                "color": "#EF5350",
                "variables": [
                    {"name": "Divida Liq./EBITDA", "unit": "x", "key_metric": "Alavancagem"},
                    {"name": "ICSD/DSCR", "unit": "x", "key_metric": "Cobertura de divida"},
                ],
            },
        ],
        "elasticities": {
            ("clima", "operacao"): 0.30,
            ("operacao", "financeiro"): 0.50,
            ("financeiro", "credito"): 0.85,
        },
    },
}


def get_chain(subsector_id: str) -> dict | None:
    return CAUSAL_CHAINS.get(subsector_id)


def get_stages(subsector_id: str) -> list[dict]:
    chain = get_chain(subsector_id)
    return chain["stages"] if chain else []


def get_elasticity(subsector_id: str, from_stage: str, to_stage: str) -> float:
    chain = get_chain(subsector_id)
    if not chain:
        return 0.0
    return chain.get("elasticities", {}).get((from_stage, to_stage), 0.0)


def propagate_shock(subsector_id: str, initial_shock_pct: float) -> list[dict]:
    """
    Propaga um choque climatico pela cadeia causal.
    Retorna lista de estagios com o impacto percentual acumulado.
    """
    chain = get_chain(subsector_id)
    if not chain:
        return []

    stages = chain["stages"]
    elasticities = chain["elasticities"]
    results = []
    current_impact = initial_shock_pct

    for i, stage in enumerate(stages):
        results.append({
            "stage": stage["name"],
            "stage_id": stage["id"],
            "impact_pct": round(current_impact, 2),
            "color": stage["color"],
            "variables": stage["variables"],
        })

        # Propagar para proximo estagio
        if i < len(stages) - 1:
            next_stage = stages[i + 1]
            elast = elasticities.get((stage["id"], next_stage["id"]), 0.5)
            current_impact = current_impact * elast

    return results
