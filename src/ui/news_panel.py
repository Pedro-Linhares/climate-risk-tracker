"""
Painel lateral deslizante de noticias do setor energetico.

Comportamento:
- Desliza da direita para a esquerda sobre a tela atual
- Largura fixa de 390px
- Fecha ao clicar fora, no X, ou com Escape
- Busca RSS feeds reais; fallback para noticias de energia gerais
- Filtrado por palavras-chave do subsetor ativo (dois passes: especifico -> geral)
"""

from datetime import datetime

import feedparser
import requests

from PySide6.QtCore import (
    QEasingCurve, QPropertyAnimation, QRect, Qt, QThread, Signal, QObject
)
from PySide6.QtGui import QCursor, QFont, QKeySequence, QShortcut
from PySide6.QtWidgets import (
    QFrame, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QSizePolicy, QVBoxLayout, QWidget,
)

from config.api_sources import RSS_FEEDS, ENERGY_KEYWORDS_FALLBACK
from config.theme import COLORS


# ── Worker para buscar RSS em background ────────────────────────────────────

class _RSSWorker(QObject):
    """
    Busca RSS feeds em thread separada.

    Dois passes de filtragem:
      1. Artigos que contem pelo menos uma keyword do subsetor
      2. Se nenhum encontrado: artigos que contem pelo menos uma keyword de energia geral
    Emite (articles, is_fallback).
    """
    finished = Signal(list, bool)  # (artigos, is_fallback)

    def __init__(self, keywords: list[str]):
        super().__init__()
        self._subsector_kws = [k.lower() for k in keywords]
        self._energy_kws = [k.lower() for k in ENERGY_KEYWORDS_FALLBACK]

    _HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; ClimateRiskTracker/1.0)"}

    def run(self):
        all_articles = []

        for feed_cfg in RSS_FEEDS:
            try:
                resp = requests.get(feed_cfg["url"], timeout=10, headers=self._HEADERS)
                if resp.status_code != 200:
                    continue
                feed = feedparser.parse(resp.content)
                for entry in feed.entries[:20]:
                    title = entry.get("title", "")
                    summary = entry.get("summary", entry.get("description", ""))
                    pub = entry.get("published_parsed") or entry.get("updated_parsed")
                    date_str = ""
                    if pub:
                        try:
                            date_str = datetime(*pub[:5]).strftime("%d/%m %H:%M")
                        except Exception:
                            pass
                    all_articles.append({
                        "title": title[:80],
                        "desc": (summary[:160]
                                 .replace("<p>", "").replace("</p>", "")
                                 .replace("<b>", "").replace("</b>", "")
                                 .replace("<br>", " ").strip()),
                        "source": feed_cfg["name"],
                        "date": date_str,
                        "url": entry.get("link", ""),
                        "_text": (title + " " + summary).lower(),
                    })
            except Exception:
                continue

        # Passe 1: filtra por keywords do subsetor
        if self._subsector_kws:
            specific = [
                a for a in all_articles
                if any(kw in a["_text"] for kw in self._subsector_kws)
            ]
            if specific:
                self.finished.emit(self._clean(specific[:15]), False)
                return

        # Passe 2: filtra por keywords gerais de energia
        energy_articles = [
            a for a in all_articles
            if any(kw in a["_text"] for kw in self._energy_kws)
        ]
        if energy_articles:
            self.finished.emit(self._clean(energy_articles[:15]), True)
            return

        # Sem filtro — retorna tudo
        self.finished.emit(self._clean(all_articles[:15]), True)

    @staticmethod
    def _clean(articles: list[dict]) -> list[dict]:
        """Remove campo interno _text antes de emitir."""
        for a in articles:
            a.pop("_text", None)
        return articles


# ── Overlay escuro clicavel (fecha painel) ───────────────────────────────────

class _Overlay(QWidget):
    """Fundo semi-transparente que fecha o painel ao clicar."""
    clicked = Signal()

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet("background-color: rgba(0, 0, 0, 80);")
        self.hide()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


# ── Painel principal ─────────────────────────────────────────────────────────

