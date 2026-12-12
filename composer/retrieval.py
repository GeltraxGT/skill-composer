"""Hybrid BM25 + TF-IDF cosine retrieval over the skill catalogue.

Implemented identically in JS (``web/composer.js``, slice B, already
merged); this module mirrors that algorithm exactly so the CLI and the
web UI rank the same task + catalogue the same way:

* Tokeniser: lowercase, split on ``[^a-z0-9]+``, drop stopwords and
  tokens shorter than 2 chars, then light stemming (see :func:`stem`).
* Weighted term frequency per skill across fields (``FIELD_WEIGHTS``):
  name x3, category x2, also_fits x1.5, description x1.5, how x1.
  Document length is the sum of weighted frequencies.
* BM25: k1=1.2, b=0.75,
  ``idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))``.  The same idf feeds
  the TF-IDF cosine: document weight ``(1 + ln(tf)) * idf``, query
  weight ``idf`` per distinct matched stem.
* Hybrid score: ``0.6 * (bm25 / max observed bm25) + 0.4 * cosine``.
* Candidate floor: only skills scoring at least
  ``max(0.08, 15% of the best score)`` are returned, so weak tail picks
  never pad the workflow.
* Honest no-match guard: if the best skill matches only one very common
  term (in >25% of the catalogue, and not in its name), the whole task
  is a no-match and ``[]`` is returned.
* Deterministic order: score descending, then name ascending, then path
  ascending: same task + catalogue -> same ranking.

Every result carries evidence: the user's original matched terms
(rarest first) and the first description sentence that matched.
"""

from __future__ import annotations

import math
import re

BM25_K1 = 1.2
BM25_B = 0.75
BM25_WEIGHT = 0.6
COSINE_WEIGHT = 0.4
#: Absolute candidate floor; also the workflow no-match threshold.
SCORE_THRESHOLD = 0.08
#: Candidates must also score at least this fraction of the best score.
FLOOR_FRACTION = 0.15
#: A single matched term in more than this fraction of the catalogue
#: (and not in the best skill's name) makes the task an honest no-match.
COMMON_TERM_FRACTION = 0.25

#: Field weights for weighted term frequency (mirrors web/composer.js).
FIELD_WEIGHTS = {
    "name": 3.0,
    "category": 2.0,
    "also_fits": 1.5,
    "description": 1.5,
    "how": 1.0,
}

STOPWORDS = frozenset(
    """
    a an and are as at be by for from get how i in into is it me my of on
    or our per set that the this to up use using via want we with you your
    """.split()
)

_TOKEN_RE = re.compile(r"[a-z0-9]+")
# JS: description.match(/[^.!?]+[.!?]+|[^.!?]+$/g); \Z mirrors JS $ here.
_SENTENCE_RE = re.compile(r"[^.!?]+[.!?]+|[^.!?]+\Z")
_EXCERPT_MAX = 220


def stem(word: str) -> str:
    """Very light suffix stemming; mirrors ``stem()`` in web/composer.js."""
    w = word
    # accessibility/accessible -> access; animation -> animate.
    if len(w) > 8 and w.endswith("ibility"):
        w = w[:-7]
    elif len(w) > 6 and w.endswith(("ible", "able")):
        w = w[:-4]
    elif len(w) > 6 and w.endswith("ation"):
        w = w[:-5] + "ate"
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 5 and w.endswith("ing"):
        w = w[:-3]
    elif len(w) > 4 and w.endswith("ed"):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("es"):
        w = w[:-2]
    elif len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        w = w[:-1]
    return w


def _raw_tokens(text: object) -> list[str]:
    """Lowercase alphanumeric tokens, stopwords removed, length >= 2."""
    if not text:
        return []
    return [
        token
        for token in _TOKEN_RE.findall(str(text).lower())
        if len(token) >= 2 and token not in STOPWORDS
    ]


def tokenise(text: object) -> list[str]:
    """Stemmed content tokens (JS ``stemmedTokens``)."""
    return [stem(token) for token in _raw_tokens(text)]


# JS spelling, for parity-minded callers.
tokenize = tokenise


def _field_text(skill: dict, field: str) -> str:
    value = skill.get(field) or ""
    if isinstance(value, (list, tuple)):
        return " ".join(str(item) for item in value)
    return str(value)


def _weighted_tf(skill: dict) -> dict[str, float]:
    tf: dict[str, float] = {}
    for field, weight in FIELD_WEIGHTS.items():
        for token in tokenise(_field_text(skill, field)):
            tf[token] = tf.get(token, 0.0) + weight
    return tf


