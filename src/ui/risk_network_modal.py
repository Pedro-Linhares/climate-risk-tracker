"""
Modal fullscreen para o Grafo de Rede de Variáveis de Risco Climático.

Comportamento Obsidian via JS embutido:
- Clicar num nó destaca ele + vizinhos diretos
- Duplo-clique ou re-clique reseta
"""

from PySide6.QtCore import Qt
from PySide6.QtGui import QCursor, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QDialog, QFrame, QHBoxLayout, QLabel, QPushButton,
    QVBoxLayout, QWidget,
)

from config.theme import COLORS
from src.ui.components.chart_widget import ChartWidget
from src.visuals.risk_network import TYPE_COLOR, TYPE_LABEL, build_risk_network_html  # noqa: F401


class RiskNetworkModal(QDialog):
    """Modal fullscreen com grafo de rede de risco climático (comportamento Obsidian)."""

    def __init__(self, parent: QWidget, subsector_id: str | None = None):
        super().__init__(parent)
        self._subsector_id = subsector_id

        self.setWindowTitle("Rede de Variáveis de Risco Climático")
        self.setModal(True)
        self.setStyleSheet(f"background-color: {COLORS['bg_primary']};")

        if parent:
            pw = parent.width()
            ph = parent.height()
            w = int(pw * 0.93)
            h = int(ph * 0.93)
            self.resize(w, h)
            cx = parent.mapToGlobal(parent.rect().center())
            self.move(cx.x() - w // 2, cx.y() - h // 2)
        else:
            self.resize(1300, 860)

        self._build_ui()

        esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        esc.activated.connect(self.close)

        self._render()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_legend_bar())
        root.addWidget(self._build_sep())

        self._chart = ChartWidget(min_height=500)
        self._chart.setStyleSheet(f"""
            ChartWidget {{
                background-color: {COLORS['bg_secondary']};
                border: none; border-radius: 0;
            }}
        """)
        root.addWidget(self._chart, 1)

    def _build_header(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(58)
        frame.setStyleSheet(f"background-color: {COLORS['bg_secondary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 0, 16, 0)
        lay.setSpacing(16)

        title = QLabel("🕸️  Rede de Variáveis de Risco Climático")
        title.setStyleSheet(
            f"font-size: 16px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        lay.addWidget(title, 1)

        # Indicador de subsetor ativo
        if self._subsector_id:
            from config.sectors import get_subsectors
            nome = {s["id"]: s["name"] for s in get_subsectors()}.get(
                self._subsector_id, self._subsector_id.title()
            )
            tag = QLabel(f"🎯  Contexto: {nome}")
            tag.setStyleSheet(f"""
                QLabel {{
                    background: {COLORS['accent']}22;
                    color: {COLORS['accent']};
                    border: 1px solid {COLORS['accent']}55;
                    border-radius: 10px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 4px 12px;
                }}
            """)
            lay.addWidget(tag)

        close_btn = QPushButton("✕  Fechar")
        close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        close_btn.setFixedHeight(34)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                color: {COLORS['text_secondary']};
                font-size: 13px;
                background: {COLORS['bg_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 0 14px;
            }}
            QPushButton:hover {{
                color: {COLORS['text_primary']};
                border-color: {COLORS['text_secondary']};
            }}
        """)
        close_btn.clicked.connect(self.close)
        lay.addWidget(close_btn)

        return frame

    def _build_legend_bar(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(40)
        frame.setStyleSheet(f"background-color: {COLORS['bg_primary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(24, 0, 24, 0)
        lay.setSpacing(10)

        intro = QLabel("Tipos:")
        intro.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        lay.addWidget(intro)

        for type_key, color in TYPE_COLOR.items():
            pill = QLabel(f"  {TYPE_LABEL[type_key]}  ")
            pill.setStyleSheet(f"""
                QLabel {{
                    background-color: {color}20;
                    color: {color};
                    border: 1px solid {color}50;
                    border-radius: 10px;
                    font-size: 11px;
                    font-weight: bold;
                    padding: 2px 8px;
                }}
            """)
            lay.addWidget(pill)

        lay.addStretch()

        hint = QLabel("Clique num nó • Duplo-clique para resetar • Scroll para zoom")
        hint.setStyleSheet(
            f"font-size: 11px; color: {COLORS['text_muted']}; background: transparent;"
        )
        lay.addWidget(hint)
        return frame

    def _build_sep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border']};")
        return sep

    def _render(self):
        html = build_risk_network_html(subsector_id=self._subsector_id)
        self._chart.set_html(html)
