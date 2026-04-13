# Setting Up Your Local LLM

Sentri uses a **local AI model** running on your own machine to review code.
No account, no API key, no subscription, no data sent anywhere.

This guide walks you through the full setup from scratch.

---

## What You Need

1. A free tool called **Ollama** — it runs AI models locally on your computer
2. A code-focused AI model downloaded through Ollama
3. Enough RAM (see table below)

| Your RAM | Recommended Model | Download Size |
|---|---|---|
| 8 GB | `qwen2.5-coder:7b` | ~4.7 GB |
| 16 GB | `qwen2.5-coder:14b` | ~9 GB |
| 32 GB+ | `qwen2.5-coder:32b` | ~20 GB |

> **Not sure how much RAM you have?**  
> Windows: Task Manager → Performance → Memory  
> macOS: Apple menu → About This Mac → Memory  
> Linux: `free -h` in terminal

---

## Step 1 — Install Ollama

Ollama is the engine that runs AI models locally. Think of it like a player app — you install it once, then download models into it.

| Platform | Instructions |
|---|---|
| **Windows** | Go to [ollama.com/download](https://ollama.com/download) → click **Download for Windows** → run the installer |
| **macOS** | Go to [ollama.com/download](https://ollama.com/download) → click **Download for Mac** → open the `.zip`, drag Ollama to Applications |
| **Linux** | Run in terminal: `curl -fsSL https://ollama.com/install.sh \| sh` |

After installing, Ollama runs quietly in the background. You will see its icon in your system tray (Windows) or menu bar (macOS).

---

## Step 2 — Download a Model

Open a **terminal** (or Command Prompt on Windows) and run:

```bash
ollama pull qwen2.5-coder:7b
```

This downloads the model to your computer. It is a one-time download (~4.7 GB).
After that it is cached — you do not need to download it again.

**To check the download worked:**
```bash
ollama list
```
You should see `qwen2.5-coder:7b` in the list.

---

## Step 3 — Make Sure Ollama Is Running

Ollama usually starts automatically when you log in. To verify:

Open your browser and go to: **http://localhost:11434**

If you see `Ollama is running` — you are ready.

If the page does not load, start Ollama manually:

- **Windows / macOS:** Open the Ollama application from your Applications or Start menu
- **Linux:** Run `ollama serve` in a terminal

---

## Step 4 — Run Sentri

Now start Sentri — see the main [README](README.md) for instructions.

When Sentri opens in your browser, you should see the **AI engine** status badge turn green in the top right corner. That confirms it found your local LLM.

---

## Choosing a Different Model

You can use any code-focused model available in Ollama.
Browse available models at [ollama.com/library](https://ollama.com/library).

Some good options for security review:

| Model | Command | RAM | Notes |
|---|---|---|---|
| qwen2.5-coder:7b | `ollama pull qwen2.5-coder:7b` | 8 GB | Best balance of speed and quality |
| qwen2.5-coder:14b | `ollama pull qwen2.5-coder:14b` | 16 GB | Better accuracy, slower |
| codellama:7b | `ollama pull codellama:7b` | 8 GB | Alternative option |
| deepseek-coder:6.7b | `ollama pull deepseek-coder:6.7b` | 8 GB | Alternative option |
| llama3.2:3b | `ollama pull llama3.2:3b` | 4 GB | Fast but less accurate |

Once downloaded, the model appears in the dropdown inside Sentri automatically.

---

## Troubleshooting

**The AI engine badge is red / "offline"**
- Make sure Ollama is running (open the Ollama app or run `ollama serve`)
- Check http://localhost:11434 loads in your browser
- Restart Sentri after starting Ollama

**`ollama pull` is very slow**
- This is a large file — a 7B model is ~4.7 GB. Normal on slower connections.
- The download resumes if interrupted — just run the command again.

**I don't have enough RAM**
- Try `llama3.2:3b` — it only needs ~4 GB RAM
- Results will be less accurate but still useful

**"model not found" error in Sentri**
- The model name in the dropdown must exactly match what you downloaded
- Run `ollama list` to see downloaded models and copy the name exactly

**I want to remove a model**
- `ollama rm qwen2.5-coder:7b` — frees up disk space

---

## Frequently Asked Questions

**Does the AI see my code?**
No external service sees your code. It goes from Sentri → Ollama, both running on your own machine. Nothing leaves your computer.

**Do I need a GPU?**
No. Ollama runs on CPU only. A GPU makes it faster, but it is not required.

**Can I use a different LLM runtime?**
Yes. Any runtime that exposes an Ollama-compatible `/api/generate` endpoint on `localhost:11434` will work. Change `LLM_API_URL` in `server.py` if your runtime uses a different port.

**Does Ollama cost anything?**
No. Ollama is free and open source. The models are also free.
