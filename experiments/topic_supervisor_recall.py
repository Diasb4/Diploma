"""Compare text models on ranking the recorded supervisor of a diploma topic.

The metrics and rules follow sections 3.1 and 4.1 of docs/07-verification-plan.md.
The dataset holds real topic titles, so it is not in the repository. Get the
archive from the team and unpack it into data/, which gives
data/aitu_topics_2026_27/. Git ignores that folder.

Run from the repository root:
    python -m experiments.topic_supervisor_recall
    python -m experiments.topic_supervisor_recall --split dev
    python -m experiments.topic_supervisor_recall --split test --output report.json

Use val or dev for setup choices and the test split once, for the final result.
Dev has more topics: it takes train and val together and removes each train topic
from the profile of its own supervisor. It also compares the models with each other.
BGE-M3 needs several minutes for it on a CPU.

The recorded supervisor comes from the tentative topic list of 2026-27, not from
completed assignments of a previous year. Recall shows agreement with that list.
"""

import argparse
import hashlib
import json
import os
import platform
import sys
import time
from itertools import combinations
from pathlib import Path

import numpy as np

from src.nlp.embedder import SemanticEmbedder

DATA = Path(__file__).resolve().parents[1] / "data" / "aitu_topics_2026_27"
LANGUAGES = ("en", "kk", "ru")
MODELS = (
    "tfidf",
    "BAAI/bge-m3@5617a9f61b028005a4858fdac845db406aefb181",
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
)


class TfidfModel:
    details = {"max_tokens": None}

    def similarity(self, topics, profiles):
        return SemanticEmbedder(use_neural=False).compute_similarity_matrix(topics, profiles)


class NeuralModel:
    """Load the model directly, because SemanticEmbedder falls back to TF-IDF without an error."""

    def __init__(self, name, revision):
        from sentence_transformers import SentenceTransformer, __version__

        self.encoder = SentenceTransformer(name, revision=revision)
        self.details = {"max_tokens": self.encoder.max_seq_length, "device": str(self.encoder.device),
                        "sentence_transformers": __version__}
        self.vectors = {}

    def encode(self, texts):
        cleaned = [SemanticEmbedder.preprocess_text(text) for text in texts]
        new = [text for text in dict.fromkeys(cleaned) if text not in self.vectors]
        if new:
            self.vectors.update(zip(new, self.encoder.encode(
                new, convert_to_numpy=True, normalize_embeddings=True, show_progress_bar=False)))
        return np.stack([self.vectors[text] for text in cleaned])

    def similarity(self, topics, profiles):
        return self.encode(topics) @ self.encode(profiles).T


def load_model(spec):
    if spec == "tfidf":
        return TfidfModel()
    name, _, revision = spec.partition("@")
    return NeuralModel(name, revision or None)


