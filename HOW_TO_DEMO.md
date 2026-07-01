# 🎬 HOW TO DEMO — Project Nexus (HR Copilot)

A presenter runbook for showcasing the **M365 Copilot HR Agent** proof-of-concept.
This local simulation mimics how an employee interacts with the agent inside
**Microsoft Teams**, with grounded answers and Copilot-style source citations.

---

## 0. Setup (do this before the audience arrives)

```powershell
# From the project root:  D:\Project Edge
pip install -r requirements.txt
python app.py
```

Then open **http://127.0.0.1:5000** in your browser and press **F11** for
full-screen so it reads as a real Teams window.

> ✅ **Pre-flight check:** Confirm the left sidebar shows **Project Nexus (HR Copilot)**
> pinned under **📌 Apps**, and the green **● Grounded** badge is visible top-right.

---

## 1. The 30-second opening pitch (say this)

> "This is **Project Nexus**, an HR Copilot agent that lives inside Microsoft Teams.
> In production it's built with Copilot Studio and grounded on our SharePoint HR
> library via Microsoft Graph. What you're seeing is a faithful local simulation of
> that experience — same conversation flow, same grounded answers, same citations.
> Watch how every answer cites the exact source document it came from."

---

## 2. The demo script — type these in order

Type each question into the composer and press **Enter**. Speak the "Talking point"
while the typing indicator animates.

| # | Type exactly this | What to point out (talking point) |
|---|-------------------|-----------------------------------|
| 1 | `How many days a week can I work remotely?` | "Notice it pulls the **Remote-First** policy — 5 days — and cites `handbook.txt`." |
| 2 | `What is the home office equipment allowance?` | "It gives the exact **$500** figure and the 2-year refresh rule, grounded in the handbook." |
| 3 | `How much paternity leave do new dads get?` | "Casual wording — 'new dads' — still resolves to the formal **4-week parental leave** policy. That's the semantic matching." |
| 4 | `When is Company Innovation Day?` | "The star of the show: our fake **Friday, October 9, 2026** holiday. Proves it's reading OUR calendar, not the public internet." |
| 5 | `What's our dental group number?` | "Sensitive lookup — returns **Delta Dental Group #99X-82**. Exactly the kind of thing employees message HR about." |
| 6 | `How do I submit an expense report?` | "Returns the step-by-step process AND the live **Expense Portal** link, cited to `benefits_faq.txt`." |

---

## 3. The "wow" moment — grounding & guardrails

After Q4 (Innovation Day), pause and say:

> "That date exists nowhere on the public internet — it's in *our* handbook. That's
> the whole point of grounding: the agent answers from **company truth**, and it
> **cites the file** so employees (and auditors) can verify it."

Then demonstrate the guardrail — type:

```
What is the capital of France?
```

> "And when something is outside the HR knowledge base, it doesn't hallucinate — it
> politely says it can't find a grounded source. In production this is what keeps the
> agent safe and on-topic."

---

## 4. Talking points for Q&A

- **"How does it find the answer?"** — A mock Microsoft Graph retrieval layer
  (`search_engine.py`) indexes the knowledge base into paragraphs and ranks them
  with hybrid keyword + fuzzy matching — a stand-in for vector/semantic search.
- **"Where do answers come from?"** — Three source files in `knowledge_base/`:
  `handbook.txt`, `holidays_2026.txt`, `benefits_faq.txt`. In production these map
  to SharePoint document libraries.
- **"Is anything sent to the cloud?"** — No. This POC runs 100% locally on this PC;
  no SharePoint, Copilot Studio, or external calls. Ideal for a safe demo.
- **"How would we ship it?"** — Swap `search_engine.py` for Microsoft Graph search
  APIs, host the KB in SharePoint, and register the agent in Copilot Studio /
  Teams Toolkit. The UX the audience just saw stays the same.

---

## 5. Quick recovery tips (if something goes sideways)

- **Server not responding?** Re-run `python app.py`; confirm it prints
  `Open: http://127.0.0.1:5000`.
- **Port 5000 busy?** Edit the last line of `app.py` and change `port=5000` to `5050`.
- **Answer looks off?** Use the exact wording from the table above — the demo chips
  under the composer are pre-loaded with safe, high-accuracy questions too.
- **Reset the conversation?** Just refresh the browser (F5).

---

### 🎯 One-line summary for leadership
> "A grounded, cited, Teams-native HR assistant that answers from company policy —
> demonstrated end-to-end, running entirely on a laptop."
