"""
CommodityStrip — faixa horizontal de preços de commodities por subsetor.

Exibe um cartão compacto por commodity com:
  • Ícone/emoji  • Nome  • Preço atual  • Variação do dia (%)
  • Unidade      • Nota sobre o uso no subsetor

Carrega de forma assíncrona via QThread para não bloquear a UI.
Usado em: generation_geo_page, subsector_page.
"""
from __future__ import annotations

from PySide6.QtCore import Qt, QObject, QThread, Signal
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget,
)

from config.theme import COLORS

_BG1  = COLORS["bg_primary"]
_BG2  = COLORS["bg_secondary"]
_BORD = COLORS["border"]
_TXTP = COLORS["text_primary"]
_TXTS = COLORS["text_secondary"]
_TXTM = COLORS["text_muted"]
_ACNT = COLORS["accent"]

_GREEN = "#66BB6A"
_RED   = "#EF5350"
_GOLD  = "#FFB300"


# ── Worker assíncrono ─────────────────────────────────────────────────────────

class _CommodityWorker(QObject):
    ready = Signal(list)  # list[dict]

    def __init__(self, subsector_id: str):
        super().__init__()
        self._sid = subsector_id

    def run(self):
        try:
            from src.data.commodity_client import get_commodities_for_subsector
            data = get_commodities_for_subsector(self._sid)
        except Exception as e:
            print(f"[commodity_strip] fetch failed: {e}")
            data = []
        self.ready.emit(data)


# ── Card individual ───────────────────────────────────────────────────────────

