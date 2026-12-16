"""UC-05 adım 3 ve 3a: gizli bilgi maskeleme."""

import pytest

from codelens.ai.masking import MASK, mask_secrets


@pytest.mark.parametrize(
    "code",
    [
        'password = "hunter2"',  # pragma: allowlist secret
        "API_KEY = 'abc123def'",  # pragma: allowlist secret
        'db_token: str = "t0ken-value"',
        'client = Client(secret="xyz")',
        'key = "sk-ant-' + "a" * 30 + '"',
        'aws = "AKIA' + "B" * 16 + '"',
        'gh = "ghp_' + "c" * 36 + '"',
        'send_to("ali.veli@example.com")',
    ],
)
def test_secret_is_masked(code):
    masked, count = mask_secrets(code)
    assert MASK in masked
    assert count == 1


def test_secret_value_does_not_remain():
    masked, _ = mask_secrets('password = "hunter2"')
    assert "hunter2" not in masked


def test_variable_name_is_kept():
    masked, _ = mask_secrets('API_KEY = "abc123def"')
    assert masked.startswith("API_KEY")


def test_key_in_sensitive_variable_counted_once():
    code = 'api_key = "sk-' + "x" * 30 + '"'
    _, count = mask_secrets(code)
    assert count == 1


def test_private_key_block():
    # pragma: allowlist nextline secret
    code = '"""-----BEGIN RSA PRIVATE KEY-----\nMIIE\n-----END RSA PRIVATE KEY-----"""'
    masked, count = mask_secrets(code)
    assert "MIIE" not in masked
    assert count == 1


def test_clean_code_unchanged():
    code = "def add(a, b):\n    return a + b\n"
    masked, count = mask_secrets(code)
    assert masked == code
    assert count == 0


def test_multiple_secrets_counted():
    code = 'password = "a1"\ntoken = "b2"\nmail = "x@y.com"\n'  # pragma: allowlist secret
    _, count = mask_secrets(code)
    assert count == 3


def test_bearer_token_masked():
    # İnceleme sırasında bulundu: değişken adı hassas olmadığı için kaçıyordu.
    code = 'headers = {"Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.abc"}'
    masked, count = mask_secrets(code)
    assert "eyJhbGci" not in masked
    assert "Bearer " + MASK in masked
    assert count == 1


# --- PR #20 review (Tahir): tırnaksız gizli bilgi artık xfail değil ---


@pytest.mark.parametrize(
    "code, secret",
    [
        ("# token: abc123xyz", "abc123xyz"),
        ("x = 1  # password=hunter2", "hunter2"),
        ("# API_KEY = sk_live_0001", "sk_live_0001"),
        ("#db_secret:s3cr3t!", "s3cr3t!"),
    ],
)
def test_unquoted_secret_in_comment_is_masked(code, secret):
    masked, count = mask_secrets(code)
    assert secret not in masked
    assert MASK in masked
    assert count == 1


def test_code_with_sensitive_name_is_not_changed():
    # Yorum dışında tırnaksız değer koddur; değiştirilirse öneri bozulur.
    code = "api_key = load_key()\ntoken = request.headers[name]\n"
    masked, count = mask_secrets(code)
    assert masked == code
    assert count == 0
