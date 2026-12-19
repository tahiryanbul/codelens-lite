"""UC-05 adım 3: AI'a göndermeden önce gizli bilgileri maskeleme.

Yaklaşım bilinçli olarak "fazla maskelemek, eksik maskelemekten iyidir" şeklindedir:
yanlış pozitif yalnızca öneri kalitesini biraz düşürür, yanlış negatif ise
gizli bilginin dış sisteme sızması demektir (STRIDE: Information Disclosure).
"""

import re

MASK = "***MASKED***"

# 1) Hassas adlı değişkenlere atanan metinler: password = "..." , API_KEY: str = '...'
_SENSITIVE_ASSIGNMENT = re.compile(
    r"""(?ix)
    (?P<name>\b\w*(?:password|passwd|pwd|secret|token|api_?key|access_?key|private_?key)\w*\b)
    (?P<sep>\s*(?::\s*\w+\s*)?[=:]\s*)
    (?P<quote>['"])(?P<value>[^'"\n]+)(?P=quote)
    """
)

# 1b) Yorum satırında tırnaksız yazılmış değerler: "# token: abc123", "# password=x"
# Yalnızca yorumlarda uygulanır; koddaki "api_key = load_key()" gibi bir çağrı
# gizli bilgi değil, koddur ve değiştirilirse öneri bozulur.
_SENSITIVE_IN_COMMENT = re.compile(
    r"""(?ix)
    (?P<prefix>\#[^\n]*?
      \b\w*(?:password|passwd|pwd|secret|token|api_?key|access_?key|private_?key)\w*\b
      \s*[:=]\s*)
    (?P<value>[^\s'"]+)
    """
)

# 2) Biçiminden tanınan anahtarlar ve diğer gizli bilgiler (değişken adından bağımsız)
_PATTERNS = [
    re.compile(
        r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?-----END [A-Z ]*PRIVATE KEY-----",
        re.DOTALL,
    ),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}"),  # Anthropic / OpenAI tarzı anahtarlar
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),  # AWS erişim anahtarı
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"),  # GitHub token
    re.compile(r"\bxox[abpr]-[A-Za-z0-9\-]{10,}"),  # Slack token
    re.compile(r"(?<=\bBearer\s)[A-Za-z0-9\-._~+/]{8,}=*"),  # HTTP Bearer token
    re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),  # e-posta
]


def mask_secrets(code: str) -> tuple[str, int]:
    """Koddaki gizli bilgileri MASK ile değiştirir.

    Dönüş: (maskelenmiş kod, maskelenen öğe sayısı). Sayı UC-05 3a'da
    kullanıcıya gösterilir.
    """
    count = 0

    def _replace_assignment(match: re.Match) -> str:
        nonlocal count
        count += 1
        q = match.group("quote")
        return f"{match.group('name')}{match.group('sep')}{q}{MASK}{q}"

    masked = _SENSITIVE_ASSIGNMENT.sub(_replace_assignment, code)
    masked, n = _SENSITIVE_IN_COMMENT.subn(lambda m: m.group("prefix") + MASK, masked)
    count += n

    for pattern in _PATTERNS:
        masked, n = pattern.subn(MASK, masked)
        count += n

    return masked, count
