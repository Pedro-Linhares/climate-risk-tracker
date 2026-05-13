"""
Generation Geo Dashboard – Tela 3 para subsetores de Geração.

Layout vertical rolável por subsetor:
  FilterBar → KpiRow → MapBlocks / ChartBlocks → SecCards → Summary → News → BottomBar

Each map/chart block: title, source tag, ChartWidget, interpretation label.
"""

from __future__ import annotations

from datetime import date

import plotly.graph_objects as go

from PySide6.QtCore import Qt, Signal, QThread, QObject
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from config.theme import COLORS
from src.ui.components.chart_widget import ChartWidget, PLOTLY_TEMPLATE

# ── Palette shortcuts ──────────────────────────────────────────────────────────
_C = COLORS
_BG1  = _C["bg_primary"]
_BG2  = _C["bg_secondary"]
_BG3  = _C.get("bg_tertiary", "#252830")
_BORD = _C["border"]
_TXTP = _C["text_primary"]
_TXTS = _C["text_secondary"]
_TXTM = _C["text_muted"]
_ACNT = _C["accent"]


def _rgba(hex_color: str, alpha: float) -> str:
    """Converte '#RRGGBB' em 'rgba(r,g,b,a)' (Plotly não aceita hex de 8 dígitos)."""
    h = hex_color.lstrip("#")
    if len(h) >= 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgba({r},{g},{b},{alpha})"
    return hex_color

# ── Risk constants ─────────────────────────────────────────────────────────────
_RISK = {
    "normal":     {"label": "Normal",      "color": "#00C853"},
    "atencao":    {"label": "Atenção",     "color": "#FFB300"},
    "critico":    {"label": "Crítico",     "color": "#FF3D00"},
    "baixa":      {"label": "Baixa",       "color": "#00C853"},
    "media":      {"label": "Média",       "color": "#FFB300"},
    "media_alta": {"label": "Média-Alta",  "color": "#FF6D00"},
    "alta":       {"label": "Alta",        "color": "#FF3D00"},
}

# ── Subsector accent colours ───────────────────────────────────────────────────
_ACCENT = {
    "hidreletrica":  "#4FC3F7",
    "eolica":        "#26C6DA",
    "solar":         "#FFCA28",
    "termoeletrica": "#FF7043",
    "biomassa":      "#66BB6A",
    "nuclear":       "#AB47BC",
}

# ── Subsector descriptions (shown below title) ────────────────────────────────
_DESC = {
    "hidreletrica": (
        "Monitora a exposição da geração hidrelétrica a variáveis climáticas "
        "físicas — precipitação, afluência, nível dos reservatórios e vazão. "
        "Variáveis com dimensão geográfica são exibidas em mapa interativo do Brasil."
    ),
    "eolica": (
        "Monitora o recurso eólico disponível e a exposição dos parques a eventos "
        "extremos — velocidade do vento, rajadas, variabilidade e sazonalidade. "
        "Concentração dos parques e potencial por estado são exibidos em mapa."
    ),
    "solar": (
        "Monitora a irradiação solar incidente e os riscos de temperatura, "
        "nebulosidade e degradação que afetam a eficiência e a geração dos parques. "
        "Recurso e localização das usinas são exibidos em mapa por estado."
    ),
    "termoeletrica": (
        "Monitora as condições climáticas que afetam o despacho e a eficiência "
        "das usinas termelétricas — temperatura ambiente, disponibilidade hídrica "
        "e localização dos principais ativos por tipo de combustível."
    ),
    "biomassa": (
        "Monitora os riscos climáticos físicos que afetam a disponibilidade de "
        "biomassa — focos de queimada, seca, temperatura e precipitação nas "
        "principais regiões sucroenergéticas do Brasil."
    ),
    "nuclear": (
        "Monitora condições operacionais e climáticas relevantes para a geração "
        "nuclear — temperatura da água de resfriamento, risco costeiro e "
        "indicadores de segurança operacional."
    ),
}

# ── Periods / regions options ─────────────────────────────────────────────────
_PERIODS = [("30", "30 dias"), ("90", "90 dias"), ("180", "180 dias"), ("365", "12 meses")]
_REGIONS = [
    ("all", "Todo Brasil"), ("sudeste", "Sudeste"), ("nordeste", "Nordeste"),
    ("sul", "Sul"), ("norte", "Norte"), ("centro_oeste", "Centro-Oeste"),
]


# ══════════════════════════════════════════════════════════════════════════════
# Helpers
# ══════════════════════════════════════════════════════════════════════════════

def _sep(h: int = 1) -> QFrame:
    s = QFrame()
    s.setFrameShape(QFrame.Shape.HLine)
    s.setFixedHeight(h)
    s.setStyleSheet(f"background:{_BORD};")
    return s


def _badge(text: str, color: str) -> QLabel:
    lbl = QLabel(f"  {text}  ")
    lbl.setStyleSheet(f"""
        QLabel {{
            background:{color}22; color:{color};
            border:1px solid {color}55;
            border-radius:9px; font-size:11px; font-weight:bold;
            padding:2px 0;
        }}
    """)
    return lbl


def _section_title(text: str) -> QLabel:
    lbl = QLabel(text)
    lbl.setStyleSheet(
        f"font-size:13px; font-weight:bold; color:{_TXTS}; background:transparent;"
    )
    return lbl


def _empty_chart_html(msg: str = "Dados ainda não disponíveis para esta variável") -> str:
    return f"""
    <html><body style="background:{_BG2}; margin:0; display:flex;
        align-items:center; justify-content:center; height:100vh;">
      <div style="text-align:center;">
        <p style="color:{_TXTM}; font-family:Segoe UI,Arial,sans-serif;
           font-size:14px; font-style:italic;">{msg}</p>
      </div>
    </body></html>
    """


# ══════════════════════════════════════════════════════════════════════════════
# FilterBar
# ══════════════════════════════════════════════════════════════════════════════

class _FilterBar(QFrame):
    """Horizontal filter strip: Period | Region | refresh hint."""

    filters_changed = Signal(str, int)   # (region, days)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(46)
        self.setStyleSheet(f"QFrame{{background:{_BG1}; border:none;}}")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)

        lay.addWidget(_section_title("Período:"))
        self._period_cb = QComboBox()
        self._period_cb.setFixedHeight(30)
        self._period_cb.setStyleSheet(self._cb_style())
        for val, lbl in _PERIODS:
            self._period_cb.addItem(lbl, val)
        lay.addWidget(self._period_cb)

        lay.addSpacing(16)
        lay.addWidget(_section_title("Região:"))
        self._region_cb = QComboBox()
        self._region_cb.setFixedHeight(30)
        self._region_cb.setStyleSheet(self._cb_style())
        for val, lbl in _REGIONS:
            self._region_cb.addItem(lbl, val)
        lay.addWidget(self._region_cb)

        lay.addStretch()

        hint = QLabel("🔍 Passe o mouse sobre os elementos do mapa para detalhes")
        hint.setStyleSheet(f"color:{_TXTM}; font-size:11px; background:transparent;")
        lay.addWidget(hint)

        self._period_cb.currentIndexChanged.connect(self._emit)
        self._region_cb.currentIndexChanged.connect(self._emit)

    def _cb_style(self) -> str:
        return f"""
            QComboBox {{
                background:{_BG2}; color:{_TXTS}; border:1px solid {_BORD};
                border-radius:6px; padding:0 10px; font-size:12px;
            }}
            QComboBox::drop-down {{border:none;}}
            QComboBox QAbstractItemView {{
                background:{_BG2}; color:{_TXTS}; border:1px solid {_BORD};
                selection-background-color:{_BG3};
            }}
        """

    def _emit(self):
        region = self._region_cb.currentData()
        days   = int(self._period_cb.currentData())
        self.filters_changed.emit(region, days)

    @property
    def region(self) -> str:
        return self._region_cb.currentData() or "all"

    @property
    def days(self) -> int:
        return int(self._period_cb.currentData() or "30")


