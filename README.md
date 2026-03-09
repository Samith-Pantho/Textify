# Textify

Textify is a premium desktop utility designed to enhance or rewrite text from any application on your computer. Leveraging local Ollama LLMs, it provides a seamless, privacy-focused way to improve your writing, whether you're in a browser, word processor, or code editor.

## Features

-   **Multi-Provider Support**: Switch between local **Ollama** and any **OpenAI-Compatible** API (like GPT-4 or custom local endpoints) directly in the settings.
-   **Unified Integrated Interface**: All functions (Results, Settings, and Messages) are consolidated into a single, seamless window. No more popups.
-   **Smart Positioning**: The app launches at the bottom-right of your screen, ready for action without obstructing your workflow.
-   **Premium UI/UX**: Modern interface featuring a circular loading indicator and elegant background blur during processing.
-   **Theme-Aware Design**: Automatically adjusts its aesthetic based on your system's light or dark mode.
-   **One-Click Capture**: Simply select text and click "Generate" to automatically capture and process it via global hotkeys.
-   **Refined Window Controls**: The standard close button minimizes the app to the background, while the dedicated Logout button fully exits the system.
-   **Multiple Styles**: Choose from various rewriting formats:
    -   **Polish**: Improves clarity and flow.
    -   **Professional**: Adapts text for a formal business context.
    -   **Email**: Converts snippets into professional email drafts.
    -   **Research**: Rewrites text in an academic tone.
    -   **Simplify**: Makes complex text easier to understand.
-   **Dynamic Model Selection**: Automatically detects and lets you switch between installed Ollama models.
-   **Replace & Paste**: One-click replacement of the selected text in your active window.
-   **Local & Private**: All processing happens on your machine via Ollama. No data leaves your computer.

## Getting Started

### Prerequisites

1.  **Ollama**: Install [Ollama](https://ollama.com/) and ensure it's running.
2.  **Download a Model**: Run `ollama run llama3.2` (or your preferred model) to ensure it's available locally.
3.  **Python 3.8+**: Ensure Python is installed on your system.

### Installation & Automated Setup (Linux)

Textify includes an automated setup process that handles Ollama availability and configuration:

1.  Clone this repository or download the source code.
2.  Run the application; it will detect if Ollama is missing and offer to run the automated setup:
    ```bash
    python main.py
    ```

### Usage

1.  **Start the app**: Run `python main.py`.
2.  **Select Text**: Highlight the text you want to enhance in any application (Word, Browser, Notepad, etc.).
3.  **Process**: Click the **Generate** button in the Textify window. The app will automatically capture your selection using global hotkeys.
4.  **Review & Apply**: 
    -   Click **Copy** to copy the result to your clipboard.
    -   Click **Replace** to automatically paste the improvement back into your original application.
5.  **Window Management**: Clicking the **X** (cancel) button minimizes the app. Click the **Logout** icon in the title bar to fully stop the application.

## Project Structure

```text
Textify/
│
├── main.py                 # Application entry point & setup handler
├── llm_client.py           # Unified LLM integration (Ollama/OpenAI)
├── prompts.py              # Style templates and prompt building
├── requirements.txt        # Python dependencies
├── build_exe.sh            # Script to package as executable
│
├── ui/                     # UI Components
│   ├── result_window.py    # Main window shell (manages results and navigation)
│   ├── settings_window.py  # Integrated settings view
│   └── message_view.py     # Custom internal alert system
│
└── utils/                  # Utilities
    ├── config_manager.py   # Persistent configuration handler
    └── model_fetcher.py    # Logic to retrieve local Ollama models
```

## API Information

Textify communicates with the local Ollama instance via its REST API:

-   **Endpoint**: `http://localhost:11434/api/generate`
-   **Model Management**: Uses `http://localhost:11434/api/tags` to fetch available local models.

## Building as Executable

To bundle Textify as a standalone executable:

```bash
bash build_exe.sh
```
The output will be located in the `dist/` directory.

## License

MIT License - See the [LICENSE](LICENSE) file for details.
