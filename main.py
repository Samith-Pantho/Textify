import sys
import subprocess
import requests
from PyQt6.QtWidgets import QApplication, QMessageBox
from ui.result_window import ResultWindow
from llm_client import LLMClient
from utils.config_manager import ConfigManager

def check_llm(config):
    client = LLMClient(
        provider=config["provider"],
        base_url=config["base_url"],
        api_key=config["api_key"],
        model=config["model"]
    )
    return client.test_connection()

def run_setup():
    print("Default LLM not reachable. Running setup...")
    try:
        import os
        setup_script = os.path.join(os.path.dirname(__file__), "utils", "setup.sh")
        if os.path.exists(setup_script):
            os.chmod(setup_script, 0o755)
            subprocess.run(["pkexec", setup_script], check=True)
            return True
    except Exception as e:
        print(f"Setup failed: {e}")
    return False

def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    config = ConfigManager.load_config()

    # Only run auto-setup for Ollama provider if it fails
    if config["provider"] == "ollama" and not check_llm(config):
        msg = QMessageBox()
        msg.setWindowTitle("Ollama Setup")
        msg.setText("Local Ollama is not running or not installed.")
        msg.setInformativeText("Would you like to run the automated setup? (Requires sudo)")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        msg.setDefaultButton(QMessageBox.StandardButton.Yes)
        
        res = msg.exec()
        
        if res == QMessageBox.StandardButton.Yes:
            if run_setup():
                QMessageBox.information(None, "Setup Complete", "Ollama has been configured. Please restart the app.")
            else:
                QMessageBox.critical(None, "Setup Failed", "Could not complete Ollama setup.")
                sys.exit(1)
        else:
            sys.exit(0)

    # Initialize UI
    result_window = ResultWindow()
    result_window.show()

    # Run App
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
