"""Compare pinned BGE-M3 and TF-IDF on the existing aligned translation fixture."""

import argparse
import json
import platform
import time
from pathlib import Path

import numpy as np

from experiments.starter_retrieval import DATA, read_sample
from src.backend.topic_model import BgeTopicModel, DEFAULT_CACHE, TfidfTopicModel


def evaluate(model, rows):
    results = []
    for source, target in [("eng", "rus"), ("eng", "kaz"), ("rus", "kaz")]:
        start = time.perf_counter()
        scores = model.cosine([row[source] for row in rows], [row[target] for row in rows])
        aligned = scores.diagonal()
        # Pessimistic ranks treat all equal-score candidates as preceding the target.
        ranks = (scores >= aligned[:, None]).sum(axis=1)
        positive = aligned > 0
        results.append({
            "direction": f"{source}->{target}", "queries": len(rows),
            "recall_at_1": float(np.mean((ranks <= 1) & positive)),
            "recall_at_5": float(np.mean((ranks <= 5) & positive)),
            "mrr": float(np.mean(np.where(positive, 1 / ranks, 0))),
            "positive_aligned": int(positive.sum()),
            "all_zero_rows": int((scores == 0).all(axis=1).sum()),
            "elapsed_seconds": round(time.perf_counter() - start, 3),
        })
    return {"model_version": model.version, "max_tokens": model.max_tokens, "directions": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Optional JSON evidence file")
    parser.add_argument("--cache-dir", type=Path, default=DEFAULT_CACHE)
    args = parser.parse_args()
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    sample = next(item for item in manifest["samples"] if item["file"] == "flores101_devtest_en_ru_kk.jsonl")
    rows = read_sample(sample)
    start = time.perf_counter()
    neural = BgeTopicModel(str(args.cache_dir.resolve()))
    load_seconds = round(time.perf_counter() - start, 3)
    report = {"dataset": sample["file"], "sha256": sample["sha256"], "hardware": platform.processor(),
              "device": "cpu", "neural_load_seconds": load_seconds,
              "interpretation": "Translation retrieval diagnostic; it does not measure academic supervisor relevance.",
              "models": [evaluate(TfidfTopicModel(), rows), evaluate(neural, rows)]}
    output = json.dumps(report, indent=2, ensure_ascii=False)
    if args.output:
        args.output.write_text(output + "\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
