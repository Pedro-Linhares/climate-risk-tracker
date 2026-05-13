"""
Gerador de diagramas Sankey para visualizar a cadeia causal
Clima -> Operacao -> Financeiro -> Credito.
"""

import plotly.graph_objects as go

from config.theme import COLORS
from src.models.causal_chain import get_chain


def build_sankey_figure(subsector_id: str) -> go.Figure | None:
    """Constroi um diagrama Sankey para a cadeia causal de um subsetor."""
    chain = get_chain(subsector_id)
    if not chain:
        return None

    stages = chain["stages"]
    elasticities = chain["elasticities"]

    # Build nodes: each variable is a node
    node_labels = []
    node_colors = []
    node_x = []
    node_y = []

    # Map stage -> x position (evenly distributed)
    num_stages = len(stages)

    for stage_idx, stage in enumerate(stages):
        x_pos = (stage_idx + 0.5) / num_stages
        num_vars = len(stage["variables"])
        for var_idx, var in enumerate(stage["variables"]):
            node_labels.append(f"{var['name']}\n({var['unit']})")
            node_colors.append(stage["color"])
            node_x.append(x_pos)
            # Distribute y positions
            if num_vars == 1:
                y_pos = 0.5
            else:
                y_pos = (var_idx + 0.5) / num_vars
            node_y.append(y_pos)

    # Build links: connect all variables of stage N to all variables of stage N+1
    sources = []
    targets = []
    values = []
    link_colors = []

    node_offset = 0
    for stage_idx in range(len(stages) - 1):
        current_stage = stages[stage_idx]
        next_stage = stages[stage_idx + 1]
        elast = elasticities.get((current_stage["id"], next_stage["id"]), 0.5)

        current_count = len(current_stage["variables"])
        next_count = len(next_stage["variables"])
        next_offset = node_offset + current_count

        for i in range(current_count):
            for j in range(next_count):
                sources.append(node_offset + i)
                targets.append(next_offset + j)
                # Value proportional to elasticity and distributed evenly
                values.append(max(elast * 10 / (current_count * next_count), 1))
                # Semi-transparent version of the stage color
                color = current_stage["color"]
                link_colors.append(f"rgba({_hex_to_rgb(color)}, 0.3)")

        node_offset += current_count

    fig = go.Figure(data=[go.Sankey(
        arrangement="snap",
        node=dict(
            pad=15,
            thickness=20,
            line=dict(color=COLORS["border"], width=0.5),
            label=node_labels,
            color=node_colors,
            x=node_x,
            y=node_y,
        ),
        link=dict(
            source=sources,
            target=targets,
            value=values,
            color=link_colors,
        ),
    )])

    fig.update_layout(
        title=f"Cadeia Causal - {chain['name']}",
        title_font_size=14,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
    )

    return fig


def _hex_to_rgb(hex_color: str) -> str:
    """Converte cor hex para string 'r, g, b'."""
    hex_color = hex_color.lstrip("#")
    r, g, b = int(hex_color[:2], 16), int(hex_color[2:4], 16), int(hex_color[4:6], 16)
    return f"{r}, {g}, {b}"
