#!/bin/bash

# setup.sh - Automated Ollama Installation and Configuration

set -e

echo "Checking for Ollama installation..."

if ! command -v ollama &> /dev/null; then
    echo "Ollama not found. Installing Ollama..."
    curl -fsSL https://ollama.com/install.sh | sh
else
    echo "Ollama is already installed."
fi

echo "Installing system dependencies for Python UI and Clipboard..."
sudo apt-get update && sudo apt-get install -y python3-tk python3-dev xclip xsel wl-clipboard

# Start Ollama service if not running
echo "Ensuring Ollama service is running..."
sudo systemctl start ollama || true

# Configure Ollama to listen on 0.0.0.0:11434
echo "Configuring Ollama service to listen on 0.0.0.0..."
SERVICE_DIR="/etc/systemd/system/ollama.service.d"
CONF_FILE="$SERVICE_DIR/override.conf"

sudo mkdir -p "$SERVICE_DIR"
cat <<EOF | sudo tee "$CONF_FILE" > /dev/null
[Service]
Environment="OLLAMA_HOST=0.0.0.0:11434"
EOF

echo "Reloading systemd daemon and restarting Ollama..."
sudo systemctl daemon-reload
sudo systemctl restart ollama

# Pull default model
echo "Pulling llama3.2 model..."
ollama pull llama3.2

echo "Ollama setup and configuration complete."
