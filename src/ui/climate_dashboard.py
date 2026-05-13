"""
Dashboard de Monitoramento de Riscos Climáticos Físicos — Energia Elétrica.

Substitui a área vazia da Página 2. Layout vertical rolável com:
  FilterBar → ExecutiveSummary → 8 ChartCards

Dados reais: Open-Meteo (precipitação, temperatura), ONS (EAR), INPE (queimadas).
Dados mock: Vazão/ANA, Alertas/CEMADEN, ENA/MLT.
"""

from __future__ import annotations

import math
import random
from datetime import date, datetime, timedelta

import pandas as pd
import plotly.graph_objects as go

from PySide6.QtCore import Qt, QThread, Signal, QObject
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QComboBox, QFrame, QHBoxLayout, QLabel,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from config.theme import COLORS
from src.ui.components.chart_widget import ChartWidget

# ── Constantes ────────────────────────────────────────────────────────────────

_RISK = {
    "normal":  {"label": "Normal",  "color": "#00C853", "bg": "#00C85318"},
    "atencao": {"label": "Atenção", "color": "#FFB300", "bg": "#FFB30018"},
    "critico": {"label": "Crítico", "color": "#FF3D00", "bg": "#FF3D0018"},
}

_REGIONS = [
    ("all",          "Todo Brasil"),
    ("sudeste",      "Sudeste"),
    ("sul",          "Sul"),
    ("nordeste",     "Nordeste"),
    ("norte",        "Norte"),
    ("centro_oeste", "Centro-Oeste"),
]

_PERIODS = [
    ("30",  "30 dias"),
    ("90",  "90 dias"),
    ("365", "12 meses"),
]

_WEATHER_LOC = {
    "all": "sudeste", "sudeste": "sudeste", "sul": "sul",
    "nordeste": "nordeste", "norte": "norte", "centro_oeste": "sudeste",
}

_EAR_SUB = {
    "all": "Sudeste", "sudeste": "Sudeste", "sul": "Sul",
    "nordeste": "Nordeste", "norte": "Norte", "centro_oeste": "Sudeste",
}

def _rgba(hex_color: str, alpha: float) -> str:
    """Converte '#RRGGBB' em 'rgba(r,g,b,a)' (Plotly não aceita hex de 8 dígitos)."""
    h = hex_color.lstrip("#")
    if len(h) >= 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgba({r},{g},{b},{alpha})"
    return hex_color


_BG2   = COLORS["bg_secondary"]
_BG1   = COLORS["bg_primary"]
_BORD  = COLORS["border"]
_TXTP  = COLORS["text_primary"]
_TXTS  = COLORS["text_secondary"]
_TXTM  = COLORS["text_muted"]
_ACNT  = COLORS["accent"]

# ── Utilitários de layout ─────────────────────────────────────────────────────

def _sep(h: int = 1) -> QFrame:
    s = QFrame()
    s.setFrameShape(QFrame.Shape.HLine)
    s.setFixedHeight(h)
    s.setStyleSheet(f"background:{_BORD};")
    return s


def _risk_badge(level: str) -> QLabel:
    r = _RISK.get(level, _RISK["normal"])
    lbl = QLabel(f"  {r['label']}  ")
    lbl.setStyleSheet(f"""
        QLabel {{
            background:{r['bg']}; color:{r['color']};
            border:1px solid {r['color']}60;
            border-radius:9px; font-size:11px; font-weight:bold;
            padding:2px 0;
        }}
    """)
    return lbl


def _dark_layout() -> dict:
    """Plotly layout base tema escuro."""
    return dict(
        paper_bgcolor=_BG2, plot_bgcolor=_BG2,
        font=dict(color=_TXTP, family="Segoe UI, Arial, sans-serif", size=12),
        xaxis=dict(gridcolor=_BORD, linecolor=_BORD, zerolinecolor=_BORD,
                   tickfont=dict(color=_TXTS), tickformat="%b/%y"),
        yaxis=dict(gridcolor=_BORD, linecolor=_BORD, zerolinecolor=_BORD,
                   tickfont=dict(color=_TXTS)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=_TXTS)),
        margin=dict(l=50, r=20, t=20, b=40),
        hovermode="x unified",
        hoverlabel=dict(bgcolor=_BG1, bordercolor=_BORD,
                        font=dict(color=_TXTP, size=12)),
    )


# ── Worker de dados ───────────────────────────────────────────────────────────

class _DataWorker(QObject):
    ready = Signal(dict)

    def __init__(self, region: str, period: int):
        super().__init__()
        self._region = region
        self._period = period

    def run(self):
        data: dict = {
            "region": self._region, "period": self._period,
            "weather": None, "ear": None, "fires": None, "ons": None,
        }
        try:
            from src.data.data_loader import get_weather_timeseries
            data["weather"] = get_weather_timeseries(
                location=_WEATHER_LOC.get(self._region, "sudeste"), days=365
            )
        except Exception:
            pass

        try:
            from src.data.data_loader import get_ear_timeseries
            data["ear"] = get_ear_timeseries(
                subsistema=_EAR_SUB.get(self._region, "Sudeste"), days=365
            )
        except Exception:
            pass

        try:
            from src.data.inpe_client import fetch_fire_spots
            fires = fetch_fire_spots(days=30)
            # Garantir que sempre seja dict (ou None) — nunca int
            if isinstance(fires, dict):
                data["fires"] = fires
        except Exception as e:
            print(f"[climate_dashboard] inpe falhou: {e}")

        try:
            from src.data.ons_extended import get_all_ons_metrics
            data["ons"] = get_all_ons_metrics()
        except Exception:
            pass

        self.ready.emit(data)


# ── Geração de figuras Plotly ─────────────────────────────────────────────────

