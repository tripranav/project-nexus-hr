"""
search_engine.py — Mock RAG / Microsoft Graph search layer for Project Nexus.

This module simulates how Microsoft Graph + Copilot retrieve grounded answers
from a corporate knowledge base. It does NOT call any external service — all
"retrieval" happens locally over the plain-text files in ./knowledge_base.

Pipeline (mimicking a real RAG stack):
  1. INDEX    — load every .txt file and split it into paragraph "chunks".
  2. RETRIEVE — score each chunk against the user query using a lightweight
                keyword + fuzzy overlap ranker (a stand-in for vector search).
  3. GROUND   — return the best-matching paragraph plus its source filename,
                so the UI can render a Copilot-style citation footer.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from difflib import SequenceMatcher

KB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge_base")

# Words that carry no retrieval signal — ignored when scoring.
STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "is", "are",
    "do", "does", "how", "what", "when", "where", "which", "i", "my", "me",
    "can", "with", "at", "as", "it", "this", "that", "there", "be", "by",
    "we", "you", "your", "our", "if", "am", "was", "were", "from", "about",
    "have", "has", "get", "many", "much", "any", "please", "tell",
}

# Domain synonyms so casual questions still hit formal handbook language.
SYNONYMS = {
    "wfh": ["remote", "work"],
    "remote": ["remote", "hybrid", "home"],
    "vacation": ["pto", "time", "off", "holiday"],
    "pto": ["pto", "time", "off"],
    "paternity": ["parental", "paternity"],
    "maternity": ["parental", "maternity"],
    "baby": ["parental", "leave"],
    "dental": ["dental", "delta"],
    "teeth": ["dental"],
    "expense": ["expense", "reimburse", "reimbursement", "portal"],
    "reimburse": ["expense", "reimburse", "portal"],
    "desk": ["equipment", "allowance", "office"],
    "monitor": ["equipment", "allowance"],
    "chair": ["equipment", "allowance"],
    "equipment": ["equipment", "allowance"],
    "money": ["allowance", "stipend"],
    "innovation": ["innovation", "holiday"],
    "holidays": ["holiday", "holidays"],
    "401k": ["401", "match"],
    "retirement": ["401", "match"],
    "insurance": ["health", "medical", "insurance"],
}


@dataclass
class Chunk:
    """A single retrievable paragraph from a knowledge-base file."""
    source: str          # filename, e.g. "handbook.txt"
    heading: str         # nearest SECTION / Q heading, for nicer display
    text: str            # the paragraph body
    tokens: set = field(default_factory=set)
    heading_tokens: set = field(default_factory=set)


@dataclass
class SearchResult:
    answer: str
    source: str
    heading: str
    score: float
    found: bool = True


def _tokenize(text: str) -> list[str]:
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


def _expand_query(tokens: list[str]) -> set[str]:
    """Add domain synonyms so informal wording matches formal policy text."""
    expanded = set(tokens)
    for tok in tokens:
        if tok in SYNONYMS:
            expanded.update(SYNONYMS[tok])
    return expanded


def _load_chunks() -> list[Chunk]:
    """Index the knowledge base: one Chunk per meaningful paragraph."""
    chunks: list[Chunk] = []
    if not os.path.isdir(KB_DIR):
        return chunks

    for fname in sorted(os.listdir(KB_DIR)):
        if not fname.endswith(".txt"):
            continue
        path = os.path.join(KB_DIR, fname)
        with open(path, "r", encoding="utf-8") as fh:
            raw = fh.read()

        current_heading = fname
        # Split on blank lines into paragraph blocks.
        for block in re.split(r"\n\s*\n", raw):
            block = block.strip()
            if not block:
                continue
            # Pure separator lines ("======") are not real content.
            stripped = block.replace("=", "").strip()
            if not stripped:
                continue
            # Treat SECTION / Q headings as the label for following text.
            # Skip pure separator ("=====") lines when hunting for the heading.
            content_lines = [
                ln.strip() for ln in block.splitlines()
                if ln.strip() and ln.replace("=", "").strip()
            ]
            is_heading_block = False
            for ln in content_lines:
                if re.match(r"^(SECTION|Q\d|SPOTLIGHT|FLOATING|\d{4}\s+PAID)", ln, re.I):
                    current_heading = re.sub(r"[:=]+$", "", ln).strip()
                    is_heading_block = True
                    break
            # A block that is *only* a heading carries no answer text; skip it.
            if is_heading_block and len(content_lines) <= 1:
                continue

            tokens = set(_tokenize(block))
            if len(tokens) < 2:
                continue
            chunks.append(
                Chunk(source=fname, heading=current_heading, text=block,
                      tokens=tokens, heading_tokens=set(_tokenize(current_heading)))
            )
    return chunks


# Build the index once at import time (like a warm vector store).
_INDEX: list[Chunk] = _load_chunks()


def _score(query_tokens: set[str], chunk: Chunk) -> float:
    """Hybrid relevance score: keyword overlap + fuzzy token similarity."""
    if not query_tokens:
        return 0.0

    # 1) Direct keyword overlap (the dominant signal).
    overlap = query_tokens & chunk.tokens
    keyword_score = len(overlap) / len(query_tokens)

    # 2) Fuzzy match to catch near-misses / typos (e.g. "paternety").
    fuzzy = 0.0
    for q in query_tokens:
        best = max(
            (SequenceMatcher(None, q, c).ratio() for c in chunk.tokens),
            default=0.0,
        )
        if best > 0.82:
            fuzzy += best
    fuzzy_score = fuzzy / len(query_tokens)

    # 3) Heading bonus: reward the section whose title matches the query, so the
    #    authoritative section wins over paragraphs that only mention the term.
    heading_overlap = query_tokens & chunk.heading_tokens
    heading_score = len(heading_overlap) / len(query_tokens)

    return round(keyword_score * 0.7 + fuzzy_score * 0.15 + heading_score * 0.15, 4)


def search(query: str, top_k: int = 1) -> SearchResult:
    """
    Retrieve the most relevant grounded answer for a natural-language query.

    Returns a SearchResult with the extracted paragraph and its source file.
    If nothing clears the relevance threshold, `found` is False so the UI can
    show a graceful "couldn't find that" Copilot-style message.
    """
    query_tokens = _expand_query(_tokenize(query))

    ranked = sorted(
        ((_score(query_tokens, c), c) for c in _INDEX),
        key=lambda pair: pair[0],
        reverse=True,
    )

    if not ranked or ranked[0][0] < 0.15:
        return SearchResult(
            answer="",
            source="",
            heading="",
            score=ranked[0][0] if ranked else 0.0,
            found=False,
        )

    best_score, best = ranked[0]
    return SearchResult(
        answer=best.text,
        source=best.source,
        heading=best.heading,
        score=best_score,
        found=True,
    )


def search_all(query: str, top_k: int = 3) -> list[SearchResult]:
    """Return the top-k grounded matches (used for multi-source answers)."""
    query_tokens = _expand_query(_tokenize(query))
    ranked = sorted(
        ((_score(query_tokens, c), c) for c in _INDEX),
        key=lambda pair: pair[0],
        reverse=True,
    )
    results = []
    for score, chunk in ranked[:top_k]:
        if score < 0.15:
            break
        results.append(
            SearchResult(answer=chunk.text, source=chunk.source,
                         heading=chunk.heading, score=score, found=True)
        )
    return results


if __name__ == "__main__":
    # Quick smoke test from the command line.
    print(f"Indexed {len(_INDEX)} chunks from {KB_DIR}\n")
    for q in [
        "how much is the equipment allowance?",
        "paternity leave policy",
        "what is the dental group number",
        "when is company innovation day",
        "how do I submit an expense report",
        "what colour is the sky",
    ]:
        r = search(q)
        print(f"Q: {q}")
        if r.found:
            print(f"   -> [{r.source}] score={r.score}  {r.heading}")
        else:
            print(f"   -> NO MATCH (score={r.score})")
        print()
