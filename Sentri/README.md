# 🛡 Sentri

> AI-powered application security scanner for any codebase.  
> Runs **100% locally** — no API keys, no cloud, your code never leaves your machine.

![License: Unlicense](https://img.shields.io/badge/license-Unlicense-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-green.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)
![Status](https://img.shields.io/badge/status-active-brightgreen.svg)

---

Sentri walks your source code file by file using a locally running AI model and identifies security vulnerabilities across a wide range of languages and frameworks. A guided setup wizard gets you running with no terminal knowledge required. Findings stream into a clean dashboard in real time. When done, export a shareable HTML report in one click.

---

## Screenshot

![Sentri Dashboard](docs/screenshot.png)

---

## Features

- **Visual setup wizard** — guided install, no terminal required for setup
- **100% local** — your code is never sent anywhere outside your machine
- **Any language** — Python, Java, JS, TS, Go, Ruby, PHP, C#, Apex, and more
- **Live dashboard** — findings appear in real time as each file is reviewed
- **Static analysis integration** — optional fast first-pass scan
- **CWE mapping** — every finding mapped to a Common Weakness Enumeration ID
- **Exportable report** — one-click shareable HTML report

---

## Supported Languages

Apex · LWC · Triggers · Visualforce · JavaScript · TypeScript · Python · Java · Kotlin · Go · Ruby · PHP · C# · C/C++ · Vue · Svelte · Shell · YAML · JSON · XML · `.env` files · and more

---

## What It Checks

| Category | Examples |
|---|---|
| **Injection** | SQL, SOQL, NoSQL, command, LDAP, template injection |
| **XSS** | Reflected, stored, DOM-based |
| **Access Control** | Missing auth, IDOR, privilege escalation, FLS/CRUD bypass |
| **Secrets** | Hardcoded passwords, API keys, tokens, certificates |
| **Cryptography** | MD5/SHA1/DES, hardcoded IVs, ECB mode |
| **API Security** | Exposed endpoints, CORS, missing rate limiting |
| **Server-side** | SSRF, XXE, path traversal, unsafe deserialisation |
| **Session** | Insecure cookies, JWT weaknesses, CSRF |
| **Code risks** | eval/exec, DML in loops, race conditions, info leakage |
| **Config** | Debug mode on, overly permissive settings |

---

## Requirements

| Requirement | Notes |
|---|---|
| **Python 3.8+** | [python.org/downloads](https://python.org/downloads) — tick "Add to PATH" on Windows |
| **A local LLM runtime** | Free — the setup wizard walks you through it step by step |
| **Static analysis CLI** *(optional)* | Enables a fast rule-based first-pass scan |

---

## Quick Start

### 1 — Install Python

Download from [python.org/downloads](https://python.org/downloads).
On Windows, tick **"Add Python to PATH"** during install.

### 2 — Get Sentri

```bash
git clone https://github.com/YOURUSERNAME/sentri.git
cd sentri
```

Or download the zip from the [Releases](../../releases) page and unzip it.

### 3 — Install dependency

```bash
pip install -r requirements.txt
```

### 4 — Run

**Windows** — double-click `START.bat`

**macOS / Linux:**
```bash
chmod +x start.sh && ./start.sh
```

**Or directly:**
```bash
python3 server.py
```

Your browser opens at **http://localhost:7788** automatically.

### 5 — Follow the setup wizard

On first run the setup wizard opens and guides you through installing the AI model — no terminal needed. Takes about 10 minutes. Every future run skips straight to the dashboard.

---

## How to Use

1. Enter your project folder path
2. Select your AI model from the dropdown
3. Optionally enable **Static analysis pass**
4. Click **Start Scan**
5. Watch findings stream in file by file
6. Click any finding to expand the issue and recommended fix
7. Click **Export Report** when done

---

## How It Works

```
Your Project Folder
        │
        ▼
[ File Walker ]
Collects all source files — skips node_modules, .git, dist, venv etc.
        │
        ▼  (optional)
[ Static Analysis Pass ]
Fast rule-based scan — results appear in their own tab
        │
        ▼
[ File-by-File AI Review ]
Each file sent to local LLM with a detailed AppSec system prompt
Understands context, logic, and multi-line vulnerability patterns
        │
        ▼
[ Structured Parser ]
Extracts: severity · line number · CWE ID · issue · fix
        │
        ▼
[ Live Dashboard ]
Streams via Server-Sent Events — findings appear instantly
        │
        ▼
[ HTML Report ]
One-click export — self-contained, works offline, shareable
```

---

## Project Structure

```
sentri/
├── server.py            — Python backend (scanner, LLM calls, SSE)
├── ui.html              — Main dashboard UI
├── setup.html           — Visual setup wizard (auto-shown on first run)
├── requirements.txt     — Python dependency
├── START.bat            — Windows launcher
├── start.sh             — macOS / Linux launcher
├── SETUP_LLM.md        — LLM setup reference guide
├── CONTRIBUTING.md      — Contribution guide
├── CHANGELOG.md         — Version history
├── LICENSE              — Public domain (Unlicense)
└── docs/                — Screenshots and assets
```

---

## Configuration

Edit the top of `server.py`:

```python
LLM_API_URL   = "http://localhost:11434"  # LLM runtime address
SERVER_PORT   = 7788                      # Dashboard port
MAX_FILE_KB   = 150                       # Skip files larger than this
DEFAULT_MODEL = "qwen2.5-coder:7b"       # Default model
```

---

## Troubleshooting

**"AI engine offline"** — Start your LLM runtime. See [SETUP_LLM.md](SETUP_LLM.md) or click **Setup** in the dashboard.

**"No source files found"** — Point Sentri at your project root folder, not a subfolder.

**Scan is slow** — Expected. Each file goes through an AI model. Use a smaller model for speed.

**Static analysis unavailable** — Run `pip install semgrep` then restart Sentri.

**Port 7788 already in use** — Change `SERVER_PORT` in `server.py`.

---

## Privacy

- No telemetry, no tracking, no analytics of any kind
- No internet required after initial model download
- Your code is sent only to `localhost` — never to any external service
- The dashboard runs on `localhost:7788` — not accessible over the network

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). All contributions welcome — bug fixes, new checks, language support, UI improvements.

---

## License

Public domain — [Unlicense](LICENSE). No attribution required. Use freely for any purpose.

---

*Not affiliated with or endorsed by any platform, tool, or vendor.*