class _CommodityCard(QFrame):
    """Card compacto para uma commodity."""

    def __init__(self, commodity: dict, parent=None):
        super().__init__(parent)
        price      = commodity.get("price")
        change_pct = commodity.get("change_pct")
        is_fb      = commodity.get("is_fallback", True)

        # Cor da variação
        if change_pct is None:
            chg_color = _TXTM
        elif change_pct > 0:
            chg_color = _GREEN
        elif change_pct < 0:
            chg_color = _RED
        else:
            chg_color = _TXTS

        self.setFixedWidth(178)
        self.setStyleSheet(f"""
            QFrame {{
                background:{_BG2};
                border:1px solid {_BORD};
                border-radius:10px;
            }}
            QFrame:hover {{
                border:1px solid {_ACNT}60;
            }}
        """)
        self.setToolTip(commodity.get("note", ""))

        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 10, 12, 10)
        lay.setSpacing(3)

        # ── Linha 1: emoji + nome ──
        row1 = QHBoxLayout()
        row1.setSpacing(6)
        emoji_lbl = QLabel(commodity.get("emoji", "📊"))
        emoji_lbl.setStyleSheet("background:transparent; font-size:16px;")
        emoji_lbl.setFixedWidth(22)
        row1.addWidget(emoji_lbl)

        name_lbl = QLabel(commodity["name"])
        name_lbl.setStyleSheet(
            f"font-size:12px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        row1.addWidget(name_lbl, 1)

        # Indicador fallback
        if is_fb:
            fb_dot = QLabel("~")
            fb_dot.setStyleSheet(f"font-size:10px; color:{_TXTM}; background:transparent;")
            fb_dot.setToolTip("Valor de referência — API indisponível")
            row1.addWidget(fb_dot)

        lay.addLayout(row1)

        # ── Linha 2: preço ──
        if price is not None:
            price_str = f"{price:,.4g}"
            price_lbl = QLabel(price_str)
        else:
            price_lbl = QLabel("—")
        price_lbl.setStyleSheet(
            f"font-size:17px; font-weight:bold; color:{_TXTP}; background:transparent;"
        )
        lay.addWidget(price_lbl)

        # ── Linha 3: unidade + variação ──
        row3 = QHBoxLayout()
        row3.setSpacing(4)

        unit_lbl = QLabel(commodity.get("unit", ""))
        unit_lbl.setStyleSheet(
            f"font-size:10px; color:{_TXTM}; background:transparent;"
        )
        row3.addWidget(unit_lbl)
        row3.addStretch()

        if change_pct is not None:
            arrow = "▲" if change_pct > 0 else ("▼" if change_pct < 0 else "●")
            chg_lbl = QLabel(f"{arrow} {abs(change_pct):.2f}%")
            chg_lbl.setStyleSheet(
                f"font-size:11px; font-weight:bold; color:{chg_color}; background:transparent;"
            )
            row3.addWidget(chg_lbl)
        lay.addLayout(row3)

        # ── Linha 4: fonte ──
        updated = commodity.get("updated_at", "")
        src = commodity.get("source", "Yahoo Finance")
        src_txt = f"Ref.: {updated}" if updated and updated != "—" else src
        src_lbl = QLabel(src_txt)
        src_lbl.setStyleSheet(
            f"font-size:9px; color:{_TXTM}; background:transparent;"
        )
        lay.addWidget(src_lbl)


# ── Strip principal ───────────────────────────────────────────────────────────

class CommodityStrip(QFrame):
    """
    Faixa horizontal rolável com preços de commodities para um subsetor.

    Uso:
        strip = CommodityStrip(subsector_id="solar")
        layout.addWidget(strip)
    """

    def __init__(self, subsector_id: str, parent=None):
        super().__init__(parent)
        self._sid    = subsector_id
        self._thread: QThread | None = None
        self._worker: _CommodityWorker | None = None

        self.setStyleSheet(f"""
            QFrame {{
                background:{_BG1};
                border:none;
                border-bottom:1px solid {_BORD};
            }}
        """)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(20, 10, 20, 10)
        outer.setSpacing(6)

        # Título da seção
        hdr = QHBoxLayout()
        title = QLabel("📦  Commodities de Insumo")
        title.setStyleSheet(
            f"font-size:12px; font-weight:bold; color:{_TXTS}; background:transparent;"
        )
        hdr.addWidget(title)
        hdr.addStretch()
        self._status_lbl = QLabel("Carregando preços…")
        self._status_lbl.setStyleSheet(
            f"font-size:10px; color:{_TXTM}; background:transparent;"
        )
        hdr.addWidget(self._status_lbl)
        outer.addLayout(hdr)

        # Scroll area horizontal com os cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setFixedHeight(108)
        scroll.setStyleSheet("QScrollArea { background:transparent; border:none; }")

        self._cards_widget = QWidget()
        self._cards_widget.setStyleSheet("background:transparent;")
        self._cards_lay = QHBoxLayout(self._cards_widget)
        self._cards_lay.setContentsMargins(0, 0, 0, 0)
        self._cards_lay.setSpacing(10)
        self._cards_lay.addStretch()

        scroll.setWidget(self._cards_widget)
        outer.addWidget(scroll)

        self._scroll = scroll
        self._load()

    # ── Carregamento assíncrono ───────────────────────────────────────────────

    def _load(self):
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(1000)

        self._thread = QThread(self)
        self._worker = _CommodityWorker(self._sid)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.ready.connect(self._on_ready)
        self._worker.ready.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.start()

    def _on_ready(self, commodities: list):
        # Limpar placeholder
        while self._cards_lay.count():
            item = self._cards_lay.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if not commodities:
            self._status_lbl.setText("Sem commodities relevantes para este subsetor")
            self._cards_lay.addStretch()
            return

        for c in commodities:
            card = _CommodityCard(c)
            self._cards_lay.addWidget(card)
        self._cards_lay.addStretch()

        # Atualizar status
        real_count = sum(1 for c in commodities if not c.get("is_fallback"))
        total = len(commodities)
        if real_count == total:
            self._status_lbl.setText(f"Yahoo Finance · {commodities[0].get('updated_at', '')} ✓")
            self._status_lbl.setStyleSheet(
                f"font-size:10px; color:{_GREEN}; background:transparent;"
            )
        else:
            self._status_lbl.setText(f"{real_count}/{total} via API · restante: referência")
            self._status_lbl.setStyleSheet(
                f"font-size:10px; color:{_GOLD}; background:transparent;"
            )

    def closeEvent(self, event):
        if self._thread and self._thread.isRunning():
            self._thread.quit()
            self._thread.wait(2000)
        super().closeEvent(event)

    # ── API pública ───────────────────────────────────────────────────────────

    def reload(self, subsector_id: str | None = None):
        """Recarrega preços, opcionalmente trocando o subsetor."""
        if subsector_id:
            self._sid = subsector_id
        self._status_lbl.setText("Atualizando preços…")
        self._status_lbl.setStyleSheet(
            f"font-size:10px; color:{_TXTM}; background:transparent;"
        )
        self._load()
