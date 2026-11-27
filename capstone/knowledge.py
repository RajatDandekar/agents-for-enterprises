"""Step 3 · The knowledge: the store's policy, whole or retrieved section by section.

The policy is one page. We can hand the model all of it on every turn, or only the sections that look relevant to
what the customer said (retrieval, Lecture 3). search() is a small keyword ranker (BM25), written out so that
nothing is hidden: no embedding model, no vector database.
"""
import math
import re

from store import DATA

POLICY = (DATA / "policy.md").read_text()


def sections(policy: str = POLICY) -> list[dict]:
    """Cut the policy at its headings. The part before the first heading holds the rules that always apply."""
    out, title, lines = [], "General rules", []
    for line in policy.splitlines():
        if line.startswith("## ") or line.startswith("### "):
            out.append({"title": title, "text": "\n".join(lines).strip()})
            title, lines = line.lstrip("# ").strip(), []
        elif not line.startswith("# "):
            lines.append(line)
    out.append({"title": title, "text": "\n".join(lines).strip()})
    return [s for s in out if s["text"]]


SECTIONS = sections()


def words(text: str) -> list[str]:
    return re.findall(r"[a-z]+", text.lower())


def search(query: str, k: int = 3) -> list[dict]:
    """The k sections whose words best match the query (BM25: rare words count more, long sections count less)."""
    docs = [words(s["title"] + " " + s["text"]) for s in SECTIONS]
    average = sum(len(d) for d in docs) / len(docs)
    scores = []
    for doc in docs:
        score = 0.0
        for w in set(words(query)):
            in_docs = sum(w in d for d in docs)
            if in_docs:
                tf = doc.count(w)
                idf = math.log(1 + (len(docs) - in_docs + 0.5) / (in_docs + 0.5))
                score += idf * tf * 2.5 / (tf + 1.5 * (0.25 + 0.75 * len(doc) / average))
        scores.append(score)
    best = sorted(range(len(docs)), key=lambda i: -scores[i])[:k]
    return [SECTIONS[i] for i in sorted(best)]


if __name__ == "__main__":
    print(f"the policy: {len(POLICY):,} characters in {len(SECTIONS)} sections:", ", ".join(s["title"] for s in SECTIONS))
    for q in ("I want to return the water bottle from my delivered order", "please cancel my order, I ordered it by mistake"):
        print(f"\n{q!r}\n   ->", [s["title"] for s in search(q)])
