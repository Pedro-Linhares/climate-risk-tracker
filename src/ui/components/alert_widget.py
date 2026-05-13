"""
Widget de alerta para exibir alertas de risco.
"""

from PySide6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel
from PySide6.QtCore import Qt

from config.theme import COLORS


class AlertWidget(QFrame):
    """Widget de alerta com icone, titulo e descricao."""

    SEVERITY_COLORS = {
        "high": COLORS["danger"],
        "medium": COLORS["warning"],
        "low": COLORS["success"],
    }

    SEVERITY_BG = {
        "high": COLORS["danger_bg"],
        "medium": COLORS["warning_bg"],
        "low": COLORS["success_bg"],
    }

    SEVERITY_ICONS = {
        "high": "\u26A0\uFE0F",
        "medium": "\u26A0",
        "low": "\u2139\uFE0F",
    }

    def __init__(self, title: str, description: str, severity: str = "medium", parent=None):
        super().__init__(parent)
        color = self.SEVERITY_COLORS.get(severity, COLORS["warning"])
        bg = self.SEVERITY_BG.get(severity, COLORS["warning_bg"])
        icon = self.SEVERITY_ICONS.get(severity, "\u26A0")

        self.setStyleSheet(f"""
            AlertWidget {{
                background-color: {bg};
                border: 1px solid {color};
                border-left: 4px solid {color};
                border-radius: 8px;
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(10)

        # Icon
        icon_label = QLabel(icon)
        icon_label.setStyleSheet(f"font-size: 18px; background: transparent;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignTop)
        layout.addWidget(icon_label)

        # Text
        text_layout = QVBoxLayout()
        text_layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {color}; font-size: 13px; font-weight: bold; background: transparent;")
        text_layout.addWidget(title_label)

        desc_label = QLabel(description)
        desc_label.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;")
        desc_label.setWordWrap(True)
        text_layout.addWidget(desc_label)

        layout.addLayout(text_layout)
        layout.addStretch()
