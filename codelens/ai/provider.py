"""AI sağlayıcısı seçimi (ADR-003).

Ayarlar:
- AI_PROVIDER: auto, anthropic, gemini veya ollama
- ANTHROPIC_API_KEY
- GEMINI_API_KEY, GEMINI_MODEL
- OLLAMA_URL, OLLAMA_MODEL

Auto önceliği: Ollama, Anthropic.
Gemini yalnızca açık sağlayıcı seçimiyle kullanılır.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from codelens.ai.client import Sender, _send_anthropic
from codelens.ai.gemini import DEFAULT_MODEL as GEMINI_DEFAULT_MODEL
from codelens.ai.gemini import send_gemini
from codelens.ai.ollama import DEFAULT_MODEL, DEFAULT_URL, send_ollama

GetSetting = Callable[[str], str | None]
StatusCheck = Callable[[str, str], str | None]


@dataclass(frozen=True)
class Provider:
    name: str
    credential: str
    send: Sender


def _cloud_provider(get: GetSetting, choice: str) -> Provider | None:
    if choice in ("auto", "anthropic"):
        key = get("ANTHROPIC_API_KEY")
        if key:
            return Provider("Anthropic", key, _send_anthropic)

    if choice == "gemini":
        key = get("GEMINI_API_KEY")
        if key:
            model = get("GEMINI_MODEL") or GEMINI_DEFAULT_MODEL
            return Provider(
                f"Gemini ({model})",
                key,
                partial(send_gemini, model=model),
            )

    return None


def _local_provider(get: GetSetting, ollama_status: StatusCheck) -> tuple[Provider | None, str]:
    url = get("OLLAMA_URL") or DEFAULT_URL
    model = get("OLLAMA_MODEL") or DEFAULT_MODEL
    reason = ollama_status(url, model)
    if reason:
        return None, reason
    return Provider(
        f"Ollama ({model}, yerel)",
        url,
        partial(send_ollama, model=model),
    ), ""


def resolve_provider(get: GetSetting, ollama_status: StatusCheck) -> tuple[Provider | None, str]:
    """(sağlayıcı, kapalıysa nedeni) döndürür."""
    choice = (get("AI_PROVIDER") or "auto").strip().lower()
    if choice not in ("auto", "anthropic", "gemini", "ollama"):
        return None, f"Bilinmeyen AI_PROVIDER değeri: {choice}"

    if choice in ("anthropic", "gemini"):
        provider = _cloud_provider(get, choice)
        if provider is not None:
            return provider, ""
        return None, "API anahtarı tanımlı değil."

    provider, reason = _local_provider(get, ollama_status)
    if provider is not None or choice == "ollama":
        return provider, reason

    provider = _cloud_provider(get, choice)
    if provider is not None:
        return provider, ""

    return None, reason
