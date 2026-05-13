"""
Funcoes geradoras de graficos Plotly reutilizaveis.
"""

import plotly.graph_objects as go
from config.theme import COLORS


def create_bar_comparison(
    categories: list[str],
    before_values: list[float],
    after_values: list[float],
    title: str = "Comparacao Antes vs. Depois",
) -> go.Figure:
    """Grafico de barras comparativo (stress test)."""
    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Cenario Base",
        x=categories,
        y=before_values,
        marker_color=COLORS["text_secondary"],
        opacity=0.7,
    ))

    fig.add_trace(go.Bar(
        name="Cenario Stress",
        x=categories,
        y=after_values,
        marker_color=COLORS["accent"],
    ))

    fig.update_layout(
        title=title,
        barmode="group",
        height=350,
        legend=dict(orientation="h", y=-0.15),
    )
    return fig


def create_gauge(value: float, title: str = "Nivel de Risco", max_val: float = 100) -> go.Figure:
    """Gauge/termometro de risco."""
    if value < max_val * 0.33:
        color = COLORS["success"]
    elif value < max_val * 0.66:
        color = COLORS["warning"]
    else:
        color = COLORS["danger"]

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        title=dict(text=title, font=dict(size=14, color=COLORS["text_secondary"])),
        number=dict(font=dict(color=COLORS["text_primary"])),
        gauge=dict(
            axis=dict(range=[0, max_val], tickfont=dict(color=COLORS["text_muted"])),
            bar=dict(color=color),
            bgcolor=COLORS["bg_tertiary"],
            borderwidth=0,
            steps=[
                dict(range=[0, max_val * 0.33], color=COLORS["success_bg"]),
                dict(range=[max_val * 0.33, max_val * 0.66], color=COLORS["warning_bg"]),
                dict(range=[max_val * 0.66, max_val], color=COLORS["danger_bg"]),
            ],
        ),
    ))

    fig.update_layout(height=250, margin=dict(l=20, r=20, t=40, b=20))
    return fig


def create_impact_waterfall(
    stages: list[str],
    impacts: list[float],
    title: str = "Propagacao do Impacto",
) -> go.Figure:
    """Grafico waterfall mostrando propagacao do impacto pela cadeia."""
    colors = [COLORS["danger"] if v < 0 else COLORS["success"] for v in impacts]

    fig = go.Figure(go.Waterfall(
        x=stages,
        y=impacts,
        connector=dict(line=dict(color=COLORS["border"])),
        increasing=dict(marker=dict(color=COLORS["success"])),
        decreasing=dict(marker=dict(color=COLORS["danger"])),
        totals=dict(marker=dict(color=COLORS["accent"])),
    ))

    fig.update_layout(
        title=title,
        height=300,
        showlegend=False,
    )
    return fig
