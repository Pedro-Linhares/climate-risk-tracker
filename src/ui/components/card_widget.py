"""
Card widget reutilizavel para exibir informacoes em formato de card.
Usado em: Landing page (setores), Energy page (subsetores), Subsector page (variaveis).
"""

from PySide6.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel, QGraphicsOpacityEffect
from PySide6.QtCore import Qt, Signal, QPropertyAnimation, QEasingCurve, QSize
from PySide6.QtGui import QFont, QCursor

from config.theme import COLORS


class CardWidget(QFrame):
    """Card clicavel com titulo, valor, descricao e indicador de cor."""

    clicked = Signal(str)  # emite o card_id ao clicar

    def __init__(
        self,
        card_id: str,
        title: str,
        icon: str = "",
        value: str = "",
        subtitle: str = "",
        risk_color: str = "",
        clickable: bool = True,
        parent=None,
    ):
        super().__init__(parent)
        self.card_id = card_id
        self._clickable = clickable
        self._setup_style()
        self._setup_ui(title, icon, value, subtitle, risk_color)
        if clickable:
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

    def _setup_style(self):
        self.setProperty("class", "card")
        self.setMinimumSize(QSize(200, 120))
        self.setMaximumHeight(200)
        self.setStyleSheet(f"""
            CardWidget {{
                background-color: {COLORS['card_bg']};
                border: 1px solid {COLORS['border']};
                border-radius: 12px;
                padding: 0px;
            }}
            CardWidget:hover {{
                border-color: {COLORS['accent']};
                background-color: {COLORS['card_hover']};
            }}
        """)

    def _setup_ui(self, title: str, icon: str, value: str, subtitle: str, risk_color: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(6)

        # Top row: icon + risk indicator
        top_row = QHBoxLayout()
        if icon:
            icon_label = QLabel(icon)
            icon_label.setFont(QFont("Segoe UI", 24))
            icon_label.setStyleSheet("background: transparent;")
            top_row.addWidget(icon_label)

        top_row.addStretch()

        if risk_color:
            risk_dot = QLabel("\u25CF")
            risk_dot.setStyleSheet(f"color: {risk_color}; font-size: 16px; background: transparent;")
            top_row.addWidget(risk_dot)

        layout.addLayout(top_row)

        # Title
        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: 15px;
            font-weight: bold;
            color: {COLORS['text_primary']};
            background: transparent;
        """)
        layout.addWidget(title_label)

        # Value (large number or metric)
        if value:
            value_label = QLabel(value)
            value_label.setStyleSheet(f"""
                font-size: 22px;
                font-weight: bold;
                color: {COLORS['accent']};
                background: transparent;
            """)
            layout.addWidget(value_label)

        # Subtitle
        if subtitle:
            sub_label = QLabel(subtitle)
            sub_label.setStyleSheet(f"""
                font-size: 12px;
                color: {COLORS['text_secondary']};
                background: transparent;
            """)
            sub_label.setWordWrap(True)
            layout.addWidget(sub_label)

        layout.addStretch()

    def mousePressEvent(self, event):
        if self._clickable and event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.card_id)
        super().mousePressEvent(event)

    def update_value(self, value: str):
        """Atualiza o valor exibido no card."""
        for child in self.findChildren(QLabel):
            if child.styleSheet() and COLORS['accent'] in child.styleSheet() and 'font-size: 22px' in child.styleSheet():
                child.setText(value)
                break

    def update_risk_color(self, color: str):
        """Atualiza a cor do indicador de risco."""
        for child in self.findChildren(QLabel):
            if child.text() == "\u25CF":
                child.setStyleSheet(f"color: {color}; font-size: 16px; background: transparent;")
                break


class InfoCardWidget(QFrame):
    """Card menor para exibir variavel com valor e variacao."""

    def __init__(self, name: str, value: str, variation: str = "", unit: str = "", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            InfoCardWidget {{
                background-color: {COLORS['bg_tertiary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(4)

        # Nome da variavel
        name_label = QLabel(name)
        name_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 11px; background: transparent;")
        layout.addWidget(name_label)

        # Valor + unidade
        val_row = QHBoxLayout()
        value_label = QLabel(value)
        value_label.setStyleSheet(f"color: {COLORS['text_primary']}; font-size: 18px; font-weight: bold; background: transparent;")
        val_row.addWidget(value_label)

        if unit:
            unit_label = QLabel(unit)
            unit_label.setStyleSheet(f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;")
            val_row.addWidget(unit_label)
        val_row.addStretch()
        layout.addLayout(val_row)

        # Variacao
        if variation:
            var_color = COLORS['success'] if variation.startswith("+") or variation.startswith("\u2191") else COLORS['danger']
            var_label = QLabel(variation)
            var_label.setStyleSheet(f"color: {var_color}; font-size: 12px; font-weight: bold; background: transparent;")
            layout.addWidget(var_label)
