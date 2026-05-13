"""
Tela 2 - Pagina de navegacao do setor Energia Eletrica.

Layout:
  Header  ← Voltar  |  ⚡ Energia Eletrica
  Tabs    Geracao (ativo) | Transmissao | Distribuicao | data
  ────────────────────────────────────────────────────
  [Cards horizontais: 6 subsetores clicaveis]
  [Area reservada para conteudos futuros]
"""

from datetime import date

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QCursor, QFont
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton,
    QVBoxLayout, QWidget,
)

from config.sectors import get_subsectors
from config.subsector_dashboard import DASHBOARD_CONFIG
from config.theme import COLORS


# Cores por subsetor (borda do card e fundo do icone)
_SUBSECTOR_COLOR = {
    # Geracao
    "hidreletrica":  "#4FC3F7",
    "eolica":        "#26C6DA",
    "solar":         "#FFCA28",
    "termoeletrica": "#FF7043",
    "biomassa":      "#66BB6A",
    "nuclear":       "#AB47BC",
    # Transmissao
    "linhas_at":     "#5C6BC0",
    "subestacoes":   "#7986CB",
    "interligacoes": "#29B6F6",
    "obras_rap":     "#26A69A",
    # Distribuicao
    "qualidade_op":  "#EF5350",
    "perdas":        "#FFA726",
    "redes_geo":     "#66BB6A",
    "mmgd":          "#D4E157",
}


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

        # Icone circular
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

        # Textos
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

        # Seta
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


class EnergyPage(QWidget):
    """Pagina de navegacao do setor de energia eletrica."""

    subsector_selected = Signal(str)
    back_requested = Signal()

    def __init__(self, parent=None):
        self._active_segment = "geracao"
        self._tab_btns: dict[str, QPushButton] = {}
        self._cards_frame: QFrame | None = None
        super().__init__(parent)
        self._setup_ui()

    # ──────────────────────────────────────────────────────────────
    # Construcao da UI
    # ──────────────────────────────────────────────────────────────

    def _setup_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_tabs())
        root.addWidget(self._build_separator())
        self._cards_frame = self._build_cards_row()
        root.addWidget(self._cards_frame)
        root.addWidget(self._build_separator())

        from src.ui.climate_dashboard import ClimateDashboard
        self._climate_dashboard = ClimateDashboard()
        root.addWidget(self._climate_dashboard, 1)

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

        title = QLabel("\u26A1\u2002 Energia Elétrica")
        title.setStyleSheet(
            f"font-size: 22px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        lay.addWidget(title)

        lay.addStretch()

        btn_net = QPushButton("🕸️  Rede de Risco")
        btn_net.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        btn_net.setFixedHeight(34)
        btn_net.setStyleSheet(f"""
            QPushButton {{
                background-color: {COLORS['bg_secondary']};
                color: #4FC3F7;
                font-size: 12px; font-weight: bold;
                border: 1.5px solid #4FC3F780;
                border-radius: 8px;
                padding: 0 16px;
            }}
            QPushButton:hover {{
                background-color: #4FC3F715;
                border-color: #4FC3F7;
            }}
        """)
        btn_net.clicked.connect(self._on_rede_risco)
        lay.addWidget(btn_net)

        return frame

    def _on_rede_risco(self):
        from src.ui.risk_network_modal import RiskNetworkModal
        modal = RiskNetworkModal(parent=self.window(), subsector_id=None)
        modal.exec()

    def _build_tabs(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(46)
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(0)

        lay.addStretch()

        for seg_id, name in [("geracao", "Geração"), ("transmissao", "Transmissão"), ("distribuicao", "Distribuição")]:
            btn = QPushButton(name)
            btn.setFlat(True)
            btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
            self._tab_btns[seg_id] = btn
            self._apply_tab_style(btn, seg_id == self._active_segment)
            btn.clicked.connect(lambda checked=False, s=seg_id: self._on_tab_click(s))
            lay.addWidget(btn)

        lay.addStretch()

        date_str = date.today().strftime("%d/%m/%Y")
        date_lbl = QLabel(f"Dados referentes à data de {date_str}  \U0001F4C5")
        date_lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 12px; background: transparent;"
        )
        lay.addWidget(date_lbl)

        return frame

    def _apply_tab_style(self, btn: QPushButton, active: bool):
        if active:
            btn.setStyleSheet(f"""
                QPushButton {{
                    color: {COLORS['accent']};
                    font-size: 14px; font-weight: bold;
                    padding: 10px 28px;
                    border-bottom: 2px solid {COLORS['accent']};
                    border-top: none; border-left: none; border-right: none;
                    background: transparent;
                }}
            """)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    color: {COLORS['text_muted']};
                    font-size: 14px;
                    padding: 10px 28px;
                    border: none;
                    background: transparent;
                }}
                QPushButton:hover {{
                    color: {COLORS['text_secondary']};
                }}
            """)

    def _on_tab_click(self, segment_id: str):
        if segment_id == self._active_segment:
            return
        self._active_segment = segment_id
        for s, btn in self._tab_btns.items():
            self._apply_tab_style(btn, s == segment_id)
        self._rebuild_cards()

    def _rebuild_cards(self):
        """Substitui os cards do segmento ativo."""
        if self._cards_frame is None:
            return
        lay = self._cards_frame.layout()
        while lay.count():
            item = lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        subsectors = get_subsectors("energia", self._active_segment)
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

    def _build_separator(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet(
            f"background-color: {COLORS['border']}; max-height: 1px;"
        )
        return sep

    def _build_cards_row(self) -> QFrame:
        frame = QFrame()
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 18, 24, 18)
        lay.setSpacing(14)

        subsectors = get_subsectors("energia", self._active_segment)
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

