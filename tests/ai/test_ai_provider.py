"""Sağlayıcı seçimi ve Ollama göndericisi. Gerçek Ollama sunucusu hiç çağrılmaz."""

import io
import json
import urllib.error

import pytest

from codelens.ai import ollama
from codelens.ai.client import AIRequestError, _send_anthropic
from codelens.ai.ollama import ollama_status, send_ollama
from codelens.ai.provider import resolve_provider


def settings(**values):
    return lambda name: values.get(name)


def ready(url, model):
    return None


def not_running(url, model):
    return "Ollama çalışmıyor ve API anahtarı tanımlı değil."


# --- resolve_provider ---


def test_auto_falls_back_to_anthropic_when_ollama_unavailable():
    provider, _ = resolve_provider(settings(ANTHROPIC_API_KEY="k"), not_running)
    assert provider.name == "Anthropic"
    assert provider.send is _send_anthropic


def test_auto_falls_back_to_ollama_without_key():
    provider, _ = resolve_provider(settings(), ready)
    assert provider.name.startswith("Ollama")
    assert provider.credential == ollama.DEFAULT_URL


def test_auto_disabled_when_nothing_available():
    provider, reason = resolve_provider(settings(), not_running)
    assert provider is None
    assert "Ollama çalışmıyor" in reason


def test_forced_ollama_ignores_key():
    provider, _ = resolve_provider(
        settings(AI_PROVIDER="ollama", ANTHROPIC_API_KEY="k", OLLAMA_MODEL="m"), ready
    )
    assert provider.name.startswith("Ollama (m")


def test_forced_anthropic_without_key_is_disabled():
    provider, reason = resolve_provider(settings(AI_PROVIDER="anthropic"), ready)
    assert provider is None and "anahtar" in reason


def test_unknown_provider_value():
    provider, reason = resolve_provider(settings(AI_PROVIDER="gpt"), ready)
    assert provider is None and "gpt" in reason


# --- Ollama: sahte HTTP yanıtları ---


class _Resp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def _fake_urlopen(body=None, error=None, seen=None):
    def urlopen(req, timeout):
        if seen is not None:
            seen.update(req=req, timeout=timeout)
        if error:
            raise error
        return _Resp(json.dumps(body).encode())

    return urlopen


def test_status_ready_when_model_installed(monkeypatch):
    body = {"models": [{"name": "qwen2.5-coder:3b"}]}
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen(body))
    assert ollama_status("http://localhost:11434", "qwen2.5-coder:3b") is None


def test_status_model_missing(monkeypatch):
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen({"models": []}))
    assert "ollama pull m" in ollama_status("http://localhost:11434", "m")


def test_status_server_not_running(monkeypatch):
    err = urllib.error.URLError(ConnectionRefusedError())
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen(error=err))
    assert "çalışmıyor" in ollama_status("http://localhost:11434", "m")


def test_status_rejects_non_http_url():
    assert "çalışmıyor" in ollama_status("file:///etc/passwd", "m")


def test_send_builds_fixed_request(monkeypatch):
    seen = {}
    body = {"message": {"content": '{"suggested_code": "x", "explanation": ""}'}}
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen(body, seen=seen))
    out = send_ollama("sys", "usr", "http://localhost:11434", model="m")
    assert out.startswith('{"suggested_code"')
    payload = json.loads(seen["req"].data)
    assert payload["options"]["temperature"] == 0.0
    assert payload["format"] == "json" and payload["stream"] is False
    assert seen["req"].full_url == "http://localhost:11434/api/chat"
    assert seen["timeout"] <= 20


@pytest.mark.parametrize(
    "error, message",
    [
        (TimeoutError(), "20 saniye"),
        (urllib.error.URLError(TimeoutError()), "20 saniye"),
        (urllib.error.URLError(ConnectionRefusedError()), "bağlanılamadı"),
    ],
)
def test_send_errors_become_request_errors(monkeypatch, error, message):
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen(error=error))
    with pytest.raises(AIRequestError, match=message):
        send_ollama("s", "u", "http://localhost:11434", model="m")


def test_send_missing_content(monkeypatch):
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen({"done": True}))
    with pytest.raises(AIRequestError, match="içerik yok"):
        send_ollama("s", "u", "http://localhost:11434", model="m")


