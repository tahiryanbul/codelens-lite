"""K3 → K1 black-box testi (UC-01 / UC-02) için girdi dosyalarını üretir.

Beklenen sonuçlar yalnızca docs/phase2/K1-kabul-kriterleri.md belgesinden alınmıştır;
ingest/ modülünün kodu okunmamıştır (black-box).

Kullanım (repo klasöründe):
    python docs/phase4/K3-blackbox-K1/make_bb_k1_files.py
Dosyalar Masaüstündeki bb_k1 klasörüne yazılır. Klasör repoya eklenmez.
Yalnızca standart kütüphane kullanılır; üretilen dosyalar hiçbir zaman çalıştırılmaz.
"""

import io
import os
import sys
import zipfile
from pathlib import Path

MB = 1_048_576  # AC-01.2: MAX_PY_BYTES
VALID = "def topla(a, b):\n    return a + b\n"


def py_of_size(n: int) -> bytes:
    """Tam olarak n bayt uzunluğunda, sözdizimi geçerli bir Python dosyası."""
    head = b"x = 1\n# "
    return head + b"a" * (n - len(head) - 1) + b"\n"


def make_zip(entries: dict[str, bytes], method: int = zipfile.ZIP_DEFLATED) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=method) as zf:
        for name, data in entries.items():
            zf.writestr(name, data)  # ad olduğu gibi yazılır (../, / ve \\ dahil)
    return buf.getvalue()


def corrupt_member_zip() -> bytes:
    """Merkezi dizini sağlam ama içindeki dosyanın verisi bozuk ZIP."""
    data = bytearray(make_zip({"proje/a.py": VALID.encode() * 200}))
    info = zipfile.ZipFile(io.BytesIO(bytes(data))).getinfo("proje/a.py")
    start = info.header_offset + 30 + len(info.filename) + len(info.extra)
    for i in range(start + 5, start + 30):
        data[i] ^= 0xFF
    return bytes(data)


def build() -> dict[str, bytes]:
    files = {
        # --- UC-01: tek .py dosyası ---
        "01_gecerli.py": VALID.encode(),
        "02_bos.py": b"",
        "03_sadece_bosluk.py": b"   \n\n\t \n",
        "04_tam_1MB.py": py_of_size(MB),
        "05_1MB_arti_1bayt.py": py_of_size(MB + 1),
        "06_yanlis_uzanti.py.txt": VALID.encode(),
        "07_BUYUK_HARF.PY": VALID.encode(),
        "08_sozdizimi_hatali.py": b"def f(:\n    return 1\n",
        "09_turkce_cp1254.py": "# Türkçe yorum: ğüşıöç\nisim = 'Çağrı'\n".encode(
            "cp1254"
        ),
        "10_null_byte.py": b"x = 1\x00\n",
        # --- UC-02: ZIP proje ---
        "11_karisik_biri_hatali.zip": make_zip(
            {
                "proje/a.py": VALID.encode(),
                "proje/b.py": b"y = 2\n",
                "proje/c.py": b"def bozuk(:\n",
                "proje/notlar.txt": b"python degil",
            }
        ),
        "12_path_traversal.zip": make_zip(
            {"proje/a.py": VALID.encode(), "../kotu.py": b"x = 1\n"}
        ),
        "13_mutlak_yol.zip": make_zip({"/etc/kotu.py": b"x = 1\n"}),
        "14_windows_yolu.zip": make_zip({"C:\\Windows\\kotu.py": b"x = 1\n"}),
        "15_py_yok.zip": make_zip(
            {"belgeler/okubeni.txt": b"merhaba", "resim.png": b"\x89PNG"}
        ),
        "16_bozuk_rastgele.zip": os.urandom(4096),
        "17_bozuk_icerik.zip": corrupt_member_zip(),
        "18_101_py.zip": make_zip({f"p/m{i:03}.py": b"x = 1\n" for i in range(101)}),
        "19_100_py.zip": make_zip({f"p/m{i:03}.py": b"x = 1\n" for i in range(100)}),
        "20_icindeki_py_1MB_ustu.zip": make_zip({"p/buyuk.py": py_of_size(2 * MB)}),
        "21_macos.zip": make_zip(
            {
                "proje/a.py": VALID.encode(),
                "__MACOSX/proje/._a.py": b"\x00\x05\x16\x07" + b"\x00" * 60,
            }
        ),
        "22_bzip2_bozuk.zip": None,  # aşağıda üretilir
    }
    # bzip2 sıkıştırmalı ZIP: akış başlığı bozulur, okuma sırasında bzip2 hatası oluşur
    data = bytearray(make_zip({"proje/a.py": b"x = 1\n" * 2000}, zipfile.ZIP_BZIP2))
    info = zipfile.ZipFile(io.BytesIO(bytes(data))).getinfo("proje/a.py")
    start = info.header_offset + 30 + len(info.filename) + len(info.extra)
    for i in range(start + 5, start + 40):
        data[i] ^= 0xFF
    files["22_bzip2_bozuk.zip"] = bytes(data)
    # 20 MB üstü ZIP: sıkıştırılamayan rastgele veri, sıkıştırmadan saklanır
    files["23_20MB_ustu.zip"] = make_zip(
        {"veri.bin": os.urandom(20 * MB + 1024)}, zipfile.ZIP_STORED
    )
    return files


def main() -> None:
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Desktop" / "bb_k1"
    out.mkdir(parents=True, exist_ok=True)
    for name, data in build().items():
        (out / name).write_bytes(data)
    print(f"{len(list(out.iterdir()))} dosya üretildi: {out}")


if __name__ == "__main__":
    main()
