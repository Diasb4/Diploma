"""Check the starter data, then test word TF-IDF on aligned translations.

Run from the repository root with python -m experiments.starter_retrieval.
"""
import hashlib
import json
from pathlib import Path

from src.nlp.embedder import SemanticEmbedder

DATA = Path(__file__).resolve().parents[1] / "data" / "starter"


def read_sample(item):
    raw = (DATA / item["file"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != item["sha256"]:
        raise ValueError(f"Checksum mismatch for {item['file']}")
    rows = [json.loads(line) for line in raw.decode("utf-8").splitlines()]
    if len(rows) != item["records"] or any(set(r) != set(item["fields"]) for r in rows):
        raise ValueError(f"Unexpected structure in {item['file']}")
    return rows


def main():
    metadata = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    samples = {s["file"]: read_sample(s) for s in metadata["samples"]}
    works = samples["openalex_aitu_article_metadata.jsonl"]
    aligned = samples["flores101_devtest_en_ru_kk.jsonl"]
    for rows, key in ((works, "openalex_id"), (works, "title"),
                      (aligned, "line_1based"), (aligned, "eng"),
                      (aligned, "rus"), (aligned, "kaz")):
        values = [str(row[key] or "").strip() for row in rows]
        print(key, "unique", len(set(values)), "blank", values.count(""))
    print("direction\tqueries\tunique correct first\tpositive aligned\tzero row")
    for src, tgt in [("eng", "rus"), ("eng", "kaz"), ("rus", "kaz")]:
        sims = SemanticEmbedder(use_neural=False).compute_similarity_matrix(
            [row[src] for row in aligned], [row[tgt] for row in aligned]
        )
        best = sims.max(axis=1)
        positive = sims.diagonal() > 0
        unique = (sims == best[:, None]).sum(axis=1) == 1
        correct = (sims.diagonal() == best) & positive & unique
        print(f"{src}->{tgt}", len(aligned), correct.sum(), positive.sum(),
              (best == 0).sum(), sep="\t")


if __name__ == "__main__":
    main()
