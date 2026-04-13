# How to Publish Sentri on GitHub

This guide walks you through publishing Sentri as a public open-source project from scratch. No experience needed.

---

## Before You Start

You need two things installed on your computer:

**Git** — download from [git-scm.com/downloads](https://git-scm.com/downloads) and install with default settings.

**A GitHub account** — sign up free at [github.com](https://github.com).

---

## Step 1 — Create the repository on GitHub

1. Log into [github.com](https://github.com)
2. Click the **+** icon in the top right corner
3. Click **New repository**
4. Fill in:
   - **Repository name:** `sentri`
   - **Description:** `AI-powered application security scanner — runs 100% locally`
   - **Visibility:** Public
5. Leave everything else unchecked — do NOT tick "Add a README file"
6. Click **Create repository**

GitHub will show you an empty repository page. Keep this tab open.

---

## Step 2 — Add a Personal Access Token (your GitHub password for Git)

GitHub no longer accepts your account password for pushing code. You need a token.

1. Click your **profile picture** → **Settings**
2. Scroll down to **Developer settings** (bottom of left sidebar)
3. Click **Personal access tokens** → **Tokens (classic)**
4. Click **Generate new token** → **Generate new token (classic)**
5. Give it a name like `sentri-publish`
6. Set expiration to **No expiration** (or 90 days)
7. Tick the **repo** checkbox
8. Click **Generate token**
9. **Copy the token immediately** — you won't see it again

Save it somewhere safe (like a notes app). You'll need it in the next step.

---

## Step 3 — Open a terminal

**Windows:** Search for **Command Prompt** in the Start menu and open it

**macOS:** Open **Terminal** from Applications → Utilities

**Linux:** Open your terminal application

---

## Step 4 — Navigate to the Sentri folder

Type this command and press Enter (replace the path with where you unzipped Sentri):

```
cd C:\Users\YourName\Downloads\Sentri
```

On macOS/Linux:
```
cd ~/Downloads/Sentri
```

---

## Step 5 — Set up Git and push to GitHub

Run these commands one at a time. Press Enter after each one.

```bash
git init
```

```bash
git add .
```

```bash
git commit -m "Initial release v1.0.0"
```

```bash
git branch -M main
```

```bash
git remote add origin https://github.com/YOURUSERNAME/sentri.git
```

Replace `YOURUSERNAME` with your actual GitHub username.

```bash
git push -u origin main
```

When it asks for your username — type your GitHub username.
When it asks for your password — paste the Personal Access Token you copied in Step 2.

---

## Step 6 — Check it worked

Go to `https://github.com/YOURUSERNAME/sentri` in your browser.

You should see all your files and the README displayed on the page.

---

## Step 7 — Make your repository look professional

**Add topics so people can find it:**

1. On your repository page, click the **gear icon ⚙** next to "About" on the right side
2. In the **Topics** field add:
   - `security`
   - `appsec`
   - `code-review`
   - `local-llm`
   - `developer-tools`
   - `static-analysis`
3. Click **Save changes**

**Add a website URL** (optional):
- In the same About panel, add `http://localhost:7788` or leave blank

---

## Step 8 — Add a screenshot

This makes your README look great on GitHub.

1. Run Sentri and scan a project
2. Take a full screenshot of the dashboard
3. Save the file as `screenshot.png`
4. Copy it into the `docs/` folder inside your Sentri project
5. Run these commands:

```bash
git add docs/screenshot.png
git commit -m "Add dashboard screenshot"
git push
```

---

## Step 9 — Create a Release

Releases let people download Sentri as a zip file without needing Git.

1. On your repository page, click **Releases** in the right sidebar
2. Click **Draft a new release**
3. Click **Choose a tag** → type `v1.0.0` → click **Create new tag**
4. Set **Release title** to `v1.0.0 — Initial Release`
5. In the description box, paste:

```
## Sentri v1.0.0 — Initial Release

AI-powered application security scanner that runs 100% locally.

### What's included
- Visual setup wizard — no terminal needed for setup
- File-by-file AI security review
- Support for 30+ file extensions across all major languages
- Live streaming dashboard
- One-click HTML report export
- Windows, macOS, and Linux support

### How to get started
Download the zip below, unzip it, and double-click START.bat (Windows) or run start.sh (macOS/Linux).
```

6. Under **Assets**, click **Attach binaries** and upload `Sentri-v1.0.0.zip`
7. Click **Publish release**

---

## Step 10 — Share it

Your project is now live at:

```
https://github.com/YOURUSERNAME/sentri
```

Share this link anywhere:
- Reddit (r/netsec, r/programming, r/Python, r/appsec)
- LinkedIn
- Dev.to
- AppSec Slack communities
- Twitter / X
- Hacker News (Show HN post)

---

## Making Updates Later

Whenever you change files and want to update GitHub:

```bash
git add .
git commit -m "Describe what you changed"
git push
```

For a new version release, update `CHANGELOG.md` first, then follow Step 9 again with a new tag like `v1.1.0`.

---

## Common Problems

**"git is not recognised as a command"**
Git is not installed. Download from [git-scm.com/downloads](https://git-scm.com/downloads) and restart your terminal.

**"Authentication failed"**
Your Personal Access Token is wrong. Go back to Step 2 and generate a new one.

**"Repository not found"**
Check you used the right username in the remote URL. Run:
```bash
git remote set-url origin https://github.com/YOURUSERNAME/sentri.git
```

**"Everything is already up to date"**
You have no new changes to push. Make a change to a file first.
