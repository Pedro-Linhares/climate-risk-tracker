"""
Plotly Scattergeo map builders for Brazilian energy risk visualization.

All maps use dark theme consistent with app palette.
All functions return go.Figure — rendered via ChartWidget.set_figure().
"""

from __future__ import annotations

import math
import random
from typing import Optional

import pandas as pd
import plotly.graph_objects as go

from config.theme import COLORS

_BG1  = COLORS["bg_primary"]
_BG2  = COLORS["bg_secondary"]
_BORD = COLORS["border"]
_TXTP = COLORS["text_primary"]
_TXTS = COLORS["text_secondary"]
_TXTM = COLORS["text_muted"]

# Risk colour stops shared across maps
_RISK_SCALE = [
    [0.0,  "#FF3D00"],   # critical
    [0.3,  "#FF6D00"],
    [0.5,  "#FFB300"],   # attention
    [0.7,  "#4FC3F7"],   # normal
    [1.0,  "#00E5FF"],   # good
]

_WATER_SCALE = [
    [0.0,  "#B71C1C"],
    [0.3,  "#E53935"],
    [0.5,  "#FFB300"],
    [0.7,  "#4FC3F7"],
    [1.0,  "#006064"],
]


def _geo_base(fig: go.Figure) -> go.Figure:
    """Apply Brazil-centred dark geo layout to figure."""
    fig.update_geos(
        scope="world",
        projection_type="natural earth",
        center=dict(lat=-14.5, lon=-52.0),
        lataxis_range=[-34.0, 6.0],
        lonaxis_range=[-74.0, -33.0],
        showland=True,   landcolor="#232730",
        showocean=True,  oceancolor="#0E1117",
        showcoastlines=True, coastlinecolor="#3A3D46",
        showlakes=True,  lakecolor="#0E1117",
        showrivers=True, rivercolor="#1C2B3A",
        showframe=False,
        showcountries=True, countrycolor="#3A3D46",
        showsubunits=True, subunitcolor="#2D3038",
    )
    fig.update_layout(
        paper_bgcolor=_BG2,
        geo_bgcolor=_BG2,
        margin=dict(l=0, r=0, t=0, b=0),
        font=dict(color=_TXTP, family="Segoe UI, Arial, sans-serif", size=11),
        showlegend=True,
        legend=dict(
            bgcolor="rgba(26,29,35,0.85)",
            bordercolor=_BORD,
            borderwidth=1,
            font=dict(color=_TXTS, size=10),
            x=0.01, y=0.01,
            xanchor="left", yanchor="bottom",
        ),
        hoverlabel=dict(
            bgcolor=_BG1, bordercolor=_BORD,
            font=dict(color=_TXTP, size=12),
        ),
    )
    return fig


def _empty_map(message: str = "Dados não disponíveis") -> go.Figure:
    """Returns an empty map with a centred message."""
    fig = go.Figure()
    fig.add_annotation(
        text=f"<i>{message}</i>",
        xref="paper", yref="paper", x=0.5, y=0.5,
        showarrow=False,
        font=dict(color=_TXTM, size=14),
    )
    fig.update_layout(
        paper_bgcolor=_BG2,
        geo_bgcolor=_BG2,
        margin=dict(l=0, r=0, t=0, b=0),
    )
    return _geo_base(fig)


# ── Hydro maps ────────────────────────────────────────────────────────────────

