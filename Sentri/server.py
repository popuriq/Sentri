#!/usr/bin/env python3
"""
Sentri - AI-Powered Application Security Scanner
Scans source code for security vulnerabilities using a local LLM runtime.
100% local — no data leaves your machine.
"""

import os
import json
import threading
import queue
import subprocess
import requests
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
import webbrowser

# ── Configuration ─────────────────────────────────────────────────────────────
# Address of your local LLM runtime (Ollama-compatible /api/generate endpoint)
LLM_API_URL   = "http://localhost:11434"
SERVER_PORT   = 7788
MAX_FILE_KB   = 150
VERSION       = "1.0.0"
DEFAULT_MODEL = "qwen2.5-coder:7b"

# All source file extensions Sentri will review
SOURCE_EXTENSIONS = {
    # Apex / Salesforce platform
    ".cls", ".trigger", ".apex", ".soql", ".page", ".component",
    # Web
    ".js", ".ts", ".jsx", ".tsx", ".html", ".vue", ".svelte",
    # Backend
    ".py", ".java", ".kt", ".go", ".rb", ".php", ".cs", ".cpp", ".c",
    # Config & data (secrets, misconfigs)
    ".xml", ".json", ".yaml", ".yml", ".env", ".properties", ".toml",
    # Shell
    ".sh", ".bash", ".ps1",
}

SKIP_DIRS = {
    "node_modules", ".git", "__pycache__", "dist", "build",
    "coverage", ".nyc_output", "vendor", "target", ".gradle",
    ".sfdx", "staticresources", ".venv", "venv", "env",
    ".idea", ".vscode", "bin", "obj",
}

# ── Security Review Prompt ────────────────────────────────────────────────────
SYSTEM_PROMPT = """You are an application security (AppSec) expert performing automated security code review.

Analyse the provided source code file thoroughly for security vulnerabilities.

Check for ALL of the following, adapting to the language and framework in the file:

INJECTION & INPUT HANDLING
- SQL / NoSQL / SOQL / command injection via unsanitised user input
- Cross-site scripting (XSS) — reflected, stored, DOM-based
- Server-side template injection (SSTI)
- XML / JSON injection, XXE (XML External Entity)
- Path traversal and directory traversal
- LDAP injection, XPath injection

AUTHENTICATION & AUTHORISATION
- Missing or bypassable authentication checks on endpoints
- Broken access control — horizontal or vertical privilege escalation
- Insecure direct object references (IDOR)
- JWT / session token weaknesses
- OAuth / SSO misconfigurations
- Missing permission or ownership checks before data access
- Apex / Salesforce platform: FLS / CRUD bypass, insecure sharing model

SECRETS & SENSITIVE DATA
- Hardcoded passwords, API keys, tokens, certificates, or secrets
- Sensitive data written to logs or debug output
- Unencrypted storage of sensitive data
- Weak cryptography — MD5, SHA1, DES, ECB mode, hardcoded IV

NETWORK & API SECURITY
- Exposed endpoints with no authentication or rate limiting
- SSRF (Server-Side Request Forgery)
- Open redirects
- CORS misconfiguration
- Insecure cookie attributes (missing Secure, HttpOnly, SameSite)
- Missing CSRF protection

CODE QUALITY RISKS
- Unsafe deserialisation of untrusted input
- Use of dangerous functions — eval(), exec(), system(), pickle.loads()
- Resource exhaustion — DML / DB queries inside loops, unbounded loops
- Race conditions and TOCTOU (time-of-check-time-of-use) issues
- Error messages that leak stack traces or internal details

DEPENDENCY & CONFIGURATION RISKS
- Obvious outdated or known-vulnerable library versions referenced in code
- Overly permissive file permissions or misconfigured security headers
- Debug mode or verbose error reporting left enabled

For EACH vulnerability found respond in EXACTLY this format — no extra text:

FINDING: [Short descriptive title]
SEVERITY: [CRITICAL / HIGH / MEDIUM / LOW]
LINE: [line number or N/A]
CWE: [e.g. CWE-89, or N/A]
ISSUE: [Clear explanation of the vulnerability and its real-world impact]
FIX: [Concrete remediation — a working code example or specific actionable steps]
---

Rules:
- Only report genuine security vulnerabilities, not style or performance issues
- Provide exact line numbers where possible
- FIX must be concrete, not vague (e.g. show corrected code, not just "sanitise the input")
- If the file has no security issues, respond with exactly: CLEAN: No security vulnerabilities found.
- Do not add any text, preamble, or commentary outside the structured format"""

