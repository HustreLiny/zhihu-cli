"""Exercise the standalone Skill helper with public-content fixtures only."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skill" / "scripts" / "shortlist.py"


def run_helper(payload):
    return subprocess.run(
        [sys.executable, "-I", "-X", "utf8", str(SCRIPT)],
        input=json.dumps(payload, ensure_ascii=False),
        capture_output=True,
        encoding="utf-8",
    )


def test_mixed_search_preserves_distinct_answers_and_exact_ids():
    qid = 2080378547047241207
    question = {"id": qid, "title": "<em>通勤</em>体验"}
    first = {"type": "answer", "id": qid + 1, "question": question, "voteup_count": 0}
    rows = [
        {"object": first},
        {"target": dict(first, id=str(qid + 1))},
        dict(first, id=qid + 2),
        {"question": question},
        {"type": "article", "id": qid, "content": "长" * 500},
        {"type": "answer", "id": float(qid)},
        {"object": None},
    ]
    result = run_helper({"data": rows})
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert (data["duplicates"], data["skipped"]) == (1, 2)
    a, b, q, article = data["items"]
    assert a["id"] == str(qid + 1) and b["id"] == str(qid + 2)
    assert a["question_id"] == b["question_id"] == q["id"] == str(qid)
    assert a["title"] == "通勤体验" and a["voteup_count"] == 0
    assert article["excerpt"] == "长" * 120


def test_question_and_topic_wrappers():
    answer = {"id": 456, "content": "<p>早晚高峰</p>"}
    question = {"id": 123, "title": "通勤", "answers": {"data": [answer]}}
    item = json.loads(run_helper(question).stdout)["items"][0]
    assert (item["type"], item["question_id"], item["excerpt"]) == ("answer", "123", "早晚高峰")
    pin = {"type": "pin", "id": "987", "content": [{"text": "晴"}, {"html": "<b>风大</b>"}]}
    topic = {"questions": {"data": [{"target": pin}]}}
    assert json.loads(run_helper(topic).stdout)["items"][0]["excerpt"] == "晴 风大"


@pytest.mark.parametrize("payload", [{"error": {"code": 40362}}, {"data": None}, {}])
def test_failed_or_malformed_response_is_not_an_empty_result(payload):
    result = run_helper(payload)
    assert result.returncode != 0 and result.stderr and not result.stdout


def test_empty_success():
    result = run_helper({"data": []})
    assert result.returncode == 0
    assert json.loads(result.stdout) == {"items": [], "duplicates": 0, "skipped": 0}
