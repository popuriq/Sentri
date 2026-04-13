# Contributing to Sentri

All contributions are welcome — bug fixes, new features, docs, or tests.

## Getting Started

```bash
git clone https://github.com/yourusername/sentri.git
cd sentri
pip install -r requirements.txt
python3 server.py
```

Open http://localhost:7788 in your browser.

## Project Structure

```
sentri/
├── server.py       — All backend logic lives here
├── ui.html         — The full dashboard (single file, no build step)
├── requirements.txt
├── START.bat       — Windows launcher
├── start.sh        — macOS / Linux launcher
├── SETUP_LLM.md   — LLM setup guide
└── docs/           — Screenshots
```

## Pull Request Guidelines

- One concern per PR
- Test on a real project folder before submitting
- Keep the UI as a single self-contained HTML file — no build tools
- Do not add new Python dependencies without a strong reason
- Do not add vendor or product names to user-facing strings

## Good Areas to Contribute

- Improve the security checks in the system prompt in `server.py`
- Add support for more file extensions in `SOURCE_EXTENSIONS`
- Docker / docker-compose support
- Improve accuracy or reduce false positives for specific languages
- UI improvements in `ui.html`
- Additional documentation or usage examples in `docs/`

## Reporting Bugs

Open a GitHub issue with:
- What you were doing
- What happened
- What you expected to happen
- Your OS, Python version, and model name
