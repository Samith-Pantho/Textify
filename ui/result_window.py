from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit,
    QPushButton, QComboBox, QLabel, QStyle, QApplication,
    QGridLayout, QProgressBar, QGraphicsBlurEffect, QStackedWidget
)

from PyQt6.QtGui import QPalette, QPainter, QPen, QColor
from PyQt6.QtCore import Qt, pyqtSignal, QThread, QEvent, QTimer

import pyperclip
import pyautogui
import time

import qtawesome as qta
from llm_client import LLMClient
from prompts import PROMPTS, get_prompt
from utils.model_fetcher import get_available_models
from utils.config_manager import ConfigManager
from ui.settings_window import SettingsWindow
from ui.message_view import MessageView


class CircularProgress(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(50, 50)
        self.angle = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_angle)
        self.timer.start(10) # 100 FPS

    def update_angle(self):
        self.angle = (self.angle + 5) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        pen = QPen()
        pen.setWidth(4)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        
        # Draw background track
        pen.setColor(QColor(255, 255, 255, 30))
        painter.setPen(pen)
        painter.drawEllipse(5, 5, 40, 40)
        
        # Draw spinning arc
        pen.setColor(QColor("#0078D4"))
        painter.setPen(pen)
        painter.drawArc(5, 5, 40, 40, -self.angle * 16, 120 * 16)


class WorkerThread(QThread):
    finished = pyqtSignal(str)

    def __init__(self, client, prompt):
        super().__init__()
        self.client = client
        self.prompt = prompt

    def run(self):
        response = self.client.generate(self.prompt)
        self.finished.emit(response if response else "")


