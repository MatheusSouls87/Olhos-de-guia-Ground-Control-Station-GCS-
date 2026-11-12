"""
Arquivo: theme.py
Descrição: Identidade visual global da aplicação Olhos de Águia.
Tema: Black Rock Shooter (BRS).
"""

BRS_COLORS = {
    "background": "#050608",
    "surface": "#0B0E14",
    "panel": "#151B25",
    "elevated": "#202B38",
    "primary": "#087BFF",
    "primary_hover": "#1455D9",
    "cyan": "#58DFFF",
    "text": "#EAF4FF",
    "muted": "#8295AD",
    "border": "#263548",
    "success": "#35C98A",
    "warning": "#F2C14E",
    "danger": "#F06464",
}


def apply_brs_theme(app):
    """Aplica o tema BRS a toda a aplicação Qt."""
    app.setStyle("Fusion")
    app.setStyleSheet("""
        QWidget {
            background-color: #050608;
            color: #EAF4FF;
            font-family: "Inter", "Segoe UI", sans-serif;
            font-size: 10pt;
        }

        QMainWindow, QDialog {
            background-color: #050608;
        }

        QWidget#upperBar {
            background-color: #0B0E14;
            border-bottom: 1px solid #263548;
        }

        QLabel#appTitle {
            color: #EAF4FF;
            font-size: 15pt;
            font-weight: 700;
        }

        QLabel#statusLabel {
            color: #58DFFF;
            font-size: 9pt;
            font-weight: 600;
            padding: 5px 10px;
            background-color: #151B25;
            border: 1px solid #263548;
            border-radius: 6px;
        }

        QLabel#sectionTitle {
            color: #58DFFF;
            font-size: 12pt;
            font-weight: 700;
            padding-bottom: 6px;
        }

        QLabel#telemetryValue {
            color: #EAF4FF;
            font-size: 11pt;
            font-weight: 600;
            padding: 5px 2px;
        }

        QPlainTextEdit {
            background-color: #0B0E14;
            color: #B8D7EA;
            border: 1px solid #263548;
            border-radius: 6px;
            padding: 8px;
            font-family: "Consolas", "Cascadia Code", monospace;
            font-size: 9pt;
        }

        QTabWidget::pane {
            background-color: #0B0E14;
            border: 1px solid #263548;
            border-radius: 8px;
            top: -1px;
        }

        QTabBar::tab {
            background-color: #151B25;
            color: #8295AD;
            border: 1px solid #263548;
            padding: 10px 18px;
            margin-right: 4px;
            border-top-left-radius: 6px;
            border-top-right-radius: 6px;
        }

        QTabBar::tab:selected {
            color: #EAF4FF;
            background-color: #202B38;
            border-bottom: 2px solid #087BFF;
        }

        QTabBar::tab:hover:!selected {
            color: #58DFFF;
            background-color: #1A2634;
        }

        QGroupBox {
            background-color: #151B25;
            border: 1px solid #263548;
            border-radius: 8px;
            margin-top: 12px;
            padding: 14px 10px 10px 10px;
            font-weight: 600;
        }

        QGroupBox::title {
            subcontrol-origin: margin;
            left: 12px;
            padding: 0 6px;
            color: #58DFFF;
        }

        QPushButton {
            background-color: #202B38;
            color: #EAF4FF;
            border: 1px solid #34465C;
            border-radius: 6px;
            padding: 9px 14px;
            min-height: 18px;
            font-weight: 600;
        }

        QPushButton:hover {
            background-color: #29394B;
            border-color: #58DFFF;
        }

        QPushButton:pressed {
            background-color: #151B25;
        }

        QPushButton:disabled {
            background-color: #151B25;
            color: #596A7E;
            border-color: #263548;
        }

        QPushButton#primaryButton {
            background-color: #087BFF;
            color: #FFFFFF;
            border: 1px solid #2990FF;
        }

        QPushButton#primaryButton:hover {
            background-color: #1455D9;
            border-color: #58DFFF;
        }

        QPushButton#primaryButton:pressed {
            background-color: #1046B5;
        }

        QPushButton#dangerButton {
            background-color: #51252D;
            border-color: #A84654;
            color: #FFECEF;
        }

        QPushButton#dangerButton:hover {
            background-color: #71303B;
            border-color: #F06464;
        }

        QComboBox, QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox,
        QDoubleSpinBox {
            background-color: #0B0E14;
            color: #EAF4FF;
            border: 1px solid #34465C;
            border-radius: 6px;
            padding: 7px 9px;
            selection-background-color: #087BFF;
        }

        QComboBox:hover, QLineEdit:hover, QTextEdit:hover,
        QPlainTextEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover {
            border-color: #58DFFF;
        }

        QComboBox QAbstractItemView {
            background-color: #151B25;
            color: #EAF4FF;
            selection-background-color: #1455D9;
            border: 1px solid #34465C;
        }

        QProgressBar {
            background-color: #0B0E14;
            border: 1px solid #34465C;
            border-radius: 5px;
            min-height: 10px;
            max-height: 10px;
            text-align: center;
        }

        QProgressBar::chunk {
            background-color: #087BFF;
            border-radius: 4px;
        }

        QMenuBar {
            background-color: #0B0E14;
            color: #EAF4FF;
            border-bottom: 1px solid #263548;
            padding: 4px;
        }

        QMenuBar::item {
            background: transparent;
            padding: 6px 10px;
            border-radius: 4px;
        }

        QMenuBar::item:selected, QMenu::item:selected {
            background-color: #202B38;
            color: #58DFFF;
        }

        QMenu {
            background-color: #151B25;
            color: #EAF4FF;
            border: 1px solid #34465C;
            padding: 5px;
        }

        QMenu::item {
            padding: 7px 24px 7px 12px;
            border-radius: 4px;
        }

        QMenu::separator {
            height: 1px;
            background: #34465C;
            margin: 5px 8px;
        }

        QLabel#connectionStatus[state="connected"],
        QLabel#connectionStatus[state="simulation"] {
            color: #35C98A;
            border-color: #287B5B;
        }

        QLabel#connectionStatus[state="connecting"] {
            color: #F2C14E;
            border-color: #92752F;
        }

        QLabel#connectionStatus[state="disconnected"] {
            color: #8295AD;
        }

        QLabel#connectionStatus[state="error"] {
            color: #F06464;
            border-color: #A84654;
        }

        QToolTip {
            background-color: #202B38;
            color: #EAF4FF;
            border: 1px solid #58DFFF;
            padding: 5px;
        }

        QScrollBar:vertical {
            background: #0B0E14;
            width: 10px;
            margin: 0;
        }

        QScrollBar::handle:vertical {
            background: #34465C;
            min-height: 24px;
            border-radius: 4px;
        }

        QScrollBar::handle:vertical:hover {
            background: #087BFF;
        }

        QScrollBar:horizontal {
            background: #0B0E14;
            height: 10px;
            margin: 0;
        }

        QScrollBar::handle:horizontal {
            background: #34465C;
            min-width: 24px;
            border-radius: 4px;
        }

        QScrollBar::handle:horizontal:hover {
            background: #087BFF;
        }

        QScrollBar::add-line, QScrollBar::sub-line {
            width: 0;
            height: 0;
        }
    """)