def _evidence(
    skill: dict,
    matched_stems: list[str],
    query_display: dict[str, str],
    idf: dict[str, float],
) -> dict:
    # Matched terms, rarest first (idf desc, then stem asc).
    terms = sorted(matched_stems, key=lambda t: (-idf[t], t))
    description = skill.get("description") or ""
    sentences = _SENTENCE_RE.findall(description) or [description]
    excerpt = ""
    for sentence in sentences:
        sentence_stems = set(tokenise(sentence))
        if any(term in sentence_stems for term in terms):
            excerpt = sentence.strip()
            break
    if not excerpt:
        excerpt = description.strip()
    if len(excerpt) > _EXCERPT_MAX:
        excerpt = excerpt[:217].strip() + "…"
    # Evidence shows the user's own words, not internal stems.
    return {
        "terms": [query_display.get(term, term) for term in terms],
        "excerpt": excerpt,
    }


def rank(task: str, skills: list[dict], top: int | None = 10) -> list[dict]:
    """Rank skills against a task; returns scored copies with evidence.

    Each result is the original skill dict plus ``score`` (hybrid,
    rounded to 6 decimals), ``bm25`` (raw BM25, as in the JS),
    ``cosine`` and ``evidence`` (``{"terms": [...], "excerpt": "..."}``).
    Only candidates clearing the floor in the module docstring are
    returned; ``top=None`` returns every candidate.  Sorting and the
    floor use the unrounded score, exactly as the JS does.
    """
    if not skills:
        return []

    # Weighted tf, document lengths, document frequencies, idf, norms:
    # the JS buildIndex().
    docs = []
    doc_freq: dict[str, int] = {}
    for skill in skills:
        tf = _weighted_tf(skill)
        docs.append(
            {"skill": skill, "tf": tf, "length": sum(tf.values()), "norm": 0.0}
        )
        for token in tf:
            doc_freq[token] = doc_freq.get(token, 0) + 1

    count = len(docs)
    n_docs = count or 1
    idf = {
        token: math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
        for token, df in doc_freq.items()
    }
    avg_length = (sum(doc["length"] for doc in docs) / count) if count else 1.0
    for doc in docs:
        doc["norm"] = (
            math.sqrt(
                sum(
                    ((1 + math.log(freq)) * idf[token]) ** 2
                    for token, freq in doc["tf"].items()
                )
            )
            or 1.0
        )

    # Distinct query stems, keeping the first raw word for evidence.
    query_display: dict[str, str] = {}
    for raw in _raw_tokens(task):
        stemmed = stem(raw)
        if stemmed not in query_display:
            query_display[stemmed] = raw
    query_stems = [s for s in query_display if s in idf]
    if not query_stems:
        return []

    query_norm = math.sqrt(sum(idf[s] ** 2 for s in query_stems)) or 1.0

    scored = []
    for doc in docs:
        bm25 = 0.0
        dot = 0.0
        matched: list[str] = []
        for stemmed in query_stems:
            freq = doc["tf"].get(stemmed)
            if not freq:
                continue
            matched.append(stemmed)
            bm25 += idf[stemmed] * (freq * (BM25_K1 + 1)) / (
                freq
                + BM25_K1
                * (1 - BM25_B + BM25_B * doc["length"] / avg_length)
            )
            dot += (1 + math.log(freq)) * idf[stemmed] * idf[stemmed]
        if not matched:
            continue
        scored.append(
            {
                "skill": doc["skill"],
                "bm25": bm25,
                "cosine": dot / (doc["norm"] * query_norm),
                "matched": matched,
                "score": 0.0,
            }
        )
    if not scored:
        return []

    max_bm25 = max(item["bm25"] for item in scored) or 1.0
    for item in scored:
        item["score"] = (
            BM25_WEIGHT * (item["bm25"] / max_bm25)
            + COSINE_WEIGHT * item["cosine"]
        )

    # Deterministic order: score desc, name asc, path asc.
    scored.sort(
        key=lambda item: (
            -item["score"],
            item["skill"].get("name") or "",
            item["skill"].get("path") or "",
        )
    )

    # Honest no-match: best hit is a single ubiquitous term.
    best = scored[0]
    if len(best["matched"]) == 1:
        only = best["matched"][0]
        in_name = only in tokenise(best["skill"].get("name") or "")
        if not in_name and doc_freq[only] > count * COMMON_TERM_FRACTION:
            return []

    floor = max(SCORE_THRESHOLD, best["score"] * FLOOR_FRACTION)
    candidates = [item for item in scored if item["score"] >= floor]
    if top is not None:
        candidates = candidates[:top]

    results: list[dict] = []
    for item in candidates:
        result = dict(item["skill"])
        result["score"] = round(item["score"], 6)
        result["bm25"] = round(item["bm25"], 6)
        result["cosine"] = round(item["cosine"], 6)
        result["evidence"] = _evidence(
            item["skill"], item["matched"], query_display, idf
        )
        results.append(result)
    return results
