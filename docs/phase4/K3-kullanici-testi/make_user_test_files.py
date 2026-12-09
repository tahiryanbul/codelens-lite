"""Kullanıcı testi (SUS) için katılımcılara verilecek örnek dosyaları üretir.

Kullanım (repo klasöründe):
    python docs/phase4/K3-kullanici-testi/make_user_test_files.py
Dosyalar Masaüstündeki kullanici_testi klasörüne yazılır. Klasör repoya eklenmez.
Yalnızca standart kütüphane kullanılır; üretilen kodlar hiçbir zaman çalıştırılmaz.
"""

import io
import sys
import zipfile
from pathlib import Path

# Görev 3 ve 4: karmaşık bir fonksiyon ve içinde sahte bir şifre
NOT_HESAPLA = '''"""Öğrenci notlarını harf notuna çevirir (kullanıcı testi örneği)."""

DB_PASSWORD = "ornek-sifre-123"  # sahte, test için


def harf_notu(puan, devamsizlik, odev_teslim, final_girdi):
    token = "sahte-token-abc"
    if not final_girdi:
        return "FF"
    if devamsizlik > 10:
        return "FD"
    if puan >= 90 and odev_teslim:
        return "AA"
    elif puan >= 85:
        return "BA"
    elif puan >= 80:
        return "BB"
    elif puan >= 75:
        return "CB"
    elif puan >= 70:
        return "CC"
    elif puan >= 60 and odev_teslim:
        return "DC"
    return "FF"


def ortalama(notlar):
    if not notlar:
        return 0
    return sum(notlar) / len(notlar)
'''

YARDIMCI = """def temizle(metin):
    return metin.strip().lower()
"""

BOZUK = """def eksik(:
    return 1
"""


def make_zip(entries: dict[str, str]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name, text in entries.items():
            zf.writestr(name, text)
    return buf.getvalue()


def main() -> None:
    out = (
        Path(sys.argv[1])
        if len(sys.argv) > 1
        else Path.home() / "Desktop" / "kullanici_testi"
    )
    out.mkdir(parents=True, exist_ok=True)
    (out / "not_hesapla.py").write_text(NOT_HESAPLA, encoding="utf-8")
    (out / "ogrenci_projesi.zip").write_bytes(
        make_zip(
            {
                "ogrenci/not_hesapla.py": NOT_HESAPLA,
                "ogrenci/yardimci.py": YARDIMCI,
                "ogrenci/eski_deneme.py": BOZUK,
                "ogrenci/OKUBENI.txt": "Kullanıcı testi örnek projesi.",
            }
        )
    )
    (out / "supheli.zip").write_bytes(make_zip({"../../gizli.py": "x = 1\n"}))
    print(f"{len(list(out.iterdir()))} dosya üretildi: {out}")


if __name__ == "__main__":
    main()