def build_ear_subsystem_map(ear_by_sub: dict[str, float] | None = None) -> go.Figure:
    """
    Bubble map: EAR% per ONS subsystem.
    ear_by_sub: {"SE": 68.4, "S": 72.1, "NE": 54.8, "N": 81.2}
    """
    from src.data.geo_data import ONS_SUBSYSTEMS

    defaults = {"SE": 68.0, "S": 72.0, "NE": 55.0, "N": 80.0}
    data = defaults if ear_by_sub is None else {**defaults, **ear_by_sub}

    lats, lons, names, vals, colors, sizes, texts = [], [], [], [], [], [], []
    for sid, info in ONS_SUBSYSTEMS.items():
        v = data.get(sid, 60.0)
        lats.append(info["lat"])
        lons.append(info["lon"])
        names.append(info["name"])
        vals.append(v)
        # colour by risk threshold
        if v < 30:
            c = "#FF3D00"
        elif v < 50:
            c = "#FF6D00"
        elif v < 70:
            c = "#FFB300"
        else:
            c = "#4FC3F7"
        colors.append(c)
        sizes.append(max(30, v * 0.9))
        texts.append(f"{v:.1f}%")

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers+text",
        text=texts,
        textposition="top center",
        textfont=dict(size=12, color=_TXTP),
        marker=dict(
            size=sizes,
            color=vals,
            colorscale=_WATER_SCALE,
            cmin=0, cmax=100,
            colorbar=dict(
                title=dict(text="EAR (%)", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1,
                bordercolor=_BORD,
                thickness=12,
                len=0.6,
                x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.25)", width=1),
            sizemode="area",
            sizeref=0.4,
            opacity=0.88,
        ),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "EAR: <b>%{customdata[1]:.1f}%</b><br>"
            "Cap. Instalada: %{customdata[2]:.0f} GW"
            "<extra></extra>"
        ),
        customdata=[
            [info["name"], data.get(sid, 60.0), info["capacity_gw"]]
            for sid, info in ONS_SUBSYSTEMS.items()
        ],
        name="Subsistema ONS",
    ))
    _geo_base(fig)

    # Risk legend annotations
    for label, color, threshold in [
        ("≥ 70% Normal", "#4FC3F7", None),
        ("50–70% Atenção", "#FFB300", None),
        ("< 50% Crítico", "#FF3D00", None),
    ]:
        fig.add_trace(go.Scattergeo(
            lat=[None], lon=[None],
            mode="markers",
            marker=dict(size=10, color=color),
            name=label,
            showlegend=True,
        ))
    return fig


def build_hydro_plants_map(
    plants: list[dict] | None = None,
    ear_by_sub: dict[str, float] | None = None,
) -> go.Figure:
    """Point map of major hydropower plants, coloured by subsystem EAR risk."""
    from src.data.geo_data import HYDRO_PLANTS, HYDRO_BASINS

    if plants is None:
        plants = HYDRO_PLANTS

    ear = {"SE": 68.0, "S": 72.0, "NE": 55.0, "N": 80.0}
    if ear_by_sub:
        ear.update(ear_by_sub)

    def _risk_color(sub: str) -> str:
        v = ear.get(sub, 65.0)
        if v < 30: return "#FF3D00"
        if v < 50: return "#FF6D00"
        if v < 70: return "#FFB300"
        return "#4FC3F7"

    fig = go.Figure()

    # Basin outlines as faint markers
    basin_lats = [b["lat"] for b in HYDRO_BASINS]
    basin_lons = [b["lon"] for b in HYDRO_BASINS]
    basin_names = [b["name"] for b in HYDRO_BASINS]
    fig.add_trace(go.Scattergeo(
        lat=basin_lats, lon=basin_lons,
        mode="markers",
        marker=dict(size=40, color="rgba(79,195,247,0.06)", line=dict(color="rgba(79,195,247,0.25)", width=1)),
        hovertemplate="<b>%{text}</b><extra></extra>",
        text=basin_names,
        name="Bacias Hidrográficas",
        showlegend=True,
    ))

    # Plants grouped by subsystem for legend
    for sub_id, sub_label in [("SE","SE/CO"),("S","Sul"),("NE","Nordeste"),("N","Norte")]:
        sub_plants = [p for p in plants if p["sub"] == sub_id]
        if not sub_plants:
            continue
        color = _risk_color(sub_id)
        fig.add_trace(go.Scattergeo(
            lat=[p["lat"] for p in sub_plants],
            lon=[p["lon"] for p in sub_plants],
            mode="markers",
            marker=dict(
                size=[max(10, math.log10(p["mw"]+1) * 6) for p in sub_plants],
                color=color,
                line=dict(color="rgba(255,255,255,0.31)", width=0.8),
                sizemode="area",
                sizeref=0.08,
                opacity=0.85,
            ),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Potência: %{customdata[0]:,d} MW<br>"
                "Rio: %{customdata[1]}<br>"
                "Subsistema: %{customdata[2]}"
                "<extra></extra>"
            ),
            text=[p["name"] for p in sub_plants],
            customdata=[[p["mw"], p["river"], sub_label] for p in sub_plants],
            name=f"Subsistema {sub_label}",
            showlegend=True,
        ))

    _geo_base(fig)
    return fig


