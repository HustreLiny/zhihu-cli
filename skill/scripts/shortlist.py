"""Project a public zhihu --json list on stdin into compact reading candidates."""

import json
import re
import sys
from html import unescape


def identifier(value):
    text = str(value)
    return text if re.fullmatch(r"[1-9][0-9]*", text) else None


def snippet(value):
    """Handle both HTML and the ordered text blocks used by pins."""
    if isinstance(value, list):
        return " ".join(filter(None, map(snippet, value)))
    if isinstance(value, dict):
        return snippet(value.get("text") or value.get("content") or value.get("html"))
    if not isinstance(value, str):
        return ""
    value = re.sub(r"<(?:br\b|/(?:p|div|li|h[1-6])\b)[^>]*>", " ", value, flags=re.I)
    return " ".join(unescape(re.sub(r"</?[a-zA-Z][^>]*>", "", value)).split())


def candidate(row, parent):
    if not isinstance(row, dict):
        return None
    obj = row.get("object", row.get("target", row))
    if not isinstance(obj, dict):
        return None
    # Rankings can wrap a question. Answers have their own IDs and stay distinct.
    kind = obj.get("type")
    if obj is row and not kind and "id" not in row and isinstance(row.get("question"), dict):
        obj = row["question"]
        kind = "question"
    if parent and not kind:
        kind = "answer"
    item_id = identifier(obj.get("id"))
    if not item_id or kind not in ("question", "answer", "article", "pin", "topic"):
        return None

    item = {"type": kind, "id": item_id}
    if kind == "answer":
        question = obj.get("question") or parent
        if isinstance(question, dict):
            item["question_id"] = identifier(question.get("id"))
            item["title"] = snippet(question.get("title"))[:140]
    if not item.get("title"):
        item["title"] = snippet(obj.get("title") or obj.get("name"))[:140]
    author = obj.get("author")
    if isinstance(author, dict):
        item["author"] = snippet(author.get("name"))[:60]
    item["excerpt"] = snippet(obj.get("excerpt") or obj.get("content"))[:120]
    dates = ("created_time", "updated_time", "created", "updated", "published_time")
    for key in (*dates, "voteup_count", "comment_count"):
        if type(obj.get(key)) in (int, str):
            item[key] = obj[key]
    return {k: v for k, v in item.items() if v is not None and v != ""}


def shortlist(payload):
    if not isinstance(payload, dict) or "error" in payload:
        raise ValueError("Expected a successful zhihu --json response")
    page = payload
    parent = None
    if "data" not in payload:
        if "answers" in payload:
            parent, page = payload, payload["answers"]
        else:
            page = payload.get("questions")
    if not isinstance(page, dict) or not isinstance(page.get("data"), list):
        raise ValueError("Expected a list in data, answers.data or questions.data")

    items = []
    seen = set()
    skipped = duplicates = 0
    for row in page["data"]:
        item = candidate(row, parent)
        if item is None:
            skipped += 1
            continue
        key = (item["type"], item["id"])
        if key in seen:
            duplicates += 1
            continue
        seen.add(key)
        items.append(item)
    return {"items": items, "duplicates": duplicates, "skipped": skipped}


if __name__ == "__main__":
    try:
        result = shortlist(json.load(sys.stdin.buffer))
    except ValueError as exc:
        sys.exit(f"shortlist: {exc}")
    print(json.dumps(result, ensure_ascii=False))
