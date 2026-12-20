"""Gemini sender tests without real API calls."""

from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from google import genai

from codelens.ai.client import (
    AIRequestError,
    request_suggestion,
)
from codelens.ai.gemini import DEFAULT_MODEL, send_gemini


@pytest.fixture
def fake_client(monkeypatch):
    client = MagicMock()
    client.__enter__.return_value = client
    factory = MagicMock(return_value=client)
    monkeypatch.setattr(genai, "Client", factory)
    return client, factory


def test_send_builds_correct_request(fake_client):
    client, factory = fake_client
    raw = '{"suggested_code": "def f(): pass"}'
    client.models.generate_content.return_value = SimpleNamespace(text=raw)

    assert send_gemini("sys", "usr", "test-key") == raw

    options = factory.call_args.kwargs["http_options"]
    assert options.timeout == 20000
    assert options.retry_options.attempts == 1
    assert factory.call_args.kwargs["api_key"] == "test-key"  # pragma: allowlist secret
    assert factory.call_args.kwargs["vertexai"] is False

    request = client.models.generate_content.call_args.kwargs
    assert request["model"] == DEFAULT_MODEL
    assert request["contents"] == "usr"
    assert request["config"].system_instruction == "sys"
    assert request["config"].temperature == 0.0
    assert request["config"].max_output_tokens == 2000
    assert request["config"].response_mime_type == "application/json"


@pytest.mark.parametrize("content", [None, "", "   "])
def test_empty_response(fake_client, content):
    client, _ = fake_client
    client.models.generate_content.return_value = SimpleNamespace(text=content)

    with pytest.raises(AIRequestError, match="içerik yok"):
        send_gemini("sys", "usr", "test-key")


def test_api_error_is_sanitized(fake_client):
    client, _ = fake_client
    client.models.generate_content.side_effect = RuntimeError("sensitive error detail")

    with pytest.raises(AIRequestError) as exc:
        send_gemini("sys", "usr", "test-key")

    assert "sensitive error detail" not in str(exc.value)


def test_custom_model(fake_client):
    client, _ = fake_client
    client.models.generate_content.return_value = SimpleNamespace(text="{}")

    send_gemini("sys", "usr", "test-key", model="custom-model")

    request = client.models.generate_content.call_args.kwargs
    assert request["model"] == "custom-model"


def test_shared_response_parser(fake_client):
    client, _ = fake_client
    client.models.generate_content.return_value = SimpleNamespace(
        text='{"suggested_code": "def f(): pass", "explanation": "ok"}'
    )

    code, explanation = request_suggestion("def f(): pass", "test-key", send=send_gemini)

    assert code == "def f(): pass"
    assert explanation == "ok"


def test_invalid_json_rejected(fake_client):
    client, _ = fake_client
    client.models.generate_content.return_value = SimpleNamespace(text="not json")

    with pytest.raises(AIRequestError, match="JSON"):
        request_suggestion("def f(): pass", "test-key", send=send_gemini)


def test_missing_sdk(monkeypatch):
    import builtins

    from codelens.ai.client import AIUnavailableError

    original_import = builtins.__import__

    def blocked_import(name, *args, **kwargs):
        if name == "google":
            raise ImportError("Simulated missing SDK")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", blocked_import)

    with pytest.raises(AIUnavailableError, match="google-genai"):
        send_gemini("sys", "usr", "test-key")


def test_gemini_receives_masked_source_after_consent(fake_client, monkeypatch):
    from streamlit.testing.v1 import AppTest

    from codelens.ai import ui
    from codelens.ai.masking import MASK
    from codelens.ai.provider import Provider

    client, _ = fake_client
    client.models.generate_content.return_value = SimpleNamespace(
        text='{"suggested_code": "def f(): return 1", "explanation": "test"}'
    )

    monkeypatch.setattr(
        ui,
        "_provider",
        lambda: (Provider("Gemini (test-model)", "test-key", send_gemini), ""),
    )

    def app():
        from codelens.ai.ui import render_ai_panel
        from codelens.models import FunctionMetric, SourceFile

        body = (
            "def f():\n"
            '    password = "dummy-pass-123"\n'  # pragma: allowlist secret
            "    # token: dummy-token-456\n"
            '    email = "demo@example.com"\n'
            "    return 1\n"
        )
        render_ai_panel(
            [SourceFile("a.py", body, 5)],
            [FunctionMetric("a.py", "f", 1, 5, 1, "A")],
        )

    at = AppTest.from_function(app).run()
    assert not at.exception
    assert at.button[0].disabled
    client.models.generate_content.assert_not_called()

    at.checkbox[0].check().run()
    assert not at.button[0].disabled
    client.models.generate_content.assert_not_called()

    at.button[0].click().run()
    assert not at.exception
    assert not at.error

    client.models.generate_content.assert_called_once()
    request = client.models.generate_content.call_args.kwargs
    payload = request["contents"]

    for value in ("dummy-pass-123", "dummy-token-456", "demo@example.com"):
        assert value not in payload

    assert f'password = "{MASK}"' in payload
    assert f"# token: {MASK}" in payload
    assert f'email = "{MASK}"' in payload
    assert "def f():" in payload
    assert "return 1" in payload
    assert any("3 gizli bilgi maskelendi" in info.value for info in at.info)