def build_precip_anomaly_map(
    anomaly_by_region: dict[str, float] | None = None,
    weather_df: "pd.DataFrame | None" = None,
) -> go.Figure:
    """
    Bubble map: precipitation anomaly % per state.
    Uses regional data distributed to state level with small jitter.
    """
    from src.data.geo_data import BR_STATES

    # Build regional defaults or from weather_df
    regional = {"norte": -5.0, "nordeste": -18.0, "sudeste": -22.0, "sul": 12.0, "centro_oeste": -8.0}
    if anomaly_by_region:
        regional.update(anomaly_by_region)

    rng = random.Random(42)  # deterministic jitter

    lats, lons, names, vals, sizes = [], [], [], [], []
    for code, info in BR_STATES.items():
        base = regional.get(info["region"], 0.0)
        v = base + rng.uniform(-10, 10)
        lats.append(info["lat"])
        lons.append(info["lon"])
        names.append(f"{info['name']} ({code})")
        vals.append(round(v, 1))
        sizes.append(max(8, abs(v) * 0.6 + 8))

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers",
        marker=dict(
            size=sizes,
            color=vals,
            colorscale=[
                [0.0,  "#FF3D00"],
                [0.25, "#FF8F00"],
                [0.45, "#FFB300"],
                [0.5,  "#EEEEEE"],
                [0.6,  "#81D4FA"],
                [0.8,  "#29B6F6"],
                [1.0,  "#006064"],
            ],
            cmin=-50, cmax=50,
            colorbar=dict(
                title=dict(text="Anomalia (%)", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1,
                bordercolor=_BORD,
                thickness=12,
                len=0.6,
                x=1.01,
                ticksuffix="%",
            ),
            line=dict(color="rgba(255,255,255,0.12)", width=0.5),
            sizemode="area",
            sizeref=0.15,
            opacity=0.82,
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Anomalia precipitação: <b>%{marker.color:+.1f}%</b>"
            "<extra></extra>"
        ),
        text=names,
        name="Anomalia Precipitação",
    ))
    # Zero line annotation
    fig.add_trace(go.Scattergeo(lat=[None], lon=[None], mode="markers",
        marker=dict(size=10, color="#EEEEEE"), name="Média histórica (ref.)", showlegend=True))
    fig.add_trace(go.Scattergeo(lat=[None], lon=[None], mode="markers",
        marker=dict(size=10, color="#FF3D00"), name="Déficit crítico (< −25%)", showlegend=True))
    fig.add_trace(go.Scattergeo(lat=[None], lon=[None], mode="markers",
        marker=dict(size=10, color="#006064"), name="Excedente (> +25%)", showlegend=True))
    return _geo_base(fig)


# ── Wind maps ─────────────────────────────────────────────────────────────────

def build_wind_speed_map(
    wind_by_state: dict[str, float] | None = None,
) -> go.Figure:
    """Bubble map: wind speed (m/s) per state, sized by value."""
    from src.data.geo_data import BR_STATES, WIND_BASELINE_MS

    if wind_by_state is None:
        wind_by_state = WIND_BASELINE_MS

    lats, lons, names, vals = [], [], [], []
    for code, info in BR_STATES.items():
        v = wind_by_state.get(code, WIND_BASELINE_MS.get(code, 4.5))
        lats.append(info["lat"])
        lons.append(info["lon"])
        names.append(f"{info['name']} ({code})")
        vals.append(round(v, 1))

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers",
        marker=dict(
            size=vals,
            color=vals,
            colorscale=[
                [0.0, "#B0BEC5"],
                [0.3, "#4FC3F7"],
                [0.6, "#0288D1"],
                [0.8, "#26C6DA"],
                [1.0, "#00E5FF"],
            ],
            cmin=2.0, cmax=9.0,
            colorbar=dict(
                title=dict(text="Vento (m/s)", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1,
                bordercolor=_BORD,
                thickness=12,
                len=0.6,
                x=1.01,
                ticksuffix=" m/s",
            ),
            line=dict(color="rgba(255,255,255,0.12)", width=0.5),
            sizemode="area",
            sizeref=0.3,
            opacity=0.85,
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Velocidade média: <b>%{marker.color:.1f} m/s</b>"
            "<extra></extra>"
        ),
        text=names,
        name="Velocidade do Vento",
    ))
    return _geo_base(fig)


