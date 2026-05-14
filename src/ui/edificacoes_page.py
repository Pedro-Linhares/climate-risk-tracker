"""
Tela 2b - Pagina de navegacao do setor Edificacoes.

Layout:
  Header  ← Voltar  |  🏗️ Edificações
  Tabs    Edifícios (ativo)
  ────────────────────────────────────────────────────
  [Cards horizontais: 6 subsetores clicaveis]
  [KPIs climaticos ao vivo — Open-Meteo]
  [Mapa mundial de eventos climaticos — GDACS/ONU + filtro por tipo]
"""

from datetime import date

import plotly.graph_objects as go

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton,
    QSizePolicy, QVBoxLayout, QWidget,
)

from config.sectors import get_subsectors
from config.subsector_dashboard import DASHBOARD_CONFIG
from config.theme import COLORS
from src.ui.components.chart_widget import ChartWidget


_SUBSECTOR_COLOR = {
    "residencial":           "#66BB6A",
    "comercial":             "#F5A623",
    "industrial":            "#FF7043",
    "infraestrutura_urbana": "#26C6DA",
    "hotelaria":             "#AB47BC",
    "saude":                 "#EF5350",
}


# ══════════════════════════════════════════════════════════════════
#  CARD DE SUBSETOR
# ══════════════════════════════════════════════════════════════════

