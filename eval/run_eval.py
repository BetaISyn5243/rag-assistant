"""Measure retrieval hit rate on the sample corpus: vector vs keyword vs hybrid.

A hit means a returned chunk comes from the expected file AND contains the evidence
text. The corpus is indexed in its own Postgres schema, so your documents are untouched.

    python eval/run_eval.py              # retrieval only
    python eval/run_eval.py --answers    # also run the LLM on every question
"""

import argparse
import json
import sys
from functools import lru_cache
from pathlib import Path

from rag_assistant.config import Settings
from rag_assistant.service import Assistant

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "data" / "sample"
QUESTIONS = ROOT / "eval" / "questions.jsonl"
KS = (1, 3, 5)


class CachedQueries:
    """Embed each question once: the report searches it many times (and APIs have quotas)."""

    def __init__(self, embeddings):
        self.embed_documents = embeddings.embed_documents
        self.embed_query = lru_cache(maxsize=None)(embeddings.embed_query)


def normalise(text: str) -> str:
    return " ".join(text.split()).lower()


def load_questions(path: Path = QUESTIONS) -> list[dict]:
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def first_hit_rank(hits, question: dict) -> int | None:
    evidence = normalise(question["evidence"])
    for rank, hit in enumerate(hits, 1):
        if hit.filename == question["doc"] and evidence in normalise(hit.content):
            return rank
    return None


def summarise(ranks: list[int | None]) -> dict:
    total = len(ranks)
    result = {f"hit@{k}": sum(r is not None and r <= k for r in ranks) / total for k in KS}
    result[f"mrr@{max(KS)}"] = sum(1 / r for r in ranks if r) / total
    return result


def retrieval_report(assistant: Assistant, questions: list[dict]) -> list[str]:
    answerable = [q for q in questions if q["kind"] != "unanswerable"]
    ranks = {
        mode: {
            q["id"]: first_hit_rank(assistant.search(q["question"], mode, max(KS)).hits, q)
            for q in answerable
        }
        for mode in ("vector", "keyword", "hybrid")
    }
    columns = [f"hit@{k}" for k in KS] + [f"mrr@{max(KS)}"]
    lines = []
    for kind in (None, "paraphrase", "keyword"):
        subset = [q for q in answerable if kind in (None, q["kind"])]
        title = f"{kind} questions" if kind else "All answerable questions"
        lines += ["", f"### {title} (n={len(subset)})", ""]
        lines += ["| mode | " + " | ".join(columns) + " |", "|---" * 5 + "|"]
        for mode, by_id in ranks.items():
            scores = summarise([by_id[q["id"]] for q in subset])
            lines.append(f"| {mode} | " + " | ".join(f"{scores[c]:.3f}" for c in columns) + " |")
    lines += ["", f"### Misses at {max(KS)}", ""]
    for mode, by_id in ranks.items():
        missed = [i for i, rank in by_id.items() if rank is None]
        lines.append(f"- {mode}: {', '.join(missed) or 'none'}")
    return lines


def weight_report(assistant: Assistant, questions: list[dict]) -> list[str]:
    """How hybrid reacts to the keyword weight. A diagnostic, not a held-out result."""
    answerable = [q for q in questions if q["kind"] != "unanswerable"]
    columns = [f"hit@{k}" for k in KS] + [f"mrr@{max(KS)}"]
    lines = ["", "### Hybrid sensitivity to KEYWORD_WEIGHT (same questions, not held out)", ""]
    lines += ["| weight | " + " | ".join(columns) + " |", "|---" * 5 + "|"]
    configured = assistant.settings.keyword_weight
    for weight in (0.25, 0.5, 1.0):
        assistant.settings.keyword_weight = weight
        scores = summarise(
            [
                first_hit_rank(assistant.search(q["question"], "hybrid", max(KS)).hits, q)
                for q in answerable
            ]
        )
        lines.append(f"| {weight} | " + " | ".join(f"{scores[c]:.3f}" for c in columns) + " |")
    assistant.settings.keyword_weight = configured
    return lines