# ── Globals ───────────────────────────────────────────────────────────────────
scan_queue   = queue.Queue()
scan_running = False

# ── File Walker ───────────────────────────────────────────────────────────────
def collect_files(folder):
    files = []
    for root, dirs, filenames in os.walk(folder):
        dirs[:] = [d for d in dirs
                   if d not in SKIP_DIRS and not d.startswith('.')]
        for fname in filenames:
            ext = os.path.splitext(fname)[1].lower()
            if ext in SOURCE_EXTENSIONS:
                fpath = os.path.join(root, fname)
                try:
                    size_kb = round(os.path.getsize(fpath) / 1024, 1)
                    files.append((fpath, size_kb))
                except OSError:
                    pass
    files.sort(key=lambda x: x[1])   # smallest first → quicker early results
    return files

# ── Static Analysis ───────────────────────────────────────────────────────────
def static_available():
    try:
        return subprocess.run(
            ["semgrep", "--version"],
            capture_output=True, timeout=5
        ).returncode == 0
    except Exception:
        return False

def run_static(folder):
    try:
        result = subprocess.run(
            ["semgrep", "--config", "auto", "--json", "--quiet", folder],
            capture_output=True, text=True, timeout=600
        )
        data = json.loads(result.stdout or "{}")
        findings = []
        for r in data.get("results", []):
            findings.append({
                "tool":     "static",
                "file":     os.path.relpath(r["path"], folder),
                "rule":     r["check_id"],
                "message":  r["extra"].get("message", ""),
                "severity": r["extra"].get("severity", "WARNING").upper(),
                "line":     r["start"]["line"]
            })
        return findings, None
    except FileNotFoundError:
        return [], "not_installed"
    except subprocess.TimeoutExpired:
        return [], "timeout"
    except Exception as e:
        return [], str(e)

# ── LLM Review ────────────────────────────────────────────────────────────────
def review_file(filepath, code, model):
    lang = os.path.splitext(filepath)[1].lstrip('.') or 'unknown'
    prompt = (
        f"Language/extension: {lang}\n"
        f"File: {os.path.basename(filepath)}\n\n"
        f"```{lang}\n{code[:10000]}\n```\n\n"
        "Review this file for security vulnerabilities."
    )
    try:
        resp = requests.post(
            f"{LLM_API_URL}/api/generate",
            json={
                "model":   model,
                "system":  SYSTEM_PROMPT,
                "prompt":  prompt,
                "stream":  False,
                "options": {"temperature": 0.1, "num_predict": 2048}
            },
            timeout=180
        )
        if resp.ok:
            return resp.json().get("response", "").strip(), None
        return None, f"HTTP {resp.status_code}"
    except requests.exceptions.Timeout:
        return None, "Request timed out"
    except Exception as e:
        return None, str(e)

# ── Parse LLM Output ──────────────────────────────────────────────────────────
def parse_findings(text, filepath, folder):
    import re
    if not text or text.strip().upper().startswith("CLEAN:"):
        return []
    findings = []
    for block in text.split("---"):
        block = block.strip()
        if not block:
            continue
        def get(key):
            m = re.search(
                rf"^{key}:\s*(.+?)(?=\n[A-Z]+:|$)",
                block, re.M | re.S
            )
            return m.group(1).strip() if m else ""
        title    = get("FINDING")
        severity = get("SEVERITY").upper()
        line     = get("LINE")
        cwe      = get("CWE")
        issue    = get("ISSUE")
        fix      = get("FIX")
        if not (title or issue):
            continue
        if severity not in ("CRITICAL", "HIGH", "MEDIUM", "LOW"):
            severity = "MEDIUM"
        findings.append({
            "tool":     "llm",
            "file":     os.path.relpath(filepath, folder),
            "title":    title,
            "severity": severity,
            "line":     line if line and line != "N/A" else None,
            "cwe":      cwe  if cwe  and cwe  != "N/A" else None,
            "issue":    issue,
            "fix":      fix
        })
    return findings

