"""
Definicao dos setores, segmentos e subsetores do aplicativo.
"""

SECTORS = [
    {
        "id": "energia",
        "name": "Energia Eletrica",
        "icon": "\u26A1",
        "active": True,
        "segments": [
            {
                "id": "geracao",
                "name": "Geracao",
                "active": True,
                "subsectors": [
                    {"id": "hidreletrica", "name": "Hidreletrica", "icon": "\U0001F4A7", "sheet": "Energia Hidrelétrica"},
                    {"id": "eolica", "name": "Eolica", "icon": "\U0001F32C\uFE0F", "sheet": "Energia Eólica"},
                    {"id": "solar", "name": "Solar", "icon": "\u2600\uFE0F", "sheet": "Energia Solar"},
                    {"id": "termoeletrica", "name": "Termoeletrica", "icon": "\U0001F525", "sheet": "Termoelétrica"},
                    {"id": "biomassa", "name": "Biomassa", "icon": "\U0001F33F", "sheet": "Biomassa"},
                    {"id": "nuclear", "name": "Nuclear", "icon": "\u2622\uFE0F", "sheet": "Nuclear"},
                ],
            },
            {
                "id": "transmissao",
                "name": "Transmissao",
                "active": True,
                "subsectors": [
                    {"id": "linhas_at",     "name": "Linhas AT",          "icon": "\U0001F50C"},
                    {"id": "subestacoes",   "name": "Subestacoes",        "icon": "\U0001F3ED"},
                    {"id": "interligacoes", "name": "Interligacoes",      "icon": "\U0001F517"},
                    {"id": "obras_rap",     "name": "Obras e RAP",        "icon": "\U0001F3D7\uFE0F"},
                ],
            },
            {
                "id": "distribuicao",
                "name": "Distribuicao",
                "active": True,
                "subsectors": [
                    {"id": "qualidade_op",  "name": "Qualidade (DEC/FEC)", "icon": "\U0001F4CA"},
                    {"id": "perdas",        "name": "Perdas Tecnicas",     "icon": "\u26A1"},
                    {"id": "redes_geo",     "name": "Redes e Geografia",   "icon": "\U0001F5FA\uFE0F"},
                    {"id": "mmgd",          "name": "MMGD",                "icon": "\U0001F331"},
                ],
            },
        ],
    },
    {"id": "agronegocio", "name": "Agronegocio", "icon": "\U0001F33E", "active": False, "segments": []},
    {"id": "industria", "name": "Industria", "icon": "\U0001F3ED", "active": False, "segments": []},
    {"id": "transportes", "name": "Transportes", "icon": "\U0001F69B", "active": False, "segments": []},
]


def get_sector(sector_id: str) -> dict | None:
    for s in SECTORS:
        if s["id"] == sector_id:
            return s
    return None


def get_subsectors(sector_id: str = "energia", segment_id: str = "geracao") -> list[dict]:
    sector = get_sector(sector_id)
    if not sector:
        return []
    for seg in sector.get("segments", []):
        if seg["id"] == segment_id:
            return seg.get("subsectors", [])
    return []


def get_subsector(subsector_id: str) -> dict | None:
    """Busca um subsetor em todos os segmentos do setor energia."""
    sector = get_sector("energia")
    if not sector:
        return None
    for seg in sector.get("segments", []):
        for sub in seg.get("subsectors", []):
            if sub["id"] == subsector_id:
                return sub
    return None


def get_segment_for_subsector(subsector_id: str) -> str:
    """Retorna o segment_id ao qual o subsetor pertence (default: 'geracao')."""
    sector = get_sector("energia")
    if not sector:
        return "geracao"
    for seg in sector.get("segments", []):
        for sub in seg.get("subsectors", []):
            if sub["id"] == subsector_id:
                return seg["id"]
    return "geracao"