def _fig_precipitation(df: pd.DataFrame, days: int) -> go.Figure | None:
    if df is None or df.empty:
        return None
    col = "precipitation_sum"
    if col not in df.columns:
        return None

    df = df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).tail(days)

    hist_mean = df[col].mean()
    # Anomalia percentual (vs média do período)
    df["anomalia"] = ((df[col] - hist_mean) / max(hist_mean, 0.01) * 100).round(1)
    # Média móvel 7 dias
    df["mm7"] = df[col].rolling(7, min_periods=1).mean()

    fig = go.Figure()
    # Barras de precipitação
    colors_bar = [
        "#FF3D00" if v < hist_mean * 0.5 else
        "#FFB300" if v < hist_mean * 0.8 else
        "#4FC3F7"
        for v in df[col]
    ]
    fig.add_trace(go.Bar(
        x=df["date"], y=df[col], name="Precipitação (mm)",
        marker_color=colors_bar, opacity=0.7,
        hovertemplate="%{x|%d/%m/%Y}<br><b>%{y:.1f} mm</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["mm7"], name="Média móvel 7d",
        line=dict(color="#4FC3F7", width=2), mode="lines",
        hovertemplate="%{x|%d/%m/%Y}<br>MM7: %{y:.1f} mm<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=[hist_mean] * len(df), name="Média histórica",
        line=dict(color="#FFB300", width=1.5, dash="dash"), mode="lines",
        hovertemplate=f"Média: {hist_mean:.1f} mm<extra></extra>",
    ))
    lay = _dark_layout()
    lay["yaxis"]["title"] = "mm/dia"
    lay["legend"] = dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)",
                         font=dict(color=_TXTS))
    fig.update_layout(**lay)
    return fig


def _fig_ear(df: pd.DataFrame, days: int) -> go.Figure | None:
    if df is None or df.empty:
        return None
    if "ear_pct" not in df.columns:
        return None

    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", "ear_pct"]).tail(days)

    last_val = df["ear_pct"].iloc[-1]
    color_line = "#FF3D00" if last_val < 30 else "#FFB300" if last_val < 50 else "#66BB6A"

    fig = go.Figure()
    # Faixas de alerta
    x_range = [df["date"].iloc[0], df["date"].iloc[-1]]
    fig.add_hrect(y0=0,  y1=30,  fillcolor=_rgba("#FF3D00", 0.07), line_width=0, layer="below")
    fig.add_hrect(y0=30, y1=50,  fillcolor=_rgba("#FFB300", 0.07), line_width=0, layer="below")
    fig.add_hrect(y0=50, y1=100, fillcolor=_rgba("#00C853", 0.04), line_width=0, layer="below")

    fig.add_trace(go.Scatter(
        x=df["date"], y=df["ear_pct"],
        fill="tozeroy", fillcolor=_rgba(color_line, 0.16),
        line=dict(color=color_line, width=2.5), name="EAR (%)",
        hovertemplate="%{x|%d/%m/%Y}<br><b>%{y:.1f}%</b><extra></extra>",
    ))
    # Linha de atenção
    fig.add_hline(y=50, line_dash="dash", line_color="#FFB300", line_width=1,
                  annotation_text="Atenção 50%", annotation_font_color="#FFB300",
                  annotation_font_size=10)
    fig.add_hline(y=30, line_dash="dash", line_color="#FF3D00", line_width=1,
                  annotation_text="Crítico 30%", annotation_font_color="#FF3D00",
                  annotation_font_size=10)

    lay = _dark_layout()
    lay["yaxis"]["title"] = "EAR (%)"
    lay["yaxis"]["range"] = [0, 105]
    fig.update_layout(**lay)
    return fig


def _fig_temperature(df: pd.DataFrame, days: int) -> go.Figure | None:
    if df is None or df.empty:
        return None
    col_max = "temperature_2m_max" if "temperature_2m_max" in df.columns else None
    col_mean = "temperature_2m_mean" if "temperature_2m_mean" in df.columns else None
    if not col_max and not col_mean:
        return None

    df = df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date"]).tail(days)

    fig = go.Figure()
    if col_max:
        colors_max = [
            "#FF3D00" if v > 38 else "#FFB300" if v > 34 else "#66BB6A"
            for v in df[col_max].fillna(0)
        ]
        fig.add_trace(go.Scatter(
            x=df["date"], y=df[col_max], name="Temp. máxima (°C)",
            line=dict(color="#FF7043", width=2.5),
            fill="tonexty" if col_mean else "tozeroy",
            fillcolor=_rgba("#FF7043", 0.09),
            hovertemplate="%{x|%d/%m/%Y}<br>Máx: <b>%{y:.1f}°C</b><extra></extra>",
        ))
    if col_mean:
        fig.add_trace(go.Scatter(
            x=df["date"], y=df[col_mean], name="Temp. média (°C)",
            line=dict(color="#FFCA28", width=1.5, dash="dot"),
            hovertemplate="%{x|%d/%m/%Y}<br>Média: %{y:.1f}°C<extra></extra>",
        ))
    # Limiar de atenção
    fig.add_hline(y=35, line_dash="dash", line_color="#FFB300", line_width=1,
                  annotation_text="Atenção 35°C", annotation_font_color="#FFB300",
                  annotation_font_size=10)

    lay = _dark_layout()
    lay["yaxis"]["title"] = "°C"
    lay["legend"] = dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)",
                         font=dict(color=_TXTS))
    fig.update_layout(**lay)
    return fig


