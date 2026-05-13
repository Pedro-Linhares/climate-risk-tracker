"""
Janela principal com QStackedWidget para navegacao entre telas.
"""

from PySide6.QtWidgets import QMainWindow, QStackedWidget, QWidget
from PySide6.QtCore import Qt

from config.theme import COLORS

_GENERATION_SUBSECTORS = {
    "hidreletrica", "eolica", "solar", "termoeletrica", "biomassa", "nuclear",
}


class MainWindow(QMainWindow):
    """Janela principal do aplicativo."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Risco Climático — Análise de Crédito em Energia")
        self.setMinimumSize(1200, 750)
        self.setStyleSheet(f"background-color: {COLORS['bg_primary']};")

        # Stack de telas
        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        # Importar e criar telas
        from src.ui.landing_page import LandingPage
        from src.ui.energy_page import EnergyPage
        from src.ui.generation_geo_page import GenerationGeoPage
        from src.ui.subsector_page import SubsectorPage
        from src.ui.news_panel import NewsPanel

        self.landing_page        = LandingPage()
        self.energy_page         = EnergyPage()
        self.generation_geo_page = GenerationGeoPage()   # Tela 3-A: Geração (mapas)
        self.subsector_page      = SubsectorPage()       # Tela 3-B: Transmissão / Distribuição

        # Adicionar telas ao stack
        self.stack.addWidget(self.landing_page)          # index 0
        self.stack.addWidget(self.energy_page)           # index 1
        self.stack.addWidget(self.generation_geo_page)   # index 2
        self.stack.addWidget(self.subsector_page)        # index 3

        # Painel de noticias (flutuante sobre a janela principal)
        self.news_panel = NewsPanel(parent=self)

        # Conectar sinais de navegacao
        self.landing_page.sector_selected.connect(self._on_sector_selected)
        self.energy_page.subsector_selected.connect(self._on_subsector_selected)
        self.energy_page.back_requested.connect(self._go_to_landing)

        # Generation geo page
        self.generation_geo_page.back_requested.connect(self._go_to_energy)
        self.generation_geo_page.news_requested.connect(self._on_news_requested)

        # Subsector page (transmissão / distribuição)
        self.subsector_page.back_requested.connect(self._go_to_energy)
        self.subsector_page.news_requested.connect(self._on_news_requested)

        # Iniciar na landing page
        self.stack.setCurrentIndex(0)

    def _on_sector_selected(self, sector_id: str):
        if sector_id == "energia":
            self.stack.setCurrentIndex(1)

    def _on_subsector_selected(self, subsector_id: str):
        if subsector_id in _GENERATION_SUBSECTORS:
            # Update the subsector_page tab indicator too (for consistency)
            # but route to generation geo page
            self.generation_geo_page.load(subsector_id)
            self.stack.setCurrentIndex(2)
        else:
            # Transmissão / Distribuição → old page
            self.subsector_page.load_subsector(subsector_id)
            self.stack.setCurrentIndex(3)

    def _on_news_requested(self, subsector_id: str, keywords: list):
        self.news_panel.open_for_subsector(subsector_id, keywords)

    def _go_to_landing(self):
        self.stack.setCurrentIndex(0)

    def _go_to_energy(self):
        self.stack.setCurrentIndex(1)

    def resizeEvent(self, event):
        """Manter painel de noticias posicionado corretamente ao redimensionar."""
        super().resizeEvent(event)
        if self.news_panel.isVisible():
            pw = self.width()
            ph = self.height()
            panel_w = self.news_panel.width()
            self.news_panel.setGeometry(pw - panel_w, 0, panel_w, ph)
            self.news_panel._overlay.setGeometry(0, 0, pw - panel_w, ph)
