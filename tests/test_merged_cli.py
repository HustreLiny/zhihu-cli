"""Compatibility between the base CLI, Plus commands, and read-only sessions."""

import json
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from tests.test_cli import _make_mock_client
from zhihu_cli.cli import READ_ONLY_COMMANDS, cli
from zhihu_cli.exceptions import DataFetchError

# Exercise command dispatch before it can ask for confirmation, read a file or open a client.
PLUS_MUTATIONS = (
    "comment",
    "reply",
    "like-comment",
    "delete-comment",
    "dm-read",
    "dm-reply",
    "create-collection",
    "delete-collection",
    "collect",
    "like-article",
    "like-pin",
    "follow-user",
    "history-add",
    "history-touch",
    "history-clear",
    "notifications-read",
    "save-draft",
    "publish-answer",
    "edit-answer",
    "delete-answer",
)


@pytest.mark.parametrize("flag", ["--readonly", "--read-only"])
@pytest.mark.parametrize("command", PLUS_MUTATIONS)
def test_readonly_blocks_plus_before_parsing_or_auth(flag, command):
    with patch("zhihu_cli.client.ZhihuClient") as client:
        result = CliRunner().invoke(cli, [flag, command])
    assert result.exit_code == 2
    assert "read-only mode" in result.output
    client.assert_not_called()


def test_all_commands_have_an_explicit_read_only_policy():
    writes = {
        "ask",
        "article",
        "pin",
        "vote",
        "follow-question",
        "delete-question",
        "delete-article",
        "delete-pin",
        *PLUS_MUTATIONS,
    }
    assert set(cli.commands) == READ_ONLY_COMMANDS | writes
    assert READ_ONLY_COMMANDS.isdisjoint(writes)


PREVIEW_COMMANDS = [
    ["comment", "123", "Example"],
    ["reply", "123", "456", "Example"],
    ["publish-answer", "123", "Example"],
    ["dm-reply", "a" * 32, "Example"],
]


@pytest.mark.parametrize("args", PREVIEW_COMMANDS)
@pytest.mark.parametrize("flags", [[], ["--dry-run"]])
def test_preview_is_offline_and_explicit_send_is_required(args, flags):
    with patch("zhihu_cli.commands.content.get_cookie_string") as cookie:
        result = CliRunner().invoke(cli, [*args, *flags, "--json"])
    cookie.assert_not_called()
    assert result.exit_code == 0, result.output
    assert json.loads(result.stdout)["dry_run"] is True


@pytest.mark.parametrize("args", PREVIEW_COMMANDS)
def test_conflicting_send_flags_are_rejected_before_auth(args):
    with patch("zhihu_cli.commands.content.get_cookie_string") as cookie:
        result = CliRunner().invoke(cli, [*args, "--dry-run", "--execute"])
    assert result.exit_code == 2
    assert "--dry-run" in result.output and "--execute" in result.output
    cookie.assert_not_called()


@pytest.mark.parametrize("args", PREVIEW_COMMANDS)
def test_execution_guard_wins_over_defaults_and_flags(args):
    with patch("zhihu_cli.commands.content.get_cookie_string") as cookie:
        preview = CliRunner().invoke(cli, args, default_map={args[0]: {"execute": True}})
        blocked = CliRunner().invoke(cli, ["--readonly", *args, "--execute"])
    assert preview.exit_code == 0 and json.loads(preview.stdout)["dry_run"]
    assert blocked.exit_code == 2 and "read-only mode" in blocked.output
    cookie.assert_not_called()


@pytest.mark.parametrize("value", ["123", "https://zhuanlan.zhihu.com/p/123?utm=test#title"])
def test_article_detail_by_id_or_url(value, saved_cookies):
    article = {"id": 123, "title": "Example article", "content": "<p>Body</p>"}
    client = _make_mock_client(get_article=article)
    with patch("zhihu_cli.client.ZhihuClient", return_value=client):
        result = CliRunner().invoke(cli, ["--readonly", "article-detail", value, "--json"])
    assert result.exit_code == 0
    assert json.loads(result.stdout) == article
    client.get_article.assert_called_once_with("123")


@pytest.mark.parametrize(
    "value",
    [
        "0",
        "https://zhuanlan.zhihu.com/p/0",
        "https://example.org/p/123",
        "https://zhuanlan.zhihu.com@other.invalid/p/1",
        "https://zhuanlan.zhihu.com/p/1/other",
    ],
)
def test_article_detail_validates_target_before_auth(value):
    with patch("zhihu_cli.commands.content.get_cookie_string") as cookie:
        result = CliRunner().invoke(cli, ["article-detail", value])
    assert result.exit_code == 2
    cookie.assert_not_called()


def test_json_feed_enriches_only_requested_items(saved_cookies):
    rows = [{"target": {"type": "article", "id": i}} for i in range(1, 7)]
    client = _make_mock_client(
        get_feed={"data": rows}, get_article={"content": "Body"}, get_comments={"data": []}
    )
    with patch("zhihu_cli.client.ZhihuClient", return_value=client):
        result = CliRunner().invoke(cli, ["--readonly", "feeds", "--limit", "1", "--json"])
    assert result.exit_code == 0
    assert len(json.loads(result.stdout)["data"]) == 1
    client.get_article.assert_called_once_with("1")
    client.get_comments.assert_called_once()


def test_ask_hint_does_not_corrupt_json(saved_cookies):
    client = _make_mock_client(create_question={"id": 123})
    with patch("zhihu_cli.client.ZhihuClient", return_value=client):
        result = CliRunner().invoke(cli, ["ask", "Question", "--json"])
    assert result.exit_code == 0
    assert json.loads(result.stdout) == {"id": 123}
    assert client.create_question.call_args.kwargs["title"] == "Question？"


def test_text_feed_keeps_comments_when_detail_is_unavailable(saved_cookies):
    client = _make_mock_client(
        get_feed={"data": [{"target": {"id": "1", "type": "answer", "excerpt": "Excerpt"}}]},
        get_comments={"data": [{"content": "Still visible"}]},
    )
    client.get_answer.side_effect = DataFetchError("detail unavailable")
    with patch("zhihu_cli.client.ZhihuClient", return_value=client):
        result = CliRunner().invoke(cli, ["feeds"])
    assert result.exit_code == 0
    assert "Excerpt" in result.stdout and "Still visible" in result.stdout
    assert "detail unavailable" in result.stderr


def test_topic_stats_remain_visible_on_partial_failure(saved_cookies):
    client = _make_mock_client(
        get_topic={"name": "Example", "followers_count": 321, "questions_count": 65}
    )
    client.get_topic_hot_questions.side_effect = DataFetchError("Restricted (40362)")
    with patch("zhihu_cli.client.ZhihuClient", return_value=client):
        result = CliRunner().invoke(cli, ["topic", "1"])
    assert result.exit_code == 0
    assert "321 Followers" in result.stdout and "65 Questions" in result.stdout
    assert "40362" in result.stderr


def test_generic_readonly_cursor_cannot_open_a_conversation(saved_cookies):
    with patch("requests.Session.get") as get:
        result = CliRunner().invoke(
            cli,
            ["--readonly", "feed", "--next-url", "https://www.zhihu.com/api/v4/chat?after_id=42"],
        )
    assert result.exit_code == 1
    assert "dm-read" in result.output
    get.assert_not_called()
