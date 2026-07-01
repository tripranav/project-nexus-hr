# 🚀 DEPLOY — Put Project Nexus online (always-on, PC can be OFF)

This guide gets you a **public URL** like
`https://project-nexus-hr-copilot.onrender.com` that your management can open
from any device, anytime — **your PC does not need to be running.**

We'll use **Render** (free tier). Total time: ~10 minutes. No credit card needed
for the free plan.

---

## What you need
- A free **GitHub** account → https://github.com/signup
- A free **Render** account → https://render.com  (sign up *with* your GitHub — easiest)
- Git installed on this PC → https://git-scm.com/download/win  (check with `git --version`)

The deploy files are already in this folder: `Procfile`, `render.yaml`,
`requirements.txt` (with `gunicorn`), and `.gitignore`. You don't need to edit them.

---

## Step 1 — Put the project on GitHub

Open PowerShell in `D:\Project Edge` and run:

```powershell
git init
git add .
git commit -m "Project Nexus HR Copilot POC"
```

Then create an **empty** repo on GitHub (name it e.g. `project-nexus-hr`),
**do not** add a README, and copy the two commands GitHub shows you under
"…or push an existing repository". They look like:

```powershell
git remote add origin https://github.com/<your-username>/project-nexus-hr.git
git branch -M main
git push -u origin main
```

> 💡 Make the GitHub repo **Private** if you don't want the (dummy) HR text public.
> Render can still deploy from a private repo.

---

## Step 2 — Deploy on Render (one click via the Blueprint)

1. Go to **https://dashboard.render.com** → **New +** → **Blueprint**.
2. Click **Connect** next to your `project-nexus-hr` GitHub repo.
3. Render reads `render.yaml` automatically and shows the service
   **project-nexus-hr-copilot**. Click **Apply**.
4. Wait ~2–4 minutes while it builds (installs Flask + gunicorn) and starts.
5. When the status turns **Live**, click the URL at the top —
   `https://project-nexus-hr-copilot.onrender.com`.

**That URL is what you share with management.** ✅ It works with your PC off.

---

## Alternative: deploy without the Blueprint (manual)
If you skip `render.yaml`: **New +** → **Web Service** → pick the repo, then set
- **Runtime:** Python 3
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app --bind 0.0.0.0:$PORT`

Everything else can stay default. Click **Create Web Service**.

---

## Good to know

- **Free-tier "cold start":** After ~15 min of no traffic, the free service sleeps
  and the **first** visit takes ~30–50 seconds to wake up. After that it's instant.
  👉 For a live management demo, open the link yourself 1 minute early to "warm it up."
  (Upgrading to Render's cheapest paid tier removes sleeping if you need it always-instant.)
- **Updating content:** Change any file (e.g. a knowledge_base `.txt`), then
  `git add . && git commit -m "update" && git push`. Render auto-redeploys in ~2 min.
- **No login yet:** The app is public and has no password. That's fine for this POC
  (all data is dummy). If you later add **real** HR data, tell me and I'll add
  authentication before you share it.

---

## Other hosts (same files work)
The `Procfile` + `requirements.txt` also work on **Railway** (railway.app) and
**Heroku** with no changes — pick whichever your workplace prefers. Render is the
simplest free option, so start there.

---

### TL;DR
1. `git init / add / commit / push` to a GitHub repo
2. Render → New → Blueprint → connect repo → Apply
3. Share the `…onrender.com` link. PC can be off. 🎉
