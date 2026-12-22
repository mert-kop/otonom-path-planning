# Otonom Path Planning Simülatörü
![A* ve Dijkstra karşılaştırması](docs/demo.gif)

*Mavi: Dijkstra'nın taradığı hücreler. Turuncu: A\*'ın taradığı hücreler (mavinin üstüne çizilir). Sarı: bulunan en kısa yol.*

**In English:** A grid-based path planning simulator that compares A* and Dijkstra, built with Python and Pygame as a two-person course project. Across 2,000 runs on 100 maps, both algorithms always found the same path cost. On random 100×100 maps, A* expanded about 90% fewer nodes with 4-way movement and about 70% fewer with 8-way movement.

Grid tabanlı bir haritada A* ve Dijkstra algoritmalarıyla yol planlama yapan ve iki algoritmayı karşılaştıran simülatör. Haritalar dosyadan yüklenir ve Pygame arayüzünde düzenlenebilir. Toplu deney betiği sonuçları CSV dosyasına kaydeder.

Otonom dersi, P1 – Autonomous Path Planning Simulator.

| Üye | Sorumluluk |
| --- | --- |
| Mert Kop (A) | Harita modeli, komşuluk ve köşe kesme kuralı, ortak arama ve Dijkstra, rota doğrulayıcı, toplu deney, testler |
| Tuğçe Sütlüoğlu (B) | Harita dosya formatı, yükleme ve kaydetme, Pygame arayüzü, sezgiler ve A*, animasyon, senaryo haritaları, grafikler |

## Gereksinimler

- Python 3.12
- Pygame ve Matplotlib (sürümleri `uv.lock` ve `requirements.txt` dosyalarında sabit)

## Kurulum

Bütün komutlar repo klasöründe çalıştırılır.

**uv ile (önerilen):**

```
uv sync
```

Bu komut gerekirse Python 3.12'yi indirir, `.venv` klasörünü oluşturur ve kütüphaneleri `uv.lock` dosyasındaki sürümlerle kurar. uv kurulu değilse: https://docs.astral.sh/uv/getting-started/installation/

**pip ile:**

```
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux
pip install -r requirements.txt
```

pip ile kurulumda aşağıdaki komutlarda `uv run` yerine `python` yazılır.

## Çalıştırma

| Komut | Ne yapar |
| --- | --- |
| `uv run app.py` | Arayüzü varsayılan haritayla (`maps/basit.json`) açar |
| `uv run app.py maps/03_labirent.json` | Arayüzü verilen haritayla açar |
| `uv run search.py maps/03_labirent.json` | Haritada Dijkstra'yı 4 ve 8 yönde çalıştırıp maliyeti, genişletilen düğüm sayısını, süreyi ve rotayı yazar |
| `uv run experiments.py` | Toplu deneyi çalıştırır ve `results/deney_sonuclari.csv` dosyasını üretir (yaklaşık 10 saniye) |
| `uv run test_proje.py` | Otomatik testleri çalıştırır, beklenen sonuç: `11/11 test geçti` |
| `uv run harita_uret.py` | Senaryo haritalarını sabit seed'lerle yeniden üretir |

Kendi haritanızı denemek için aynı formatta bir JSON dosyası hazırlayıp yolunu komuta vermeniz yeterlidir. Kodda değişiklik gerekmez.

### Arayüz kontrolleri

| Tuş / işlem | İşlev |
| --- | --- |
| E + sol tık | Engel ekle / kaldır |
| B + sol tık | Başlangıcı taşı |
| H + sol tık | Hedefi taşı |
| K | Haritayı açılan dosyanın üzerine kaydet |
| M | 4 yön ↔ 8 yön |
| A | A* çalıştır |
| D | Dijkstra çalıştır |
| C | Karşılaştırma: iki algoritma birlikte canlandırılır, sonuçlar alt alta yazılır |
| Boşluk | Animasyonu atla |
| P | Ekran görüntüsünü `results/` klasörüne PNG olarak kaydet |


Başlangıç ve hedefin üstüne engel konamaz. Başlangıç ve hedef engelin ya da birbirinin üstüne taşınamaz.

## Harita dosyası formatı

```json
{
  "rows": 5,
  "cols": 6,
  "start": [0, 0],
  "goal": [4, 5],
  "obstacles": [[1, 2], [2, 2], [3, 2]]
}
```

Koordinatlar `[satır, sütun]` biçimindedir ve `(0, 0)` sol üst köşedir. Dosya bulunamazsa, JSON bozuksa, bir alan eksikse, boyut pozitif değilse, bir engel harita dışındaysa ya da başlangıç veya hedef harita dışında veya engel üstündeyse `load_map` anlaşılır mesajlı bir `ValueError` verir.

