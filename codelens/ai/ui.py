"""UC-05/06 Streamlit arayüzü. app.py bu modülden yalnızca render_ai_panel'i çağırır."""

import hashlib
import os

import streamlit as st

from codelens.ai.client import (
    MAX_FUNCTION_LINES,
    AIInputTooLongError,
    AIRequestError,
    AIUnavailableError,
    is_too_long,
    request_suggestion,
)
from codelens.ai.compare import build_suggestion, unified_diff, verdict
from codelens.ai.extract import extract_function_source
from codelens.ai.masking import mask_secrets
from codelens.ai.ollama import ollama_status
from codelens.ai.provider import Provider, resolve_provider
from codelens.models import FunctionMetric, SourceFile, Suggestion

LOW_CC_WARNING = 5  # UC-05 1a
_STATE_KEY = "ai_suggestion"


def _setting(name: str) -> str | None:
    """Önce Streamlit secrets, sonra ortam değişkeni. Anahtar koda yazılmaz."""
    value = None
    # secrets.toml yokken st.secrets'a doğrudan erişmek ekrana uyarı basar;
    # önce dosyanın varlığı sessizce kontrol edilir.
    if st.secrets.load_if_toml_exists():
        value = st.secrets.get(name)
    return value or os.environ.get(name) or None


@st.cache_data(ttl=30, show_spinner=False)
def _cached_ollama_status(url: str, model: str) -> str | None:
    return ollama_status(url, model)


def _provider() -> tuple[Provider | None, str]:
    return resolve_provider(_setting, _cached_ollama_status)


def render_ai_panel(sources: list[SourceFile], functions: list[FunctionMetric]) -> None:
    st.subheader("AI sadeleştirme önerisi")
    if not functions:
        st.info("Öneri almak için önce analizi çalıştırın.")
        return

    metric = _select_function(functions)
    if metric.complexity < LOW_CC_WARNING:
        st.warning(
            f"Bu fonksiyonun CC değeri {metric.complexity}. "
            "Sadeleştirme gerekli olmayabilir, yine de devam edebilirsiniz."
        )

    length_ok = _check_length(metric)
    provider = _show_provider()
    consent = _cloud_consent(provider, metric, sources)
    if st.button(
        "Öneri al",
        disabled=provider is None or not length_ok or not consent,
    ):
        _run_request(sources, metric, provider)

    entry = st.session_state.get(_STATE_KEY)
    source = _find_source(sources, metric)
    if is_current(entry, metric, source):
        _render_suggestion(entry["suggestion"])
    elif entry is not None:
        # Farklı fonksiyon seçildi veya dosyanın yeni bir sürümü yüklendi:
        # eski öneri ekranda kalmasın.
        st.session_state.pop(_STATE_KEY, None)


def _cloud_consent(
    provider: Provider | None,
    metric: FunctionMetric,
    sources: list[SourceFile],
) -> bool:
    if provider is None:
        return True

    if provider.name.startswith("Gemini"):
        service = "Gemini"
        recipient = "Google"
    elif provider.name == "Anthropic":
        service = "Anthropic"
        recipient = "Anthropic"
    else:
        return True

    source = _find_source(sources, metric)
    if source is None:
        return False

    st.warning(
        f"{service} kullanıldığında seçilen fonksiyon {recipient} sunucularına gönderilir. "
        "Maskeleme tüm hassas bilgileri temizlemeyi garanti etmez. "
        "Gizli veya kişisel bilgi içeren kodları göndermeyin."
    )

    if service == "Gemini":
        st.warning(
            "Ücretsiz API kapsamında içerik ürün geliştirme "
            "ve insan incelemesi için kullanılabilir."
        )
        st.markdown("[Gemini API kullanım koşulları]" "(https://ai.google.dev/gemini-api/terms)")
    else:
        st.markdown("[Anthropic gizlilik politikası]" "(https://www.anthropic.com/legal/privacy)")

    return st.checkbox(
        f"Kodun gizli veya kişisel bilgi içermediğini ve "
        f"{service} sağlayıcısına gönderilmesini onaylıyorum.",
        value=False,
        key=f"{service.lower()}_consent_{metric.key}_{fingerprint(source.content)}",
    )


