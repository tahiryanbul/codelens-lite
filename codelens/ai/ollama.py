"""Yerel Ollama sunucusu üzerinden AI önerisi (ADR-003, revizyon 1).

Ek kütüphane gerektirmez: yalnızca standart kütüphanenin urllib modülü kullanılır.
Kod bilgisayardan dışarı çıkmaz; maskeleme yine de uygulanır (savunma katmanı).
"""

import json
import urllib.error
import urllib.request
from urllib.parse import urlparse

from codelens.ai.client import (
    MAX_TOKENS,
    TEMPERATURE,
    TOTAL_TIME_BUDGET_SECONDS,
    AIRequestError,
)

DEFAULT_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5-coder:3b"
STATUS_TIMEOUT_SECONDS = 1  # sunucu açık mı diye bakarken sayfa beklemesin


def _endpoint(base_url: str, path: str) -> str:
    """Yalnızca http/https adreslerine izin verir (file:// gibi şemalar reddedilir)."""
    if urlparse(base_url).scheme not in ("http", "https"):
        raise AIRequestError("Ollama adresi http veya https ile başlamalı.")
    return base_url.rstrip("/") + path


def _model_installed(names: list[str], model: str) -> bool:
    return any(n == model or n.startswith(model + ":") for n in names)


def ollama_status(base_url: str, model: str) -> str | None:
    """Ollama kullanıma hazırsa None, değilse kullanıcıya gösterilecek nedeni döndürür."""
    try:
        url = _endpoint(base_url, "/api/tags")
        # B310: adresin şeması _endpoint içinde http/https olarak doğrulanır.
        with urllib.request.urlopen(url, timeout=STATUS_TIMEOUT_SECONDS) as resp:  # nosec B310
            names = [m.get("name", "") for m in json.load(resp).get("models", [])]
    except (AIRequestError, OSError, ValueError):
        return "Ollama çalışmıyor. Ollama sunucusunun açık olduğunu kontrol edin."
    if not _model_installed(names, model):
        return f"Ollama'da '{model}' modeli kurulu değil (ollama pull {model})."
    return None


def send_ollama(system_prompt: str, user_message: str, base_url: str, *, model: str) -> str:
    """client.Sender imzasına uyar; üçüncü parametre anahtar yerine sunucu adresidir."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": TEMPERATURE, "num_predict": MAX_TOKENS},
    }
    request = urllib.request.Request(
        _endpoint(base_url, "/api/chat"),
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        # B310: adresin şeması _endpoint içinde http/https olarak doğrulanır.
        with urllib.request.urlopen(request, timeout=TOTAL_TIME_BUDGET_SECONDS) as resp:  # nosec B310
            data = json.load(resp)
    except TimeoutError as exc:
        raise AIRequestError(
            f"AI {TOTAL_TIME_BUDGET_SECONDS} saniye içinde yanıt vermedi."
        ) from exc
    except urllib.error.URLError as exc:
        if isinstance(exc.reason, TimeoutError):
            raise AIRequestError(
                f"AI {TOTAL_TIME_BUDGET_SECONDS} saniye içinde yanıt vermedi."
            ) from exc
        raise AIRequestError("Ollama'ya bağlanılamadı. Ollama açık mı?") from exc
    except ValueError as exc:
        raise AIRequestError("Ollama yanıtı okunamadı.") from exc
    content = data.get("message", {}).get("content") if isinstance(data, dict) else None
    if not isinstance(content, str):
        raise AIRequestError("Ollama yanıtında içerik yok.")
    return content
