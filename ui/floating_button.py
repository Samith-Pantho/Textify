from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import Qt, pyqtSignal, QPoint

class FloatingButton(QPushButton):
    clicked_signal = pyqtSignal(str)

    def __init__(self, text_to_process=""):
        super().__init__("✨")

        self.text_to_process = text_to_process
        self.setToolTip("Textify: Click to enhance selected text (Drag to move)")

        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.Tool
        )

        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.setFixedSize(40, 40)

        self.setStyleSheet("""
            QPushButton {
                background-color: #0078D7;
                color: white;
                border-radius: 20px;
                font-weight: bold;
                font-size: 18px;
                border: 2px solid #005A9E;
            }
            QPushButton:hover {
                background-color: #0086F0;
            }
        """)

        self.setCursor(Qt.CursorShape.SizeAllCursor)

        self.clicked.connect(self.on_click)

        self.dragging = False
        self.offset = QPoint()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.dragging = True
            self.offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self.dragging:
            new_pos = event.globalPosition().toPoint() - self.offset
            self.move(new_pos)

    def mouseReleaseEvent(self, event):
        self.dragging = False
        super().mouseReleaseEvent(event)

    def on_click(self):
        self.clicked_signal.emit("")
        self.hide()