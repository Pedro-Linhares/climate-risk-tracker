"""
Paleta de cores para graficos Plotly.
"""

from config.theme import COLORS

PLOTLY_COLORS = [
    COLORS["accent"],       # Dourado XP
    "#4FC3F7",              # Azul claro
    "#66BB6A",              # Verde
    "#AB47BC",              # Roxo
    "#FF7043",              # Laranja
    "#26C6DA",              # Ciano
    "#EF5350",              # Vermelho
    "#FFCA28",              # Amarelo
]

RISK_COLORS = {
    "low": COLORS["success"],
    "medium": COLORS["warning"],
    "high": COLORS["danger"],
}

STAGE_COLORS = {
    "clima": "#4FC3F7",
    "recurso": "#29B6F6",
    "operacao": "#FF9800",
    "comercial": "#AB47BC",
    "financeiro": "#66BB6A",
    "credito": "#EF5350",
}