class NewsPanel(QWidget):
    """
    Painel lateral deslizante de noticias.
    Deve ser filho da janela principal (parent) para sobrepor corretamente.
    """

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self._width = 390
        self._keywords: list[str] = []
        self._thread: QThread | None = None
        self._worker: _RSSWorker | None = None

        self.setFixedWidth(self._width)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(f"""
            NewsPanel {{
                background-color: {COLORS['bg_secondary']};
                border-left: 1.5px solid {COLORS['border']};
            }}
        """)

        # Overlay escuro
        self._overlay = _Overlay(parent)
        self._overlay.clicked.connect(self.close_panel)

        self._build_ui()

        self._animation = QPropertyAnimation(self, b"geometry")
        self._animation.setDuration(280)
        self._animation.setEasingCurve(QEasingCurve.Type.OutCubic)

        # Atalho Escape
        self._esc = QShortcut(QKeySequence(Qt.Key.Key_Escape), self)
        self._esc.activated.connect(self.close_panel)

        self.hide()

    # ──────────────────────────────────────────────────────────────
    # Construcao da UI
    # ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        root.addWidget(self._build_header())
        root.addWidget(self._build_sep())

        self._filter_label = QLabel()
        self._filter_label.setStyleSheet(
            f"color: {COLORS['accent']}; font-size: 11px; "
            "background: transparent; padding: 6px 16px 2px 16px;"
        )
        self._filter_label.hide()
        root.addWidget(self._filter_label)

        # Scroll area para artigos
        self._scroll = QScrollArea()
        self._scroll.setWidgetResizable(True)
        self._scroll.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._scroll.setStyleSheet(f"""
            QScrollArea {{ background: transparent; border: none; }}
            QScrollBar:vertical {{
                background: {COLORS['bg_primary']};
                width: 6px; border-radius: 3px;
            }}
            QScrollBar::handle:vertical {{
                background: {COLORS['border']};
                border-radius: 3px; min-height: 20px;
            }}
        """)

        self._content_widget = QWidget()
        self._content_widget.setStyleSheet("background: transparent;")
        self._content_layout = QVBoxLayout(self._content_widget)
        self._content_layout.setContentsMargins(16, 8, 16, 20)
        self._content_layout.setSpacing(0)
        self._content_layout.addStretch()

        self._scroll.setWidget(self._content_widget)
        root.addWidget(self._scroll, 1)

    def _build_header(self) -> QFrame:
        frame = QFrame()
        frame.setFixedHeight(56)
        frame.setStyleSheet(f"background-color: {COLORS['bg_secondary']};")
        lay = QHBoxLayout(frame)
        lay.setContentsMargins(16, 0, 12, 0)
        lay.setSpacing(8)

        title = QLabel("📰  Notícias do Setor")
        title.setStyleSheet(
            f"font-size: 15px; font-weight: bold; "
            f"color: {COLORS['text_primary']}; background: transparent;"
        )
        lay.addWidget(title, 1)

        close_btn = QPushButton("✕  Fechar")
        close_btn.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        close_btn.setFixedHeight(32)
        close_btn.setStyleSheet(f"""
            QPushButton {{
                color: {COLORS['text_secondary']};
                font-size: 13px;
                background: {COLORS['bg_primary']};
                border: 1px solid {COLORS['border']};
                border-radius: 6px;
                padding: 0 12px;
            }}
            QPushButton:hover {{
                color: {COLORS['text_primary']};
                border-color: {COLORS['text_secondary']};
            }}
        """)
        close_btn.clicked.connect(self.close_panel)
        lay.addWidget(close_btn)
        return frame

    def _build_sep(self) -> QFrame:
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setFixedHeight(1)
        sep.setStyleSheet(f"background-color: {COLORS['border']};")
        return sep

    # ──────────────────────────────────────────────────────────────
    # API publica
    # ──────────────────────────────────────────────────────────────

    def open_for_subsector(self, subsector_id: str, keywords: list[str] | None = None):
        """Abre o painel e carrega noticias filtradas pelo subsetor."""
        self._keywords = keywords or []
        self._filter_label.hide()
        self._show_loading()
        self._start_fetch()
        self._slide_in()

    def close_panel(self):
        """Fecha o painel com animacao."""
        self._slide_out()

    # ──────────────────────────────────────────────────────────────
    # Animacao
    # ──────────────────────────────────────────────────────────────

    def _slide_in(self):
        parent = self.parent()
        h = parent.height()
        pw = parent.width()

        # Posicionar overlay
        self._overlay.setGeometry(0, 0, pw - self._width, h)
        self._overlay.raise_()
        self._overlay.show()

        self.setGeometry(QRect(pw, 0, self._width, h))
        self.show()
        self.raise_()

        target = QRect(pw - self._width, 0, self._width, h)
        self._animation.stop()
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(target)
        self._animation.start()

    def _slide_out(self):
        parent = self.parent()
        pw = parent.width()
        h = parent.height()

        self._overlay.hide()

        target = QRect(pw, 0, self._width, h)
        self._animation.stop()
        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(target)
        # Disconnect old connection safely before adding new one
        try:
            self._animation.finished.disconnect(self._on_slide_out_done)
        except RuntimeError:
            pass
        self._animation.finished.connect(self._on_slide_out_done)
        self._animation.start()

    def _on_slide_out_done(self):
        self.hide()
        try:
            self._animation.finished.disconnect(self._on_slide_out_done)
        except RuntimeError:
            pass

    # ──────────────────────────────────────────────────────────────
    # Busca RSS
    # ──────────────────────────────────────────────────────────────

    def _start_fetch(self):
        if self._thread and self._thread.isRunning():
            self._thread.quit()

        self._thread = QThread()
        self._worker = _RSSWorker(self._keywords)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._on_articles_ready)
        self._worker.finished.connect(self._thread.quit)
        self._thread.start()

    def _show_loading(self):
        self._clear_content()
        lbl = QLabel("⏳  Buscando notícias…")
        lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 13px; background: transparent;"
        )
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._content_layout.insertWidget(0, lbl)

    def _on_articles_ready(self, articles: list[dict], is_fallback: bool):
        self._clear_content()
        if not articles:
            self._show_empty()
            return

        if is_fallback:
            self._filter_label.setText("⚠️  Sem notícias específicas — exibindo notícias gerais de energia")
            self._filter_label.show()
        else:
            self._filter_label.hide()

        for i, article in enumerate(articles):
            self._content_layout.insertWidget(
                self._content_layout.count() - 1,
                self._make_article_card(article)
            )
            if i < len(articles) - 1:
                sep = QFrame()
                sep.setFrameShape(QFrame.Shape.HLine)
                sep.setFixedHeight(1)
                sep.setStyleSheet(f"background-color: {COLORS['border']};")
                self._content_layout.insertWidget(
                    self._content_layout.count() - 1, sep
                )

    def _show_empty(self):
        lbl = QLabel(
            "Nenhuma notícia encontrada.\n\nVerifique sua conexão com a internet."
        )
        lbl.setStyleSheet(
            f"color: {COLORS['text_muted']}; font-size: 13px; background: transparent;"
        )
        lbl.setWordWrap(True)
        lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._content_layout.insertWidget(0, lbl)

    def _clear_content(self):
        while self._content_layout.count() > 1:  # manter o stretch final
            item = self._content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    # ──────────────────────────────────────────────────────────────
    # Cards de artigo
    # ──────────────────────────────────────────────────────────────

    def _make_article_card(self, article: dict) -> QFrame:
        card = QFrame()
        card.setStyleSheet("background: transparent;")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(0, 12, 0, 12)
        lay.setSpacing(4)

        # Fonte + data
        meta_row = QHBoxLayout()
        source_lbl = QLabel(article["source"])
        source_lbl.setStyleSheet(
            f"color: {COLORS['accent']}; font-size: 11px; "
            "font-weight: bold; background: transparent;"
        )
        meta_row.addWidget(source_lbl)
        meta_row.addStretch()
        if article["date"]:
            date_lbl = QLabel(article["date"])
            date_lbl.setStyleSheet(
                f"color: {COLORS['text_muted']}; font-size: 11px; background: transparent;"
            )
            meta_row.addWidget(date_lbl)
        lay.addLayout(meta_row)

        # Titulo
        title_lbl = QLabel(article["title"])
        title_lbl.setStyleSheet(
            f"color: {COLORS['text_primary']}; font-size: 13px; "
            "font-weight: bold; background: transparent;"
        )
        title_lbl.setWordWrap(True)
        lay.addWidget(title_lbl)

        # Descricao
        if article["desc"]:
            desc_lbl = QLabel(article["desc"])
            desc_lbl.setStyleSheet(
                f"color: {COLORS['text_secondary']}; font-size: 12px; background: transparent;"
            )
            desc_lbl.setWordWrap(True)
            lay.addWidget(desc_lbl)

        return card