def _check_length(metric: FunctionMetric) -> bool:
    if not is_too_long(metric.endline - metric.lineno + 1):
        return True
    st.warning(
        f"Bu fonksiyon {MAX_FUNCTION_LINES} satırdan uzun. AI önerisi alınamaz; "
        "önce fonksiyonu daha küçük parçalara bölmeyi deneyin."
    )
    return False


def _show_provider() -> Provider | None:
    provider, reason = _provider()
    if provider is None:
        st.info(f"AI önerisi devre dışı: {reason}")
    else:
        st.caption(f"AI sağlayıcısı: {provider.name}")
    return provider


def fingerprint(content: str) -> str:
    """Kaynak dosyanın SHA-256 parmak izi (K4'ün UC-07 yöntemiyle aynı)."""
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def is_current(entry: dict | None, metric: FunctionMetric, source: SourceFile | None) -> bool:
    """Kayıtlı öneri, seçili fonksiyona ve dosyanın şu anki içeriğine mi ait?"""
    if entry is None or source is None:
        return False
    return entry["suggestion"].function_key == metric.key and entry["fingerprint"] == fingerprint(
        source.content
    )


def _find_source(sources: list[SourceFile], metric: FunctionMetric) -> SourceFile | None:
    return next((s for s in sources if s.path == metric.file_path), None)


def _select_function(functions: list[FunctionMetric]) -> FunctionMetric:
    ordered = sorted(functions, key=lambda m: m.complexity, reverse=True)
    return st.selectbox(
        "Fonksiyon seçin",
        ordered,
        format_func=lambda m: f"{m.name}  (CC={m.complexity}, {m.file_path})",
    )


def _run_request(sources: list[SourceFile], metric: FunctionMetric, provider: Provider) -> None:
    source = _find_source(sources, metric)
    if source is None:
        st.error("Fonksiyonun bulunduğu dosya bulunamadı.")
        return

    masked, count = mask_secrets(extract_function_source(source, metric))
    if count:
        st.info(f"{count} gizli bilgi maskelendi ve AI'a gönderilmedi.")

    try:
        with st.spinner("Öneri alınıyor..."):
            code, explanation = request_suggestion(masked, provider.credential, send=provider.send)
    except AIInputTooLongError as exc:
        st.warning(str(exc))
        return
    except (AIRequestError, AIUnavailableError) as exc:
        st.error(f"{exc} Tekrar denemek için 'Öneri al' düğmesine basın.")
        return

    st.session_state[_STATE_KEY] = {
        "suggestion": build_suggestion(metric, masked, code, explanation, count),
        "fingerprint": fingerprint(source.content),
    }


def _render_suggestion(s: Suggestion) -> None:
    st.caption(
        "Bu öneri koda otomatik uygulanmaz. Davranışın korunduğunu kendiniz değerlendirin. "
        "***MASKED*** yazan değerleri kendi kodunuzdaki gerçek değerlerle değiştirmeniz gerekir."
    )
    if s.explanation:
        st.write(s.explanation)

    _render_cc(s)

    left, right = st.columns(2)
    with left:
        st.markdown("**Orijinal**")
        st.code(s.original_code, language="python")
    with right:
        st.markdown("**Öneri**")
        st.code(s.suggested_code, language="python")  # st.code'un kopyalama düğmesi var

    with st.expander("Farkları göster"):
        st.code(unified_diff(s.original_code, s.suggested_code), language="diff")


def _render_cc(s: Suggestion) -> None:
    result = verdict(s)
    if result == "invalid":
        st.error("Öneri geçerli bir Python kodu değil; karmaşıklık karşılaştırması yapılmadı.")
        return
    if result == "missing_function":
        st.error("Öneri, seçilen fonksiyonu içermiyor; karmaşıklık karşılaştırması yapılmadı.")
        return
    col1, col2 = st.columns(2)
    col1.metric("Orijinal CC", s.original_cc)
    col2.metric(
        "Öneri CC",
        s.suggested_cc,
        delta=s.suggested_cc - s.original_cc,
        delta_color="inverse",
    )
    if result == "not_reduced":
        st.warning("Öneri karmaşıklığı azaltmadı.")
