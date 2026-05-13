"""
Tema visual do aplicativo - cores, fontes e QSS global.
Inspirado na identidade visual da XP Inc. (fundo escuro + dourado).
"""

COLORS = {
    "bg_primary": "#0E1117",
    "bg_secondary": "#1A1D23",
    "bg_tertiary": "#252830",
    "bg_hover": "#2D3040",
    "accent": "#F5A623",
    "accent_hover": "#FFB833",
    "accent_dark": "#C4841A",
    "text_primary": "#FAFAFA",
    "text_secondary": "#8B8D93",
    "text_muted": "#5A5C63",
    "success": "#00C853",
    "success_bg": "#0A2E1A",
    "warning": "#FFB300",
    "warning_bg": "#2E2A0A",
    "danger": "#FF3D00",
    "danger_bg": "#2E0A0A",
    "border": "#2D2F36",
    "border_light": "#3D3F46",
    "card_bg": "#1A1D23",
    "card_hover": "#22252D",
    "scrollbar": "#3D3F46",
    "scrollbar_hover": "#55575E",
}

FONTS = {
    "family": "-apple-system, Helvetica Neue, Segoe UI, Arial, sans-serif",
    "size_xs": "11px",
    "size_sm": "12px",
    "size_md": "14px",
    "size_lg": "16px",
    "size_xl": "20px",
    "size_xxl": "28px",
    "size_hero": "36px",
}


def get_global_stylesheet() -> str:
    c = COLORS
    f = FONTS
    return f"""
    /* ===== GLOBAL ===== */
    * {{
        font-family: {f['family']};
        color: {c['text_primary']};
    }}

    QMainWindow {{
        background-color: {c['bg_primary']};
    }}

    QWidget {{
        background-color: transparent;
    }}

    /* ===== LABELS ===== */
    QLabel {{
        background: transparent;
        color: {c['text_primary']};
        font-size: {f['size_md']};
    }}

    QLabel[class="title"] {{
        font-size: {f['size_xxl']};
        font-weight: bold;
        color: {c['text_primary']};
    }}

    QLabel[class="subtitle"] {{
        font-size: {f['size_lg']};
        color: {c['text_secondary']};
    }}

    QLabel[class="hero"] {{
        font-size: {f['size_hero']};
        font-weight: bold;
        color: {c['text_primary']};
    }}

    QLabel[class="accent"] {{
        color: {c['accent']};
        font-weight: bold;
    }}

    QLabel[class="muted"] {{
        color: {c['text_muted']};
        font-size: {f['size_sm']};
    }}

    /* ===== BUTTONS ===== */
    QPushButton {{
        background-color: {c['bg_secondary']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        padding: 10px 20px;
        font-size: {f['size_md']};
        font-weight: 500;
    }}

    QPushButton:hover {{
        background-color: {c['bg_hover']};
        border-color: {c['accent']};
    }}

    QPushButton:pressed {{
        background-color: {c['accent_dark']};
    }}

    QPushButton[class="primary"] {{
        background-color: {c['accent']};
        color: {c['bg_primary']};
        border: none;
        font-weight: bold;
    }}

    QPushButton[class="primary"]:hover {{
        background-color: {c['accent_hover']};
    }}

    QPushButton[class="ghost"] {{
        background-color: transparent;
        border: 1px solid {c['border']};
    }}

    QPushButton[class="ghost"]:hover {{
        background-color: {c['bg_tertiary']};
        border-color: {c['accent']};
    }}

    QPushButton[class="back"] {{
        background-color: transparent;
        border: none;
        color: {c['text_secondary']};
        padding: 5px 10px;
        font-size: {f['size_sm']};
    }}

    QPushButton[class="back"]:hover {{
        color: {c['accent']};
    }}

    /* ===== SCROLL AREA ===== */
    QScrollArea {{
        border: none;
        background-color: transparent;
    }}

    QScrollBar:vertical {{
        background-color: {c['bg_primary']};
        width: 8px;
        border-radius: 4px;
    }}

    QScrollBar::handle:vertical {{
        background-color: {c['scrollbar']};
        border-radius: 4px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {c['scrollbar_hover']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
    }}

    QScrollBar:horizontal {{
        background-color: {c['bg_primary']};
        height: 8px;
        border-radius: 4px;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {c['scrollbar']};
        border-radius: 4px;
        min-width: 30px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background-color: {c['scrollbar_hover']};
    }}

    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
        width: 0px;
    }}

    /* ===== COMBO BOX ===== */
    QComboBox {{
        background-color: {c['bg_secondary']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 6px;
        padding: 6px 12px;
        font-size: {f['size_md']};
    }}

    QComboBox:hover {{
        border-color: {c['accent']};
    }}

    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QComboBox QAbstractItemView {{
        background-color: {c['bg_secondary']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        selection-background-color: {c['bg_hover']};
    }}

    /* ===== SLIDER ===== */
    QSlider::groove:horizontal {{
        border: none;
        height: 6px;
        background: {c['bg_tertiary']};
        border-radius: 3px;
    }}

    QSlider::handle:horizontal {{
        background: {c['accent']};
        border: none;
        width: 16px;
        height: 16px;
        margin: -5px 0;
        border-radius: 8px;
    }}

    QSlider::handle:horizontal:hover {{
        background: {c['accent_hover']};
    }}

    QSlider::sub-page:horizontal {{
        background: {c['accent']};
        border-radius: 3px;
    }}

    /* ===== TABLE ===== */
    QTableWidget {{
        background-color: {c['bg_secondary']};
        alternate-background-color: {c['bg_tertiary']};
        border: 1px solid {c['border']};
        border-radius: 8px;
        gridline-color: {c['border']};
        font-size: {f['size_sm']};
    }}

    QTableWidget::item {{
        padding: 6px 10px;
        border: none;
    }}

    QTableWidget::item:selected {{
        background-color: {c['bg_hover']};
        color: {c['accent']};
    }}

    QHeaderView::section {{
        background-color: {c['bg_tertiary']};
        color: {c['text_secondary']};
        border: none;
        border-bottom: 1px solid {c['border']};
        padding: 8px 10px;
        font-size: {f['size_sm']};
        font-weight: bold;
    }}

    /* ===== TAB WIDGET ===== */
    QTabWidget::pane {{
        border: 1px solid {c['border']};
        border-radius: 8px;
        background-color: {c['bg_secondary']};
    }}

    QTabBar::tab {{
        background-color: {c['bg_tertiary']};
        color: {c['text_secondary']};
        border: none;
        padding: 10px 20px;
        font-size: {f['size_md']};
    }}

    QTabBar::tab:selected {{
        background-color: {c['bg_secondary']};
        color: {c['accent']};
        border-bottom: 2px solid {c['accent']};
    }}

    QTabBar::tab:hover:!selected {{
        background-color: {c['bg_hover']};
        color: {c['text_primary']};
    }}

    /* ===== FRAME (usado como card container) ===== */
    QFrame[class="card"] {{
        background-color: {c['card_bg']};
        border: 1px solid {c['border']};
        border-radius: 12px;
    }}

    QFrame[class="card"]:hover {{
        border-color: {c['accent']};
        background-color: {c['card_hover']};
    }}

    /* ===== TOOLTIP ===== */
    QToolTip {{
        background-color: {c['bg_tertiary']};
        color: {c['text_primary']};
        border: 1px solid {c['border']};
        border-radius: 4px;
        padding: 6px;
        font-size: {f['size_sm']};
    }}
    """
