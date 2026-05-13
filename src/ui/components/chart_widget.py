"""
Wrapper QWebEngineView para renderizar graficos Plotly dentro do PySide6.
Reutilizavel: basta passar uma Plotly Figure e o widget renderiza.
"""

from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import QVBoxLayout, QFrame
from PySide6.QtCore import QUrl

import plotly.graph_objects as go
import plotly.io as pio

from config.theme import COLORS


# Template Plotly com tema escuro consistente com o app
PLOTLY_TEMPLATE = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor=COLORS["bg_secondary"],
        plot_bgcolor=COLORS["bg_secondary"],
        font=dict(color=COLORS["text_primary"], family="Segoe UI, Arial, sans-serif", size=12),
        title=dict(font=dict(size=16, color=COLORS["text_primary"])),
        xaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            zerolinecolor=COLORS["border"],
            tickfont=dict(color=COLORS["text_secondary"]),
        ),
        yaxis=dict(
            gridcolor=COLORS["border"],
            linecolor=COLORS["border"],
            zerolinecolor=COLORS["border"],
            tickfont=dict(color=COLORS["text_secondary"]),
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=COLORS["text_secondary"]),
        ),
        margin=dict(l=40, r=20, t=40, b=40),
    )
)


class ChartWidget(QFrame):
    """Widget que exibe um grafico Plotly via QWebEngineView."""

    def __init__(self, parent=None, min_height: int = 300):
        super().__init__(parent)
        self.setStyleSheet(f"""
            ChartWidget {{
                background-color: {COLORS['bg_secondary']};
                border: 1px solid {COLORS['border']};
                border-radius: 8px;
            }}
        """)
        self.setMinimumHeight(min_height)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._web_view = QWebEngineView()
        self._web_view.setStyleSheet("background: transparent;")
        self._web_view.page().setBackgroundColor(COLORS["bg_secondary"])
        layout.addWidget(self._web_view)

    def set_figure(self, fig: go.Figure):
        """Renderiza uma Plotly Figure no widget."""
        fig.update_layout(template=PLOTLY_TEMPLATE)
        html = pio.to_html(fig, include_plotlyjs="cdn", full_html=True, config={
            "displayModeBar": True,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            "displaylogo": False,
            "responsive": True,
        })
        # Inject background color in body
        html = html.replace("<body>", f'<body style="background-color: {COLORS["bg_secondary"]}; margin: 0;">')
        self._web_view.setHtml(html)

    def set_html(self, html: str):
        """Renderiza HTML customizado diretamente."""
        self._web_view.setHtml(html)

    def clear(self):
        """Limpa o grafico."""
        self._web_view.setHtml(f"""
            <html><body style="background-color: {COLORS['bg_secondary']};
            display: flex; align-items: center; justify-content: center; height: 100vh; margin: 0;">
            <p style="color: {COLORS['text_muted']}; font-family: Segoe UI, Arial, sans-serif;">
            Selecione um subsetor para visualizar</p>
            </body></html>
        """)