## Algoritmalar ve kurallar

- **Hareket:** 4 yönde (yukarı, aşağı, sol, sağ) adım maliyeti 1. 8 yönde bunlara ek olarak çapraz adımlar var, maliyetleri √2 ≈ 1,414.
- **Köşe kesme:** Çapraz adım yalnızca hedef hücre ve çaprazın iki yanındaki düz hücre boşsa yapılabilir. Robotun engel köşesine sürtünmesi bu şekilde engellenir.
- **Dijkstra:** Kuyruktan her seferinde başlangıca en ucuz ulaşılan hücreyi seçer (öncelik = g).
- **A\*:** Öncelik = g + h. 4 yönde Manhattan, 8 yönde Octile sezgisi kullanılır. İki sezgi de gerçek maliyeti aşmadığı için A* da en kısa yolu bulur. 8 yönde Manhattan kullanılmaz, çünkü çapraz adımı olduğundan pahalı tahmin eder.
- Dijkstra ve A* aynı arama fonksiyonunu (`search.py` içindeki `arama`) kullanır. Aralarındaki tek fark sezgi fonksiyonudur (Dijkstra'da sezgi 0).
- **Sınır durumlar:** Rota yoksa `path` ve `cost` değerleri `None` olur. Başlangıç = hedef ise rota `[start]`, maliyet 0 olur. Başlangıç ya da hedef geçersizse `ValueError` verilir.
- **Süre ölçümü** yalnızca arama döngüsünü kapsar. Çizim, doğrulama ve dosya işlemleri ölçüme dahil değildir. Arama, genişletme sırasını (`expanded_order`) bir liste olarak döndürür ve animasyon bu listeyi sonradan oynatır.

## Senaryo haritaları

| Dosya | Boyut | Amaç |
| --- | --- | --- |
| `01_bos` | 20×20 | Engelsiz temel durum |
| `02_dar_koridor` | 11×30 | Tek hücre genişliğinde dolambaçlı koridor |
| `03_labirent` | 21×21 | Labirent (seed 3) |
| `04_yogun_engel` | 30×30 | %35 rastgele engel (seed 3) |
| `05_ulasilamaz` | 15×15 | Hedefin etrafı kapalı, rota olmamalı |
| `06_baslangic_hedef` | 10×10 | Başlangıç = hedef |
| `07_orta_50` | 50×50 | %20 rastgele engel (seed 42) |
| `08_buyuk_100` | 100×100 | %20 rastgele engel (seed 1) |
| `basit`, `koridor` | 5×6 | Elle kontrol edilebilen küçük örnekler |

## Deney

`experiments.py` iki grup haritada çalışır:

- **Senaryo haritaları:** `maps/` klasöründeki bütün JSON dosyaları.
- **Rastgele haritalar:** 20, 50 ve 100 boyutlarında, %10, %20 ve %30 engel oranıyla, her ikili için 10 seed (1–10). Toplam 90 harita.

Her haritada iki mod (4 ve 8 yön) ve iki algoritma 5'er kez çalıştırılır. Her çalıştırma `results/deney_sonuclari.csv` dosyasına bir satır olarak yazılır. Sütunlar şunlardır: `harita`, `grup`, `rows`, `cols`, `engel_orani`, `seed`, `mode`, `algoritma`, `tekrar`, `bulundu`, `gecerli`, `maliyet` (rota yoksa boş), `genisletilen`, `sure_ms`.

Betik sonunda iki kontrol yapar: bulunan her rota doğrulayıcıdan (`validator.py`) geçmeli ve Dijkstra ile A* her haritada aynı maliyeti bulmalıdır.

## Dosya yapısı

| Dosya | Sorumlu | İçerik |
| --- | --- | --- |
| `grid.py` | A | `Grid` sınıfı: sınır, boş hücre, 4/8 komşuluk, köşe kesme kuralı |
| `search.py` | A + B | Ortak arama ve `dijkstra` (A), `astar` (B) |
| `sezgiler.py` | B | Manhattan ve Octile sezgileri |
| `validator.py` | A | Rota doğrulayıcı: uçlar, hücreler, adımlar, maliyet |
| `map_io.py` | B | `load_map`, `save_map` |
| `app.py` | B | Pygame arayüzü |
| `harita_uret.py` | B | Senaryo haritalarını üretir |
| `experiments.py` | A | Toplu deney ve CSV |
| `test_proje.py` | A | Otomatik testler |
| `maps/` | B | Senaryo haritaları |
| `results/` | A + B | Deney sonuçları (CSV) ve grafikler (PNG) |
| `docs/` | A + B | Proje planı |