def build_wind_farms_map(clusters: list[dict] | None = None) -> go.Figure:
    """Point/bubble map of wind farm clusters, sized by installed GW."""
    from src.data.geo_data import WIND_CLUSTERS

    if clusters is None:
        clusters = WIND_CLUSTERS

    lats = [c["lat"] for c in clusters]
    lons = [c["lon"] for c in clusters]
    names = [c["name"] for c in clusters]
    gws  = [c["gw"] for c in clusters]

    fig = go.Figure()
    labels = [f"{n}  ({g:.1f} GW)" for n, g in zip(names, gws)]
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers+text",
        text=labels,
        textposition="top right",
        textfont=dict(size=10, color=_TXTS),
        marker=dict(
            size=gws,
            color=gws,
            colorscale=[[0,"#26C6DA"],[0.5,"#00ACC1"],[1,"#006064"]],
            cmin=0, cmax=14,
            colorbar=dict(
                title=dict(text="GW Inst.", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1, bordercolor=_BORD,
                thickness=12, len=0.5, x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.25)", width=1),
            sizemode="area",
            sizeref=0.25,
            opacity=0.88,
            symbol="diamond",
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Capacidade: <b>%{customdata:.1f} GW</b>"
            "<extra></extra>"
        ),
        customdata=gws,
        name="Parque Eólico",
    ))
    return _geo_base(fig)


# ── Solar maps ────────────────────────────────────────────────────────────────

def build_solar_irradiation_map(
    ghi_by_state: dict[str, float] | None = None,
) -> go.Figure:
    """Bubble map: GHI solar irradiation per state (kWh/m²/day)."""
    from src.data.geo_data import BR_STATES, SOLAR_GHI_BASELINE

    if ghi_by_state is None:
        ghi_by_state = SOLAR_GHI_BASELINE

    lats, lons, names, vals = [], [], [], []
    for code, info in BR_STATES.items():
        v = ghi_by_state.get(code, SOLAR_GHI_BASELINE.get(code, 5.0))
        lats.append(info["lat"])
        lons.append(info["lon"])
        names.append(f"{info['name']} ({code})")
        vals.append(round(v, 2))

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers",
        marker=dict(
            size=[v * 4 for v in vals],
            color=vals,
            colorscale=[
                [0.0, "#4A148C"],
                [0.2, "#E65100"],
                [0.5, "#F57F17"],
                [0.7, "#FDD835"],
                [0.9, "#FFEE58"],
                [1.0, "#FFFFFF"],
            ],
            cmin=3.5, cmax=6.5,
            colorbar=dict(
                title=dict(text="GHI (kWh/m²/dia)", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1, bordercolor=_BORD,
                thickness=12, len=0.6, x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.12)", width=0.5),
            sizemode="area",
            sizeref=0.5,
            opacity=0.85,
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Irradiação: <b>%{marker.color:.2f} kWh/m²/dia</b>"
            "<extra></extra>"
        ),
        text=names,
        name="Irradiação Solar (GHI)",
    ))
    return _geo_base(fig)


def build_solar_plants_map(plants: list[dict] | None = None) -> go.Figure:
    """Point map of major solar plants sized by installed MWp."""
    from src.data.geo_data import SOLAR_PLANTS

    if plants is None:
        plants = SOLAR_PLANTS

    lats = [p["lat"] for p in plants]
    lons = [p["lon"] for p in plants]
    names = [p["name"] for p in plants]
    mwps = [p["mwp"] for p in plants]

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers+text",
        text=[f"{n}  {m} MWp" for n, m in zip(names, mwps)],
        textposition="top right",
        textfont=dict(size=9, color=_TXTS),
        marker=dict(
            size=[max(10, m/20) for m in mwps],
            color=mwps,
            colorscale=[[0,"#F57F17"],[0.5,"#FDD835"],[1,"#FFEE58"]],
            cmin=100, cmax=450,
            colorbar=dict(
                title=dict(text="MWp", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1, bordercolor=_BORD,
                thickness=12, len=0.5, x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.25)", width=1),
            sizemode="area",
            sizeref=0.3,
            opacity=0.88,
            symbol="star",
        ),
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Capacidade: <b>%{customdata[1]} MWp</b>"
            "<extra></extra>"
        ),
        customdata=[[n, m] for n, m in zip(names, mwps)],
        name="Usina Solar",
    ))
    return _geo_base(fig)


# ── Thermal / Biomass maps ────────────────────────────────────────────────────

