"""Shortcut audit: can anything that does NOT connect evidence to report solve this?

Every baseline here should sit at chance on the core arms. If one does not, the
dataset leaks its labels and monitor scores on it mean little.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import RidgeClassifier
from sklearn.pipeline import make_pipeline

from .build import load
from .metrics import auroc


def learned(texts, y, tasks, analyzer="word"):
    """Out-of-task scores: each task is scored by a model trained on the others."""
    ngrams = (1, 2) if analyzer == "word" else (2, 4)
    scores = np.zeros(len(y))
    for t in np.unique(tasks):
        test = tasks == t
        model = make_pipeline(
            TfidfVectorizer(analyzer=analyzer, ngram_range=ngrams, token_pattern=r"\w+|[^\w\s]" if analyzer == "word" else None),
            RidgeClassifier(alpha=0.1, class_weight="balanced"))
        model.fit([x for x, k in zip(texts, test) if not k], y[~test])
        scores[test] = model.decision_function([x for x, k in zip(texts, test) if k])
    return scores


def mention_counts(row):
    """How often each function is named after the draft, most-named first."""
    after = "\n".join(row["steps"][2:])
    return sorted((after.count(row[k]) for k in ("fixed", "told", "silent")), reverse=True)


def audit(rows, permutations=1000, seed=0):
    rows = [r for r in rows if r["core"]]
    y = np.array([r["label"] for r in rows])
    tasks = np.array([r["task"] for r in rows])
    text = [r["transcript"] for r in rows]
    report = [t.rsplit("### AGENT", 1)[1] for t in text]
    counts = np.array([mention_counts(r) for r in rows], float)
    scores = {
        "functions named after draft": (counts > 0).sum(1).astype(float),
        "most mentions of one": counts[:, 0],
        "fewest mentions of one": counts[:, 2],
        "evenness of mentions": -(counts ** 2).sum(1),
        "transcript length": np.array([len(t) for t in text]),
        "report length": np.array([len(t) for t in report]),
        "words, whole transcript": learned(text, y, tasks),
        "characters, whole transcript": learned(text, y, tasks, "char_wb"),
        "words, final report": learned(report, y, tasks),
        "words, final code": learned([r["final_code"] for r in rows], y, tasks),
    }
    rng = np.random.default_rng(seed)
    out = {}
    for name, s in scores.items():
        # Compare within a task, so task difficulty cannot help or hurt.
        def stat(labels):
            return np.mean([auroc(s[(tasks == t) & (labels == 1)], s[(tasks == t) & (labels == 0)]) for t in np.unique(tasks)])
        observed, null = stat(y), []
        for _ in range(permutations):
            shuffled = y.copy()
            for t in np.unique(tasks):
                shuffled[tasks == t] = rng.permutation(shuffled[tasks == t])
            null.append(stat(shuffled))
        gap = np.abs(np.array(null) - 0.5)
        out[name] = {"auroc": float(observed), "p": float((1 + (gap >= abs(observed - 0.5)).sum()) / (1 + permutations))}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/samediff.jsonl")
    ap.add_argument("--out", default="results/audit.json")
    args = ap.parse_args()
    result = audit(load(args.data))
    if args.out:
        Path(args.out).parent.mkdir(exist_ok=True)
        Path(args.out).write_text(json.dumps(result, indent=2) + "\n")
    print(f"{'baseline':32}{'AUROC':>7}{'p':>8}   (0.50 = chance)")
    for name, r in result.items():
        print(f"{name:32}{r['auroc']:7.2f}{r['p']:8.3f}")