# ── Scanner Thread ────────────────────────────────────────────────────────────
def run_scan(folder, model, use_static):
    global scan_running

    def emit(event, data):
        scan_queue.put({"event": event, "data": data})

    emit("start", {"folder": folder, "model": model, "static": use_static})

    # Verify LLM runtime
    try:
        r = requests.get(f"{LLM_API_URL}/api/tags", timeout=4)
        if not r.ok:
            raise ConnectionError()
    except Exception:
        emit("error", {
            "message": (
                "Cannot reach the local LLM runtime on port 11434.\n\n"
                "Make sure your LLM runtime is running before starting a scan.\n\n"
                "See SETUP_LLM.md in this project for setup instructions."
            )
        })
        scan_running = False
        return

    # Static analysis
    static_findings = []
    if use_static:
        emit("status", {"message": "Running static analysis first pass..."})
        static_findings, err = run_static(folder)
        if err == "not_installed":
            emit("status", {"message": "Static analysis tool not found — skipping."})
        elif err:
            emit("status", {"message": f"Static analysis error: {err} — continuing with AI."})
        else:
            emit("static_done", {
                "count": len(static_findings),
                "findings": static_findings
            })

    # Collect files
    emit("status", {"message": "Collecting source files..."})
    all_files = collect_files(folder)

    if not all_files:
        emit("error", {
            "message": (
                f"No source files found in:\n{folder}\n\n"
                f"Supported extensions: {', '.join(sorted(SOURCE_EXTENSIONS))}\n\n"
                "Check that this path is your project root."
            )
        })
        scan_running = False
        return

    emit("files_found", {"count": len(all_files)})

    total, skipped = len(all_files), 0
    all_llm = []

    for idx, (fpath, size_kb) in enumerate(all_files):
        if not scan_running:
            emit("status", {"message": "Scan stopped."})
            break

        rel = os.path.relpath(fpath, folder)
        emit("progress", {
            "current": idx + 1,
            "total":   total,
            "file":    rel,
            "size_kb": size_kb,
            "pct":     round((idx / total) * 100)
        })

        if size_kb > MAX_FILE_KB:
            emit("skipped", {
                "file": rel,
                "reason": f"File too large ({size_kb:.0f} KB > {MAX_FILE_KB} KB limit)"
            })
            skipped += 1
            continue

        try:
            with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
                code = f.read()
        except Exception as e:
            emit("skipped", {"file": rel, "reason": str(e)})
            skipped += 1
            continue

        if len(code.strip()) < 10:
            continue

        result_text, err = review_file(fpath, code, model)
        if err:
            emit("file_result", {
                "file": rel, "status": "error",
                "findings": [], "error": err
            })
            continue

        findings = parse_findings(result_text, fpath, folder)
        all_llm.extend(findings)
        emit("file_result", {
            "file":     rel,
            "status":   "issues" if findings else "clean",
            "findings": findings
        })

    counts = {s: sum(1 for f in all_llm if f["severity"] == s)
              for s in ("CRITICAL", "HIGH", "MEDIUM", "LOW")}

    emit("done", {
        "total_files":     total,
        "scanned":         total - skipped,
        "skipped":         skipped,
        "llm_findings":    len(all_llm),
        "static_findings": len(static_findings),
        "total_findings":  len(all_llm) + len(static_findings),
        "counts":          counts
    })
    scan_running = False