# ══════════════════════════════════════════════════════════════════════════════
# MapCard — wraps a ChartWidget with header, source tag and interpretation
# ══════════════════════════════════════════════════════════════════════════════

class _MapCard(QFrame):
    def __init__(
        self,
        title: str,
        source: str,
        height: int = 420,
        parent=None,
    ):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame{{
                background:{_BG2}; border:1px solid {_BORD};
                border-radius:10px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Header
        hdr = QFrame()
        hdr.setFixedHeight(40)
        hdr.setStyleSheet(f"background:{_BG2}; border-radius:10px 10px 0 0;")
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(14, 0, 14, 0)
        title_lbl = QLabel(title)
        title_lbl.setStyleSheet(
            f"font-size:13px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        hl.addWidget(title_lbl)
        lay.addWidget(hdr)

        lay.addWidget(_sep())

        # Chart
        self.chart = ChartWidget(min_height=height)
        self.chart.setStyleSheet(f"""
            ChartWidget {{
                background:{_BG2}; border:none; border-radius:0;
            }}
        """)
        lay.addWidget(self.chart, 1)

        # Source footer
        from datetime import date as _date
        src_footer = QFrame()
        src_footer.setStyleSheet(f"""
            QFrame {{
                background:{_BG1};
                border-top:1px solid {_BORD};
                border-bottom:none;
            }}
        """)
        src_lay = QHBoxLayout(src_footer)
        src_lay.setContentsMargins(14, 4, 14, 4)
        src_lay.setSpacing(6)
        src_icon = QLabel("📊")
        src_icon.setStyleSheet("background:transparent; font-size:11px;")
        src_lay.addWidget(src_icon)
        src_lbl = QLabel(source)
        src_lbl.setStyleSheet(f"font-size:10px; color:{_TXTM}; background:transparent;")
        src_lay.addWidget(src_lbl, 1)
        date_lbl = QLabel(_date.today().strftime("Ref.: %d/%m/%Y"))
        date_lbl.setStyleSheet(f"font-size:10px; color:{_TXTM}; background:transparent;")
        src_lay.addWidget(date_lbl)
        lay.addWidget(src_footer)

        # Interpretation footer
        self._interp = QLabel("—")
        self._interp.setWordWrap(True)
        self._interp.setStyleSheet(f"""
            QLabel {{
                font-size:11px; color:{_TXTS}; background:{_BG1};
                border-top:1px solid {_BORD};
                border-radius:0 0 10px 10px;
                padding:8px 14px;
            }}
        """)
        lay.addWidget(self._interp)

    def set_figure(self, fig: go.Figure):
        self.chart.set_figure(fig)

    def set_html(self, html: str):
        self.chart.set_html(html)

    def set_interpretation(self, text: str):
        self._interp.setText(f"🔍 {text}")

    def set_empty(self, msg: str = "Dados ainda não disponíveis para esta variável"):
        self.chart.set_html(_empty_chart_html(msg))
        self._interp.setText(f"ℹ️ {msg}")


# ══════════════════════════════════════════════════════════════════════════════
# KPI Row — same style as original but standalone
# ══════════════════════════════════════════════════════════════════════════════

class _KpiCard(QFrame):
    def __init__(self, label: str, value: str, unit: str, variation: str,
                 icon: str, color: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background:{_BG2}; border:1px solid {_BORD};
                border-radius:10px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 12, 14, 12)
        lay.setSpacing(4)

        top = QHBoxLayout()
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 20))
        icon_lbl.setStyleSheet("background:transparent;")
        top.addWidget(icon_lbl)
        top.addStretch()
        lay.addLayout(top)

        val_lbl = QLabel(
            f"{value} <span style='font-size:12px; color:{_TXTM};'>{unit}</span>"
        )
        val_lbl.setTextFormat(Qt.TextFormat.RichText)
        val_lbl.setStyleSheet(
            f"font-size:22px; font-weight:bold; color:{color}; background:transparent;"
        )
        lay.addWidget(val_lbl)

        lbl_lbl = QLabel(label)
        lbl_lbl.setStyleSheet(
            f"font-size:11px; color:{_TXTM}; background:transparent;"
        )
        lay.addWidget(lbl_lbl)

        var_lbl = QLabel(variation)
        var_lbl.setStyleSheet(
            f"font-size:11px; color:{_TXTS}; background:transparent;"
        )
        lay.addWidget(var_lbl)


def _make_kpi_row(cards_cfg: list[dict], color: str) -> QFrame:
    frame = QFrame()
    frame.setStyleSheet("QFrame{background:transparent; border:none;}")
    lay = QHBoxLayout(frame)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(12)
    for c in cards_cfg:
        lay.addWidget(_KpiCard(
            label=c.get("label", ""),
            value=c.get("fallback_value", "—"),
            unit=c.get("unit", ""),
            variation=c.get("fallback_variation", ""),
            icon=c.get("icon", "📊"),
            color=color,
        ), 1)
    return frame


# ══════════════════════════════════════════════════════════════════════════════
# Secondary Cards Row
# ══════════════════════════════════════════════════════════════════════════════

class _SecCard(QFrame):
    def __init__(self, cfg: dict, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            QFrame {{
                background:{_BG2}; border:1px solid {_BORD};
                border-radius:8px;
            }}
        """)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(2)

        lbl = QLabel(cfg.get("label", ""))
        lbl.setStyleSheet(f"font-size:12px; font-weight:bold; color:{_TXTP}; background:transparent;")
        lay.addWidget(lbl)

        sub = QLabel(cfg.get("sublabel", ""))
        sub.setStyleSheet(f"font-size:10px; color:{_TXTM}; background:transparent;")
        lay.addWidget(sub)

        val = QLabel(cfg.get("fallback_value", "—"))
        val.setStyleSheet(f"font-size:20px; font-weight:bold; color:{_TXTS}; background:transparent;")
        lay.addWidget(val)

        var = QLabel(cfg.get("fallback_variation", ""))
        var.setStyleSheet(f"font-size:11px; color:{_TXTM}; background:transparent;")
        lay.addWidget(var)


def _make_sec_row(cfgs: list[dict]) -> QFrame:
    frame = QFrame()
    frame.setStyleSheet("QFrame{background:transparent; border:none;}")
    lay = QHBoxLayout(frame)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(12)
    for c in cfgs:
        lay.addWidget(_SecCard(c), 1)
    return frame


# ══════════════════════════════════════════════════════════════════════════════
# Insights block
# ══════════════════════════════════════════════════════════════════════════════

def _make_insights_block(insights: list[str], exposure: str, color: str) -> QFrame:
    frame = QFrame()
    frame.setStyleSheet(f"""
        QFrame {{
            background:{_BG2}; border:1px solid {_BORD}; border-radius:10px;
        }}
    """)
    lay = QVBoxLayout(frame)
    lay.setContentsMargins(16, 14, 16, 14)
    lay.setSpacing(8)

    top = QHBoxLayout()
    t = QLabel("🧭  Síntese de Risco Climático")
    t.setStyleSheet(f"font-size:13px; font-weight:bold; color:{_TXTP}; background:transparent;")
    top.addWidget(t)
    top.addStretch()
    risk_key = exposure.lower().replace("-", "_").replace(" ", "_")
    risk_info = _RISK.get(risk_key, _RISK.get("media", {"label": exposure, "color": color}))
    top.addWidget(_badge(f"Exposição: {risk_info['label']}", risk_info["color"]))
    lay.addLayout(top)

    lay.addWidget(_sep())

    for i, txt in enumerate(insights, 1):
        row = QHBoxLayout()
        dot = QLabel("●")
        dot.setFixedWidth(14)
        dot.setStyleSheet(f"color:{color}; font-size:10px; background:transparent;")
        row.addWidget(dot)
        il = QLabel(txt)
        il.setWordWrap(True)
        il.setStyleSheet(f"font-size:12px; color:{_TXTS}; background:transparent;")
        row.addWidget(il, 1)
        lay.addLayout(row)

    return frame


# ══════════════════════════════════════════════════════════════════════════════
# Data Worker
# ══════════════════════════════════════════════════════════════════════════════

class _DataWorker(QObject):
    ready = Signal(dict)

    def __init__(self, subsector_id: str, region: str, days: int):
        super().__init__()
        self._sid = subsector_id
        self._region = region
        self._days = days

    def run(self):
        from datetime import date as _date
        d: dict = {"subsector": self._sid, "region": self._region, "days": self._days}

        loc_map = {
            "all": "sudeste", "sudeste": "sudeste", "nordeste": "nordeste",
            "sul": "sul", "norte": "norte", "centro_oeste": "sudeste",
        }
        ear_map = {
            "all": "Sudeste", "sudeste": "Sudeste", "nordeste": "Nordeste",
            "sul": "Sul", "norte": "Norte", "centro_oeste": "Sudeste",
        }

        loc = loc_map.get(self._region, "sudeste")
        ear_sub = ear_map.get(self._region, "Sudeste")

        try:
            from src.data.data_loader import get_weather_timeseries
            d["weather"] = get_weather_timeseries(location=loc, days=self._days)
        except Exception:
            d["weather"] = None

        try:
            from src.data.data_loader import get_ear_timeseries
            d["ear"] = get_ear_timeseries(subsistema=ear_sub, days=self._days)
        except Exception:
            d["ear"] = None

        try:
            from src.data.data_loader import get_ena_timeseries
            d["ena"] = get_ena_timeseries(subsistema=ear_sub, days=self._days)
        except Exception:
            d["ena"] = None

        if self._sid == "biomassa":
            try:
                from src.data.inpe_client import fetch_fire_spots_historical
                d["fires"] = fetch_fire_spots_historical(year=_date.today().year)
            except Exception:
                d["fires"] = None

        self.ready.emit(d)


# ══════════════════════════════════════════════════════════════════════════════
# Chart helpers (time series)
# ══════════════════════════════════════════════════════════════════════════════

def _dark_layout() -> dict:
    return dict(
        paper_bgcolor=_BG2, plot_bgcolor=_BG2,
        font=dict(color=_TXTP, family="Segoe UI, Arial, sans-serif", size=11),
        xaxis=dict(gridcolor=_BORD, linecolor=_BORD, zerolinecolor=_BORD,
                   tickfont=dict(color=_TXTS), tickformat="%b/%y"),
        yaxis=dict(gridcolor=_BORD, linecolor=_BORD, zerolinecolor=_BORD,
                   tickfont=dict(color=_TXTS)),
        legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(color=_TXTS)),
        margin=dict(l=50, r=20, t=20, b=40),
        hovermode="x unified",
        hoverlabel=dict(bgcolor=_BG1, bordercolor=_BORD, font=dict(color=_TXTP, size=12)),
    )


def _fig_ear_series(ear_df, color: str = "#4FC3F7") -> go.Figure | None:
    import pandas as pd
    if ear_df is None or (hasattr(ear_df, "empty") and ear_df.empty):
        return None
    col = "ear_pct"
    if col not in ear_df.columns:
        return None
    df = ear_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).sort_values("date")

    fig = go.Figure()
    # Risk zones
    fig.add_hrect(y0=0,  y1=30, fillcolor=_rgba("#FF3D00", 0.08), line_width=0, layer="below")
    fig.add_hrect(y0=30, y1=50, fillcolor=_rgba("#FFB300", 0.08), line_width=0, layer="below")
    fig.add_hline(y=30, line=dict(color="#FF3D00", width=1, dash="dash"),
                  annotation_text="Crítico 30%", annotation_font=dict(color="#FF3D00", size=10))
    fig.add_hline(y=50, line=dict(color="#FFB300", width=1, dash="dash"),
                  annotation_text="Atenção 50%", annotation_font=dict(color="#FFB300", size=10))

    fig.add_trace(go.Scatter(
        x=df["date"], y=df[col],
        mode="lines", fill="tozeroy",
        fillcolor=_rgba(color, 0.16),
        line=dict(color=color, width=2),
        name="EAR (%)",
        hovertemplate="%{x|%d/%m/%Y}<br>EAR: <b>%{y:.1f}%</b><extra></extra>",
    ))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="EAR (%)", yaxis_range=[0, 100])
    return fig


def _fig_ena_series(ena_df, color: str = "#F5A623") -> go.Figure | None:
    import pandas as pd
    if ena_df is None or (hasattr(ena_df, "empty") and ena_df.empty):
        return None
    # Try to find pct_mlt column
    pct_col = next((c for c in ena_df.columns if "pct" in c.lower() or "mlt" in c.lower()), None)
    if pct_col is None and "ena_mwmed" in ena_df.columns:
        pct_col = "ena_mwmed"
    if pct_col is None:
        return None
    df = ena_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", pct_col]).sort_values("date")

    vals = df[pct_col].values
    is_pct = vals.max() <= 200

    fig = go.Figure()
    if is_pct:
        fig.add_hline(y=100, line=dict(color=color, width=1, dash="dot"),
                      annotation_text="100% MLT", annotation_font=dict(color=color, size=10))
        fig.add_hrect(y0=0, y1=70, fillcolor=_rgba("#FF3D00", 0.07), line_width=0, layer="below")

    bar_colors = [
        "#FF3D00" if v < 70 else "#FFB300" if v < 100 else "#4FC3F7"
        for v in vals
    ]
    fig.add_trace(go.Bar(
        x=df["date"], y=df[pct_col],
        marker_color=bar_colors,
        name="ENA % MLT" if is_pct else "ENA (MWmed)",
        hovertemplate="%{x|%b %Y}<br>ENA: <b>%{y:.1f}" + ("%" if is_pct else " MWmed") + "</b><extra></extra>",
    ))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="% da MLT" if is_pct else "MWmed",
                      bargap=0.15)
    return fig


def _fig_precip_anomaly(weather_df, days: int, color: str = "#4FC3F7") -> go.Figure | None:
    import pandas as pd
    if weather_df is None or (hasattr(weather_df, "empty") and weather_df.empty):
        return None
    col = "precipitation_sum"
    if col not in weather_df.columns:
        return None
    df = weather_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).tail(days)
    if len(df) < 5:
        return None
    hist_mean = df[col].mean()
    df["anomalia"] = ((df[col] - hist_mean) / max(hist_mean, 0.01) * 100).round(1)
    df["mm7"] = df[col].rolling(7, min_periods=1).mean()
    bar_colors = [("#4FC3F7" if v >= 0 else "#FF6D00") for v in df["anomalia"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=df["date"], y=df["anomalia"],
        marker_color=bar_colors, name="Anomalia diária",
        hovertemplate="%{x|%d/%m/%Y}<br>Anomalia: <b>%{y:+.1f}%</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["mm7"] / max(hist_mean, 0.01) * 100 - 100,
        mode="lines", line=dict(color=_ACNT, width=2), name="Média móvel 30d",
        hovertemplate="%{x|%d/%m/%Y}<br>MM30d: <b>%{y:+.1f}%</b><extra></extra>",
    ))
    fig.add_hline(y=0, line=dict(color="rgba(255,255,255,0.31)", width=1))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="Anomalia (%)", bargap=0.1)
    return fig


def _fig_wind_series(weather_df, days: int, color: str = "#26C6DA") -> go.Figure | None:
    import pandas as pd
    if weather_df is None or (hasattr(weather_df, "empty") and weather_df.empty):
        return None
    col = next((c for c in ["wind_speed_10m_max", "windspeed_10m_max", "wind_speed_10m_mean"] if c in weather_df.columns), None)
    if col is None:
        return None
    df = weather_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).tail(days)
    if len(df) < 5:
        return None
    mean_val = df[col].mean()
    df["mm7"] = df[col].rolling(7, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df[col],
        mode="lines", fill="tozeroy", fillcolor=_rgba(color, 0.12),
        line=dict(color=color, width=1.5), name="Vel. vento",
        hovertemplate="%{x|%d/%m/%Y}<br>Vento: <b>%{y:.1f} m/s</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["mm7"],
        mode="lines", line=dict(color=_ACNT, width=2, dash="dot"),
        name="Média 7d",
    ))
    fig.add_hline(y=mean_val, line=dict(color="rgba(255,255,255,0.25)", width=1, dash="dash"),
                  annotation_text=f"Média {mean_val:.1f} m/s",
                  annotation_font=dict(color=_TXTM, size=10))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="Velocidade (m/s)")
    return fig


def _fig_solar_series(weather_df, days: int, color: str = "#FFCA28") -> go.Figure | None:
    import pandas as pd
    if weather_df is None or (hasattr(weather_df, "empty") and weather_df.empty):
        return None
    col = next((c for c in ["shortwave_radiation_sum", "direct_radiation_sum"] if c in weather_df.columns), None)
    if col is None:
        return None
    df = weather_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).tail(days)
    if len(df) < 5:
        return None
    df["ghi"] = (df[col] / 3.6).round(2)
    mean_val = df["ghi"].mean()
    df["mm7"] = df["ghi"].rolling(7, min_periods=1).mean()
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["ghi"],
        mode="lines", fill="tozeroy", fillcolor=_rgba(color, 0.12),
        line=dict(color=color, width=1.5), name="GHI",
        hovertemplate="%{x|%d/%m/%Y}<br>GHI: <b>%{y:.2f} kWh/m²</b><extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df["mm7"],
        mode="lines", line=dict(color=_ACNT, width=2, dash="dot"), name="Média 7d",
    ))
    fig.add_hline(y=mean_val, line=dict(color="rgba(255,255,255,0.25)", width=1, dash="dash"),
                  annotation_text=f"Média {mean_val:.2f} kWh/m²/d",
                  annotation_font=dict(color=_TXTM, size=10))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="GHI (kWh/m²/dia)")
    return fig


def _fig_temp_series(weather_df, days: int, color: str = "#FF7043",
                     threshold: float = 35.0) -> go.Figure | None:
    import pandas as pd
    if weather_df is None or (hasattr(weather_df, "empty") and weather_df.empty):
        return None
    col_max  = next((c for c in ["temperature_2m_max"] if c in weather_df.columns), None)
    col_mean = next((c for c in ["temperature_2m_mean"] if c in weather_df.columns), None)
    col = col_max or col_mean
    if col is None:
        return None
    df = weather_df.copy()
    if "date" not in df.columns:
        df["date"] = pd.to_datetime(df.index)
    df["date"] = pd.to_datetime(df["date"])
    df = df.dropna(subset=["date", col]).tail(days)
    if len(df) < 5:
        return None
    mean_val = df[col].mean()
    fig = go.Figure()
    if col_mean and col_mean != col and col_mean in df.columns:
        fig.add_trace(go.Scatter(
            x=df["date"], y=df[col_mean],
            mode="lines", line=dict(color="#29B6F6", width=1.5), name="Média",
            hovertemplate="%{x|%d/%m/%Y}<br>T média: <b>%{y:.1f}°C</b><extra></extra>",
        ))
    fig.add_trace(go.Scatter(
        x=df["date"], y=df[col],
        mode="lines", fill="tozeroy" if col_mean is None else None,
        fillcolor=_rgba(color, 0.12),
        line=dict(color=color, width=2),
        name="T máxima" if col_max else "Temperatura",
        hovertemplate="%{x|%d/%m/%Y}<br>T max: <b>%{y:.1f}°C</b><extra></extra>",
    ))
    fig.add_hline(y=threshold, line=dict(color="#FF3D00", width=1, dash="dash"),
                  annotation_text=f"Crítico {threshold:.0f}°C",
                  annotation_font=dict(color="#FF3D00", size=10))
    fig.add_hline(y=mean_val, line=dict(color="rgba(255,255,255,0.25)", width=1, dash="dash"),
                  annotation_text=f"Média {mean_val:.1f}°C",
                  annotation_font=dict(color=_TXTM, size=10))
    fig.update_layout(**_dark_layout())
    fig.update_layout(yaxis_title="Temperatura (°C)")
    return fig


# ══════════════════════════════════════════════════════════════════════════════
# GenerationGeoPage — main widget
# ══════════════════════════════════════════════════════════════════════════════

class GenerationGeoPage(QWidget):
    """Vertical-scroll generation risk dashboard with geographic maps."""

    back_requested   = Signal()
    news_requested   = Signal(str, list)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._current_sid: str | None = None
        self._data: dict = {}
        self._thread: QThread | None = None
        self._worker: _DataWorker | None = None

        self._setup_skeleton()

    # ── Skeleton ──────────────────────────────────────────────────────────────

    def _setup_skeleton(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_fixed_header())

        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setStyleSheet("QScrollArea{border:none; background:transparent;}")

        self._content = QWidget()
        self._content.setStyleSheet(f"background:{_BG1};")
        self._content_lay = QVBoxLayout(self._content)
        self._content_lay.setContentsMargins(24, 16, 24, 24)
        self._content_lay.setSpacing(16)

        self._scroll.setWidget(self._content)
        root.addWidget(self._scroll, 1)

    def _build_fixed_header(self) -> QFrame:
        """Fixed top header with back button, title, and tabs — same style as SubsectorPage."""
        outer = QFrame()
        outer.setStyleSheet(f"QFrame{{background:{_BG1};}}")
        lay = QVBoxLayout(outer)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        # Title row
        top = QFrame()
        top.setFixedHeight(56)
        top.setStyleSheet(f"background:{_BG1};")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(24, 0, 24, 0)

        back = QPushButton("← Voltar")
        back.setFlat(True)
        back.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        back.setStyleSheet(
            f"color:{_TXTS}; font-size:14px; background:transparent; border:none; padding:0;"
        )
        back.clicked.connect(self.back_requested.emit)
        tl.addWidget(back)
        tl.addStretch()

        title = QLabel("⚡  Energia Elétrica")
        title.setStyleSheet(
            f"font-size:22px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        tl.addWidget(title)
        tl.addStretch()

        spacer = QWidget()
        spacer.setFixedWidth(80)
        tl.addWidget(spacer)
        lay.addWidget(top)

        # Tabs row
        tabs_row = QFrame()
        tabs_row.setFixedHeight(46)
        tabs_row.setStyleSheet(f"background:{_BG1};")
        tr = QHBoxLayout(tabs_row)
        tr.setContentsMargins(24, 0, 24, 0)
        tr.setSpacing(0)
        tr.addStretch()
        for seg_id, name in [("geracao", "Geração"), ("transmissao", "Transmissão"), ("distribuicao", "Distribuição")]:
            lbl = QLabel(name)
            if seg_id == "geracao":
                lbl.setStyleSheet(f"""
                    color:{_ACNT}; font-size:14px; font-weight:bold;
                    padding:10px 28px;
                    border-bottom:2px solid {_ACNT};
                    background:transparent;
                """)
            else:
                lbl.setStyleSheet(f"""
                    color:{_TXTM}; font-size:14px;
                    padding:10px 28px; background:transparent;
                """)
            tr.addWidget(lbl)
        tr.addStretch()
        lay.addWidget(tabs_row)

        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background:{_BORD}; max-height:1px;")
        lay.addWidget(sep)

        return outer

    def _clear(self):
        while self._content_lay.count():
            item = self._content_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ── Public entry point ────────────────────────────────────────────────────

    def load(self, subsector_id: str):
        self._current_sid = subsector_id
        self._data = {}
        self._clear()

        # Show loading placeholder
        loading = QLabel("⏳  Carregando dados…")
        loading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        loading.setStyleSheet(f"font-size:14px; color:{_TXTM}; padding:40px;")
        self._content_lay.addWidget(loading)
        self._content_lay.addStretch()

        # Encerrar thread anterior antes de iniciar nova
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(2000)

        # Start background fetch
        self._thread = QThread(self)
        self._worker = _DataWorker(subsector_id, "all", 180)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.ready.connect(self._on_data_ready)
        self._worker.ready.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.start()

    def closeEvent(self, event):
        """Encerra thread em background antes de fechar."""
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(3000)
        super().closeEvent(event)

    def _on_data_ready(self, data: dict):
        self._data = data
        sid = self._current_sid
        if sid is None:
            return
        self._clear()
        try:
            self._build_page(sid)
        except Exception as e:
            import traceback
            traceback.print_exc()
            err = QLabel(f"⚠️  Erro ao montar dashboard: {type(e).__name__}\nTente recarregar.")
            err.setAlignment(Qt.AlignmentFlag.AlignCenter)
            err.setStyleSheet(f"font-size:13px; color:{_TXTM}; padding:40px;")
            err.setWordWrap(True)
            self._content_lay.addWidget(err)
            self._content_lay.addStretch()

    # ── Page assembly ─────────────────────────────────────────────────────────

    def _build_page(self, sid: str):
        from config.subsector_dashboard import get_dashboard_config
        cfg = get_dashboard_config(sid)
        if not cfg:
            return

        color  = _ACCENT.get(sid, _ACNT)
        data   = self._data
        days   = data.get("days", 180)

        # ── Subheader ────────────────────────────────────────────────────────
        self._content_lay.addWidget(self._build_subheader(sid, cfg, color))
        self._content_lay.addWidget(_sep())

        # ── Filter bar ───────────────────────────────────────────────────────
        fb = _FilterBar()
        # Reconnect to reload on filter change (simplified: just rebuild)
        self._content_lay.addWidget(fb)

        # ── KPI row ──────────────────────────────────────────────────────────
        self._content_lay.addWidget(_section_title("📊  Indicadores Operacionais"))
        self._content_lay.addWidget(_make_kpi_row(cfg["operational_cards"], color))

        # ── Commodity strip (apenas para subsetores com insumos negociados) ──
        _SIDS_WITH_COMMODITIES = {"eolica", "solar", "termoeletrica", "biomassa", "nuclear"}
        if sid in _SIDS_WITH_COMMODITIES:
            self._content_lay.addWidget(_sep())
            self._content_lay.addWidget(_section_title("💹  Preços de Insumo — Commodities Relevantes"))
            from src.ui.components.commodity_strip import CommodityStrip
            self._commodity_strip = CommodityStrip(sid)
            self._content_lay.addWidget(self._commodity_strip)

        self._content_lay.addWidget(_sep())

        # ── Map / chart blocks ───────────────────────────────────────────────
        self._content_lay.addWidget(_section_title("🗺️  Risco Climático — Visualização Geoespacial"))

        if sid == "hidreletrica":
            self._build_hydro_blocks(data, days, color)
        elif sid == "eolica":
            self._build_wind_blocks(data, days, color)
        elif sid == "solar":
            self._build_solar_blocks(data, days, color)
        elif sid == "termoeletrica":
            self._build_thermo_blocks(data, days, color)
        elif sid == "biomassa":
            self._build_biomass_blocks(data, days, color)
        elif sid == "nuclear":
            self._build_nuclear_blocks(data, days, color)

        self._content_lay.addWidget(_sep())

        # ── Secondary cards ──────────────────────────────────────────────────
        self._content_lay.addWidget(_section_title("📋  Indicadores Complementares"))
        self._content_lay.addWidget(_make_sec_row(cfg["secondary_risk_cards"]))

        self._content_lay.addWidget(_sep())

        # ── Insights ─────────────────────────────────────────────────────────
        summary = cfg.get("climate_summary", {})
        self._content_lay.addWidget(_make_insights_block(
            summary.get("insights", []),
            summary.get("exposure_level", "Media"),
            color,
        ))

        # ── Bottom bar ───────────────────────────────────────────────────────
        self._content_lay.addWidget(self._build_bottom_bar(sid, cfg))
        self._content_lay.addStretch()

    # ── Subheader ─────────────────────────────────────────────────────────────

    def _build_subheader(self, sid: str, cfg: dict, color: str) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"QFrame{{background:{_BG2}; border-radius:10px;}}")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(14)

        icon_frame = QFrame()
        icon_frame.setFixedSize(52, 52)
        icon_frame.setStyleSheet(f"QFrame{{background:{color}28; border-radius:26px; border:none;}}")
        il = QVBoxLayout(icon_frame)
        il.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(cfg.get("icon", "⚡"))
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 22))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background:transparent;")
        il.addWidget(icon_lbl)
        lay.addWidget(icon_frame)

        txt_lay = QVBoxLayout()
        txt_lay.setSpacing(4)
        title_lbl = QLabel(cfg.get("title", sid.title()))
        title_lbl.setStyleSheet(
            f"font-size:18px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        txt_lay.addWidget(title_lbl)
        desc_lbl = QLabel(_DESC.get(sid, ""))
        desc_lbl.setWordWrap(True)
        desc_lbl.setStyleSheet(f"font-size:12px; color:{_TXTS}; background:transparent;")
        txt_lay.addWidget(desc_lbl)
        lay.addLayout(txt_lay, 1)

        summary = cfg.get("climate_summary", {})
        exp = summary.get("exposure_level", "Media")
        risk_key = exp.lower().replace("-", "_").replace(" ", "_")
        ri = _RISK.get(risk_key, {"label": exp, "color": color})
        lay.addWidget(_badge(f"Exposição: {ri['label']}", ri["color"]))

        date_lbl = QLabel(f"📅 {date.today().strftime('%d/%m/%Y')}")
        date_lbl.setStyleSheet(f"font-size:11px; color:{_TXTM}; background:transparent;")
        lay.addWidget(date_lbl)

        return frame

    # ── Hydro blocks ──────────────────────────────────────────────────────────

    def _build_hydro_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import (
            build_ear_subsystem_map, build_hydro_plants_map, build_precip_anomaly_map,
        )

        # Row 1: EAR map + Hydro plants map
        row1 = QHBoxLayout()
        row1.setSpacing(12)

        card_ear = _MapCard("Nível dos Reservatórios por Subsistema (EAR)", "ONS Dados Abertos", height=400)
        try:
            fig_ear = build_ear_subsystem_map()
            card_ear.set_figure(fig_ear)
            card_ear.set_interpretation(
                "Bubbles maiores indicam maior capacidade instalada. "
                "Cor vermelha = EAR crítico (< 30%) — risco elevado de restrição operativa."
            )
        except Exception:
            card_ear.set_empty()
        row1.addWidget(card_ear, 1)

        card_hydro = _MapCard("Principais Usinas Hidrelétricas — Risco por Subsistema", "ONS / ANEEL", height=400)
        try:
            fig_hydro = build_hydro_plants_map()
            card_hydro.set_figure(fig_hydro)
            card_hydro.set_interpretation(
                "Círculos maiores = maior potência instalada. "
                "Cor indica risco do subsistema: azul = EAR normal, laranja = atenção, vermelho = crítico."
            )
        except Exception:
            card_hydro.set_empty()
        row1.addWidget(card_hydro, 1)

        row1_frame = QFrame()
        row1_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row1_frame.setLayout(row1)
        self._content_lay.addWidget(row1_frame)

        # Row 2: Precipitation anomaly map + ENA time series
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        card_precip_map = _MapCard("Anomalia de Precipitação por Estado", "Open-Meteo / INMET", height=400)
        try:
            fig_pm = build_precip_anomaly_map()
            card_precip_map.set_figure(fig_pm)
            card_precip_map.set_interpretation(
                "Vermelho = déficit de chuva; azul escuro = excedente. "
                "Estados com anomalia < −25% têm risco elevado para afluência e reservatórios."
            )
        except Exception:
            card_precip_map.set_empty()
        row2.addWidget(card_precip_map, 1)

        # EAR time series on right
        card_ear_ts = _MapCard("EAR (%) — Série Temporal por Subsistema", "ONS Dados Abertos", height=400)
        ear_df = data.get("ear")
        fig_ear_ts = _fig_ear_series(ear_df, color)
        if fig_ear_ts:
            card_ear_ts.set_figure(fig_ear_ts)
            card_ear_ts.set_interpretation(
                "Zona vermelha = EAR crítico (< 30%). Zona âmbar = atenção (30–50%). "
                "Tendência de queda no período seco eleva risco de restrição operativa."
            )
        else:
            card_ear_ts.set_empty("EAR: aguardando dados ONS")
        row2.addWidget(card_ear_ts, 1)

        row2_frame = QFrame()
        row2_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row2_frame.setLayout(row2)
        self._content_lay.addWidget(row2_frame)

        # Row 3: Precipitation anomaly time series (full width)
        card_precip_ts = _MapCard(
            "Precipitação — Anomalia Diária (%)", "Open-Meteo", height=260,
        )
        fig_pt = _fig_precip_anomaly(data.get("weather"), days, color)
        if fig_pt:
            card_precip_ts.set_figure(fig_pt)
            card_precip_ts.set_interpretation(
                "Barras azuis = dias com chuva acima da média histórica; "
                "barras laranjas = déficit. Linha dourada = média móvel 30 dias."
            )
        else:
            card_precip_ts.set_empty("Precipitação: aguardando dados Open-Meteo")
        self._content_lay.addWidget(card_precip_ts)

    # ── Wind blocks ───────────────────────────────────────────────────────────

    def _build_wind_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import build_wind_speed_map, build_wind_farms_map

        row1 = QHBoxLayout()
        row1.setSpacing(12)

        card_wind_map = _MapCard("Velocidade Média do Vento por Estado (m/s)", "Climatológico 100m", height=420)
        try:
            fig_wm = build_wind_speed_map()
            card_wind_map.set_figure(fig_wm)
            card_wind_map.set_interpretation(
                "Estados em azul escuro / ciano = maior recurso eólico. "
                "Nordeste concentra os melhores ventos do Brasil (> 7 m/s médio anual)."
            )
        except Exception:
            card_wind_map.set_empty()
        row1.addWidget(card_wind_map, 1)

        card_farms = _MapCard("Concentração de Parques Eólicos Instalados (GW)", "ANEEL / ABSOLAR", height=420)
        try:
            fig_farms = build_wind_farms_map()
            card_farms.set_figure(fig_farms)
            card_farms.set_interpretation(
                "Diamantes maiores = maior capacidade instalada por cluster. "
                "Nordeste Costeiro (RN/CE) lidera com ~12 GW; Sertão BA/PI em expansão."
            )
        except Exception:
            card_farms.set_empty()
        row1.addWidget(card_farms, 1)

        row1_frame = QFrame()
        row1_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row1_frame.setLayout(row1)
        self._content_lay.addWidget(row1_frame)

        # Wind time series
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        card_wind_ts = _MapCard("Velocidade do Vento — Série Histórica (m/s)", "Open-Meteo", height=280)
        fig_wt = _fig_wind_series(data.get("weather"), days, color)
        if fig_wt:
            card_wind_ts.set_figure(fig_wt)
            card_wind_ts.set_interpretation(
                "Velocidade diária do vento na região selecionada. "
                "Linha tracejada = média do período. Fator de capacidade segue diretamente o recurso eólico."
            )
        else:
            card_wind_ts.set_empty("Vento: aguardando dados Open-Meteo")
        row2.addWidget(card_wind_ts, 1)

        card_precip_ts = _MapCard("Precipitação — Anomalia Diária (%)", "Open-Meteo", height=280)
        fig_pt = _fig_precip_anomaly(data.get("weather"), days, "#29B6F6")
        if fig_pt:
            card_precip_ts.set_figure(fig_pt)
            card_precip_ts.set_interpretation(
                "Chuvas acima da média podem reduzir a previsibilidade do recurso eólico "
                "e aumentar o risco de eventos extremos nos parques."
            )
        else:
            card_precip_ts.set_empty()
        row2.addWidget(card_precip_ts, 1)

        row2_frame = QFrame()
        row2_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row2_frame.setLayout(row2)
        self._content_lay.addWidget(row2_frame)

    # ── Solar blocks ──────────────────────────────────────────────────────────

    def _build_solar_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import build_solar_irradiation_map, build_solar_plants_map

        row1 = QHBoxLayout()
        row1.setSpacing(12)

        card_ghi_map = _MapCard("Irradiação Solar GHI por Estado (kWh/m²/dia)", "INMET / NASA POWER", height=420)
        try:
            fig_ghi = build_solar_irradiation_map()
            card_ghi_map.set_figure(fig_ghi)
            card_ghi_map.set_interpretation(
                "Piauí, Bahia e Nordeste têm as maiores irradiações do Brasil (> 5,8 kWh/m²/dia). "
                "Valores menores no Sul reduzem o fator de capacidade e a receita por MWp instalado."
            )
        except Exception:
            card_ghi_map.set_empty()
        row1.addWidget(card_ghi_map, 1)

        card_plants = _MapCard("Usinas Solares — Localização e Capacidade (MWp)", "ANEEL", height=420)
        try:
            fig_plants = build_solar_plants_map()
            card_plants.set_figure(fig_plants)
            card_plants.set_interpretation(
                "Estrelas maiores = maior capacidade instalada. "
                "Concentração no Nordeste e MG alinhada com o maior recurso solar do país."
            )
        except Exception:
            card_plants.set_empty()
        row1.addWidget(card_plants, 1)

        row1_frame = QFrame()
        row1_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row1_frame.setLayout(row1)
        self._content_lay.addWidget(row1_frame)

        # GHI + Temperature time series
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        card_ghi_ts = _MapCard("Irradiação Solar — Série Histórica (kWh/m²/dia)", "Open-Meteo", height=280)
        fig_gs = _fig_solar_series(data.get("weather"), days, color)
        if fig_gs:
            card_ghi_ts.set_figure(fig_gs)
            card_ghi_ts.set_interpretation(
                "GHI diário na região selecionada. "
                "Quedas abruptas indicam nebulosidade elevada — reduz diretamente a geração solar."
            )
        else:
            card_ghi_ts.set_empty("Irradiação: aguardando dados Open-Meteo")
        row2.addWidget(card_ghi_ts, 1)

        card_temp_ts = _MapCard("Temperatura Máxima — Impacto na Eficiência dos Painéis (°C)", "Open-Meteo", height=280)
        fig_tt = _fig_temp_series(data.get("weather"), days, "#FF7043", threshold=35.0)
        if fig_tt:
            card_temp_ts.set_figure(fig_tt)
            card_temp_ts.set_interpretation(
                "Cada 1°C acima de 25°C reduz a eficiência em ~0,4%. "
                "Temperaturas > 35°C frequentes elevam o risco de queda no Performance Ratio."
            )
        else:
            card_temp_ts.set_empty()
        row2.addWidget(card_temp_ts, 1)

        row2_frame = QFrame()
        row2_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row2_frame.setLayout(row2)
        self._content_lay.addWidget(row2_frame)

    # ── Thermal blocks ────────────────────────────────────────────────────────

    def _build_thermo_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import build_thermal_plants_map

        # Full-width thermal map
        card_map = _MapCard(
            "Usinas Termelétricas — Localização e Tipo de Combustível",
            "ANEEL / ONS", height=440,
        )
        try:
            fig_map = build_thermal_plants_map()
            card_map.set_figure(fig_map)
            card_map.set_interpretation(
                "Laranja = gás natural (maior parcela do parque); "
                "cinza = carvão mineral (maior emissão); roxo = nuclear. "
                "Tamanho proporcional à capacidade instalada (MW)."
            )
        except Exception:
            card_map.set_empty()
        self._content_lay.addWidget(card_map)

        # Temperature + Precipitation time series
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        card_temp = _MapCard("Temperatura Máxima — Eficiência Térmica e Despacho (°C)", "Open-Meteo", height=280)
        fig_tt = _fig_temp_series(data.get("weather"), days, color, threshold=38.0)
        if fig_tt:
            card_temp.set_figure(fig_tt)
            card_temp.set_interpretation(
                "Temperaturas elevadas reduzem a eficiência das turbinas e aumentam "
                "o consumo de água de resfriamento — pressiona custos operacionais."
            )
        else:
            card_temp.set_empty()
        row2.addWidget(card_temp, 1)

        card_precip = _MapCard("Precipitação — Disponibilidade Hídrica para Resfriamento (%)", "Open-Meteo", height=280)
        fig_pt = _fig_precip_anomaly(data.get("weather"), days, "#29B6F6")
        if fig_pt:
            card_precip.set_figure(fig_pt)
            card_precip.set_interpretation(
                "Déficit hídrico prolongado (barras laranjas) pode reduzir a disponibilidade "
                "de água para resfriamento e elevar o custo variável unitário (CVU)."
            )
        else:
            card_precip.set_empty()
        row2.addWidget(card_precip, 1)

        row2_frame = QFrame()
        row2_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row2_frame.setLayout(row2)
        self._content_lay.addWidget(row2_frame)

    # ── Biomass blocks ────────────────────────────────────────────────────────

    def _build_biomass_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import build_fire_spots_map, build_biomass_regions_map

        row1 = QHBoxLayout()
        row1.setSpacing(12)

        card_fire = _MapCard("Focos de Queimada por Estado (acumulado 30 dias)", "INPE BDQueimadas", height=420)
        try:
            fig_fire = build_fire_spots_map()
            card_fire.set_figure(fig_fire)
            card_fire.set_interpretation(
                "Vermelho intenso = maior concentração de focos. "
                "Queimadas perto de usinas de biomassa afetam o transporte do bagaço e a disponibilidade do insumo."
            )
        except Exception:
            card_fire.set_empty()
        row1.addWidget(card_fire, 1)

        card_bio = _MapCard("Regiões Sucroenergéticas — Índice de Risco Hídrico", "CONAB / UNICA", height=420)
        try:
            fig_bio = build_biomass_regions_map()
            card_bio.set_figure(fig_bio)
            card_bio.set_interpretation(
                "Hexágonos maiores = maior produção relativa de cana. "
                "Cor indica risco hídrico estimado: verde = baixo, vermelho = alto. "
                "Interior de SP e Triângulo Mineiro concentram maior volume."
            )
        except Exception:
            card_bio.set_empty()
        row1.addWidget(card_bio, 1)

        row1_frame = QFrame()
        row1_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row1_frame.setLayout(row1)
        self._content_lay.addWidget(row1_frame)

        # Precipitation + Temperature time series
        row2 = QHBoxLayout()
        row2.setSpacing(12)

        card_precip = _MapCard("Precipitação — Anomalia Diária (%)", "Open-Meteo", height=280)
        fig_pt = _fig_precip_anomaly(data.get("weather"), days, color)
        if fig_pt:
            card_precip.set_figure(fig_pt)
            card_precip.set_interpretation(
                "Seca prolongada (barras laranjas consecutivas) reduz a produtividade "
                "da cana-de-açúcar e eleva o risco de indisponibilidade de biomassa."
            )
        else:
            card_precip.set_empty()
        row2.addWidget(card_precip, 1)

        card_temp = _MapCard("Temperatura Máxima — Risco de Queimadas (°C)", "Open-Meteo", height=280)
        fig_tt = _fig_temp_series(data.get("weather"), days, "#FF7043", threshold=35.0)
        if fig_tt:
            card_temp.set_figure(fig_tt)
            card_temp.set_interpretation(
                "Temperatura acima de 35°C associada a baixa umidade eleva risco de incêndio. "
                "Linha vermelha tracejada = limiar crítico para queimadas."
            )
        else:
            card_temp.set_empty()
        row2.addWidget(card_temp, 1)

        row2_frame = QFrame()
        row2_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row2_frame.setLayout(row2)
        self._content_lay.addWidget(row2_frame)

    # ── Nuclear blocks ────────────────────────────────────────────────────────

    def _build_nuclear_blocks(self, data: dict, days: int, color: str):
        from src.visuals.geo_maps import build_thermal_plants_map, build_precip_anomaly_map

        # Nuclear map (filter to nuclear only)
        from src.data.geo_data import THERMAL_PLANTS
        nuclear_plants = [p for p in THERMAL_PLANTS if p["fuel"] == "nuclear"]

        row1 = QHBoxLayout()
        row1.setSpacing(12)

        card_map = _MapCard("Localização das Usinas Nucleares e Risco Costeiro", "CNEN / ANEEL", height=420)
        try:
            fig_map = build_thermal_plants_map(plants=nuclear_plants)
            card_map.set_figure(fig_map)
            card_map.set_interpretation(
                "Angra 1 e 2 (RJ): únicas usinas nucleares em operação no Brasil. "
                "Localização costeira aumenta exposição a elevação do nível do mar e ressacas."
            )
        except Exception:
            card_map.set_empty()
        row1.addWidget(card_map, 1)

        card_temp = _MapCard("Temperatura Máxima — Resfriamento de Reatores (°C)", "Open-Meteo", height=420)
        fig_tt = _fig_temp_series(data.get("weather"), days, color, threshold=32.0)
        if fig_tt:
            card_temp.set_figure(fig_tt)
            card_temp.set_interpretation(
                "Temperatura da água de resfriamento monitorada continuamente. "
                "Limiar de 32°C (linha vermelha): acima deste nível, eficiência do sistema de resfriamento cai."
            )
        else:
            card_temp.set_empty()
        row1.addWidget(card_temp, 1)

        row1_frame = QFrame()
        row1_frame.setStyleSheet("QFrame{background:transparent; border:none;}")
        row1_frame.setLayout(row1)
        self._content_lay.addWidget(row1_frame)

        # Precipitation anomaly (coastal risk)
        card_precip = _MapCard(
            "Precipitação Costeira — Risco de Ressaca e Inundação (%)",
            "Open-Meteo", height=260,
        )
        fig_pt = _fig_precip_anomaly(data.get("weather"), days, "#4FC3F7")
        if fig_pt:
            card_precip.set_figure(fig_pt)
            card_precip.set_interpretation(
                "Eventos de precipitação extrema na costa fluminense elevam risco de ressaca "
                "e inundação nas instalações litorâneas de Angra dos Reis."
            )
        else:
            card_precip.set_empty()
        self._content_lay.addWidget(card_precip)

    # ── Bottom bar ────────────────────────────────────────────────────────────

    def _build_bottom_bar(self, sid: str, cfg: dict) -> QFrame:
        from config.subsector_dashboard import get_dashboard_config
        bar = QFrame()
        bar.setFixedHeight(52)
        bar.setStyleSheet(f"QFrame{{background:{_BG2}; border-radius:8px;}}")
        lay = QHBoxLayout(bar)
        lay.setContentsMargins(16, 0, 16, 0)
        lay.setSpacing(10)

        def _btn(text: str, border_color: str) -> QPushButton:
            b = QPushButton(text)
            b.setFixedHeight(34)
            b.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            b.setStyleSheet(f"""
                QPushButton {{
                    background:{_BG1}; color:{_TXTS};
                    font-size:12px; border:1px solid {border_color};
                    border-radius:7px; padding:0 14px;
                }}
                QPushButton:hover {{
                    background:{_BG2}; color:{_TXTP};
                    border-color:{_TXTS};
                }}
            """)
            return b

        keywords = cfg.get("news_keywords", [])
        btn_news = _btn("📰  Notícias", _BORD)
        btn_news.clicked.connect(lambda: self.news_requested.emit(sid, keywords))
        lay.addWidget(btn_news)

        btn_risk = _btn("🕸️  Rede de Risco", "#4FC3F780")
        btn_risk.clicked.connect(self._open_network)
        lay.addWidget(btn_risk)

        lay.addStretch()

        date_lbl = QLabel(f"Dados referentes a {date.today().strftime('%d/%m/%Y')}")
        date_lbl.setStyleSheet(f"font-size:11px; color:{_TXTM}; background:transparent;")
        lay.addWidget(date_lbl)

        return bar

    def _open_network(self):
        from src.ui.risk_network_modal import RiskNetworkModal
        modal = RiskNetworkModal(parent=self.window(), subsector_id=self._current_sid)
        modal.exec()