def _fig_fires(fires_data: dict | None, days: int) -> go.Figure | None:
    """Focos de queimada mensais (mock histórico + dado atual do INPE)."""
    # Mock mensal dos últimos 12 meses com pico em agosto/setembro (Brasil)
    random.seed(42)
    today = date.today()
    months = []
    values = []
    base_pattern = [30, 25, 35, 45, 80, 200, 350, 600, 800, 500, 150, 50]  # jan-dez
    for i in range(12, 0, -1):
        m = today.replace(day=1) - timedelta(days=30 * (i - 1))
        months.append(m)
        v = base_pattern[(m.month - 1) % 12]
        v += random.randint(-int(v * 0.2), int(v * 0.2))
        values.append(max(0, v))

    # Substituir último mês com dado real se disponível
    if fires_data and fires_data.get("total_br"):
        values[-1] = fires_data["total_br"]

    colors = [
        "#FF3D00" if v > 500 else "#FFB300" if v > 200 else "#66BB6A"
        for v in values
    ]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=[m.strftime("%b/%y") for m in months],
        y=values, name="Focos de calor",
        marker_color=colors,
        hovertemplate="<b>%{x}</b><br>%{y} focos<extra></extra>",
    ))
    if fires_data and fires_data.get("total_cana"):
        fig.add_trace(go.Scatter(
            x=[months[-1].strftime("%b/%y")],
            y=[fires_data["total_cana"]],
            mode="markers", name="Focos cana (mês atual)",
            marker=dict(color="#FFCA28", size=12, symbol="diamond"),
        ))

    lay = _dark_layout()
    lay["yaxis"]["title"] = "Nº focos"
    lay["xaxis"]["tickformat"] = None  # strings, não datas
    lay["xaxis"]["tickfont"] = dict(size=10, color=_TXTS)
    fig.update_layout(**lay)
    return fig


def _fig_river_flow_mock(days: int) -> go.Figure:
    """Vazão natural — dados mock ANA HidroWeb."""
    random.seed(7)
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(days, 0, -1)]
    # Sazonalidade: pico em fev/mar, vale em set/out
    base = [
        800 + 600 * math.sin(math.pi * (d.month - 2) / 6)
        for d in dates
    ]
    values = [max(50, v + random.gauss(0, 50)) for v in base]
    normal_min = [v * 0.6 for v in base]
    normal_max = [v * 1.4 for v in base]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=normal_max, fill=None, mode="lines",
        line=dict(color="rgba(0,0,0,0)"), showlegend=False, hoverinfo="skip",
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=normal_min, fill="tonexty", mode="lines",
        name="Faixa normal",
        line=dict(color="rgba(0,0,0,0)"),
        fillcolor=_rgba("#4FC3F7", 0.09),
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=values, name="Vazão observada (m³/s)",
        line=dict(color="#4FC3F7", width=2.5),
        hovertemplate="%{x|%d/%m/%Y}<br><b>%{y:.0f} m³/s</b><extra></extra>",
    ))

    lay = _dark_layout()
    lay["yaxis"]["title"] = "m³/s"
    fig.update_layout(**lay)
    return fig


def _fig_forecast_mock(df: pd.DataFrame | None) -> go.Figure:
    """Previsão 7 dias — Open-Meteo ou mock."""
    today = date.today()
    days_fwd = [(today + timedelta(days=i)) for i in range(8)]

    if df is not None and not df.empty and "temperature_2m_max" in df.columns:
        last_t = float(df["temperature_2m_max"].iloc[-1])
        last_p = float(df.get("precipitation_sum", pd.Series([5])).iloc[-1])
    else:
        last_t, last_p = 30.0, 5.0

    random.seed(99)
    t_max  = [last_t + random.gauss(0, 2) for _ in days_fwd]
    t_min  = [t - random.uniform(6, 10) for t in t_max]
    precip = [max(0, last_p + random.gauss(0, 4)) for _ in days_fwd]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=days_fwd, y=precip, name="Chuva prevista (mm)",
        marker_color="#4FC3F7", opacity=0.6, yaxis="y2",
        hovertemplate="%{x|%d/%m}<br>Chuva: <b>%{y:.1f} mm</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=days_fwd, y=t_max, name="Temp. máx. (°C)",
        line=dict(color="#FF7043", width=2.5),
        hovertemplate="%{x|%d/%m}<br>Máx: <b>%{y:.1f}°C</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=days_fwd, y=t_min, name="Temp. mín. (°C)",
        line=dict(color="#4FC3F7", width=1.5, dash="dot"),
        hovertemplate="%{x|%d/%m}<br>Mín: <b>%{y:.1f}°C</b><extra></extra>",
    ))

    lay = _dark_layout()
    lay["yaxis"]["title"] = "°C"
    lay["xaxis"]["tickformat"] = "%d/%m"
    lay["yaxis2"] = dict(
        title="mm", overlaying="y", side="right",
        gridcolor=_BORD, tickfont=dict(color=_TXTS),
        showgrid=False,
    )
    lay["legend"] = dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)",
                         font=dict(color=_TXTS))
    fig.update_layout(**lay)
    return fig


