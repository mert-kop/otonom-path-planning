## Harita, arayüz ve senaryolar (Üye B)

> 🇹🇷 Türkçe · English version below

### Durum

- [x] JSON harita formatı, okuma ve kaydetme (`map_io.py`)
- [x] Pygame arayüzü: harita çizimi, engel / başlangıç / hedef düzenleme, kaydetme (`app.py`)
- [x] 8 senaryo haritası, sabit seed ile üretiliyor (`harita_uret.py`, `maps/`)
- [x] A* sezgileri: Manhattan ve Octile (`sezgiler.py`)
- [ ] `astar` (ortak arama yapısı `search.py` gelince)
- [ ] Arayüzde algoritma çalıştırma, arama animasyonu, rota çizimi, karşılaştırma ekranı
- [ ] Grafikler (PNG)

### Çalıştırma

Repo klasöründe:

```
uv run app.py                            # varsayılan harita: maps/basit.json
uv run app.py maps/03_labirent.json      # başka bir harita
```

uv kullanmıyorsanız Python ve Pygame kuruluyken `python app.py ...` da çalışır (`python -m pip install pygame`).

### Arayüz kontrolleri

| Tuş / işlem | İşlev |
| --- | --- |
| E + sol tık | Engel ekle / kaldır |
| B + sol tık | Başlangıcı taşı |
| H + sol tık | Hedefi taşı |
| K | Haritayı açılan dosyanın üzerine kaydet |

Başlangıç ve hedefin üstüne engel konamaz; başlangıç ve hedef engelin ya da birbirinin üstüne taşınamaz.

### Harita dosyası formatı

```json
{
  "rows": 5,
  "cols": 6,
  "start": [0, 0],
  "goal": [4, 5],
  "obstacles": [[1, 2], [2, 2], [3, 2]]
}
```

Koordinatlar `[satır, sütun]` biçimindedir, `(0, 0)` sol üst köşedir. `load_map(path)` dosyayı okur ve bir `Grid` döndürür. Dosya bulunamazsa, JSON bozuksa, bir alan eksikse, boyut pozitif değilse, engel harita dışındaysa ya da başlangıç veya hedef harita dışında veya engel üstündeyse anlaşılır mesajlı `ValueError` verir. `save_map(path, grid)` haritayı aynı formatta kaydeder.

### Senaryo haritaları

Hepsini yeniden üretmek için:

```
uv run harita_uret.py
```

| Dosya | Boyut | Amaç |
| --- | --- | --- |
| `01_bos` | 20×20 | Engelsiz temel durum |
| `02_dar_koridor` | 11×30 | Tek hücre genişliğinde dolambaçlı koridor |
| `03_labirent` | 21×21 | Labirent (seed 3) |
| `04_yogun_engel` | 30×30 | %35 rastgele engel (seed 7) |
| `05_ulasilamaz` | 15×15 | Hedefin etrafı kapalı, rota olmamalı |
| `06_baslangic_hedef` | 10×10 | Başlangıç = hedef |
| `07_orta_50` | 50×50 | %20 rastgele engel (seed 42) |
| `08_buyuk_100` | 100×100 | %20 rastgele engel (seed 42) |

### Sezgiler

`sezgiler.py`: `manhattan(cell, goal)` 4 yön için, `octile(cell, goal)` 8 yön için. `sezgi_sec(mode)` moda uygun olanı döndürür. Kontrol: `uv run sezgiler.py` (beklenen: 9, 0, 4.2426…, 6.6568…).

---

## Maps, user interface and scenarios (Member B)

> 🇬🇧 English

### Status

- [x] JSON map format, loading and saving (`map_io.py`)
- [x] Pygame interface: map drawing, editing obstacles / start / goal, saving (`app.py`)
- [x] 8 scenario maps generated with fixed seeds (`harita_uret.py`, `maps/`)
- [x] A* heuristics: Manhattan and Octile (`sezgiler.py`)
- [ ] `astar` (once the shared search in `search.py` is available)
- [ ] Running algorithms from the interface, search animation, path drawing, comparison screen
- [ ] Charts (PNG)

### Running

From the repository folder:

```
uv run app.py                            # default map: maps/basit.json
uv run app.py maps/03_labirent.json      # another map
```

Without uv, `python app.py ...` also works if Python and Pygame are installed (`python -m pip install pygame`).

### Interface controls

| Key / action | Function |
| --- | --- |
| E + left click | Add / remove obstacle |
| B + left click | Move start |
| H + left click | Move goal |
| K | Save the map over the opened file |

Obstacles cannot be placed on the start or goal, and the start and goal cannot be moved onto an obstacle or onto each other.

### Map file format

```json
{
  "rows": 5,
  "cols": 6,
  "start": [0, 0],
  "goal": [4, 5],
  "obstacles": [[1, 2], [2, 2], [3, 2]]
}
```

Coordinates are `[row, column]`, with `(0, 0)` at the top-left corner. `load_map(path)` reads the file and returns a `Grid`. It raises a `ValueError` with a clear message if the file is missing, the JSON is invalid, a field is missing, the size is not positive, an obstacle is outside the map, or the start or goal is outside the map or on an obstacle. `save_map(path, grid)` writes the map back in the same format.

### Scenario maps

To regenerate all of them:

```
uv run harita_uret.py
```

| File | Size | Purpose |
| --- | --- | --- |
| `01_bos` | 20×20 | Empty map, baseline |
| `02_dar_koridor` | 11×30 | Winding one-cell-wide corridor |
| `03_labirent` | 21×21 | Maze (seed 3) |
| `04_yogun_engel` | 30×30 | 35% random obstacles (seed 7) |
| `05_ulasilamaz` | 15×15 | Goal is enclosed, no path should exist |
| `06_baslangic_hedef` | 10×10 | Start = goal |
| `07_orta_50` | 50×50 | 20% random obstacles (seed 42) |
| `08_buyuk_100` | 100×100 | 20% random obstacles (seed 42) |

### Heuristics

`sezgiler.py`: `manhattan(cell, goal)` for 4-connected movement, `octile(cell, goal)` for 8-connected movement. `sezgi_sec(mode)` returns the matching one. Check: `uv run sezgiler.py` (expected: 9, 0, 4.2426…, 6.6568…).
