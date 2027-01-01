import hashlib
import json
import sys
import types

import numpy as np
import pytest

from experiments import topic_supervisor_recall as recall

TOPICS = [
    ("TOP-1", "val", "SUP-1", "Crop disease detection", "Выявление болезней растений"),
    ("TOP-2", "val", "SUP-2", "Phishing message detection", ""),
    ("TOP-3", "val", "SUP-9", "Phishing website detection", "Выявление фишинговых сайтов"),
    ("TOP-4", "test", "SUP-1", "Crop yield forecast", "Прогноз урожая растений"),
]
SUPERVISORS = [
    ("SUP-1", "Crop monitoring. Plant disease recognition", "Мониторинг растений"),
    ("SUP-2", "Phishing detection. Network security", "Выявление фишинговых писем"),
]


@pytest.fixture
def data(tmp_path):
    files = {
        "topics.jsonl": [dict(topic_id=i, split=s, supervisor_id=v, title_en=en, title_kk="", title_ru=ru)
                         for i, s, v, en, ru in TOPICS],
        "supervisors.jsonl": [dict(supervisor_id=i, profile_en=en, profile_kk="", profile_ru=ru)
                              for i, en, ru in SUPERVISORS],
    }
    manifest = {"dataset": "sample", "files": []}
    for name, rows in files.items():
        raw = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()
        (tmp_path / name).write_bytes(raw)
        manifest["files"].append({"file": name, "records": len(rows), "sha256": hashlib.sha256(raw).hexdigest()})
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    return tmp_path


def test_ranks_count_equal_scores_against_the_recorded_supervisor():
    scores = np.array([[0.9, 0.1, 0.2], [0.5, 0.5, 0.1], [0.0, 0.0, 0.0]])
    assert recall.ranks(scores, [0, 1, 2]).tolist() == [1, 2, 3]


def test_metrics_follow_the_verification_plan():
    result = recall.metrics(np.array([1, 2, 4, 10]))
    assert (result["recall_at_1"], result["recall_at_3"], result["recall_at_5"]) == (0.25, 0.5, 0.75)
    assert result["mrr"] == pytest.approx((1 + 1 / 2 + 1 / 4 + 1 / 10) / 4)


def test_changed_file_is_rejected(data):
    with (data / "topics.jsonl").open("a", encoding="utf-8") as file:
        file.write("{}\n")
    with pytest.raises(ValueError, match="topics.jsonl"):
        recall.load(data)


def test_unusable_topics_are_excluded_and_counted(data):
    topics, supervisors, _ = recall.load(data)
    rows = recall.evaluate(recall.TfidfModel(), topics, supervisors, "val")
    by_direction = {row["direction"]: row for row in rows}
    assert by_direction["en->en"]["queries"] == 2
    assert by_direction["en->en"]["without_listed_supervisor"] == 1
    assert by_direction["en->en"]["recall_at_1"] == 1.0
    assert by_direction["ru->ru"]["queries"] == 1
    assert by_direction["ru->ru"]["without_title"] == 1
    assert by_direction["kk->en"] == {"direction": "kk->en", "queries": 0, "without_title": 2,
                                      "without_listed_supervisor": 1}


def test_unavailable_model_is_reported_and_not_replaced(data, tmp_path, monkeypatch, capsys):
    def refuse(*args, **kwargs):
        raise OSError("no such model")

    monkeypatch.setitem(sys.modules, "sentence_transformers",
                        types.SimpleNamespace(SentenceTransformer=refuse, __version__="0"))
    output = tmp_path / "report.json"
    status = recall.main(["--data", str(data), "--model", "tfidf", "--model", "some/model", "--output", str(output)])
    report = json.loads(output.read_text(encoding="utf-8"))
    assert status == 1
    assert "directions" in report["models"][0]
    assert report["models"][1] == {"model": "some/model", "unavailable": "OSError: no such model"}
    assert "some/model: unavailable" in capsys.readouterr().out


def test_report_contains_no_rows_of_the_dataset(data, tmp_path):
    output = tmp_path / "report.json"
    assert recall.main(["--data", str(data), "--model", "tfidf", "--output", str(output)]) == 0
    text = output.read_text(encoding="utf-8")
    assert json.loads(text)["split"] == "val"
    assert not any(value in text for row in TOPICS for value in (row[0], row[2], row[3]))