class _NavCard(QFrame):
    """Card horizontal clicavel representando um subsetor."""

    def __init__(self, subsector_id: str, name: str, icon: str,
                 color: str, on_click, parent=None):
        super().__init__(parent)
        self._subsector_id = subsector_id
        self._on_click = on_click
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self.setFixedHeight(88)
        self._color = color
        self._set_style(hover=False)
        self._build_ui(name, icon, color)

    def _set_style(self, hover: bool):
        bg = COLORS["bg_tertiary"] if hover else COLORS["bg_secondary"]
        border_w = "2px" if hover else "1.5px"
        self.setStyleSheet(f"""
            _NavCard {{
                background-color: {bg};
                border: {border_w} solid {self._color};
                border-radius: 12px;
            }}
        """)

    def _build_ui(self, name: str, icon: str, color: str):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 0, 16, 0)
        layout.setSpacing(14)

        icon_frame = QFrame()
        icon_frame.setFixedSize(52, 52)
        icon_frame.setStyleSheet(f"""
            QFrame {{
                background-color: {color}28;
                border-radius: 26px;
                border: none;
            }}
        """)
        il = QVBoxLayout(icon_frame)
        il.setContentsMargins(0, 0, 0, 0)
        icon_lbl = QLabel(icon)
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 22))
        icon_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_lbl.setStyleSheet("background: transparent;")
        il.addWidget(icon_lbl)
        layout.addWidget(icon_frame)

        text = QVBoxLayout()
        text.setSpacing(2)
        name_lbl = QLabel(name)
        name_lbl.setStyleSheet(
            f"font-size: 15px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        text.addWidget(name_lbl)
        sub_lbl = QLabel("Clique para analisar")
        sub_lbl.setStyleSheet(
            f"font-size: 12px; color: {COLORS['text_muted']}; background: transparent;"
        )
        text.addWidget(sub_lbl)
        layout.addLayout(text, 1)

        arrow = QLabel("›")
        arrow.setStyleSheet(
            f"font-size: 24px; color: {COLORS['text_muted']}; background: transparent;"
        )
        layout.addWidget(arrow)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._on_click(self._subsector_id)
        super().mousePressEvent(event)

    def enterEvent(self, event):
        self._set_style(hover=True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._set_style(hover=False)
        super().leaveEvent(event)


# ══════════════════════════════════════════════════════════════════
#  WORKER GDACS (thread separada para não bloquear UI)
# ══════════════════════════════════════════════════════════════════

class _GDACSWorker(QThread):
    events_ready = Signal(list)

    def run(self):
        try:
            from src.data.gdacs_client import fetch_gdacs_events
            events = fetch_gdacs_events(timeout=12)
        except Exception:
            events = []
        self.events_ready.emit(events)


# ══════════════════════════════════════════════════════════════════
#  MAPA MUNDIAL DE EVENTOS CLIMATICOS
# ══════════════════════════════════════════════════════════════════

class _ClimateEventMap(QFrame):
    """Mapa Plotly Scattergeo com eventos GDACS ao vivo e filtro lateral por tipo."""

    _TYPES = [
        ("Todos",            None,  "🌍"),
        ("Enchente",         "FL",  "🌊"),
        ("Furacão/Ciclone",  "TC",  "🌀"),
        ("Terremoto",        "EQ",  "⚡"),
        ("Seca",             "DR",  "☀️"),
        ("Incêndio",         "WF",  "🔥"),
        ("Vulcão",           "VO",  "🌋"),
    ]

    _SEV_PROPS = {
        "Green":  {"color": "#4CAF50", "size": 10, "label": "Baixo"},
        "Orange": {"color": "#F5A623", "size": 16, "label": "Moderado"},
        "Red":    {"color": "#EF5350", "size": 22, "label": "Alto"},
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._all_events: list[dict] = []
        self._active_code: str | None = None   # None = Todos
        self._chip_btns: dict = {}
        self._worker: _GDACSWorker | None = None
        self._setup_ui()
        self._fetch_events()

    # ── Estrutura ─────────────────────────────────────────────────

    def _setup_ui(self):
        self.setStyleSheet("background-color: transparent; border: none;")

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 4, 24, 16)
        root.setSpacing(10)

        # Título + status
        title_row = QHBoxLayout()
        title_lbl = QLabel("🌍  Eventos Climáticos Globais — Ao Vivo")
        title_lbl.setStyleSheet(
            f"font-size: 14px; font-weight: bold; "
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        title_row.addWidget(title_lbl)
        title_row.addStretch()

        self._status_lbl = QLabel("Consultando GDACS/ONU…")
        self._status_lbl.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        title_row.addWidget(self._status_lbl)
        root.addLayout(title_row)

        # Mapa (esq.) + filtro (dir.)
        content = QHBoxLayout()
        content.setSpacing(12)

        self._map_widget = ChartWidget(min_height=320)
        content.addWidget(self._map_widget, 1)
        content.addWidget(self._build_filter_panel(), 0)

        root.addLayout(content, 1)

        # Nota de fonte
        note = QLabel(
            "Fonte: GDACS — Global Disaster Alert and Coordination System (ONU) • "
            "Dados ao vivo via RSS público sem necessidade de API key"
        )
        note.setStyleSheet(
            f"font-size: 10px; color: {COLORS['text_muted']}; background: transparent;"
        )
        root.addWidget(note)

        self._show_loading_map()

    def _build_filter_panel(self) -> QFrame:
        panel = QFrame()
        panel.setFixedWidth(185)
        panel.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        lay = QVBoxLayout(panel)
        lay.setContentsMargins(12, 16, 12, 16)
        lay.setSpacing(6)

        # Título dos chips
        type_lbl = QLabel("Tipo de evento")
        type_lbl.setStyleSheet(
            f"font-size: 11px; font-weight: bold; letter-spacing: 0.5px; "
            f"color: {COLORS['text_muted']}; background: transparent;"
        )
        lay.addWidget(type_lbl)
        lay.addSpacing(2)

        # Chips de filtro
        for label, code, emoji in self._TYPES:
            btn = QPushButton(f"{emoji}  {label}")
            btn.setCheckable(False)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            btn.setMinimumHeight(34)
            btn.clicked.connect(lambda _checked, c=code: self._on_type_selected(c))
            self._chip_btns[code] = btn
            lay.addWidget(btn)

        self._apply_chip_styles(None)   # "Todos" ativo por padrão

        # Separador
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(
            f"background-color: {COLORS['border']}; max-height: 1px; margin-top: 4px; margin-bottom: 4px;"
        )
        lay.addWidget(sep)

        # Legenda de severidade
        sev_lbl = QLabel("Severidade")
        sev_lbl.setStyleSheet(
            f"font-size: 11px; font-weight: bold; letter-spacing: 0.5px; "
            f"color: {COLORS['text_muted']}; background: transparent;"
        )
        lay.addWidget(sev_lbl)
        lay.addSpacing(2)

        for sev in ("Green", "Orange", "Red"):
            props = self._SEV_PROPS[sev]
            row = QHBoxLayout()
            row.setSpacing(8)
            dot = QLabel("●")
            dot.setStyleSheet(
                f"color: {props['color']}; font-size: 18px; background: transparent;"
            )
            dot.setFixedWidth(22)
            lbl = QLabel(props["label"])
            lbl.setStyleSheet(
                f"font-size: 12px; color: {COLORS['text_secondary']}; background: transparent;"
            )
            row.addWidget(dot)
            row.addWidget(lbl)
            row.addStretch()
            lay.addLayout(row)

        lay.addStretch()
        return panel

    # ── Estilos dos chips ─────────────────────────────────────────

    def _apply_chip_styles(self, active_code):
        for code, btn in self._chip_btns.items():
            is_active = (code == active_code)
            if is_active:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {COLORS['accent']}20;
                        border: 1.5px solid {COLORS['accent']};
                        border-radius: 8px;
                        color: {COLORS['accent']};
                        font-size: 12px; font-weight: bold;
                        padding: 4px 10px;
                        text-align: left;
                    }}
                """)
            else:
                btn.setStyleSheet(f"""
                    QPushButton {{
                        background-color: transparent;
                        border: 1px solid {COLORS['border']};
                        border-radius: 8px;
                        color: {COLORS['text_secondary']};
                        font-size: 12px;
                        padding: 4px 10px;
                        text-align: left;
                    }}
                    QPushButton:hover {{
                        border-color: {COLORS['accent']}80;
                        color: {COLORS['text_primary']};
                        background-color: {COLORS['bg_hover']};
                    }}
                """)

    # ── Eventos ───────────────────────────────────────────────────

    def _on_type_selected(self, code):
        self._active_code = code
        self._apply_chip_styles(code)
        self._refresh_map()

    def _fetch_events(self):
        self._worker = _GDACSWorker()
        self._worker.events_ready.connect(self._on_events_loaded)
        self._worker.start()

    def _on_events_loaded(self, events: list):
        from src.data.gdacs_client import FALLBACK_EVENTS
        if events:
            self._all_events = events
            self._status_lbl.setText(f"GDACS/ONU — {len(events)} eventos ativos agora")
        else:
            self._all_events = FALLBACK_EVENTS
            self._status_lbl.setText("Dados representativos (GDACS temporariamente indisponível)")
        self._refresh_map()

    # ── Renderização do mapa ──────────────────────────────────────

    def _show_loading_map(self):
        fig = go.Figure()
        fig.update_geos(**self._geo_config())
        fig.update_layout(
            autosize=True,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor=COLORS["bg_primary"],
            plot_bgcolor=COLORS["bg_primary"],
            annotations=[dict(
                text="🌍  Carregando eventos climáticos…",
                x=0.5, y=0.5, xref="paper", yref="paper",
                showarrow=False,
                font=dict(size=15, color=COLORS["text_muted"],
                          family="Segoe UI, Arial, sans-serif"),
            )],
        )
        self._map_widget.set_figure(fig)

    def _refresh_map(self):
        if self._active_code is None:
            filtered = self._all_events
        else:
            filtered = [e for e in self._all_events
                        if e.get("event_type") == self._active_code]
        self._map_widget.set_figure(self._build_map_figure(filtered))

    def _geo_config(self) -> dict:
        return dict(
            showland=True,
            landcolor="#171C28",
            showocean=True,
            oceancolor="#0D1219",
            showframe=False,
            showcountries=True,
            countrycolor="#252A38",
            showcoastlines=True,
            coastlinecolor="#252A38",
            showrivers=False,
            showlakes=True,
            lakecolor="#0D1219",
            bgcolor=COLORS["bg_primary"],
            projection_type="natural earth",
        )

    def _build_map_figure(self, events: list[dict]) -> go.Figure:
        traces = []

        # Renderiza em ordem crescente de severidade (green → orange → red)
        # para que os eventos críticos fiquem por cima
        for sev in ("Green", "Orange", "Red"):
            sev_events = [e for e in events if e.get("severity") == sev]
            if not sev_events:
                continue

            props = self._SEV_PROPS[sev]
            hover_texts = [
                (f"<b>{e['title']}</b><br>"
                 f"País: {e.get('country', '—')}<br>"
                 f"Tipo: {e.get('type_label', '—')}<br>"
                 f"Severidade: <span style='color:{props['color']}'>"
                 f"<b>{props['label']}</b></span>")
                for e in sev_events
            ]

            traces.append(go.Scattergeo(
                lat=[e["lat"] for e in sev_events],
                lon=[e["lon"] for e in sev_events],
                mode="markers",
                marker=dict(
                    color=props["color"],
                    size=props["size"],
                    opacity=0.88,
                    line=dict(width=1.2, color="rgba(0,0,0,0.45)"),
                    symbol="circle",
                ),
                text=hover_texts,
                hovertemplate="%{text}<extra></extra>",
                name=props["label"],
                showlegend=True,
            ))

        if not traces:
            traces = [go.Scattergeo(
                lat=[], lon=[], mode="markers",
                marker=dict(color=COLORS["text_muted"], size=8),
                name="Sem eventos para este filtro",
                showlegend=True,
            )]

        fig = go.Figure(traces)
        fig.update_geos(**self._geo_config())
        fig.update_layout(
            autosize=True,
            margin=dict(l=0, r=0, t=4, b=4),
            paper_bgcolor=COLORS["bg_primary"],
            plot_bgcolor=COLORS["bg_primary"],
            font=dict(color=COLORS["text_primary"],
                      family="Segoe UI, Arial, sans-serif"),
            legend=dict(
                orientation="h",
                yanchor="bottom", y=0.02,
                xanchor="left",   x=0.01,
                font=dict(color=COLORS["text_primary"], size=11),
                bgcolor="rgba(14,17,23,0.88)",
                bordercolor=COLORS["border"],
                borderwidth=1,
            ),
        )
        return fig


# ══════════════════════════════════════════════════════════════════
#  PAGINA PRINCIPAL DE EDIFICACOES
# ══════════════════════════════════════════════════════════════════

class EdificacoesPage(QWidget):
    """Pagina de navegacao do setor de edificacoes."""

    subsector_selected = Signal(str)
    back_requested = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_tabs())
        root.addWidget(self._build_separator())
        root.addWidget(self._build_cards_row())
        root.addWidget(self._build_separator())
        root.addWidget(self._build_sector_kpis())      # KPIs clima — altura natural
        root.addWidget(self._build_separator())
        root.addWidget(_ClimateEventMap(), 1)           # mapa — ocupa o resto

    # ── Header ────────────────────────────────────────────────────

    def _build_header(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(56)
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 0, 24, 0)

        back = QPushButton("← Voltar")
        back.setFlat(True)
        back.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        back.setStyleSheet(
            f"color: {COLORS['text_secondary']}; font-size: 14px; "
            "background: transparent; border: none; padding: 0;"
        )
        back.clicked.connect(self.back_requested.emit)
        lay.addWidget(back)

        lay.addStretch()

        title = QLabel("\U0001F3D7️  Edificações")
        title.setStyleSheet(
            f"font-size: 22px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        lay.addWidget(title)

        lay.addStretch()

        spacer = QWidget()
        spacer.setFixedWidth(80)
        lay.addWidget(spacer)

        return frame

    # ── Tabs ──────────────────────────────────────────────────────

    def _build_tabs(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(46)
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(0)

        lay.addStretch()

        for name, active in [("Edifícios", True)]:
            lbl = QLabel(name)
            if active:
                lbl.setStyleSheet(f"""
                    color: {COLORS['accent']};
                    font-size: 14px; font-weight: bold;
                    padding: 10px 28px;
                    border-bottom: 2px solid {COLORS['accent']};
                    background: transparent;
                """)
            else:
                lbl.setStyleSheet(f"""
                    color: {COLORS['text_muted']};
                    font-size: 14px;
                    padding: 10px 28px;
                    background: transparent;
                """)
            lay.addWidget(lbl)

        lay.addStretch()

        date_str = date.today().strftime("%d/%m/%Y")
        date_lbl = QLabel(f"Dados referentes à data de {date_str}  \U0001F4C5")
        date_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;"
        )
        lay.addWidget(date_lbl)

        return frame

    # ── Separador ─────────────────────────────────────────────────

    def _build_separator(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(f"background-color: {COLORS['border']}; max-height: 1px;")
        return sep

    # ── Cards de subsetores ───────────────────────────────────────

    def _build_cards_row(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 18, 24, 18)
        lay.setSpacing(14)

        subsectors = get_subsectors(sector_id="edificacoes", segment_id="edificios")
        for sub in subsectors:
            color = (
                DASHBOARD_CONFIG.get(sub["id"], {}).get("accent_color")
                or _SUBSECTOR_COLOR.get(sub["id"], COLORS["accent"])
            )
            card = _NavCard(
                subsector_id=sub["id"],
                name=sub["name"],
                icon=sub["icon"],
                color=color,
                on_click=self.subsector_selected.emit,
            )
            lay.addWidget(card, 1)

        return frame

    # ── KPIs climáticos ao vivo ───────────────────────────────────

    def _build_sector_kpis(self) -> QFrame:
        """Faixa compacta de KPIs climáticos — Open-Meteo ao vivo."""
        outer = QFrame()
        outer.setStyleSheet("background-color: transparent;")
        ol = QVBoxLayout(outer)
        ol.setContentsMargins(24, 10, 24, 10)
        ol.setSpacing(10)

        title = QLabel("\U0001F321️  Panorama Climático — Principais Cidades BR")
        title.setStyleSheet(
            f"font-size: 13px; font-weight: bold; "
            f"color: {COLORS['text_secondary']}; background: transparent;"
        )
        ol.addWidget(title)

        kpi_row = QHBoxLayout()
        kpi_row.setSpacing(10)

        for kpi in self._fetch_sector_kpis():
            kpi_row.addWidget(self._make_kpi_card(kpi), 1)

        ol.addLayout(kpi_row)
        return outer

    def _fetch_sector_kpis(self) -> list[dict]:
        kpis = [
            {"label": "Temp. Máx. SP",       "value": "—", "unit": "°C",   "icon": "\U0001F321", "color": "#FF7043"},
            {"label": "Temp. Máx. RJ",        "value": "—", "unit": "°C",   "icon": "\U0001F321", "color": "#FF7043"},
            {"label": "Precipitação Sudeste", "value": "—", "unit": "mm",   "icon": "\U0001F327", "color": "#4FC3F7"},
            {"label": "Precipitação Sul",     "value": "—", "unit": "mm",   "icon": "\U0001F327", "color": "#26C6DA"},
            {"label": "Umidade Rel. SP",      "value": "—", "unit": "%",    "icon": "\U0001F4A7", "color": "#66BB6A"},
            {"label": "Vento Máx. Sudeste",   "value": "—", "unit": "km/h", "icon": "\U0001F4A8", "color": "#AB47BC"},
        ]
        try:
            from src.data.data_loader import get_weather_timeseries
            w_se  = get_weather_timeseries(location="sudeste", days=7)
            w_sul = get_weather_timeseries(location="sul",     days=7)

            if not w_se.empty:
                if "temperature_2m_max" in w_se.columns:
                    kpis[0]["value"] = f"{w_se['temperature_2m_max'].iloc[-1]:.1f}"
                    kpis[1]["value"] = f"{w_se['temperature_2m_max'].mean():.1f}"
                if "precipitation_sum" in w_se.columns:
                    kpis[2]["value"] = f"{w_se['precipitation_sum'].sum():.1f}"
                if "relative_humidity_2m_mean" in w_se.columns:
                    kpis[4]["value"] = f"{w_se['relative_humidity_2m_mean'].iloc[-1]:.0f}"
                if "wind_speed_10m_max" in w_se.columns:
                    kpis[5]["value"] = f"{w_se['wind_speed_10m_max'].max() * 3.6:.0f}"

            if not w_sul.empty and "precipitation_sum" in w_sul.columns:
                kpis[3]["value"] = f"{w_sul['precipitation_sum'].sum():.1f}"
        except Exception:
            pass
        return kpis

    def _make_kpi_card(self, kpi: dict) -> QFrame:
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 10px;
            }}
        """)
        lay = QVBoxLayout(card)
        lay.setContentsMargins(14, 10, 14, 10)
        lay.setSpacing(3)

        header = QHBoxLayout()
        icon_lbl = QLabel(kpi["icon"])
        icon_lbl.setFont(QFont(".AppleSystemUIFont", 18))
        icon_lbl.setStyleSheet("background: transparent;")
        header.addWidget(icon_lbl)
        header.addStretch()
        lay.addLayout(header)

        color = kpi["color"]
        val_lbl = QLabel(
            f"{kpi['value']} "
            f"<span style='font-size:12px; color:{COLORS['text_muted']};'>{kpi['unit']}</span>"
        )
        val_lbl.setTextFormat(Qt.TextFormat.RichText)
        val_lbl.setStyleSheet(
            f"font-size: 20px; font-weight: bold; color: {color}; background: transparent;"
        )
        lay.addWidget(val_lbl)

        label_lbl = QLabel(kpi["label"])
        label_lbl.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        lay.addWidget(label_lbl)

        return card
