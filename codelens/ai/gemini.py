"""Gemini API üzerinden AI sadeleştirme önerisi."""

from codelens.ai.client import (
    MAX_TOKENS,
    TEMPERATURE,
    TIMEOUT_SECONDS,
    AIRequestError,
    AIUnavailableError,
)

DEFAULT_MODEL = "gemini-3.5-flash-lite"


def send_gemini(
    system_prompt: str,
    user_message: str,
    api_key: str,
    *,
    model: str = DEFAULT_MODEL,
) -> str:
    """Mevcut Sender arayüzüne uygun Gemini göndericisi."""
    try:
        from google import genai
        from google.genai import types
    except ImportError as exc:
        raise AIUnavailableError("google-genai kütüphanesi kurulu değil.") from exc

    try:
        with genai.Client(
            api_key=api_key,
            vertexai=False,
            http_options=types.HttpOptions(
                timeout=int(TIMEOUT_SECONDS * 1000),
                retry_options=types.HttpRetryOptions(attempts=1),
            ),
        ) as client:
            response = client.models.generate_content(
                model=model,
                contents=user_message,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=TEMPERATURE,
                    max_output_tokens=MAX_TOKENS,
                    response_mime_type="application/json",
                ),
            )
            content = response.text
    except Exception as exc:
        raise AIRequestError(f"Gemini isteği başarısız oldu: {type(exc).__name__}") from exc

    if not isinstance(content, str) or not content.strip():
        raise AIRequestError("Gemini yanıtında içerik yok.")

    return content
