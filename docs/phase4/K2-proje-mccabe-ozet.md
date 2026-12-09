# Proje McCabe Özeti (tüm modüller)

Hazırlayan: K2 – Buğra · Tarih: 09.12.2026 · Branch: `bugra` (main + K4 `history/` dahil)
Araç: Radon 6.0.1 · Yeniden üretmek için: `python scripts/mccabe_summary.py` (CSV için `--csv`)

## 1. Özet tablo

Yalnızca fonksiyon ve metotlar sayıldı (sınıf blokları hariç). Bu yüzden `radon cc codelens -s -a` komutunun "91 blok, ortalama 2,62" sonucundan biraz farklıdır: o sayıma dataclass'lar gibi sınıf blokları da girer.

| Modül | Sahibi | Fonksiyon | Ortalama CC | En yüksek CC | CC > 10 |
|---|---|---|---|---|---|
| ingest/ | K1 Ayşenur | 21 | 2.81 (A) | 6 (B) `_check_declared_limits` | 0 |
| analysis/ | K2 Buğra | 19 | 3.11 (A) | 7 (B) `compute_score` | 0 |
| report/ | K2 Buğra | 15 | 2.07 (A) | 3 (A) `rank_counts` | 0 |
| ai/ | K3 Tuana | 0 | - | - | 0 |
| history/ | K4 Tahir | 16 | 3.19 (A) | 7 (B) `render_saved_report` | 0 |
| app.py + models.py | Ortak | 9 | 2.78 (A) | 6 (B) `render_analysis_section` | 0 |
| **Toplam** |  | 80 | 2.81 (A) | 7 (B) `compute_score` | 0 |

`ai/` bu branch'te yalnızca boş `__init__.py` içeriyor. K3'ün kodu (`feature/uc-05-ai-oneri`) main'e girince `python scripts/mccabe_summary.py` tekrar çalıştırılıp tablo güncellenmeli.

## 2. Grafik

![Modül bazında McCabe karmaşıklığı](K2-proje-mccabe.png)

Her modül için ortalama ve en yüksek CC; kesikli çizgi quality gate eşiği (CC = 10).

## 3. Rank dağılımı

| Rank | CC aralığı | Fonksiyon sayısı | Oran |
|---|---|---|---|
| A | 1–5 | 74 | %92,5 |
| B | 6–10 | 6 | %7,5 |
| C–F | 11+ | 0 | %0 |

B rank'li 6 fonksiyon:

| Fonksiyon | Modül | CC |
|---|---|---|
| `compute_score` | analysis/ | 7 |
| `render_saved_report` | history/ | 7 |
| `render_compare` | history/ | 7 |
| `_candidate_reasons` | analysis/ | 6 |
| `_check_declared_limits` | ingest/ | 6 |
| `render_analysis_section` | app.py | 6 |

## 4. Yorum

- **Quality gate sağlanıyor:** Projede CC > 10 fonksiyon yok. Bu sonuç CI'daki üç kontrolle sürekli denetleniyor: `radon cc`, `ruff --select C901` ve `scripts/check_complexity.py`. Hiçbir modülde refactor gerekmedi.
- **Karmaşıklık dengeli dağılmış:** Modül ortalamaları 2,07–3,19 arasında. En karmaşık fonksiyonlar UC'lerin "karar veren" yerleri: skor hesabı (K2), karşılaştırma ekranı (K4), ZIP limitleri (K1).
- **CC bir üst sınır göstergesidir, kalite ölçüsü değildir:** K2 white-box incelemesinde (`K2-whitebox-mccabe.md`, bölüm 2.3) `compute_score`'un CC'sinin çoğunun tek satırlık sayım üreteçlerinden geldiği, skoru sınırlayan `min()`/`max()` dallarının ise hiç sayılmadığı görüldü. Düşük CC tek başına "doğru" ya da "okunabilir" anlamına gelmiyor; bu yüzden CC, testler ve code review ile birlikte kullanıldı.
- **CC ve test sayısı:** CC, bir fonksiyon için gereken en az basis path test sayısıdır. Ama yollar aynı listeyi dolaşan döngüler içerdiğinde bazıları uygulanamaz (K1 `_check_declared_limits` P6, K2 `compute_score` P5–P7). Bu nedenle gereken test sayısı pratikte V(G)'den az olabilir.

## 5. Modül bazında detaylı McCabe dokümanları

- K1: `docs/phase4/K1-whitebox-mccabe.md`
- K2: `docs/phase4/K2-whitebox-mccabe.md`
- K3: eklenecek (`ai/` kodu main'e girdikten sonra)
- K4: `docs/phase4/K4-mccabe.md`