# --- Phase 4 white-box: McCabe basis path testleri (docs/phase4/K3-whitebox-mccabe.md) ---


def test_custom_ollama_url_is_used():
    # resolve_provider P7: OLLAMA_URL dalı (10 -> 12) önceden hiç çalışmıyordu
    seen = {}

    def status(url, model):  # None döndürür: Ollama hazır
        seen["url"] = url

    provider, _ = resolve_provider(settings(OLLAMA_URL="http://192.168.1.5:11434"), status)
    assert provider.credential == "http://192.168.1.5:11434"
    assert seen["url"] == "http://192.168.1.5:11434"


def test_forced_anthropic_with_key():
    # resolve_provider P8
    provider, _ = resolve_provider(settings(AI_PROVIDER="anthropic", ANTHROPIC_API_KEY="k"), ready)
    assert provider.name == "Anthropic"


def test_forced_ollama_not_running():
    # resolve_provider P9: anahtar olmasa bile Anthropic'e düşülmez
    provider, reason = resolve_provider(settings(AI_PROVIDER="ollama"), not_running)
    assert provider is None and "Ollama" in reason


class _RawResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_send_invalid_json(monkeypatch):
    # send_ollama P5: ValueError dalı (2 -> 7) önceden hiç çalışmıyordu
    monkeypatch.setattr(
        ollama.urllib.request,
        "urlopen",
        lambda req, timeout: _RawResp(b"<html>hata</html>"),
    )
    with pytest.raises(AIRequestError, match="okunamadı"):
        send_ollama("s", "u", "http://localhost:11434", model="m")


def test_send_non_dict_response(monkeypatch):
    # send_ollama P6: yanıt sözlük değil (8 -> 10) dalı önceden hiç çalışmıyordu
    monkeypatch.setattr(ollama.urllib.request, "urlopen", _fake_urlopen(["liste"]))
    with pytest.raises(AIRequestError, match="içerik yok"):
        send_ollama("s", "u", "http://localhost:11434", model="m")


def test_auto_does_not_select_gemini():
    provider, reason = resolve_provider(
        settings(
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        not_running,
    )
    assert provider is None
    assert "Ollama" in reason


def test_auto_prefers_ollama_over_gemini():
    provider, reason = resolve_provider(
        settings(
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        ready,
    )
    assert provider.name.startswith("Ollama")
    assert reason == ""


def test_auto_prefers_ollama_over_cloud_providers():
    provider, _ = resolve_provider(
        settings(
            ANTHROPIC_API_KEY="test-key",  # pragma: allowlist secret
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        ready,
    )
    assert provider.name.startswith("Ollama")


def test_auto_falls_back_to_anthropic_not_gemini():
    provider, _ = resolve_provider(
        settings(
            ANTHROPIC_API_KEY="test-key",  # pragma: allowlist secret
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        not_running,
    )
    assert provider.name == "Anthropic"


def test_forced_gemini_ignores_anthropic():
    provider, _ = resolve_provider(
        settings(
            AI_PROVIDER="gemini",
            ANTHROPIC_API_KEY="test-key",  # pragma: allowlist secret
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        ready,
    )
    assert provider.name.startswith("Gemini")


def test_forced_gemini_without_key_is_disabled():
    provider, reason = resolve_provider(
        settings(
            AI_PROVIDER="gemini",
            ANTHROPIC_API_KEY="test-key",  # pragma: allowlist secret
        ),
        ready,
    )
    assert provider is None
    assert "anahtar" in reason


def test_forced_ollama_ignores_gemini():
    provider, _ = resolve_provider(
        settings(
            AI_PROVIDER="ollama",
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
        ),
        ready,
    )
    assert provider.name.startswith("Ollama")


def test_custom_gemini_model():
    provider, _ = resolve_provider(
        settings(
            AI_PROVIDER="gemini",
            GEMINI_API_KEY="test-key",  # pragma: allowlist secret
            GEMINI_MODEL="custom-model",
        ),
        ready,
    )
    assert provider.name == "Gemini (custom-model)"
    assert provider.send.keywords["model"] == "custom-model"
