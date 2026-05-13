"""
Tela 1 - Landing Page: selecao de setores.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpacerItem, QSizePolicy
)
from PySide6.QtCore import Qt, Signal

from config.theme import COLORS
from config.sectors import SECTORS
from src.ui.components.card_widget import CardWidget


class LandingPage(QWidget):
    """Landing page com cards de setores."""

    sector_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(60, 40, 60, 40)
        layout.setSpacing(20)

        # Spacer top
        layout.addSpacerItem(QSpacerItem(20, 60, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        # Logo / Hero
        hero_label = QLabel("Risco Climático & Crédito")
        hero_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        hero_label.setStyleSheet(f"""
            font-size: 42px;
            font-weight: bold;
            color: {COLORS['text_primary']};
            background: transparent;
        """)
        layout.addWidget(hero_label)

        # Subtitle
        sub_label = QLabel("Monitoramento de risco climático para análise de crédito no setor energético")
        sub_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub_label.setStyleSheet(f"""
            font-size: 16px;
            color: {COLORS['text_secondary']};
            background: transparent;
            margin-bottom: 10px;
        """)
        layout.addWidget(sub_label)

        # Accent line
        line = QLabel()
        line.setFixedSize(60, 3)
        line.setStyleSheet(f"background-color: {COLORS['accent']}; border-radius: 1px;")
        line_container = QHBoxLayout()
        line_container.addStretch()
        line_container.addWidget(line)
        line_container.addStretch()
        layout.addLayout(line_container)

        layout.addSpacing(30)

        # Section label
        section_label = QLabel("Selecione um setor para iniciar a análise")
        section_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        section_label.setStyleSheet(f"""
            font-size: 14px;
            color: {COLORS['text_muted']};
            background: transparent;
        """)
        layout.addWidget(section_label)

        layout.addSpacing(10)

        # Cards de setores
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        cards_layout.addStretch()

        for sector in SECTORS:
            subtitle = "" if sector["active"] else "Em desenvolvimento"
            risk_color = "" if not sector["active"] else ""
            card = CardWidget(
                card_id=sector["id"],
                title=sector["name"],
                icon=sector["icon"],
                subtitle=subtitle,
                clickable=sector["active"],
            )
            if not sector["active"]:
                card.setEnabled(False)
                card.setStyleSheet(card.styleSheet() + f"""
                    CardWidget {{
                        opacity: 0.5;
                        border-color: {COLORS['border']};
                    }}
                    CardWidget:hover {{
                        border-color: {COLORS['border']};
                        background-color: {COLORS['card_bg']};
                    }}
                """)
            card.clicked.connect(self._on_card_clicked)
            cards_layout.addWidget(card)

        cards_layout.addStretch()
        layout.addLayout(cards_layout)

        # Spacer bottom
        layout.addSpacerItem(QSpacerItem(20, 60, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding))

        # Footer
        footer = QLabel("GAS Challenge 2026.1 | XP Inc. + Insper")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet(f"""
            font-size: 11px;
            color: {COLORS['text_muted']};
            background: transparent;
        """)
        layout.addWidget(footer)

    def _on_card_clicked(self, card_id: str):
        self.sector_selected.emit(card_id)
