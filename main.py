import sys
import subprocess
import requests
from PyQt6.QtWidgets import QApplication, QMessageBox
from ui.floating_button import FloatingButton
from ui.result_window import ResultWindow

def check_ollama():
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=2)
        return response.status_code == 200
    except:
        return False

def run_setup():
    print("Ollama not reachable. Running setup...")
    try:
        # Assuming the script is in utils relative to main.py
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
    # Ensure app stays alive even when windows are hidden
    app.setQuitOnLastWindowClosed(False)

    if not check_ollama():
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setText("Ollama is not running or not installed.")
        msg.setInformativeText("Would you like to run the automated setup? (Requires sudo)")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if msg.exec() == QMessageBox.StandardButton.Yes:
            if run_setup():
                QMessageBox.information(None, "Setup Complete", "Ollama has been configured. Please restart the app if it doesn't work immediately.")
            else:
                QMessageBox.critical(None, "Setup Failed", "Could not complete Ollama setup.")
                sys.exit(1)
        else:
            sys.exit(0)

    # Initialize UI
    floating_btn = FloatingButton()
    result_window = ResultWindow(floating_btn=floating_btn)

    # Connections
    floating_btn.clicked_signal.connect(result_window.set_text)

    # Show persistent floating icon immediately
    floating_btn.show()

    # Run App
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
