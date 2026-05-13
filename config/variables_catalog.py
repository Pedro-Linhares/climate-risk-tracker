"""
Catalogo de variaveis pre-configuradas, parseadas do variaveis_energia.xlsx.
Estrutura: setor -> segmento -> subsetor -> categoria -> lista de variaveis.
"""

import pandas as pd
from pathlib import Path

EXCEL_PATH = Path(__file__).parent.parent / "data" / "variaveis_energia.xlsx"

# Mapeamento de abas do Excel para subsetores
SHEET_MAP = {
    "Indicadores Gerais": "indicadores_gerais",
    "Energia Hidrelétrica": "hidreletrica",
    "Energia Eólica": "eolica",
    "Energia Solar": "solar",
    "Termoelétrica": "termoeletrica",
    "Biomassa": "biomassa",
    "Nuclear": "nuclear",
}


def _parse_subsector_sheet(df: pd.DataFrame) -> list[dict]:
    """Parseia uma aba de subsetor do Excel em lista de variaveis por categoria."""
    variables = []
    current_category = ""

    for _, row in df.iterrows():
        vals = [str(v).strip() if pd.notna(v) else "" for v in row.values[:6]]

        # Detectar headers de categoria (ex: "Geografia (Hidrologia)", "Operacional", etc.)
        if vals[0] and not vals[1] and not vals[2]:
            # Eh um header de categoria
            cat = vals[0].strip()
            if cat and cat not in ("Variável / driver",):
                current_category = cat
            continue

        # Pular header de colunas
        if vals[0] == "Variável / driver":
            continue

        # Pular linhas vazias
        if not vals[0]:
            continue

        variables.append({
            "variable": vals[0],
            "metric": vals[1],
            "unit": vals[2],
            "importance": vals[3],
            "sources": vals[4],
            "category": current_category,
        })

    return variables


def _parse_general_indicators(df: pd.DataFrame) -> dict[str, list[dict]]:
    """Parseia a aba de Indicadores Gerais que tem 6 blocos lado a lado."""
    blocks = {}
    block_names = ["Operacional", "Comercial", "Regulatório", "Financeiro", "Climático", "Financeiro_Detalhado"]
    block_cols = [(1, 6), (7, 12), (13, 18), (19, 24), (25, 30), (31, 37)]

    for name, (start, end) in zip(block_names, block_cols):
        vars_list = []
        for _, row in df.iterrows():
            vals = row.values
            if start >= len(vals):
                continue
            col_vals = [str(v).strip() if pd.notna(v) else "" for v in vals[start:end]]
            if len(col_vals) < 4:
                continue
            if not col_vals[0] or col_vals[0] in ("Variável / driver", "Operacional", "Comercial",
                                                     "Regulatório ", "Regulatório", "Financeiro",
                                                     "Climático", "Bloco", ""):
                continue
            var_entry = {
                "variable": col_vals[0],
                "metric": col_vals[1] if len(col_vals) > 1 else "",
                "unit": col_vals[2] if len(col_vals) > 2 else "",
                "importance": col_vals[3] if len(col_vals) > 3 else "",
                "sources": col_vals[4] if len(col_vals) > 4 else "",
                "category": name,
            }
            vars_list.append(var_entry)
        if vars_list:
            blocks[name] = vars_list

    return blocks


def load_catalog() -> dict:
    """Carrega e parseia todo o catalogo de variaveis do Excel."""
    catalog = {
        "indicadores_gerais": {},
        "subsectors": {},
    }

    try:
        xls = pd.ExcelFile(EXCEL_PATH)
    except FileNotFoundError:
        return catalog

    for sheet_name in xls.sheet_names:
        df = pd.read_excel(xls, sheet_name=sheet_name, header=None)
        subsector_id = SHEET_MAP.get(sheet_name)

        if not subsector_id:
            continue

        if subsector_id == "indicadores_gerais":
            catalog["indicadores_gerais"] = _parse_general_indicators(df)
        else:
            catalog["subsectors"][subsector_id] = _parse_subsector_sheet(df)

    return catalog


def get_subsector_variables(subsector_id: str) -> list[dict]:
    """Retorna variaveis de um subsetor especifico."""
    catalog = load_catalog()
    return catalog.get("subsectors", {}).get(subsector_id, [])


def get_general_indicators() -> dict[str, list[dict]]:
    """Retorna indicadores gerais organizados por bloco."""
    catalog = load_catalog()
    return catalog.get("indicadores_gerais", {})


# Cache do catalogo carregado
_CATALOG_CACHE = None


def get_catalog() -> dict:
    """Retorna catalogo cacheado (carrega uma vez)."""
    global _CATALOG_CACHE
    if _CATALOG_CACHE is None:
        _CATALOG_CACHE = load_catalog()
    return _CATALOG_CACHE
