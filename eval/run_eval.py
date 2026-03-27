"""
Evaluation Runner — runs the test question set against the RAG engine
and scores answers for grounding, relevance, and quality.

Run with:
    python -m eval.run_eval
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.rag.engine import ask


EVAL_DIR = Path(__file__).resolve().parent
QUESTIONS_FILE = EVAL_DIR / "test_questions.json"
RESULTS_FILE = EVAL_DIR / "eval_results.json"


def load_questions() -> list[dict]:
    with open(QUESTIONS_FILE) as f:
        return json.load(f)


def run_evaluation():
    """Run all test questions and save results."""
    questions = load_questions()
    print(f"🧪 Running evaluation with {len(questions)} questions...\n")

    results = []
    total_latency = 0
    errors = 0

    for q in questions:
        qid = q["id"]
        question = q["question"]
        print(f"  Q{qid}: {question[:60]}...", end=" ", flush=True)

        try:
            start = time.time()
            response = ask(question)
            elapsed = (time.time() - start) * 1000

            # Basic automated checks
            answer_lower = response.answer.lower()
            topics_found = [
                t for t in q.get("expected_topics", [])
                if t.lower() in answer_lower
            ]
            topic_coverage = len(topics_found) / max(len(q.get("expected_topics", [])), 1)
            has_sources = len(response.sources) > 0

            result = {
                "id": qid,
                "question": question,
                "persona": q["persona"],
                "expected_format": q["expected_format"],
                "answer": response.answer,
                "sources": response.sources,
                "latency_ms": elapsed,
                "chunks_retrieved": response.chunks_retrieved,
                "topic_coverage": round(topic_coverage, 2),
                "topics_found": topics_found,
                "topics_expected": q.get("expected_topics", []),
                "has_sources": has_sources,
            }
            results.append(result)
            total_latency += elapsed
            status = "✅" if topic_coverage >= 0.5 else "⚠️"
            print(f"{status} {elapsed:.0f}ms | topics: {len(topics_found)}/{len(q.get('expected_topics', []))}")

        except Exception as e:
            print(f"❌ Error: {e}")
            errors += 1
            results.append({
                "id": qid,
                "question": question,
                "error": str(e),
            })

    # Save results
    with open(RESULTS_FILE, "w") as f:
        json.dump(results, f, indent=2)

    # Summary
    valid = [r for r in results if "error" not in r]
    avg_latency = total_latency / max(len(valid), 1)
    avg_coverage = sum(r["topic_coverage"] for r in valid) / max(len(valid), 1)
    with_sources = sum(1 for r in valid if r["has_sources"])

    print("\n" + "=" * 60)
    print("📊 EVALUATION SUMMARY")
    print("=" * 60)
    print(f"  Questions run     : {len(questions)}")
    print(f"  Errors            : {errors}")
    print(f"  Avg latency       : {avg_latency:.0f}ms")
    print(f"  Avg topic coverage: {avg_coverage:.0%}")
    print(f"  Answers w/ sources: {with_sources}/{len(valid)}")
    print(f"\n  Results saved to: {RESULTS_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    run_evaluation()
