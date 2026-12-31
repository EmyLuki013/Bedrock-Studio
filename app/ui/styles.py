"""Folha de estilos escura compartilhada pelo Bedrock Studio."""

STYLESHEET = """
QWidget {
    background-color: #14171f;
    color: #e7eaf3;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}

QLabel {
    background: transparent;
}

QMainWindow, QDialog {
    background-color: #14171f;
}

QFrame#Sidebar {
    background-color: #10131a;
    border-right: 1px solid #262b38;
}

QLabel#BrandMark {
    background-color: #3ddc97;
    color: #0c1a14;
    font-size: 22px;
    font-weight: 700;
    border-radius: 10px;
}

QLabel#BrandTitle {
    font-size: 17px;
    font-weight: 700;
    color: #f3f5fb;
}

QLabel#BrandSubtitle, QLabel#SidebarSection, QLabel#Footer {
    color: #7c859b;
    font-size: 11px;
}

QLabel#SidebarSection {
    font-weight: 700;
    letter-spacing: 1px;
    padding: 12px 12px 4px 12px;
}

QLabel#PageTitle {
    font-size: 25px;
    font-weight: 700;
    color: #f3f5fb;
}

QLabel#PageSubtitle, QLabel#CardMeta, QLabel#Hint {
    color: #8b94aa;
    font-size: 12px;
}

QLabel#CardTitle {
    font-size: 14px;
    font-weight: 700;
    color: #f1f4fb;
}

QLabel#CardChip {
    background-color: #242b3b;
    color: #9dc0ff;
    border: 1px solid #303a50;
    border-radius: 5px;
    padding: 2px 7px;
    font-size: 11px;
}

QLabel#CardIcon {
    background: transparent;
}

QLabel#IconPreview {
    background-color: #11151d;
    border: 1px solid #303749;
    border-radius: 8px;
}

QLabel#CardDescription {
    color: #a8b0c4;
    font-size: 12px;
}

QLabel#EmptyTitle {
    font-size: 17px;
    font-weight: 700;
    color: #e7eaf3;
}

QLabel#EmptyHint {
    color: #8b94aa;
    font-size: 12px;
}

QLabel#ErrorLabel {
    color: #ff7b72;
    font-size: 11px;
}

QFrame#Toolbar, QFrame#HeaderLine {
    background-color: #1a1e28;
    border: 1px solid #272d3b;
    border-radius: 10px;
}

QFrame#ProjectCard {
    background-color: #1b202b;
    border: 1px solid #2b3243;
    border-radius: 12px;
}

QFrame#ProjectCard:hover {
    background-color: #212736;
    border-color: #3d4a66;
}

QFrame#ProjectCard[selected="true"] {
    background-color: #222b3d;
    border: 1px solid #5b8cff;
}

QPushButton {
    background-color: #252b39;
    color: #e7eaf3;
    border: 1px solid #333b4e;
    border-radius: 8px;
    padding: 8px 14px;
    font-weight: 600;
}

QPushButton:hover {
    background-color: #2e3648;
    border-color: #47536e;
}

QPushButton:pressed {
    background-color: #1f2532;
}

QPushButton:disabled {
    background-color: #1c202a;
    color: #5b6275;
    border-color: #262b38;
}

QPushButton#primary {
    background-color: #4c8dff;
    color: #ffffff;
    border-color: #4c8dff;
}

QPushButton#primary:hover {
    background-color: #669dff;
    border-color: #669dff;
}

QPushButton#primary:pressed {
    background-color: #3a78e8;
}

QPushButton#secondary {
    background-color: #202735;
    border-color: #36415a;
}

QPushButton#nav, QPushButton#navActive {
    background-color: transparent;
    border: none;
    border-radius: 8px;
    color: #9aa3b8;
    text-align: left;
    padding: 10px 14px;
}

QPushButton#nav:hover {
    background-color: #1d2330;
    color: #e7eaf3;
}

QPushButton#nav:disabled {
    color: #545d72;
}

QPushButton#navActive {
    background-color: #23304a;
    color: #9dc0ff;
}

QPushButton#cardAction, QPushButton#cardActionDanger {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 6px;
    padding: 5px 9px;
    font-size: 12px;
    color: #aeb7cc;
}

QPushButton#cardAction:hover, QPushButton#cardActionDanger:hover {
    background-color: #2d364a;
    border-color: #3c4863;
    color: #ffffff;
}

QPushButton#cardAction:disabled, QPushButton#cardActionDanger:disabled {
    background-color: transparent;
    border-color: transparent;
    color: #545d72;
}

QPushButton#cardActionDanger:hover {
    background-color: #3c2429;
    border-color: #6b363e;
    color: #ff8e86;
}

QLineEdit, QTextEdit, QComboBox {
    background-color: #11151d;
    color: #e7eaf3;
    border: 1px solid #303749;
    border-radius: 8px;
    padding: 8px 11px;
    selection-background-color: #4c8dff;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #5b8cff;
}

QLineEdit#search {
    padding-left: 32px;
    min-width: 220px;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #9aa3b8;
    margin-right: 5px;
}

QComboBox QAbstractItemView {
    background-color: #1b202b;
    color: #e7eaf3;
    border: 1px solid #333b4e;
    selection-background-color: #2d3d60;
}

QScrollArea#ProjectScroll {
    background-color: transparent;
    border: none;
}

QScrollBar:vertical {
    background-color: #11151e;
    width: 12px;
    margin: 2px;
    border-radius: 6px;
}

QScrollBar::groove:vertical {
    background: transparent;
}

QScrollBar::handle:vertical {
    background-color: #3b465e;
    border-radius: 6px;
    min-height: 36px;
    margin: 1px;
}

QScrollBar::handle:vertical:hover {
    background-color: #56678a;
}

QScrollBar::handle:vertical:pressed {
    background-color: #6d81a8;
}

QScrollBar:horizontal {
    background-color: #11151e;
    height: 12px;
    margin: 2px;
    border-radius: 6px;
}

QScrollBar::groove:horizontal {
    background: transparent;
}

QScrollBar::handle:horizontal {
    background-color: #3b465e;
    border-radius: 6px;
    min-width: 36px;
    margin: 1px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #56678a;
}

QScrollBar::handle:horizontal:pressed {
    background-color: #6d81a8;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0;
    height: 0;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical,
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {
    background: transparent;
}

/* ---- Abas de arquivos abertos ---- */
QTabWidget::pane {
    border: 1px solid #272d3b;
    border-top: none;
    background-color: #14171f;
    border-bottom-left-radius: 8px;
    border-bottom-right-radius: 8px;
}

QTabBar::tab {
    background-color: #1a1f2a;
    color: #9aa3b8;
    border: 1px solid #272d3b;
    border-bottom: none;
    border-top-left-radius: 7px;
    border-top-right-radius: 7px;
    padding: 8px 12px;
    margin-right: 2px;
    min-width: 96px;
}

QTabBar::tab:selected {
    background-color: #222b3d;
    color: #f1f4fb;
    border-top: 2px solid #4c8dff;
}

QTabBar::tab:hover:!selected {
    background-color: #232a38;
    color: #dce3f2;
}

QTabBar::close-button {
    border-radius: 4px;
    margin: 1px 2px;
}

QTabBar::close-button:hover {
    background-color: #3c2429;
}

QStatusBar {
    background-color: #10131a;
    color: #8b94aa;
    border-top: 1px solid #262b38;
}

QMenu {
    background-color: #1b202b;
    border: 1px solid #333b4e;
    border-radius: 8px;
    padding: 4px;
}

QMenu::item {
    padding: 7px 24px;
    border-radius: 5px;
}

QMenu::item:selected {
    background-color: #2d3d60;
}

QCheckBox {
    spacing: 8px;
}

QDialog {
    min-width: 480px;
}

/* ---- Área de trabalho / editor em blocos ---- */
QTreeWidget#FileTree {
    background-color: transparent;
    border: none;
    outline: none;
    font-size: 13px;
}

QTreeWidget#FileTree::item {
    padding: 5px 4px;
    border-radius: 6px;
}

QTreeWidget#FileTree::item:hover {
    background-color: #222a3a;
    color: #f1f4fb;
}

QTreeWidget#FileTree::item:selected {
    background-color: #2d3d60;
    color: #ffffff;
}

QFrame#BlockCard {
    background-color: #1b202b;
    border: 1px solid #2b3243;
    border-radius: 12px;
}

QFrame#BlockCard[category="header"] {
    border-top: 4px solid #f5b942;
}

QFrame#BlockCard[category="modules"] {
    border-top: 4px solid #4c8dff;
}

QFrame#BlockCard[category="dependencies"] {
    border-top: 4px solid #a97bff;
}

QFrame#BlockCard[category="metadata"] {
    border-top: 4px solid #3ddc97;
}

QLabel#BlockTitle {
    font-size: 15px;
    font-weight: 700;
}

QLabel#BlockTitle[category="header"] { color: #f5b942; }
QLabel#BlockTitle[category="modules"] { color: #6da4ff; }
QLabel#BlockTitle[category="dependencies"] { color: #be9cff; }
QLabel#BlockTitle[category="metadata"] { color: #5ae8ac; }

QLabel#BlockSubtitle {
    color: #8b94aa;
    font-size: 12px;
}

QLabel#FieldLabel {
    color: #c4ccde;
    font-size: 12px;
    font-weight: 600;
    padding-top: 2px;
}

QFrame#NestedBlock {
    background-color: #141923;
    border: 1px solid #2b3243;
    border-radius: 9px;
}

QSpinBox {
    background-color: #11151d;
    color: #e7eaf3;
    border: 1px solid #303749;
    border-radius: 8px;
    padding: 6px 8px;
}

QSpinBox:focus {
    border-color: #5b8cff;
}

/* ---- Editor de itens em blocos ---- */
QFrame#PalettePanel {
    background-color: #161a24;
    border: 1px solid #2b3243;
    border-radius: 12px;
}

QListWidget {
    background-color: transparent;
    border: none;
    outline: none;
}

QListWidget::item {
    background-color: #20283b;
    color: #dce4f7;
    border: 1px solid #33415e;
    border-radius: 7px;
    padding: 7px 10px;
    margin: 2px 0;
}

QListWidget::item:hover {
    background-color: #2a3550;
    border-color: #5b8cff;
}

QListWidget::item:selected {
    background-color: #2d3d60;
    border-color: #5b8cff;
}

QWidget#DropArea {
    background-color: transparent;
}

QFrame#ComponentBlock {
    background-color: #1b202b;
    border: 1px solid #2b3243;
    border-radius: 10px;
}

QFrame#ComponentBlock[category="visual"] { border-left: 4px solid #4c8dff; }
QFrame#ComponentBlock[category="combate"] { border-left: 4px solid #e5534b; }
QFrame#ComponentBlock[category="funcional"] { border-left: 4px solid #3ddc97; }
QFrame#ComponentBlock[category="geral"] { border-left: 4px solid #f5b942; }
QFrame#ComponentBlock[category="unknown"] {
    border-left: 4px solid #a97bff;
    background-color: #1e1b2b;
}

QLabel#ComponentBlockTitle {
    font-size: 13px;
    font-weight: 700;
}

QLabel#ComponentBlockTitle[category="visual"] { color: #6da4ff; }
QLabel#ComponentBlockTitle[category="combate"] { color: #ff8e86; }
QLabel#ComponentBlockTitle[category="funcional"] { color: #5ae8ac; }
QLabel#ComponentBlockTitle[category="geral"] { color: #f5b942; }
QLabel#ComponentBlockTitle[category="unknown"] { color: #c4a6ff; }

QLabel#ComponentChip {
    background-color: #141923;
    color: #8b94aa;
    border: 1px solid #2d3547;
    border-radius: 5px;
    padding: 2px 7px;
    font-size: 11px;
}
"""


def load_stylesheet() -> str:
    return STYLESHEET