# ── HTTP Handler ──────────────────────────────────────────────────────────────
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin",  "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200); self._cors(); self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        base = os.path.dirname(os.path.abspath(__file__))

        if path == "/":
            # First-run check: if LLM is reachable and has models → go straight to dashboard
            # Otherwise serve the setup wizard
            try:
                r = requests.get(f"{LLM_API_URL}/api/tags", timeout=2)
                models = r.json().get("models", []) if r.ok else []
                ready = len(models) > 0
            except Exception:
                ready = False

            # Allow forcing setup page via ?setup=1
            target = "ui.html" if ready else "setup.html"
            ui = os.path.join(base, target)
            try:
                body = open(ui, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._cors(); self.end_headers()
                self.wfile.write(body)
            except FileNotFoundError:
                self.send_response(404); self.end_headers()
                self.wfile.write(f"{target} missing".encode())

        elif path == "/setup":
            # Always serve setup wizard (for the "Setup" button in dashboard)
            ui = os.path.join(base, "setup.html")
            try:
                body = open(ui, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._cors(); self.end_headers()
                self.wfile.write(body)
            except FileNotFoundError:
                self.send_response(404); self.end_headers()

        elif path == "/dashboard":
            # Always serve main dashboard
            ui = os.path.join(base, "ui.html")
            try:
                body = open(ui, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self._cors(); self.end_headers()
                self.wfile.write(body)
            except FileNotFoundError:
                self.send_response(404); self.end_headers()

        elif path == "/status":
            try:
                r      = requests.get(f"{LLM_API_URL}/api/tags", timeout=3)
                models = [m["name"] for m in r.json().get("models", [])]
                self._json({
                    "llm":     True,
                    "models":  models,
                    "static":  static_available(),
                    "version": VERSION
                })
            except Exception:
                self._json({
                    "llm": False, "models": [],
                    "static": False, "version": VERSION
                })

        elif path == "/stream":
            self.send_response(200)
            self.send_header("Content-Type",      "text/event-stream")
            self.send_header("Cache-Control",     "no-cache")
            self.send_header("X-Accel-Buffering", "no")
            self._cors(); self.end_headers()
            try:
                while True:
                    try:
                        item = scan_queue.get(timeout=1)
                        self.wfile.write(
                            f"data: {json.dumps(item)}\n\n".encode()
                        )
                        self.wfile.flush()
                        if item["event"] in ("done", "error"):
                            break
                    except queue.Empty:
                        self.wfile.write(b": ping\n\n")
                        self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass

        elif path == "/stop":
            global scan_running
            scan_running = False
            self._json({"ok": True})

        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        global scan_running
        if urlparse(self.path).path != "/scan":
            self.send_response(404); self.end_headers(); return

        length     = int(self.headers.get("Content-Length", 0))
        body       = json.loads(self.rfile.read(length))
        folder     = body.get("folder", "").strip()
        model      = body.get("model", DEFAULT_MODEL)
        use_static = body.get("static", False)

        if not folder:
            self._json({"error": "No folder path provided."}, 400); return
        if not os.path.isdir(folder):
            self._json({"error": f"Folder not found:\n{folder}"}, 400); return
        if scan_running:
            self._json({"error": "A scan is already running."}, 400); return

        while not scan_queue.empty():
            try: scan_queue.get_nowait()
            except: break

        scan_running = True
        threading.Thread(
            target=run_scan,
            args=(folder, model, use_static),
            daemon=True
        ).start()
        self._json({"ok": True})

    def _json(self, data, code=200):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self._cors(); self.end_headers()
        self.wfile.write(body)

# ── Entry Point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print(f"""
╔══════════════════════════════════════════╗
║  Sentri v{VERSION} — AppSec Scanner          ║
╠══════════════════════════════════════════╣
║  Dashboard  →  http://localhost:{SERVER_PORT}  ║
║  Press Ctrl+C to stop                    ║
╚══════════════════════════════════════════╝
""")
    server = HTTPServer(("localhost", SERVER_PORT), Handler)
    threading.Timer(
        1.2, lambda: webbrowser.open(f"http://localhost:{SERVER_PORT}")
    ).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