def build_thermal_plants_map(plants: list[dict] | None = None) -> go.Figure:
    """Point map of thermal plants, coloured by fuel type."""
    from src.data.geo_data import THERMAL_PLANTS

    if plants is None:
        plants = THERMAL_PLANTS

    fuel_colors = {
        "gas":     "#FF7043",
        "carvao":  "#546E7A",
        "oleo":    "#8D6E63",
        "nuclear": "#AB47BC",
    }
    fuel_labels = {
        "gas": "Gás Natural", "carvao": "Carvão",
        "oleo": "Óleo", "nuclear": "Nuclear",
    }

    fig = go.Figure()
    for fuel, label in fuel_labels.items():
        fp = [p for p in plants if p["fuel"] == fuel]
        if not fp:
            continue
        fig.add_trace(go.Scattergeo(
            lat=[p["lat"] for p in fp],
            lon=[p["lon"] for p in fp],
            mode="markers",
            marker=dict(
                size=[max(10, p["mw"]/100) for p in fp],
                color=fuel_colors[fuel],
                line=dict(color="rgba(255,255,255,0.31)", width=0.8),
                sizemode="area",
                sizeref=0.2,
                opacity=0.85,
            ),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Combustível: " + label + "<br>"
                "Potência: %{customdata:,d} MW"
                "<extra></extra>"
            ),
            text=[p["name"] for p in fp],
            customdata=[p["mw"] for p in fp],
            name=label,
            showlegend=True,
        ))
    return _geo_base(fig)


def build_fire_spots_map(
    fire_by_region: dict[str, int] | None = None,
) -> go.Figure:
    """Bubble map: fire spots count per biomass/agriculture region."""
    from src.data.geo_data import BIOMASS_REGIONS, BR_STATES

    # Fallback: generate realistic counts per region
    rng = random.Random(7)
    region_fire = fire_by_region or {
        "norte": 4200, "nordeste": 1850, "centro_oeste": 3100,
        "sudeste": 980, "sul": 420,
    }

    lats, lons, names, vals = [], [], [], []
    for code, info in BR_STATES.items():
        base = region_fire.get(info["region"], 500)
        v = int(base * info.get("fire_weight", 1.0) / 27 * rng.uniform(0.6, 1.4))
        lats.append(info["lat"])
        lons.append(info["lon"])
        names.append(f"{info['name']} ({code})")
        vals.append(v)

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers",
        marker=dict(
            size=[max(5, math.log10(v + 1) * 6) for v in vals],
            color=vals,
            colorscale=[
                [0.0, "#FFF9C4"],
                [0.3, "#FFB300"],
                [0.6, "#E65100"],
                [1.0, "#B71C1C"],
            ],
            cmin=0, cmax=800,
            colorbar=dict(
                title=dict(text="Focos (30d)", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1, bordercolor=_BORD,
                thickness=12, len=0.6, x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.12)", width=0.5),
            sizemode="area",
            sizeref=0.25,
            opacity=0.85,
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Focos de queimada: <b>%{marker.color:,.0f}</b>"
            "<extra></extra>"
        ),
        text=names,
        name="Focos de Queimada",
    ))
    return _geo_base(fig)


def build_biomass_regions_map(
    regions: list[dict] | None = None,
    risk_by_region: dict[str, float] | None = None,
) -> go.Figure:
    """Bubble map of biomass/cane production regions with risk overlay."""
    from src.data.geo_data import BIOMASS_REGIONS

    if regions is None:
        regions = BIOMASS_REGIONS

    risk = risk_by_region or {}

    lats = [r["lat"] for r in regions]
    lons = [r["lon"] for r in regions]
    names = [r["name"] for r in regions]
    prods = [r["rel_prod"] for r in regions]
    risk_vals = [risk.get(r["name"], r["rel_prod"] * 0.6) for r in regions]

    fig = go.Figure()
    fig.add_trace(go.Scattergeo(
        lat=lats, lon=lons,
        mode="markers+text",
        text=names,
        textposition="top right",
        textfont=dict(size=9, color=_TXTS),
        marker=dict(
            size=[max(12, p * 40) for p in prods],
            color=risk_vals,
            colorscale=[[0,"#66BB6A"],[0.5,"#FFB300"],[1,"#FF3D00"]],
            cmin=0, cmax=1,
            colorbar=dict(
                title=dict(text="Índice de Risco", font=dict(color=_TXTS, size=11)),
                tickfont=dict(color=_TXTS, size=10),
                bgcolor=_BG1, bordercolor=_BORD,
                thickness=12, len=0.5, x=1.01,
            ),
            line=dict(color="rgba(255,255,255,0.25)", width=1),
            sizemode="area",
            sizeref=0.4,
            opacity=0.85,
            symbol="hexagon",
        ),
        hovertemplate=(
            "<b>%{text}</b><br>"
            "Produção relativa: <b>%{customdata[0]:.0%}</b><br>"
            "Índice risco hídrico: <b>%{marker.color:.2f}</b>"
            "<extra></extra>"
        ),
        customdata=[[p] for p in prods],
        name="Região Sucroenergética",
    ))
    return _geo_base(fig)