class ResultWindow(QWidget):

    def __init__(self):
        super().__init__()

        self._load_llm_client()
        self.original_text = ""
        self.current_theme = None
        self._drag_pos = None
        self._is_capturing = False 
        self._prev_stack_index = 0
        self._is_quitting = False

        self.setWindowTitle("✨ Textify AI")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowType.WindowContextHelpButtonHint & ~Qt.WindowType.WindowMaximizeButtonHint)

        self.setup_ui()
        self.apply_theme()
        self.position_bottom_right()

    def position_bottom_right(self):
        screen = QApplication.primaryScreen().availableGeometry()
        margin = 10
        self.move(
            screen.width() - self.width() - margin,
            screen.height() - self.height() - margin
        )



    def is_dark_mode(self):
        palette = self.palette()
        bg_color = palette.color(QPalette.ColorRole.Window)
        return bg_color.lightness() < 128

    def apply_theme(self):
        dark = self.is_dark_mode()
        if self.current_theme == dark:
            return

        self.current_theme = dark

        bg_color = "#1E1E1E" if dark else "#FFFFFF"
        text_color = "#D4D4D4" if dark else "#000000"
        border_color = "#333333" if dark else "#CCCCCC"
        accent_color = "#0078D4"
        hover_color = "#2D2D2D" if dark else "#F0F0F0"
        combo_bg = "#252526" if dark else "#F3F3F3"

        action_btn_bg = "rgba(255,255,255,0.2)" if dark else "rgba(0,0,0,0.08)"
        action_btn_hover = "rgba(255,255,255,0.35)" if dark else "rgba(0,0,0,0.15)"

        self.setStyleSheet(f"""
        QWidget {{
            background-color: {bg_color};
            color: {text_color};
            font-family: 'Segoe UI';
            border-radius: 8px;
        }}
        QTextEdit {{
            background-color: {combo_bg};
            color: {text_color};
            border: 1px solid {border_color};
            border-radius: 6px;
            padding: 10px;
            font-size: 14px;
        }}
        QComboBox {{
            background-color: {combo_bg};
            color: {text_color};
            border: 1px solid {border_color};
            border-radius: 4px;
            padding: 4px 10px;
        }}
        QPushButton {{
            border: none;
            padding: 4px;
        }}
        QPushButton:hover {{
            background-color: {hover_color};
        }}
        #GenerateBtn {{
            background-color: {accent_color};
            color: white;
            padding: 6px 12px;
            font-weight: bold;
        }}
        #ActionOverlayBtn {{
            background-color: {action_btn_bg};
            border: 1px solid {border_color};
            border-radius: 6px;
        }}
        #ActionOverlayBtn:hover {{
            background-color: {action_btn_hover};
        }}
        """)

    def setup_ui(self):
        self.setFixedSize(580, 390)

        self.layout_container = QVBoxLayout()
        self.layout_container.setContentsMargins(10, 10, 10, 10)

        # --- CONTENT WRAPPER ---
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.content_layout.setSpacing(8)

        # ---------- TITLE BAR ----------
        self.title_bar = QWidget()
        self.title_bar.setCursor(Qt.CursorShape.SizeAllCursor)
        title_layout = QHBoxLayout(self.title_bar)
        title_layout.setContentsMargins(0, 0, 0, 0)

        # Title label
        title = QLabel("")
        title.setStyleSheet("font-weight:bold; color:#888;")
        title_layout.addWidget(title)
        title_layout.addStretch()

        # Settings button
        self.settings_btn = QPushButton()
        self.settings_btn.setIcon(qta.icon('fa5s.cog', color='#888'))
        self.settings_btn.setFixedSize(28, 28)
        self.settings_btn.setToolTip("Settings")
        self.settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.settings_btn.clicked.connect(self.open_settings)

        # Logout button 
        self.logout_btn = QPushButton()
        self.logout_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.logout_btn.setIcon(qta.icon('fa5s.sign-out-alt', color='#888'))
        self.logout_btn.setFixedSize(28, 28)
        self.logout_btn.setToolTip("Logout / Close")
        self.logout_btn.clicked.connect(self.quit_app)

        title_layout.addWidget(self.settings_btn)
        title_layout.addWidget(self.logout_btn)

        self.content_layout.addWidget(self.title_bar)

        # Ensure title label allows dragging
        title.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.title_bar.setCursor(Qt.CursorShape.SizeAllCursor)

        # ---------- CONTROLS ----------
        control_row = QHBoxLayout()
        control_row.setSpacing(10)
        style_layout = QHBoxLayout()
        style_layout.addWidget(QLabel("Style:"))
        self.style_combo = QComboBox()
        self.style_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.style_combo.view().setCursor(Qt.CursorShape.PointingHandCursor)
        # Capitalize Style names
        self.style_combo.addItems([s.capitalize() for s in PROMPTS.keys()])
        style_layout.addWidget(self.style_combo)
        control_row.addLayout(style_layout)
        control_row.addStretch() 

        model_layout = QHBoxLayout()
        model_layout.addWidget(QLabel("Model:"))
        self.model_combo = QComboBox()
        self.model_combo.setCursor(Qt.CursorShape.PointingHandCursor)
        self.model_combo.view().setCursor(Qt.CursorShape.PointingHandCursor)
        self._refresh_models()
        model_layout.addWidget(self.model_combo)
        control_row.addLayout(model_layout)
        self.content_layout.addLayout(control_row)

        # ---------- TEXT AREA ----------
        self.container = QWidget()
        container_layout = QGridLayout(self.container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        self.text_display = QTextEdit()
        self.text_display.setPlaceholderText("Select text and click Generate")
        container_layout.addWidget(self.text_display, 0, 0)
        self.content_layout.addWidget(self.container)

        # ---------- BOTTOM BAR ----------
        bottom_row = QHBoxLayout()
        bottom_row.addStretch()
        self.generate_btn = QPushButton("Generate")
        self.generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.generate_btn.setObjectName("GenerateBtn")
        self.generate_btn.clicked.connect(self.start_generation)
        bottom_row.addWidget(self.generate_btn)
        self.content_layout.addLayout(bottom_row)

        # --- SETTINGS VIEW ---
        self.settings_view = SettingsWindow(self)
        self.settings_view.back_signal.connect(self.close_settings)

        # --- STACKED WIDGET ---
        self.stack = QStackedWidget()
        self.stack.addWidget(self.content_widget)
        self.stack.addWidget(self.settings_view)
        
        # --- MESSAGE VIEW ---
        self.message_view = MessageView(self)
        self.message_view.closed_signal.connect(self.close_internal_message)
        self.stack.addWidget(self.message_view)

        self.layout_container.addWidget(self.stack)
        
        # ---------- OVERLAY BUTTONS (Child of Window for visibility) ----------
        self.overlay_widget = QWidget(self)
        overlay_layout = QHBoxLayout(self.overlay_widget)
        overlay_layout.setContentsMargins(0, 0, 0, 0)
        overlay_layout.setSpacing(5)

        self.copy_btn = QPushButton()
        self.copy_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.copy_btn.setObjectName("ActionOverlayBtn")
        self.copy_btn.setIcon(qta.icon('fa5s.copy', color='white'))
        self.copy_btn.setFixedSize(32, 32)
        self.copy_btn.setToolTip("Copy results")
        self.copy_btn.clicked.connect(self.copy_to_clipboard)

        self.replace_btn = QPushButton()
        self.replace_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.replace_btn.setObjectName("ActionOverlayBtn")
        self.replace_btn.setIcon(qta.icon('fa5s.check', color='white'))
        self.replace_btn.setFixedSize(32, 32)
        self.replace_btn.setToolTip("Replace selection in app")
        self.replace_btn.clicked.connect(self.replace_and_paste)

        overlay_layout.addWidget(self.copy_btn)
        overlay_layout.addWidget(self.replace_btn)
        self.overlay_widget.show()

        # ---------- LOADING OVERLAY ----------
        self.loading_overlay = QWidget(self)
        self.loading_overlay.hide()
        self.loading_overlay.setStyleSheet("background-color: rgba(0, 0, 0, 100); border-radius: 8px;")
        
        overlay_layout_inner = QVBoxLayout(self.loading_overlay)
        self.spinner = CircularProgress()
        overlay_layout_inner.addWidget(self.spinner, 0, Qt.AlignmentFlag.AlignCenter)

        self.blur_effect = QGraphicsBlurEffect()
        self.blur_effect.setBlurRadius(0)
        self.content_widget.setGraphicsEffect(self.blur_effect)

        self.setLayout(self.layout_container)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.loading_overlay.setGeometry(self.rect())
        
        # Relative to self
        margin = 20
        w = 80
        h = 40
        # Position overlay buttons relative to stack's first page (results)
        self.overlay_widget.setGeometry(
            self.width() - w - margin,
            self.height() - h - 50, # Adjust for bottom bar
            w,
            h
        )
        self.overlay_widget.raise_()

    def set_text(self, text=""):
        self._load_llm_client() # Reload in case settings changed
        self.apply_theme()
        self.show()
        self.raise_()
        self.activateWindow()
        self.overlay_widget.raise_() 

    def _load_llm_client(self):
        self.config = ConfigManager.load_config()
        self.client = LLMClient(
            provider=self.config["provider"],
            base_url=self.config["base_url"],
            api_key=self.config["api_key"],
            model=self.config["model"]
        )
        if hasattr(self, 'model_combo'):
            self._refresh_models()

    def _refresh_models(self):
        self.model_combo.clear()
        if self.config["provider"] == "ollama":
            models = get_available_models(self.config["base_url"])
            if models:
                self.model_combo.addItems([m.capitalize() for m in models])
                # Try to select the one from config if it exists
                index = self.model_combo.findText(self.config["model"].capitalize())
                if index >= 0: self.model_combo.setCurrentIndex(index)
            else:
                self.model_combo.addItem(self.config["model"].capitalize())
        else:
            # For custom providers, just show the model from settings
            self.model_combo.addItem(self.config["model"].capitalize())
            self.model_combo.setEnabled(False) # Locked to settings choice

    def open_settings(self):
        self.stack.setCurrentWidget(self.settings_view)
        self.overlay_widget.hide()

    def close_settings(self):
        self._load_llm_client()
        self.stack.setCurrentWidget(self.content_widget)
        self.overlay_widget.show()
        self.overlay_widget.raise_()

    def show_internal_message(self, title, text, icon_type="info"):
        self._prev_stack_index = self.stack.currentIndex()
        self.message_view.set_message(title, text, icon_type)
        self.stack.setCurrentWidget(self.message_view)
        self.overlay_widget.hide()

    def close_internal_message(self):
        self.stack.setCurrentIndex(self._prev_stack_index)
        if self.stack.currentIndex() == 0: # Results view
            self.overlay_widget.show()
            self.overlay_widget.raise_()

    def start_generation(self):
        captured_text = ""
        self._is_capturing = True
        try:
            self.hide()
            QApplication.processEvents()
            time.sleep(0.15)
            pyautogui.hotkey("ctrl", "c")
            time.sleep(0.25)
            captured_text = pyperclip.paste().strip()
        except KeyboardInterrupt:
            # Handle user interruption (e.g. Ctrl+C in terminal)
            print("Capture interrupted by user")
            captured_text = ""
        except Exception as e:
            print(f"Error during capture: {e}")
            captured_text = ""
        finally:
            self._is_capturing = False
            # We don't show() here, we wait for the check
        
        if not captured_text:
            self.show_internal_message("No Text Captured", "Please select some text first.")
            self.show()
            return

        self.show()
        self.raise_()
        self.activateWindow()
        self.overlay_widget.raise_()

        self.original_text = captured_text
        # Map capitalized display names back to lowercase keys (for Ollama)
        style_key = self.style_combo.currentText().lower()
        
        # If model_combo is enabled (Ollama), use its value, otherwise use client's default
        if self.model_combo.isEnabled():
            self.client.model = self.model_combo.currentText().lower()
        
        prompt = get_prompt(style_key, self.original_text)
        self.text_display.clear()
        self.generate_btn.setEnabled(False)
        self.blur_effect.setBlurRadius(10)
        self.loading_overlay.show()
        self.loading_overlay.raise_()

        self.worker = WorkerThread(self.client, prompt)
        self.worker.finished.connect(self.handle_result)
        self.worker.start()

    def handle_result(self, response):
        self.blur_effect.setBlurRadius(0)
        self.loading_overlay.hide()
        if response:
            cleaned = response.strip()
            if cleaned.lower().startswith("here is"):
                lines = cleaned.split("\n")
                if len(lines) > 1: cleaned = "\n".join(lines[1:]).strip()
            self.text_display.setPlainText(cleaned)
        else:
            self.text_display.setPlainText("Error: Ollama not responding.")
        self.generate_btn.setEnabled(True)
        self.overlay_widget.raise_()

    def copy_to_clipboard(self):
        text = self.text_display.toPlainText()
        if text:
            pyperclip.copy(text)
            # No longer hiding window since floating button is gone

    def replace_and_paste(self):
        text = self.text_display.toPlainText()
        if not text: return
        pyperclip.copy(text)
        self.hide()
        time.sleep(0.1)
        pyautogui.hotkey("ctrl", "v")
        self.show() # Return focus to window

    def quit_app(self):
        """Fully stop the system."""
        self._is_quitting = True
        QApplication.instance().quit()

    def closeEvent(self, event):
        """Override the close event (cancel button) to minimize the UI, unless quitting."""
        if self._is_quitting:
            event.accept()
        else:
            event.ignore()
            self.showMinimized()