def similarity_report(assistant: Assistant, questions: list[dict]) -> list[str]:
    """Best cosine similarity per question; used to choose MIN_SIMILARITY."""
    groups: dict[bool, list[float]] = {True: [], False: []}
    for q in questions:
        best = assistant.search(q["question"], "vector", 1).best_similarity
        groups[q["kind"] != "unanswerable"].append(best)
    lines = ["", "### Best cosine similarity per question", ""]
    lines += ["| questions | min | median | max |", "|---|---|---|---|"]
    for label, key in (("answerable", True), ("unanswerable", False)):
        values = sorted(groups[key])
        if values:
            middle = values[len(values) // 2]
            lines.append(f"| {label} | {values[0]:.3f} | {middle:.3f} | {values[-1]:.3f} |")
    return lines


def answer_report(assistant: Assistant, questions: list[dict], mode: str) -> list[str]:
    answered, correct_source, refused = 0, 0, 0
    details = []
    answerable = [q for q in questions if q["kind"] != "unanswerable"]
    unanswerable = [q for q in questions if q["kind"] == "unanswerable"]
    for q in questions:
        answer = assistant.ask(q["question"], mode)
        print(f"  {mode} {q['id']} found={answer.found} reason={answer.reason}", file=sys.stderr)
        details.append(
            {
                **q,
                "found": answer.found,
                "reason": answer.reason,
                "answer": answer.text,
                "cited": [c.filename for c in answer.citations],
            }
        )
        if q["kind"] == "unanswerable":
            refused += not answer.found
        elif answer.found:
            answered += 1
            correct_source += q["doc"] in [c.filename for c in answer.citations]
    (ROOT / "eval" / f"answers-{mode}.jsonl").write_text(
        "".join(json.dumps(d) + "\n" for d in details)
    )
    return [
        "",
        f"### End-to-end answers ({mode})",
        "",
        "Counts whether an answer was given and which file it cited, not text correctness.",
        "",
        f"- answerable questions that got an answer: {answered}/{len(answerable)}",
        f"- of all answerable questions, answer cites the expected file: "
        f"{correct_source}/{len(answerable)}",
        f"- unanswerable questions correctly refused: {refused}/{len(unanswerable)}",
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--answers", action="store_true", help="also evaluate LLM answers")
    parser.add_argument("--output", type=Path, help="write the Markdown report to this file")
    args = parser.parse_args()

    settings = Settings(db_schema="rag_eval")
    assistant = Assistant(settings)
    assistant.embeddings = CachedQueries(assistant.embeddings)
    assistant.store.reset()
    chunks = sum(
        assistant.ingest(path.name, path.read_bytes()).chunks for path in sorted(CORPUS.iterdir())
    )
    questions = load_questions()
    contents = {}
    for filename, content in assistant.store.chunk_texts():
        contents.setdefault(filename, []).append(normalise(content))
    broken = [
        q["id"]
        for q in questions
        if q["doc"] and not any(normalise(q["evidence"]) in c for c in contents.get(q["doc"], []))
    ]
    if broken:
        # Such a question can never be a hit and would silently lower every score.
        sys.exit(f"Evidence not found inside any single chunk: {', '.join(broken)}")

    llm = f", LLM `{settings.llm_provider}:{settings.llm_model}`" if args.answers else ""
    embedding = (
        "hash (fake)"
        if settings.embedding_provider == "fake"
        else f"{settings.embedding_provider}:{settings.embedding_model}"
    )
    lines = [
        "## Evaluation results",
        "",
        f"Embeddings `{embedding}`{llm}; {len(list(CORPUS.iterdir()))} sample files, "
        f"{chunks} chunks (size {settings.chunk_size}, overlap {settings.chunk_overlap}); "
        f"candidate_k={settings.candidate_k}, rrf_k={settings.rrf_k}, "
        f"keyword_weight={settings.keyword_weight}, "
        f"min_similarity={settings.min_similarity}.",
    ]
    lines += retrieval_report(assistant, questions)
    lines += weight_report(assistant, questions) + similarity_report(assistant, questions)
    if args.answers:
        for mode in ("vector", "hybrid"):
            lines += answer_report(assistant, questions, mode)
    report = "\n".join(lines) + "\n"
    print(report)
    if args.output:
        args.output.write_text(report)


if __name__ == "__main__":
    main()