def _fig_ena_mock(days: int) -> go.Figure:
    """ENA vs MLT — mock com padrão sazonal realista."""
    random.seed(13)
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(days, 0, -1)]
    # MLT (média de longo prazo) — linha de referência com sazonalidade
    mlt = [
        60000 + 30000 * math.sin(math.pi * (d.month - 1) / 6)
        for d in dates
    ]
    ena_obs = [max(1000, v * (0.70 + 0.40 * random.random()) + random.gauss(0, 2000)) for v in mlt]
    ena_pct = [o / m * 100 for o, m in zip(ena_obs, mlt)]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=dates, y=mlt, name="MLT (referência)",
        line=dict(color="#FFB300", width=1.5, dash="dash"),
        hovertemplate="%{x|%d/%m/%Y}<br>MLT: %{y:,.0f} MWmed<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=dates, y=ena_obs, name="ENA observada (MWmed)",
        line=dict(color="#4FC3F7", width=2.5),
        fill="tonexty", fillcolor=_rgba("#4FC3F7", 0.08),
        hovertemplate="%{x|%d/%m/%Y}<br>ENA: <b>%{y:,.0f} MWmed</b> (%{customdata:.1f}% MLT)<extra></extra>",
        customdata=ena_pct,
    ))
    fig.add_hline(y=0.80 * sum(mlt) / len(mlt), line_dash="dash",
                  line_color="#FF3D00", line_width=1,
                  annotation_text="80% MLT", annotation_font_color="#FF3D00",
                  annotation_font_size=10)

    lay = _dark_layout()
    lay["yaxis"]["title"] = "MWmed"
    lay["legend"] = dict(orientation="h", y=1.08, bgcolor="rgba(0,0,0,0)",
                         font=dict(color=_TXTS))
    fig.update_layout(**lay)
    return fig


# ── Widgets ───────────────────────────────────────────────────────────────────

