#!/bin/bash
# Sentri - macOS / Linux launcher

set -e

echo ""
echo "================================================"
echo "  Sentri v1.0.0"
echo "  AI-Powered Application Security Scanner"
echo "================================================"
echo ""

# ── Python check ──────────────────────────────────────────────────────────────
if ! command -v python3 &>/dev/null; then
    echo "[ERROR] Python 3 not found."
    echo "Install from: https://python.org/downloads"
    exit 1
fi

# ── Dependencies ──────────────────────────────────────────────────────────────
echo "Checking dependencies..."
python3 -c "import requests" 2>/dev/null || {
    echo "Installing: requests"
    pip3 install -r requirements.txt --quiet
}
echo "Dependencies OK."
echo ""

# ── LLM runtime check ─────────────────────────────────────────────────────────
if curl -s http://localhost:11434 >/dev/null 2>&1; then
    echo "LLM runtime detected on port 11434 - ready."
else
    echo "[WARNING] Local LLM runtime not detected on port 11434."
    echo ""
    echo "  Sentri needs a local LLM to review code."
    echo "  See SETUP_LLM.md for setup instructions."
    echo ""
    echo "  Starting anyway — you can set up the LLM and retry."
fi
echo ""

# ── Static analysis ───────────────────────────────────────────────────────────
if command -v semgrep &>/dev/null; then
    echo "Static analysis tool found - ready."
else
    echo "[INFO] Static analysis tool not found."
    echo "  To enable: pip3 install semgrep"
fi
echo ""

# ── Launch ────────────────────────────────────────────────────────────────────
echo "Starting Sentri..."
echo "Browser will open at http://localhost:7788"
echo "Press Ctrl+C to stop."
echo "================================================"
echo ""

cd "$(dirname "$0")"
python3 server.py
