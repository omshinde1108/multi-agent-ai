# 🚀 NEXUS AI — Complete GitHub Upload & Deployment Guide

Follow these steps **exactly** to get your project on GitHub and running.

---

## PART 1 — Push to GitHub

### Step 1: Create a GitHub Repository

1. Go to **https://github.com** and sign in (or create a free account)
2. Click the **"+"** in the top-right → **"New repository"**
3. Fill in:
   - **Repository name:** `multi-agent-ai`
   - **Description:** `Collaborative Multi-Agent AI System — 100% Free & Local`
   - **Visibility:** Public (required for free GitHub Pages)
   - ❌ Do NOT check "Add a README" (we already have one)
4. Click **"Create repository"**
5. Copy the repository URL — it looks like:
   `https://github.com/YOUR_USERNAME/multi-agent-ai.git`

---

### Step 2: Initialize Git in Your Project

Open a terminal in the `multi-agent-ai/` folder and run:

```bash
# Navigate to your project folder
cd multi-agent-ai

# Initialize git
git init

# Set main as default branch
git branch -M main

# Add all files
git add .

# Make the first commit
git commit -m "feat: initial commit — NEXUS AI multi-agent system"

# Link to your GitHub repo (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/multi-agent-ai.git

# Push to GitHub
git push -u origin main
```

✅ Your code is now on GitHub!

---

### Step 3: Verify the Upload

Go to `https://github.com/YOUR_USERNAME/multi-agent-ai`

You should see all these files and folders:
```
backend/       frontend/      scripts/       tests/
.github/       .env.example   .gitignore     README.md
requirements.txt
```

---

## PART 2 — Deploy Frontend to GitHub Pages (FREE)

### Step 4: Enable GitHub Pages

1. In your repository, click **"Settings"** (top tab)
2. Scroll down to **"Pages"** in the left sidebar
3. Under **"Source"**, select:
   - Branch: `main`
   - Folder: `/ (root)` → then change to `/frontend` if the option appears
   
   > If you can't select `/frontend`, use `/ (root)` and GitHub Pages will serve `index.html` from root. To fix this, move frontend files to root OR use the Actions workflow.

4. Click **"Save"**
5. Wait 2–3 minutes
6. Your frontend will be live at:
   ```
   https://YOUR_USERNAME.github.io/multi-agent-ai/
   ```

### Step 5: Auto-Deploy with GitHub Actions (Better Option)

The repo already includes `.github/workflows/deploy-pages.yml`.

To activate it:
1. Go to **Settings → Pages**
2. Under **Source**, select **"GitHub Actions"**
3. Every push to `main` with frontend changes will auto-deploy!

---

## PART 3 — Run the Backend Locally

The backend (FastAPI + Ollama) MUST run locally — it cannot run on GitHub Pages (which only serves static files).

### Step 6: Start the Backend on Your Machine

```bash
# Clone your own repo (if on a new machine)
git clone https://github.com/YOUR_USERNAME/multi-agent-ai.git
cd multi-agent-ai

# Run setup (first time only)
bash scripts/setup.sh

# Start the server
source venv/bin/activate
bash scripts/start.sh
```

The backend runs at: `http://localhost:8000`

---

## PART 4 — Connect Frontend to Your Backend

### Option A: Use Locally (Simplest)

Just open `http://localhost:8000` — the backend serves the frontend too!

### Option B: Use GitHub Pages Frontend with Local Backend

Edit `frontend/js/app.js` line 8:

```javascript
// Change this:
const API_BASE = window.location.hostname === '127.0.0.1' || ...

// To hardcode your local IP (for LAN access):
const API_BASE = 'http://YOUR_LOCAL_IP:8000';
```

### Option C: Expose Backend to Internet (ngrok — Free)

Use ngrok to create a temporary public URL for your local backend:

```bash
# Install ngrok (free account)
# https://ngrok.com/download

# Expose port 8000
ngrok http 8000
```

ngrok gives you a URL like `https://abc123.ngrok.io`.

Then update `frontend/js/app.js`:
```javascript
const API_BASE = 'https://abc123.ngrok.io';
```

Push the change → GitHub Pages auto-deploys → anyone can use your app!

---

## PART 5 — Future Updates

Every time you make changes:

```bash
# Stage changes
git add .

# Commit with a meaningful message
git commit -m "feat: add new agent / fix bug / improve UI"

# Push to GitHub
git push origin main
```

GitHub Actions will automatically:
- Run CI tests ✅
- Re-deploy the frontend to GitHub Pages ✅

---

## PART 6 — Keeping Your Repo Clean

```bash
# See what's changed
git status

# See commit history
git log --oneline

# Pull latest changes (if collaborating)
git pull origin main

# Create a feature branch (best practice)
git checkout -b feature/my-new-feature
git push origin feature/my-new-feature
# Then open a Pull Request on GitHub
```

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `git push` rejected | Run `git pull --rebase origin main` first |
| GitHub Pages shows 404 | Wait 5 min after enabling, check Settings → Pages |
| Backend won't start | Run `pip install -r requirements.txt` again |
| Ollama not reachable | Run `ollama serve` in a separate terminal |
| CORS error in browser | Make sure backend is running on port 8000 |
| Model not found | Run `ollama pull llama3` |

---

## Quick Reference Commands

```bash
# First time setup
bash scripts/setup.sh

# Start server
source venv/bin/activate && bash scripts/start.sh

# Test without browser
python scripts/test_cli.py "Your task here"

# Run unit tests
pytest tests/ -v

# Push to GitHub
git add . && git commit -m "update" && git push
```

---

*Your project is now version-controlled, tested, and deployed. 🎉*
