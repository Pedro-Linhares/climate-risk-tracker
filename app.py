"""
Climate Risk Tracker - Aplicativo de monitoramento de risco climatico para credito.
Setor: Energia Eletrica | GAS Challenge 2026.1 | XP Inc. + Insper

Entry point do aplicativo.
"""

import sys
import os

# Adicionar diretorio raiz ao path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPainter, QPixmap, QColor, QBrush, QPen

from config.theme import get_global_stylesheet, COLORS
from src.ui.main_window import MainWindow


def _make_app_icon() -> QIcon:
    """Gera ícone vetorial do app: fundo escuro com raio dourado."""
    size = 256
    px = QPixmap(size, size)
    px.fill(QColor(0, 0, 0, 0))
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)

    # Fundo circular escuro
    p.setBrush(QBrush(QColor("#1A1D23")))
    p.setPen(QPen(QColor("#F5A623"), size * 0.04))
    p.drawEllipse(int(size * 0.04), int(size * 0.04),
                  int(size * 0.92), int(size * 0.92))

    # Raio ⚡ via texto
    p.setFont(QFont(".AppleSystemUIFont", int(size * 0.48)))
    p.setPen(QColor("#F5A623"))
    p.drawText(px.rect(), Qt.AlignmentFlag.AlignCenter, "⚡")
    p.end()
    return QIcon(px)


def main():
    # High DPI support
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Risco Climático — Energia")
    app.setApplicationDisplayName("Risco Climático — Energia")
    app.setOrganizationName("GAS Challenge XP")
    app.setWindowIcon(_make_app_icon())

    # Fonte global
    font = QFont(".AppleSystemUIFont", 12)
    font.setStyleStrategy(QFont.StyleStrategy.PreferAntialias)
    app.setFont(font)

    # Aplicar tema escuro global
    app.setStyleSheet(get_global_stylesheet())

    # Criar e exibir janela principal
    window = MainWindow()
    window.showMaximized()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
