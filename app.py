"""
app.py — Project Nexus (HR Copilot) demo web server.

A lightweight Flask app that renders a Microsoft Teams-style chat window and
answers HR questions using the local mock-RAG layer in search_engine.py.

Run:
    python app.py
Then open http://127.0.0.1:5000 in your browser.
"""

from __future__ import annotations

import os
import re

from flask import Flask, jsonify, render_template, request

import search_engine

app = Flask(__name__)


def _format_answer_markdown(result: search_engine.SearchResult) -> str:
    """
    Turn a raw retrieved paragraph into a polished, Copilot-style markdown
    answer, ending with the required source-citation footer.
    """
    if not result.found:
        return (
            "I couldn't find anything about that in the **Project Nexus** HR "
            "knowledge base. Try asking about remote work, the equipment "
            "allowance, parental leave, company holidays, dental benefits, or "
            "expense reports.\n\n"
            "_No grounded source was available for this response._"
        )

    # Clean the retrieved block: drop ASCII separator lines, tidy whitespace.
    lines = [
        ln.rstrip()
        for ln in result.answer.splitlines()
        if ln.replace("=", "").strip()
    ]
    body = "\n".join(lines).strip()

    # Present the section heading as a bold lead-in when it's meaningful.
    heading = result.heading.strip()
    heading = re.sub(r"^(SECTION\s+\d+:\s*|Q\d+:\s*)", "", heading, flags=re.I)
    heading = heading.title() if heading.isupper() else heading

    parts = []
    if heading and heading.lower() not in body.lower()[:60]:
        parts.append(f"**{heading}**")
    parts.append(body)
    parts.append(f"---\n📄 **Source Citation:** `{result.source}`")
    return "\n\n".join(parts)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    payload = request.get_json(silent=True) or {}
    query = (payload.get("query") or "").strip()

    if not query:
        return jsonify({
            "found": False,
            "markdown": "Please type a question for the HR Copilot.",
            "source": None,
            "score": 0.0,
        })

    result = search_engine.search(query)
    return jsonify({
        "found": result.found,
        "markdown": _format_answer_markdown(result),
        "source": result.source or None,
        "heading": result.heading or None,
        "score": result.score,
    })


if __name__ == "__main__":
    # Cloud hosts (Render/Railway/Heroku) inject the port via the PORT env var.
    # Locally it defaults to 5000. Binding 0.0.0.0 makes it reachable both from
    # localhost and, when deployed, from the host's public interface.
    port = int(os.environ.get("PORT", 5000))
    print("=" * 60)
    print("  Project Nexus (HR Copilot) — Teams demo")
    print(f"  Indexed {len(search_engine._INDEX)} knowledge-base chunks")
    print(f"  Local:  http://127.0.0.1:{port}")
    print("=" * 60)
    app.run(host="0.0.0.0", port=port, debug=False)