class _RiskCard(QFrame):
    """Card com título, badge de risco, ChartWidget e interpretação."""

    def __init__(self, title: str, subtitle: str, source: str,
                 interpretation: str, chart_height: int = 300,
                 parent=None):
        super().__init__(parent)
        self._interp_text = interpretation
        self.setStyleSheet(f"""
            _RiskCard, QFrame#riskcard {{
                background:{_BG2};
                border:1px solid {_BORD};
                border-radius:12px;
            }}
        """)
        self.setObjectName("riskcard")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        root = QVBoxLayout(self)
        root.setContentsMargins(20, 18, 20, 18)
        root.setSpacing(10)

        # ── Header ──
        hdr = QHBoxLayout()
        hdr.setSpacing(10)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        t = QLabel(title)
        t.setStyleSheet(
            f"font-size:15px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        title_col.addWidget(t)
        sub = QLabel(subtitle)
        sub.setStyleSheet(f"font-size:11px; color:{_TXTM}; background:transparent;")
        title_col.addWidget(sub)
        hdr.addLayout(title_col, 1)

        self._badge = _risk_badge("normal")
        hdr.addWidget(self._badge, 0, Qt.AlignmentFlag.AlignTop)
        root.addLayout(hdr)

        root.addWidget(_sep())

        # ── Valor atual ──
        self._value_lbl = QLabel("Carregando…")
        self._value_lbl.setStyleSheet(
            f"font-size:13px; color:{_TXTS}; background:transparent;"
        )
        root.addWidget(self._value_lbl)

        # ── Gráfico ──
        self._chart = ChartWidget(min_height=chart_height)
        self._chart.setStyleSheet(f"""
            ChartWidget {{
                background:{_BG2};
                border:1px solid {_BORD};
                border-radius:8px;
            }}
        """)
        self._chart.setMinimumHeight(chart_height)
        root.addWidget(self._chart)

        # ── Footer: fonte + data de referência ──
        footer = QFrame()
        footer.setStyleSheet(f"""
            QFrame {{
                background:{_BG1};
                border:none;
                border-top:1px solid {_BORD};
                border-radius:0 0 6px 6px;
            }}
        """)
        footer_lay = QHBoxLayout(footer)
        footer_lay.setContentsMargins(10, 5, 10, 5)
        footer_lay.setSpacing(6)

        src_icon = QLabel("📊")
        src_icon.setStyleSheet("background:transparent; font-size:11px;")
        footer_lay.addWidget(src_icon)

        src_lbl = QLabel(source)
        src_lbl.setStyleSheet(
            f"font-size:10px; color:{_TXTM}; background:transparent;"
        )
        src_lbl.setWordWrap(False)
        footer_lay.addWidget(src_lbl, 1)

        from datetime import date as _date
        date_lbl = QLabel(_date.today().strftime("Ref.: %d/%m/%Y"))
        date_lbl.setStyleSheet(
            f"font-size:10px; color:{_TXTM}; background:transparent;"
        )
        footer_lay.addWidget(date_lbl)

        root.addWidget(footer)

        # ── Interpretação executiva ──
        interp = QLabel(f"💡  {interpretation}")
        interp.setWordWrap(True)
        interp.setStyleSheet(
            f"font-size:12px; color:{_TXTS}; "
            f"padding:6px 10px; border-radius:6px; "
            f"background:{_BG1}; border:1px solid {_BORD};"
        )
        root.addWidget(interp)

    def set_risk(self, level: str):
        r = _RISK.get(level, _RISK["normal"])
        self._badge.setText(f"  {r['label']}  ")
        self._badge.setStyleSheet(f"""
            QLabel {{
                background:{r['bg']}; color:{r['color']};
                border:1px solid {r['color']}60;
                border-radius:9px; font-size:11px; font-weight:bold;
                padding:2px 0;
            }}
        """)

    def set_current_value(self, text: str):
        self._value_lbl.setText(text)

    def set_figure(self, fig: go.Figure):
        self._chart.set_figure(fig)

    def set_loading(self):
        self._chart.clear()
        self._value_lbl.setText("Buscando dados…")

    def set_unavailable(self):
        self._chart.set_html(f"""
            <html><body style="background:{_BG2}; display:flex; align-items:center;
            justify-content:center; height:100%; margin:0;">
            <p style="color:{_TXTM}; font-family:Segoe UI,Arial;font-size:13px;text-align:center;">
            ⚠️  Fonte temporariamente indisponível<br>
            <span style="font-size:11px;">Tente novamente mais tarde</span></p>
            </body></html>
        """)
        self._value_lbl.setText("Fonte indisponível")


class _FilterBar(QFrame):
    """Barra de filtros: Região, Período."""
    filters_changed = Signal(str, int)  # (region, period_days)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(52)
        self.setStyleSheet(f"""
            QFrame {{
                background:{_BG1};
                border-bottom:1px solid {_BORD};
            }}
            QComboBox {{
                background:{_BG2}; color:{_TXTP};
                border:1px solid {_BORD}; border-radius:6px;
                padding:4px 10px; font-size:12px; min-width:130px;
            }}
            QComboBox::drop-down {{ border:none; width:20px; }}
            QComboBox::down-arrow {{ color:{_TXTM}; }}
            QComboBox QAbstractItemView {{
                background:{_BG2}; color:{_TXTP};
                border:1px solid {_BORD};
                selection-background-color:{_BORD};
            }}
        """)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(12)

        lay.addWidget(self._make_title())

        lay.addStretch()

        # Legenda de risco
        for lvl, r in _RISK.items():
            dot = QLabel(f"● {r['label']}")
            dot.setStyleSheet(f"color:{r['color']}; font-size:11px; background:transparent;")
            lay.addWidget(dot)

        lay.addWidget(_sep_v())

        lay.addWidget(self._lbl("Região:"))

        self._region_cb = QComboBox()
        for key, name in _REGIONS:
            self._region_cb.addItem(name, key)
        lay.addWidget(self._region_cb)

        lay.addWidget(self._lbl("Período:"))
        self._period_cb = QComboBox()
        for key, name in _PERIODS:
            self._period_cb.addItem(name, int(key))
        self._period_cb.setCurrentIndex(1)  # 90 dias default
        lay.addWidget(self._period_cb)

        self._region_cb.currentIndexChanged.connect(self._emit)
        self._period_cb.currentIndexChanged.connect(self._emit)

    def _make_title(self) -> QLabel:
        lbl = QLabel("⛅  Monitoramento de Riscos Climáticos Físicos")
        lbl.setStyleSheet(
            f"font-size:13px; font-weight:bold; color:{COLORS['accent']}; background:transparent;"
        )
        return lbl

    def _lbl(self, text: str) -> QLabel:
        l = QLabel(text)
        l.setStyleSheet(f"color:{_TXTS}; font-size:12px; background:transparent;")
        return l

    def _emit(self):
        region = self._region_cb.currentData()
        period = self._period_cb.currentData()
        self.filters_changed.emit(region, period)

    def current_region(self) -> str:
        return self._region_cb.currentData()

    def current_period(self) -> int:
        return self._period_cb.currentData()


def _sep_v() -> QFrame:
    s = QFrame()
    s.setFrameShape(QFrame.Shape.VLine)
    s.setFixedWidth(1)
    s.setStyleSheet(f"background:{_BORD};")
    return s


class _ExecutiveSummary(QFrame):
    """Card de resumo executivo dinâmico."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:0,
                    stop:0 #1a2332, stop:1 {_BG2}
                );
                border:1px solid {COLORS['accent']}40;
                border-radius:12px;
                border-left:3px solid {COLORS['accent']};
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 14, 20, 14)
        lay.setSpacing(8)

        header = QHBoxLayout()
        icon = QLabel("📋")
        icon.setFont(QFont(".AppleSystemUIFont", 18))
        icon.setStyleSheet("background:transparent;")
        header.addWidget(icon)
        title = QLabel("Resumo Executivo — Riscos Climáticos")
        title.setStyleSheet(
            f"font-size:14px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        header.addWidget(title, 1)

        self._badge = _risk_badge("normal")
        header.addWidget(self._badge)
        lay.addLayout(header)

        self._text = QLabel(
            "Carregando análise de risco climático para a região selecionada…"
        )
        self._text.setWordWrap(True)
        self._text.setStyleSheet(f"font-size:13px; color:{_TXTS}; background:transparent; line-height:1.5;")
        lay.addWidget(self._text)

        self._kpis_row = QHBoxLayout()
        self._kpis_row.setSpacing(10)
        lay.addLayout(self._kpis_row)

    def update_from_data(self, data: dict, risks: dict[str, str]):
        """Atualiza o resumo com base nos dados carregados."""
        # Determinar nível de risco geral
        levels = list(risks.values())
        if "critico" in levels:
            overall = "critico"
        elif "atencao" in levels:
            overall = "atencao"
        else:
            overall = "normal"

        self._badge.setText(f"  {_RISK[overall]['label']}  ")
        r = _RISK[overall]
        self._badge.setStyleSheet(f"""
            QLabel {{
                background:{r['bg']}; color:{r['color']};
                border:1px solid {r['color']}60;
                border-radius:9px; font-size:11px; font-weight:bold;
                padding:2px 0;
            }}
        """)

        # Texto gerado
        parts = []
        ear = data.get("ear")
        weather = data.get("weather")
        fires = data.get("fires")

        if ear is not None and not ear.empty and "ear_pct" in ear.columns:
            last_ear = ear["ear_pct"].iloc[-1]
            if last_ear < 30:
                parts.append(f"nível dos reservatórios em situação crítica ({last_ear:.1f}%)")
            elif last_ear < 50:
                parts.append(f"nível dos reservatórios em atenção ({last_ear:.1f}%)")
            else:
                parts.append(f"reservatórios em nível adequado ({last_ear:.1f}%)")

        if weather is not None and not weather.empty:
            if "precipitation_sum" in weather.columns:
                recent_precip = weather["precipitation_sum"].tail(30).mean()
                hist_precip   = weather["precipitation_sum"].mean()
                pct_diff = (recent_precip - hist_precip) / max(hist_precip, 0.01) * 100
                if pct_diff < -25:
                    parts.append(f"precipitação {abs(pct_diff):.0f}% abaixo da média histórica")
                elif pct_diff > 25:
                    parts.append(f"precipitação {pct_diff:.0f}% acima da média histórica")

        if fires and fires.get("total_br"):
            n = fires["total_br"]
            if n > 500:
                parts.append(f"{n} focos de calor ativos no Brasil — risco crítico de queimadas")
            elif n > 200:
                parts.append(f"{n} focos de calor registrados — atenção a queimadas")

        if parts:
            text = "A região selecionada apresenta: " + "; ".join(parts) + ". "
            text += "Esses fatores podem impactar a geração hidrelétrica, biomassa e a integridade da rede de transmissão e distribuição."
        else:
            text = "Monitoramento climático ativo. Dados sendo processados para a região selecionada."

        self._text.setText(text)

        # KPIs resumidos
        while self._kpis_row.count():
            item = self._kpis_row.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        kpis = []
        if ear is not None and not ear.empty and "ear_pct" in ear.columns:
            kpis.append(("💧 EAR", f"{ear['ear_pct'].iloc[-1]:.1f}%", overall if overall != "normal" else "normal"))
        if weather is not None and not weather.empty and "temperature_2m_max" in weather.columns:
            t = weather["temperature_2m_max"].iloc[-1]
            kpis.append(("🌡 Temp.", f"{t:.1f}°C", "critico" if t > 38 else "atencao" if t > 34 else "normal"))
        if fires and fires.get("total_br"):
            n = fires["total_br"]
            kpis.append(("🔥 Focos", str(n), "critico" if n > 500 else "atencao" if n > 200 else "normal"))

        for label, value, lvl in kpis:
            kpi = self._make_mini_kpi(label, value, lvl)
            self._kpis_row.addWidget(kpi)
        self._kpis_row.addStretch()

    def _make_mini_kpi(self, label: str, value: str, level: str) -> QFrame:
        r = _RISK.get(level, _RISK["normal"])
        f = QFrame()
        f.setStyleSheet(f"""
            QFrame {{
                background:{r['bg']};
                border:1px solid {r['color']}50;
                border-radius:8px;
            }}
        """)
        l = QVBoxLayout(f)
        l.setContentsMargins(12, 8, 12, 8)
        l.setSpacing(2)
        v = QLabel(value)
        v.setStyleSheet(f"font-size:18px; font-weight:bold; color:{r['color']}; background:transparent;")
        k = QLabel(label)
        k.setStyleSheet(f"font-size:11px; color:{_TXTS}; background:transparent;")
        l.addWidget(v)
        l.addWidget(k)
        return f


# ── Dashboard principal ───────────────────────────────────────────────────────

class ClimateDashboard(QWidget):
    """
    Dashboard vertical de monitoramento de riscos climáticos físicos.
    Substitui a área vazia da Página 2 da EnergyPage.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._thread: QThread | None = None
        self._worker: _DataWorker | None = None
        self._cards: dict[str, _RiskCard] = {}
        self._data: dict = {}
        self._setup_ui()
        self._load_data()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ── Barra de filtros ──
        self._filter_bar = _FilterBar()
        self._filter_bar.filters_changed.connect(self._on_filters_changed)
        root.addWidget(self._filter_bar)

        # ── Scroll area ──
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet(f"""
            QScrollArea {{ background:{_BG1}; border:none; }}
            QScrollBar:vertical {{
                background:{_BG1}; width:7px; border-radius:3px;
            }}
            QScrollBar::handle:vertical {{
                background:{_BORD}; border-radius:3px; min-height:30px;
            }}
            QScrollBar::handle:vertical:hover {{
                background:{COLORS['accent']}80;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height:0px;
            }}
        """)

        # Container do conteúdo
        content = QWidget()
        content.setStyleSheet(f"background:{_BG1};")
        self._content_layout = QVBoxLayout(content)
        self._content_layout.setContentsMargins(24, 20, 24, 40)
        self._content_layout.setSpacing(20)

        # ── Resumo executivo ──
        self._summary = _ExecutiveSummary()
        self._content_layout.addWidget(self._summary)

        # ── Cards ──
        cards_spec = [
            ("overview", "🌡  Visão Geral do Risco Climático",
             "Indicadores consolidados do setor elétrico",
             "INMET, ONS, INPE, Open-Meteo",
             "Os indicadores macro permitem antecipar pressões sobre a geração, transmissão e distribuição de energia.",
             200),
            ("precipitacao", "🌧  Precipitação vs Média Histórica",
             "Desvio da estação chuvosa/seca em relação ao padrão climatológico",
             "Open-Meteo (archive-api)",
             "Precipitação abaixo da média por semanas reduz afluência e pressiona reservatórios, aumentando risco hidrológico.",
             300),
            ("ena", "🌊  ENA / Afluência vs MLT",
             "Energia Natural Afluente em relação à Média de Longo Prazo",
             "ONS Dados Abertos (estimativa + mock histórico)",
             "ENA abaixo de 80% da MLT ativa o risco de GSF negativo no MRE, expondo geradoras à compra de energia no mercado spot.",
             300),
            ("ear", "💧  Nível dos Reservatórios / EAR",
             "Energia Armazenada nos reservatórios por subsistema",
             "ONS Dados Abertos — EAR Sudeste",
             "EAR abaixo de 50% sinaliza atenção; abaixo de 30% indica risco crítico para a segurança energética do SIN.",
             300),
            ("temperatura", "🌡  Temperatura Máxima e Ondas de Calor",
             "Temperaturas extremas afetam eficiência de painéis solares e elevam demanda",
             "Open-Meteo (archive-api)",
             "Temperaturas acima de 35°C reduzem em até 0,5% a eficiência dos painéis solares por grau e pressiona transformadores na distribuição.",
             300),
            ("rios", "🏞  Vazão Natural e Nível dos Rios",
             "Complementa a leitura hidrológica além dos dados ONS",
             "ANA HidroWeb (em breve) — dados simulados",
             "A vazão dos rios é a base física da geração hidrelétrica. Períodos de seca prolongada reduzem diretamente a capacidade de geração.",
             300),
            ("queimadas", "🔥  Queimadas e Focos de Calor",
             "Risco de incêndio para transmissão, biomassa e infraestrutura exposta",
             "INPE BDQueimadas (TerraMA WFS)",
             "Alta concentração de focos próximos a linhas de transmissão pode causar desligamentos, reduzir biomassa disponível e elevar custos de manutenção.",
             280),
            ("previsao", "🌤  Previsão Meteorológica — Próximos 7 dias",
             "Temperatura e chuva previstas para curto prazo",
             "Open-Meteo (forecast) — estimativa baseada em histórico",
             "Dias consecutivos com baixa precipitação e alta temperatura indicam janelas de risco para geração hídrica e demanda de ponta.",
             300),
        ]

        for key, title, subtitle, source, interp, chart_h in cards_spec:
            card = _RiskCard(title, subtitle, source, interp, chart_h)
            card.set_loading()
            self._cards[key] = card
            self._content_layout.addWidget(card)

        self._content_layout.addStretch()
        scroll.setWidget(content)
        root.addWidget(scroll, 1)

    def closeEvent(self, event):
        """Encerra thread em background antes de fechar."""
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(3000)
        super().closeEvent(event)

    def _load_data(self):
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(2000)

        region = self._filter_bar.current_region()
        period = self._filter_bar.current_period()

        self._thread = QThread(self)
        self._worker = _DataWorker(region, period)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.ready.connect(self._on_data_ready)
        self._worker.ready.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.start()

    def _on_filters_changed(self, region: str, period: int):
        for card in self._cards.values():
            card.set_loading()
        self._load_data()

    def _on_data_ready(self, data: dict):
        self._data = data
        period = data.get("period", 90)
        weather = data.get("weather")
        ear     = data.get("ear")
        fires   = data.get("fires")

        risks: dict[str, str] = {}

        # ── Precipitação ──
        try:
            fig_p = _fig_precipitation(weather, period)
            if fig_p:
                self._cards["precipitacao"].set_figure(fig_p)
                if weather is not None and "precipitation_sum" in weather.columns:
                    r30 = weather["precipitation_sum"].tail(30).mean()
                    hist = weather["precipitation_sum"].mean()
                    pct = (r30 - hist) / max(hist, 0.01) * 100
                    risk_p = "critico" if pct < -25 else "atencao" if pct < -10 else "normal"
                    self._cards["precipitacao"].set_risk(risk_p)
                    self._cards["precipitacao"].set_current_value(
                        f"Precipitação média (30d): {r30:.1f} mm/dia  •  Desvio vs histórico: {pct:+.1f}%"
                    )
                    risks["precipitacao"] = risk_p
            else:
                self._cards["precipitacao"].set_unavailable()
        except Exception as e:
            print(f"[climate_dashboard] precipitacao falhou: {e}")
            self._cards["precipitacao"].set_unavailable()

        # ── ENA ──
        try:
            fig_ena = _fig_ena_mock(period)
            self._cards["ena"].set_figure(fig_ena)
            self._cards["ena"].set_risk("atencao")
            self._cards["ena"].set_current_value("ENA estimada — dado simulado. ONS em integração.")
            risks["ena"] = "atencao"
        except Exception as e:
            print(f"[climate_dashboard] ena falhou: {e}")
            self._cards["ena"].set_unavailable()

        # ── EAR ──
        try:
            fig_ear = _fig_ear(ear, period)
            if fig_ear:
                self._cards["ear"].set_figure(fig_ear)
                if ear is not None and not ear.empty and "ear_pct" in ear.columns:
                    last = ear["ear_pct"].iloc[-1]
                    risk_e = "critico" if last < 30 else "atencao" if last < 50 else "normal"
                    self._cards["ear"].set_risk(risk_e)
                    self._cards["ear"].set_current_value(
                        f"EAR atual: {last:.1f}%  •  Referência: > 50% Normal"
                    )
                    risks["ear"] = risk_e
            else:
                self._cards["ear"].set_unavailable()
        except Exception as e:
            print(f"[climate_dashboard] ear falhou: {e}")
            self._cards["ear"].set_unavailable()

        # ── Temperatura ──
        try:
            fig_t = _fig_temperature(weather, period)
            if fig_t:
                self._cards["temperatura"].set_figure(fig_t)
                if weather is not None and "temperature_2m_max" in weather.columns:
                    last_t = weather["temperature_2m_max"].iloc[-1]
                    risk_t = "critico" if last_t > 38 else "atencao" if last_t > 34 else "normal"
                    self._cards["temperatura"].set_risk(risk_t)
                    self._cards["temperatura"].set_current_value(
                        f"Temperatura máxima recente: {last_t:.1f}°C"
                    )
                    risks["temperatura"] = risk_t
            else:
                self._cards["temperatura"].set_unavailable()
        except Exception as e:
            print(f"[climate_dashboard] temperatura falhou: {e}")
            self._cards["temperatura"].set_unavailable()

        # ── Rios (mock) ──
        try:
            self._cards["rios"].set_figure(_fig_river_flow_mock(period))
            self._cards["rios"].set_risk("normal")
            self._cards["rios"].set_current_value("Vazão estimada (simulação) — integração ANA HidroWeb em breve")
            risks["rios"] = "normal"
        except Exception as e:
            print(f"[climate_dashboard] rios falhou: {e}")
            self._cards["rios"].set_unavailable()

        # ── Queimadas ──
        try:
            fig_f = _fig_fires(fires, period)
            if fig_f:
                self._cards["queimadas"].set_figure(fig_f)
                if fires and fires.get("total_br"):
                    n = fires["total_br"]
                    risk_q = "critico" if n > 500 else "atencao" if n > 200 else "normal"
                    self._cards["queimadas"].set_risk(risk_q)
                    self._cards["queimadas"].set_current_value(
                        f"Focos ativos (mês atual): {n}  •  Cana/biomassa: {fires.get('total_cana', '—')}"
                    )
                    risks["queimadas"] = risk_q
            else:
                self._cards["queimadas"].set_unavailable()
        except Exception as e:
            print(f"[climate_dashboard] queimadas falhou: {e}")
            self._cards["queimadas"].set_unavailable()

        # ── Previsão ──
        try:
            self._cards["previsao"].set_figure(_fig_forecast_mock(weather))
            self._cards["previsao"].set_risk("normal")
            self._cards["previsao"].set_current_value("Previsão para os próximos 7 dias — estimativa baseada em dados históricos")
            risks["previsao"] = "normal"
        except Exception as e:
            print(f"[climate_dashboard] previsao falhou: {e}")
            self._cards["previsao"].set_unavailable()

        # ── Overview (KPI card simplificado) ──
        try:
            ons = data.get("ons") or {}
            self._update_overview_card(ons, risks)
        except Exception as e:
            print(f"[climate_dashboard] overview falhou: {e}")
            self._cards["overview"].set_unavailable()

        # ── Resumo executivo ──
        try:
            self._summary.update_from_data(data, risks)
        except Exception as e:
            print(f"[climate_dashboard] resumo executivo falhou: {e}")

    def _update_overview_card(self, ons: dict, risks: dict):
        card = self._cards["overview"]
        overall = (
            "critico" if "critico" in risks.values()
            else "atencao" if "atencao" in risks.values()
            else "normal"
        )
        card.set_risk(overall)

        # EAR Sudeste vem de data["ear"] (não de ons_extended)
        ear_sudeste = None
        try:
            ear_df = self._data.get("ear")
            if ear_df is not None and not ear_df.empty and "ear_pct" in ear_df.columns:
                ear_sudeste = f"{ear_df['ear_pct'].iloc[-1]:.1f}"
        except Exception:
            pass

        lines = []
        if ons.get("hydro_capacity"):
            lines.append(f"Capacidade hidro: {ons['hydro_capacity']} GW")
        if ear_sudeste:
            lines.append(f"EAR Sudeste: {ear_sudeste}%")
        if ons.get("hydro_generation"):
            lines.append(f"Geração hídrica (mês): {ons['hydro_generation']} TWh")
        n_risks = sum(1 for v in risks.values() if v != "normal")
        lines.append(f"Indicadores em atenção/crítico: {n_risks}/{len(risks)}")
        card.set_current_value("  •  ".join(lines) if lines else "Dados sendo carregados…")
        # Sem gráfico no overview — mostrar HTML de KPIs
        self._render_overview_html(ons, risks, ear_sudeste)

    def _render_overview_html(self, ons: dict, risks: dict, ear_sudeste: str | None = None):
        card = self._cards["overview"]
        risk_counts = {"normal": 0, "atencao": 0, "critico": 0}
        for v in risks.values():
            risk_counts[v] = risk_counts.get(v, 0) + 1

        def _v(key: str) -> str:
            v = ons.get(key)
            if v is None or v == "":
                return "—"
            return str(v)

        n_fires = "—"
        try:
            f = self._data.get("fires") or {}
            if isinstance(f, dict) and f.get("total_br"):
                n_fires = str(f["total_br"])
        except Exception:
            pass

        kpi_items = [
            ("⚡", "Capacidade Hidro",   f"{_v('hydro_capacity')} GW",     "#F5A623"),
            ("💧", "EAR Sudeste",        f"{ear_sudeste or '—'}%",         "#4FC3F7"),
            ("🌊", "Geração Hídrica",   f"{_v('hydro_generation')} TWh",  "#29B6F6"),
            ("💨", "Geração Eólica",    f"{_v('wind_generation')} TWh",   "#26C6DA"),
            ("☀️", "Geração Solar",      f"{_v('solar_generation')} TWh",  "#FFCA28"),
            ("🔥", "Focos Ativos",       n_fires,                          "#FF7043"),
        ]

        kpi_html = "".join(f"""
            <div style="background:#1A1D23;border:1px solid #2D2F36;border-radius:10px;
                        padding:14px;flex:1;min-width:120px;text-align:center;">
              <div style="font-size:22px">{icon}</div>
              <div style="font-size:18px;font-weight:bold;color:{color};margin:4px 0">{val}</div>
              <div style="font-size:10px;color:#8B8D93">{label}</div>
            </div>
        """ for icon, label, val, color in kpi_items)

        risk_bar = "".join(f"""
            <div style="background:{_RISK[k]['bg']};color:{_RISK[k]['color']};
                        border:1px solid {_RISK[k]['color']}50;border-radius:8px;
                        padding:8px 16px;font-weight:bold;font-size:13px;text-align:center;">
              {_RISK[k]['label']}<br>
              <span style="font-size:22px;font-weight:bold">{v}</span><br>
              <span style="font-size:10px">indicadores</span>
            </div>
        """ for k, v in risk_counts.items())

        html = f"""
        <html><body style="background:{_BG2};margin:0;padding:12px;
            font-family:Segoe UI,Arial,sans-serif;color:{_TXTP};">
          <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px">
            {kpi_html}
          </div>
          <div style="display:flex;gap:10px;margin-top:4px">
            {risk_bar}
          </div>
        </body></html>
        """
        card._chart.set_html(html)
