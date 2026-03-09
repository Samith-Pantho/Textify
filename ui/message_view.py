from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import Qt, pyqtSignal
import qtawesome as qta

class MessageView(QWidget):
    closed_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()

    def setup_ui(self):
        # Determine theme
        dark = True
        try:
            from PyQt6.QtGui import QPalette
            bg = self.palette().color(QPalette.ColorRole.Window)
            dark = bg.lightness() < 128
        except: pass

        bg_color = "#1E1E1E" if dark else "#FFFFFF"
        text_color = "#D4D4D4" if dark else "#000000"
        border_color = "#333333" if dark else "#CCCCCC"
        accent_color = "#0078D4"

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # Icon and Title Row
        header = QHBoxLayout()
        self.icon_label = QLabel()
        self.icon_label.setFixedSize(48, 48)
        header.addWidget(self.icon_label)
        
        self.title_label = QLabel("Alert")
        self.title_label.setStyleSheet("font-size: 20px; font-weight: bold;")
        header.addWidget(self.title_label)
        header.addStretch()
        layout.addLayout(header)

        # Message Text
        self.text_label = QLabel("")
        self.text_label.setWordWrap(True)
        self.text_label.setStyleSheet(f"font-size: 15px; color: {text_color};")
        layout.addWidget(self.text_label)
        
        layout.addStretch()

        # OK Button
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.ok_btn = QPushButton("OK")
        self.ok_btn.setMinimumHeight(40)
        self.ok_btn.setMinimumWidth(120)
        self.ok_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.ok_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {accent_color};
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{ background-color: #0086F0; }}
        """)
        self.ok_btn.clicked.connect(self.closed_signal.emit)
        btn_layout.addWidget(self.ok_btn)
        layout.addLayout(btn_layout)

    def set_message(self, title, text, icon_type="info"):
        self.title_label.setText(title)
        self.text_label.setText(text)
        
        icon_map = {
            "info": ("fa5s.info-circle", "#0078D4"),
            "warning": ("fa5s.exclamation-triangle", "#FFA500"),
            "error": ("fa5s.times-circle", "#FF4444"),
            "question": ("fa5s.question-circle", "#0078D4")
        }
        
        icon_spec = icon_map.get(icon_type, icon_map["info"])
        self.icon_label.setPixmap(qta.icon(icon_spec[0], color=icon_spec[1]).pixmap(48, 48))