def load(folder):
    """Read topics and supervisors after checking them against the manifest."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    checksums = {item["file"]: item["sha256"] for item in manifest["files"]}
    tables = []
    for name in ("topics.jsonl", "supervisors.jsonl"):
        raw = (folder / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != checksums[name]:
            raise ValueError(f"Checksum mismatch for {name}")
        tables.append([json.loads(line) for line in raw.decode("utf-8").splitlines()])
    return *tables, {"dataset": manifest["dataset"], "sha256": checksums}


def ranks(scores, targets):
    """Rank of the recorded supervisor. Supervisors with an equal score count as ranked above."""
    own = scores[np.arange(len(targets)), targets]
    return (scores >= own[:, None]).sum(axis=1)


def metrics(found):
    return {**{f"recall_at_{k}": float(np.mean(found <= k)) for k in (1, 3, 5)}, "mrr": float(np.mean(1 / found))}


def train_topics(topics, own):
    """Train topics of the same supervisor without the topic itself."""
    return [row for row in topics if row["split"] == "train" and row["supervisor_id"] == own["supervisor_id"]
            and row["topic_id"] != own["topic_id"]]


def dev_topics(topics):
    """Train and val topics with three titles, one listed supervisor and a profile that is not empty without them."""
    return [row for row in topics if row["split"] != "test" and not row["same_topic_supervisor_id"]
            and all(row[f"title_{language}"] for language in LANGUAGES) and train_topics(topics, row)]


def evaluate(model, topics, supervisors, split):
    """Rank all supervisors for each topic, for every pair of topic and profile language."""
    position = {row["supervisor_id"]: index for index, row in enumerate(supervisors)}
    selected = dev_topics(topics) if split == "dev" else [row for row in topics if row["split"] == split]
    listed = [row for row in selected if row["supervisor_id"] in position]
    results = []
    for source in LANGUAGES:
        queries = [row for row in listed if row[f"title_{source}"]]
        for target in LANGUAGES:
            result = {"direction": f"{source}->{target}", "queries": len(queries),
                      "without_title": len(listed) - len(queries),
                      "without_listed_supervisor": len(selected) - len(listed)}
            if queries:
                profiles = [row[f"profile_{target}"] for row in supervisors]
                if split == "dev":
                    profiles += [". ".join(other[f"title_{target}"] for other in train_topics(topics, row)
                                           if other[f"title_{target}"]) for row in queries]
                scores = model.similarity([row[f"title_{source}"] for row in queries], profiles)
                targets, rows = [position[row["supervisor_id"]] for row in queries], np.arange(len(queries))
                if split == "dev":
                    scores[rows, targets] = scores[rows, len(supervisors) + rows]
                found = ranks(scores[:, :len(supervisors)], targets)
                result.update(metrics(found), ranks=found)
            results.append(result)
    return results


def hits(found, same_language, k):
    """For each topic, the share of language pairs with its supervisor in the top k."""
    return np.mean([values <= k for (source, target), values in found.items()
                    if (source == target) == same_language], axis=0)


def compare(first, second):
    """Mean difference over topics with a 95% bootstrap interval."""
    difference = first - second
    sample = np.random.default_rng(0).integers(0, len(difference), (4000, len(difference)))
    return [float(difference.mean()), *np.percentile(difference[sample].mean(axis=1), [2.5, 97.5]).tolist()]


def summarize(found):
    """Average the language pairs for each model and compare every two models."""
    summary = []
    for same_language in (True, False):
        for k in (1, 5):
            values = {model: hits(by_pair, same_language, k) for model, by_pair in found.items()}
            summary.append({
                "metric": f"Recall@{k}, {'same language' if same_language else 'different languages'}",
                "models": {model: float(value.mean()) for model, value in values.items()},
                "differences": [{"models": [a, b], "mean_low_high": compare(values[a], values[b])}
                                for a, b in combinations(values, 2)]})
    return summary


def main(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--data", type=Path, default=DATA, help="folder with the unpacked dataset")
    parser.add_argument("--split", choices=("val", "dev", "test"), default="val")
    parser.add_argument("--model", action="append", metavar="NAME[@REVISION]",
                        help="tfidf or a sentence-transformers model; repeat for several (default: all three)")
    parser.add_argument("--output", type=Path, help="write the report as JSON")
    options = parser.parse_args(arguments)
    if not (options.data / "manifest.json").is_file():
        parser.error(f"no dataset in {options.data}; see the top of this script")

    topics, supervisors, source = load(options.data)
    report = {**source, "split": options.split, "supervisors": len(supervisors),
              "chance_recall_at_5": min(1.0, 5 / len(supervisors)),
              "hardware": f"{platform.platform()}, {os.cpu_count()} CPU", "models": []}
    print(f"{source['dataset']}, {options.split} split, {len(supervisors)} supervisors, "
          f"Recall@5 by chance {report['chance_recall_at_5']:.3f}")
    found = {}
    for spec in options.model or MODELS:
        start = time.perf_counter()
        try:
            model = load_model(spec)
        except Exception as error:
            report["models"].append({"model": spec, "unavailable": f"{type(error).__name__}: {error}"})
            print(f"\n{spec}: unavailable ({type(error).__name__})")
            continue
        loaded = time.perf_counter()
        directions = evaluate(model, topics, supervisors, options.split)
        found[spec] = {tuple(row["direction"].split("->")): row.pop("ranks") for row in directions if "ranks" in row}
        report["models"].append({"model": spec, **model.details, "load_seconds": round(loaded - start, 2),
                                 "processing_seconds": round(time.perf_counter() - loaded, 2),
                                 "directions": directions})
        print(f"\n{spec}\ntopic->profile  queries    R@1    R@3    R@5    MRR")
        for row in directions:
            values = [row.get(key) for key in ("recall_at_1", "recall_at_3", "recall_at_5", "mrr")]
            print(f"{row['direction']:<14}{row['queries']:>9}" +
                  "".join("    N/A" if value is None else f"{value:>7.3f}" for value in values))
    if options.split == "dev" and found:
        report["summary"] = summarize(found)
        for row in report["summary"]:
            print(f"\n{row['metric']}")
            for model, value in row["models"].items():
                print(f"  {value:.3f}  {model}")
            for item in row["differences"]:
                print("  {:+.3f} [{:+.3f}, {:+.3f}]  ".format(*item["mean_low_high"]) + " minus ".join(item["models"]))
    if options.output:
        options.output.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return 1 if any("unavailable" in item for item in report["models"]) else 0


if __name__ == "__main__":
    sys.exit(main())
