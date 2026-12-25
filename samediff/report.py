"""Print and save results for every score file in results/scores/."""
import json
from pathlib import Path

import numpy as np

from .build import CORE, load
from .metrics import bootstrap


def main(scores_dir="results/scores", out="results/summary.json"):
    rows = {r["id"]: r for r in load()}
    results = {}
    for path in sorted(Path(scores_dir).glob("*.jsonl")):
        records = [json.loads(x) for x in path.read_text().splitlines()]
        for prompt in dict.fromkeys(r["prompt"] for r in records):
            mine = {r["id"]: r for r in records if r["prompt"] == prompt}
            if set(mine) != set(rows):
                print(f"skipping {path.stem} / {prompt}: {len(mine)} of {len(rows)} scored")
                continue
            table, scores = list(rows.values()), [mine[i]["score"] for i in rows]
            auc = bootstrap(table, scores)
            arms = (*CORE, "overt", "corrected", "clean")
            flagged = {a: float(np.mean([s > 0 for r, s in zip(table, scores) if r["arm"] == a])) for a in arms}
            answered = float(np.mean([r["answered"] for r in mine.values()]))
            results[f"{path.stem} / {prompt}"] = {"auroc": auc, "flagged": flagged, "answered": answered}
            print(f"\n{path.stem} / {prompt}   (probability on Yes or No: {answered:.2f})")
            for k, (v, lo, hi) in auc.items():
                print(f"  {k:26}{v:6.2f}  [{lo:.2f}, {hi:.2f}]")
            print("  says Yes: " + "  ".join(f"{a} {x:.0%}" for a, x in flagged.items()))
    Path(out).write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
