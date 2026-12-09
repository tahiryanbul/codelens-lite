"""Hangi AI sağlayıcısının kullanılacağına karar verir (ADR-003, revizyon 1).

Ayar adları (.streamlit/secrets.toml veya ortam değişkeni):
- AI_PROVIDER: "auto" (varsayılan), "anthropic" veya "ollama"
- ANTHROPIC_API_KEY
- OLLAMA_URL (varsayılan http://localhost:11434), OLLAMA_MODEL

"auto" modunda: anahtar varsa Anthropic, yoksa Ollama çalışıyorsa Ollama,
hiçbiri yoksa özellik kapalı (UC-05 4b). Streamlit Cloud'da Ollama'ya
erişilemediği için orada özellik anahtar yoksa kapalı kalır.
"""

from collections.abc import Callable
from dataclasses import dataclass
from functools import partial

from codelens.ai.client import Sender, _send_anthropic
from codelens.ai.ollama import DEFAULT_MODEL, DEFAULT_URL, send_ollama

GetSetting = Callable[[str], str | None]
StatusCheck = Callable[[str, str], str | None]  # (adres, model) -> neden veya None


@dataclass(frozen=True)
class Provider:
    name: str
    credential: str  # Anthropic için API anahtarı, Ollama için sunucu adresi
    send: Sender


def resolve_provider(
    get: GetSetting, ollama_status: StatusCheck
) -> tuple[Provider | None, str]:
    """(sağlayıcı, kapalıysa nedeni) döndürür."""
    choice = (get("AI_PROVIDER") or "auto").strip().lower()
    if choice not in ("auto", "anthropic", "ollama"):
        return None, f"Bilinmeyen AI_PROVIDER değeri: {choice}"

    key = get("ANTHROPIC_API_KEY")
    if choice != "ollama" and key:
        return Provider("Anthropic", key, _send_anthropic), ""
    if choice == "anthropic":
        return None, "API anahtarı tanımlı değil."

    url = get("OLLAMA_URL") or DEFAULT_URL
    model = get("OLLAMA_MODEL") or DEFAULT_MODEL
    reason = ollama_status(url, model)
    if reason:
        return None, reason
    return Provider(
        f"Ollama ({model}, yerel)", url, partial(send_ollama, model=model)
    ), ""
