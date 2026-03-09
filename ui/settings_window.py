from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QComboBox, QPushButton, QMessageBox,
    QFormLayout, QFrame, QApplication
)
from PyQt6.QtCore import Qt, pyqtSignal
from utils.config_manager import ConfigManager
from llm_client import LLMClient
from utils.model_fetcher import get_available_models
import qtawesome as qta

class SettingsWindow(QWidget):
    back_signal = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.config = ConfigManager.load_config()
        self.setup_ui()
        # Trigger initial state
        self.on_provider_changed()

    def setup_ui(self):
        # Determine theme based on parent or application
        dark = True # Default to dark for premium look if unclear
        try:
            from PyQt6.QtGui import QPalette
            bg = self.palette().color(QPalette.ColorRole.Window)
            dark = bg.lightness() < 128
        except: pass

        bg_color = "#1E1E1E" if dark else "#FFFFFF"
        text_color = "#D4D4D4" if dark else "#000000"
        border_color = "#333333" if dark else "#CCCCCC"
        input_bg = "#252526" if dark else "#F3F3F3"

        self.setStyleSheet(f"""
            QWidget {{ background-color: {bg_color}; color: {text_color}; }}
            QLabel {{ color: {text_color}; }}
            QLineEdit, QComboBox {{
                background-color: {input_bg};
                color: {text_color};
                border: 1px solid {border_color};
                border-radius: 4px;
                padding: 6px 10px;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 10, 20, 20)
        layout.setSpacing(15)

        # Title / Header row with Back button
        header = QHBoxLayout()
        title = QLabel("Configuration")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #888;")
        header.addWidget(title)
        header.addStretch()
        
        self.back_btn = QPushButton()
        self.back_btn.setIcon(qta.icon('fa5s.arrow-left', color='#888'))
        self.back_btn.setFixedSize(30, 30)
        self.back_btn.setToolTip("Back to results")
        self.back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_btn.clicked.connect(self.back_signal.emit)
        header.addWidget(self.back_btn)
        
        layout.addLayout(header)

        self.form = QFormLayout()
        self.form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        self.form.setSpacing(12)

        # Provider
        self.provider_combo = QComboBox()
        self.provider_combo.addItems(["Ollama", "OpenAI"])
        self.provider_combo.setCurrentText("Ollama" if self.config["provider"] == "ollama" else "OpenAI")
        self.provider_combo.setMinimumHeight(35)
        self.provider_combo.currentTextChanged.connect(self.on_provider_changed)
        self.form.addRow("AI Provider:", self.provider_combo)

        # Base URL
        self.url_input = QLineEdit(self.config["base_url"])
        self.url_input.setPlaceholderText("e.g., http://localhost:11434")
        self.url_input.setMinimumHeight(35)
        self.form.addRow("API Base URL:", self.url_input)

        # API Key
        self.key_input = QLineEdit(self.config["api_key"])
        self.key_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_input.setMinimumHeight(35)
        self.form.addRow("API Key:", self.key_input)

        # Model Name (Dropdown for Ollama, LineEdit for Custom)
        self.model_stack = QHBoxLayout()
        self.model_combo = QComboBox()
        self.model_combo.setMinimumHeight(35)
        self.model_input = QLineEdit(self.config["model"])
        self.model_input.setPlaceholderText("e.g., gpt-4")
        self.model_input.setMinimumHeight(35)
        
        self.form.addRow("Model Name:", self.model_combo)
        self.form.addRow("Model Name:", self.model_input)
        
        layout.addLayout(self.form)
        layout.addStretch()

        # Buttons
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(15)

        self.test_btn = QPushButton("Test Connection")
        self.test_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.test_btn.setMinimumHeight(40)
        self.test_btn.clicked.connect(self.test_connection)
        self.test_btn.setStyleSheet("""
            QPushButton {
                background-color: #0078D4;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                padding: 0 20px;
            }
            QPushButton:hover { background-color: #0086F0; }
        """)
        
        self.save_btn = QPushButton("Save Settings")
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.setMinimumHeight(40)
        self.save_btn.clicked.connect(self.save_settings)
        self.save_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                border-radius: 6px;
                font-weight: bold;
                padding: 0 20px;
            }
            QPushButton:hover { background-color: #218838; }
        """)

        btn_layout.addWidget(self.test_btn)
        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        layout.addLayout(btn_layout)

    def on_provider_changed(self):
        is_ollama = self.provider_combo.currentText() == "Ollama"
        
        def toggle_row(widget, show):
            widget.setVisible(show)
            label = self.form.labelForField(widget)
            if label:
                label.setVisible(show)

        if is_ollama:
            self.url_input.setText("http://localhost:11434")
            self.url_input.setReadOnly(True)
            self.key_input.setText("")
            self.key_input.setEnabled(False)
            
            toggle_row(self.model_combo, True)
            toggle_row(self.model_input, False)
            
            models = get_available_models("http://localhost:11434")
            self.model_combo.clear()
            if models:
                self.model_combo.addItems(models)
                idx = self.model_combo.findText(self.config.get("model", "llama3.2"))
                if idx >= 0: self.model_combo.setCurrentIndex(idx)
            else:
                self.model_combo.addItem("llama3.2")
        else:
            self.url_input.setReadOnly(False)
            self.key_input.setEnabled(True)
            if self.config["provider"] != "openai":
                self.url_input.clear()
                self.key_input.clear()
                self.model_input.clear()
            
            toggle_row(self.model_combo, False)
            toggle_row(self.model_input, True)

    def test_connection(self):
        provider = "ollama" if self.provider_combo.currentText() == "Ollama" else "openai"
        model = self.model_combo.currentText() if provider == "ollama" else self.model_input.text().strip()
        client = LLMClient(
            provider=provider,
            base_url=self.url_input.text().strip(),
            api_key=self.key_input.text().strip(),
            model=model
        )
        if client.test_connection():
            self.window().show_internal_message("Success", f"Successfully connected to {self.provider_combo.currentText()}!")
        else:
            self.window().show_internal_message("Failed", f"Could not connect to {self.provider_combo.currentText()}. Please check your URL and Key.", icon_type="warning")

    def save_settings(self):
        self.config["provider"] = "ollama" if self.provider_combo.currentText() == "Ollama" else "openai"
        self.config["base_url"] = self.url_input.text().strip()
        self.config["api_key"] = self.key_input.text().strip()
        self.config["model"] = self.model_combo.currentText() if self.config["provider"] == "ollama" else self.model_input.text().strip()
        
        if ConfigManager.save_config(self.config):
            self.window().show_internal_message("Saved", "Settings saved successfully!")
            self.back_signal.emit()
        else:
            self.window().show_internal_message("Error", "Failed to save settings.", icon_type="error")
