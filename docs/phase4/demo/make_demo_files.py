"""Demo için örnek yükleme dosyalarını üretir (UC-01 / UC-02).

Kullanım (proje kökünden):  python docs/phase4/demo/make_demo_files.py
Dosyalar docs/phase4/demo/dosyalar/ içine yazılır (git'e eklenmez). Hiçbir dosya çalıştırılmaz.
"""

import io
import zipfile
from pathlib import Path

OUT = Path(__file__).parent / "dosyalar"

GECERLI = "def topla(a, b):\n    return a + b\n\n\nprint(topla(1, 2))\n"
SOZDIZIMI_HATALI = "def f(:\n    pass\n"
UTILS = "def kare(x):\n    return x * x\n"
MAIN = "from utils import kare\n\nprint(kare(4))\n"


def zip_bytes(entries: dict[str, str | bytes], method: int = zipfile.ZIP_STORED) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", method) as zf:
        for name, content in entries.items():
            zf.writestr(name, content)
    return buffer.getvalue()


def bozuk_icerikli_zip() -> bytes:
    raw = bytearray(zip_bytes({"a.py": "x = 1\n" * 500}, zipfile.ZIP_DEFLATED))
    raw[30 + len("a.py") + 3] ^= 0xFF  # sıkıştırılmış veride tek bayt bozulur
    return bytes(raw)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    files: dict[str, str | bytes] = {
        "1_gecerli.py": GECERLI,
        "2_sozdizimi_hatali.py": SOZDIZIMI_HATALI,
        "3_proje.zip": zip_bytes(
            {"proje/utils.py": UTILS, "proje/main.py": MAIN, "proje/bozuk.py": SOZDIZIMI_HATALI}
        ),
        "4_path_traversal.zip": zip_bytes({"ok.py": GECERLI, "../evil.py": "x = 1\n"}),
        "5_zip_bomb_benzeri.zip": zip_bytes(
            {"bomba.py": "0" * (2 * 1024 * 1024)}, zipfile.ZIP_DEFLATED
        ),
        "6_bozuk_icerikli.zip": bozuk_icerikli_zip(),
        "7_bozuk_dosya.zip": b"bu bir zip dosyasi degil",
        "8_macos_zip.zip": zip_bytes(
            {"proje/utils.py": UTILS, "__MACOSX/proje/._utils.py": b"\x00\x05\x16\x07"}
        ),
    }
    for name, content in files.items():
        data = content.encode("utf-8") if isinstance(content, str) else content
        (OUT / name).write_bytes(data)
        print(f"{name}  ({len(data)} bayt)")


if __name__ == "__main__":
    main()
