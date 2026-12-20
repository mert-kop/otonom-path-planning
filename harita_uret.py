# Senaryo haritalarını üretir ve maps/ klasörüne kaydeder (Üye B)
# Rastgele haritalar sabit seed kullanır: her çalıştırmada aynı harita çıkar
import random
from grid import Grid
from map_io import save_map


def bos(rows, cols):
    # rows x cols boyutunda, tamamı boş (0) harita
    return [[0] * cols for _ in range(rows)]


def dolu(rows, cols):
    # rows x cols boyutunda, tamamı engel (1) harita
    return [[1] * cols for _ in range(rows)]


def kaydet(ad, cells, start, goal):
    # Tabloyu Grid'e çevirip maps/<ad>.json olarak kaydet
    grid = Grid(len(cells), len(cells[0]), cells, start, goal)
    save_map(f"maps/{ad}.json", grid)
    print("Oluşturuldu:", ad, f"({grid.rows}x{grid.cols})")


def rastgele(rows, cols, oran, seed, start, goal):
    # Her hücre "oran" olasılıkla engel olur. Seed sabit = hep aynı harita
    rng = random.Random(seed)
    cells = bos(rows, cols)
    for r in range(rows):
        for c in range(cols):
            if rng.random() < oran:
                cells[r][c] = 1
    # Başlangıç ve hedef her zaman boş kalsın
    cells[start[0]][start[1]] = 0
    cells[goal[0]][goal[1]] = 0
    return cells


def labirent(boyut, seed):
    # Derinlik öncelikli "kazıma" ile labirent. boyut tek sayı olmalı
    # Önce her yer duvar; tek sayılı hücreler oda, aralarındaki duvarlar kazılır
    rng = random.Random(seed)
    cells = dolu(boyut, boyut)
    cells[1][1] = 0
    yigin = [(1, 1)]                     # gidilen odaların listesi
    while yigin:
        r, c = yigin[-1]                 # en son gelinen oda
        adaylar = []
        for dr, dc in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
            r2, c2 = r + dr, c + dc
            # Harita içinde ve henüz kazılmamış oda mı?
            if 0 < r2 < boyut - 1 and 0 < c2 < boyut - 1 and cells[r2][c2] == 1:
                adaylar.append((r2, c2))
        if adaylar:
            r2, c2 = rng.choice(adaylar)
            cells[(r + r2) // 2][(c + c2) // 2] = 0   # aradaki duvarı kaz
            cells[r2][c2] = 0                          # yeni odayı aç
            yigin.append((r2, c2))
        else:
            yigin.pop()                  # çıkmaz: bir önceki odaya dön
    return cells


# 1) Boş harita: hiç engel yok
kaydet("01_bos", bos(20, 20), (0, 0), (19, 19))

# 2) Dar koridor: her yer duvar, tek hücre genişliğinde yılan gibi bir koridor
cells = dolu(11, 30)
for c in range(1, 29):
    cells[1][c] = 0           # üst koridor
    cells[5][c] = 0           # orta koridor
    cells[9][c] = 0           # alt koridor
for r in range(1, 6):
    cells[r][28] = 0          # sağdan aşağı bağlantı
for r in range(5, 10):
    cells[r][1] = 0           # soldan aşağı bağlantı
kaydet("02_dar_koridor", cells, (1, 1), (9, 28))

# 3) Labirent (seed = 3)
kaydet("03_labirent", labirent(21, seed=3), (1, 1), (19, 19))

# 4) Yoğun engel: hücrelerin %35'i engel (seed = 7)
kaydet("04_yogun_engel", rastgele(30, 30, 0.35, 3, (0, 0), (29, 29)), (0, 0), (29, 29))

# 5) Ulaşılamayan hedef: hedefin etrafındaki 8 hücre engel
cells = bos(15, 15)
for dr in (-1, 0, 1):
    for dc in (-1, 0, 1):
        if (dr, dc) != (0, 0):
            cells[11 + dr][11 + dc] = 1
kaydet("05_ulasilamaz", cells, (0, 0), (11, 11))

# 6) Başlangıç = hedef
kaydet("06_baslangic_hedef", bos(10, 10), (5, 5), (5, 5))

# 7) ve 8) Farklı boyutlar: %20 engel (seed = 42)
kaydet("07_orta_50", rastgele(50, 50, 0.20, 42, (0, 0), (49, 49)), (0, 0), (49, 49))
kaydet("08_buyuk_100", rastgele(100, 100, 0.20, 1, (0, 0), (99, 99)), (0, 0), (99, 99))
