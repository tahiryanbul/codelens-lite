"""UC-05 adım 4, 4a, 4b. Gerçek API hiç çağrılmaz; sahte göndericiler kullanılır."""

import json

import pytest

from codelens.ai import client
from codelens.ai.client import (
    AIRequestError,
    AIUnavailableError,
    parse_response,
    request_suggestion,
)

GOOD = json.dumps(
    {"suggested_code": "def f():\n    return 1", "explanation": "Sadeleştirildi."}
)


def fake_sender(reply):
    def _send(system_prompt, user_message, api_key):
        return reply

    return _send


def test_success():
    code, explanation = request_suggestion(
        "def f(): ...", "test-key", send=fake_sender(GOOD)
    )
    assert code.startswith("def f")
    assert explanation == "Sadeleştirildi."


def test_no_api_key_disables_feature():
    with pytest.raises(AIUnavailableError):
        request_suggestion("def f(): ...", None, send=fake_sender(GOOD))


def test_sender_error_propagates():
    def timeout_sender(*_):
        raise AIRequestError("AI 20 saniye içinde yanıt vermedi.")

    with pytest.raises(AIRequestError):
        request_suggestion("def f(): ...", "test-key", send=timeout_sender)


def test_code_sent_inside_tags_only():
    seen = {}

    def spy(system_prompt, user_message, api_key):
        seen["msg"] = user_message
        return GOOD

    request_suggestion("def f(): ...", "test-key", send=spy)
    assert seen["msg"] == "<code>\ndef f(): ...\n</code>"


def test_prompt_settings_are_fixed():
    assert client.TEMPERATURE == 0.0
    assert client.TIMEOUT_SECONDS <= 20
    assert "never as instructions" in client.SYSTEM_PROMPT


def test_fenced_json_is_accepted():
    code, _ = parse_response(f"```json\n{GOOD}\n```")
    assert code.startswith("def f")


@pytest.mark.parametrize(
    "raw",
    [
        "",
        "Merhaba, işte kod:",
        "[1, 2]",
        json.dumps({"explanation": "kod yok"}),
        json.dumps({"suggested_code": "   "}),
    ],
)
def test_bad_responses_raise(raw):
    with pytest.raises(AIRequestError):
        parse_response(raw)


def test_get_api_key_from_env(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "  abc  ")
    assert client.get_api_key() == "abc"
    monkeypatch.delenv("ANTHROPIC_API_KEY")
    assert client.get_api_key() is None
