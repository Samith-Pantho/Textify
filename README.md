# Textify

Textify is a premium desktop utility designed to enhance or rewrite text from any application on your computer. Leveraging local Ollama LLMs, it provides a seamless, privacy-focused way to improve your writing, whether you're in a browser, word processor, or code editor.

## ✨ Features

-   **Interactive Trigger**: A persistent, draggable ✨ icon stays on your screen for quick access. 
-   **Premium UI/UX**: Modern interface featuring a circular loading indicator and elegant background blur during processing.
-   **Theme-Aware Design**: Automatically adjusts its aesthetic based on your system's light or dark mode.
-   **One-Click Capture**: Simply select text and click "Generate" to automatically capture and process it.
-   **Multiple Styles**: Choose from various rewriting formats:
    -   **Polish**: Improves clarity and flow.
    -   **Professional**: Adapts text for a formal business context.
    -   **Email**: Converts snippets into professional email drafts.
    -   **Research**: Rewrites text in an academic tone.
    -   **Simplify**: Makes complex text easier to understand.
-   **Dynamic Model Selection**: Automatically detects and lets you switch between installed Ollama models (e.g., Llama3.2, Mistral, Phi3).
-   **Replace & Paste**: One-click replacement of the selected text in your active window.
-   **Local & Private**: All processing happens on your machine via Ollama. No data leaves your computer.

## 🚀 Getting Started

### Prerequisites

1.  **Ollama**: Install [Ollama](https://ollama.com/) and ensure it's running.
2.  **Download a Model**: Run `ollama run llama3.2` (or your preferred model) to ensure it's available locally.
3.  **Python 3.8+**: Ensure Python is installed on your system.

### Installation & Automated Setup (Linux)

Textify includes a setup script that handles Ollama installation, system dependencies, and service configuration:

1.  Clone this repository or download the source code.
2.  Run the application; it will detect if Ollama is missing and offer to run the setup script:
    ```bash
    python main.py
    ```
    *Alternatively, you can run the setup script manually:*
    ```bash
    bash utils/setup.sh
    ```

### Usage

1.  **Start the app**: Run `python main.py`.
2.  **Open the UI**: Click the floating ✨ icon on your screen.
3.  **Select Text**: Highlight the text you want to enhance in any application (Word, Browser, Notepad, etc.).
4.  **Process**: Click the **Generate** button in the Textify window. The app will automatically capture your selection.
5.  **Review & Apply**: 
    -   Click **Copy** to copy the result to your clipboard.
    -   Click **Replace** to automatically paste the improvement back into your original application.

## 🛠️ Project Structure

```text
Textify/
│
├── main.py                 # Application entry point & Ollama checker
├── ollama_client.py        # Ollama API integration logic
├── prompts.py              # Style templates and prompt building
├── requirements.txt        # Python dependencies
├── build_exe.sh            # Script to package as executable
│
├── ui/                     # UI Components
│   ├── floating_button.py  # The persistent ✨ trigger icon
│   └── result_window.py    # The main interaction window (loading, blur, result)
│
└── utils/                  # Utilities
    ├── model_fetcher.py    # Logic to retrieve local Ollama models
    └── setup.sh            # Automated installation & configuration script
```

## 🔌 API Information

Textify communicates with the local Ollama instance via its REST API:

-   **Endpoint**: `http://localhost:11434/api/generate`
-   **Model Management**: Uses `http://localhost:11434/api/tags` to fetch available local models.

## 📦 Building as Executable

To bundle Textify as a standalone executable:

```bash
bash build_exe.sh
```
The output will be located in the `dist/` directory.

## 📜 License

MIT License - See the [LICENSE](LICENSE) file for details.
