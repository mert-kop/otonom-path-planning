# Toplu deney: bütün haritalarda Dijkstra ve A*'ı çalıştırır, sonuçları CSV'ye yazar (Üye A)
import csv
import glob
import math
import os
import random

from grid import Grid
from map_io import load_map
from search import arama, dijkstra
from sezgiler import sezgi_sec
from validator import validate_path

# --- Deney ayarları ---
TEKRAR = 5                       # her ölçüm kaç kez tekrarlanacak (süre ortalaması için)
MODLAR = [4, 8]
ALGORITMALAR = ["Dijkstra", "A*"]
BOYUTLAR = [20, 50, 100]         # rastgele haritaların kenar uzunluğu
ORANLAR = [0.10, 0.20, 0.30]     # rastgele haritalardaki engel oranı
SEEDLER = list(range(1, 11))     # 1, 2, ..., 10: her boyut/oran ikilisi için 10 farklı harita
CIKTI = "results/deney_sonuclari.csv"

SUTUNLAR = ["harita", "grup", "rows", "cols", "engel_orani", "seed", "mode", "algoritma",
            "tekrar", "bulundu", "gecerli", "maliyet", "genisletilen", "sure_ms"]


def calistir(algoritma, grid, mode):
    if algoritma == "Dijkstra":
        return dijkstra(grid, mode)
    # A*: astar(grid, sezgi_sec(mode), mode) ile aynı çağrı
    return arama(grid, mode, sezgi_sec(mode))


def rastgele_harita(n, oran, seed):
    # n x n harita; her hücre "oran" olasılıkla engel. Aynı seed her seferinde aynı haritayı verir
    rng = random.Random(seed)
    cells = []
    for r in range(n):
        cells.append([0] * n)
    for r in range(n):
        for c in range(n):
            if rng.random() < oran:
                cells[r][c] = 1
    cells[0][0] = 0                  # başlangıç ve hedef her zaman boş kalsın
    cells[n - 1][n - 1] = 0
    return Grid(n, n, cells, (0, 0), (n - 1, n - 1))


def engel_orani(grid):
    # Gerçekte hücrelerin ne kadarı engel?
    engel = 0
    for satir in grid.cells:
        engel += sum(satir)
    return engel / (grid.rows * grid.cols)


def olc(grid, harita, grup, oran, seed, yazici, ozet):
    # Bir haritada 2 mod x 2 algoritma x TEKRAR çalıştırma yapar, her birini CSV'ye bir satır yazar
    for mode in MODLAR:
        for algoritma in ALGORITMALAR:
            for tekrar in range(1, TEKRAR + 1):
                sonuc = calistir(algoritma, grid, mode)
                bulundu = sonuc["path"] is not None
                gecerli, _, _ = validate_path(grid, sonuc["path"], mode)
                yazici.writerow({
                    "harita": harita,
                    "grup": grup,
                    "rows": grid.rows,
                    "cols": grid.cols,
                    "engel_orani": oran,
                    "seed": seed,
                    "mode": mode,
                    "algoritma": algoritma,
                    "tekrar": tekrar,
                    "bulundu": bulundu,
                    "gecerli": gecerli,
                    "maliyet": "" if sonuc["cost"] is None else round(sonuc["cost"], 4),
                    "genisletilen": sonuc["expanded_count"],
                    "sure_ms": round(sonuc["elapsed_ms"], 4),
                })
                if tekrar == 1:      # kontroller için her durumun ilk sonucunu sakla
                    ozet.append((harita, mode, algoritma, sonuc["cost"], bulundu, gecerli))


def kontrol_et(ozet):
    # 1) Bulunan her rota doğrulayıcıdan geçmeli
    # 2) Dijkstra ve A* aynı haritada aynı maliyeti bulmalı
    sorun = 0
    maliyet = {}
    for harita, mode, algoritma, cost, bulundu, gecerli in ozet:
        maliyet[(harita, mode, algoritma)] = cost
        if bulundu and not gecerli:
            print("UYARI: geçersiz rota:", harita, mode, algoritma)
            sorun += 1
    for harita, mode, algoritma, cost, bulundu, gecerli in ozet:
        if algoritma != "Dijkstra":
            continue
        a = maliyet[(harita, mode, "A*")]
        ayni = (cost is None and a is None) or (
            cost is not None and a is not None and math.isclose(cost, a))
        if not ayni:
            print("UYARI: maliyetler farklı:", harita, mode, cost, a)
            sorun += 1
    return sorun


def main():
    os.makedirs("results", exist_ok=True)     # klasör yoksa oluştur
    ozet = []
    with open(CIKTI, "w", newline="", encoding="utf-8") as dosya:
        yazici = csv.DictWriter(dosya, fieldnames=SUTUNLAR)
        yazici.writeheader()

        # 1) Senaryo haritaları (maps/ klasöründeki bütün JSON dosyaları)
        for yol in sorted(glob.glob("maps/*.json")):
            grid = load_map(yol)
            ad = os.path.splitext(os.path.basename(yol))[0]     # "maps/01_bos.json" -> "01_bos"
            olc(grid, ad, "senaryo", round(engel_orani(grid), 3), "", yazici, ozet)
            print("Bitti:", ad)

        # 2) Rastgele haritalar: boyut x engel oranı x seed
        for n in BOYUTLAR:
            for oran in ORANLAR:
                for seed in SEEDLER:
                    grid = rastgele_harita(n, oran, seed)
                    ad = f"rastgele_{n}_{round(oran * 100)}_s{seed}"
                    olc(grid, ad, "rastgele", oran, seed, yazici, ozet)
            print("Bitti: rastgele haritalar, boyut", n)

    sorun = kontrol_et(ozet)
    print(f"{len(ozet) * TEKRAR} satır yazıldı: {CIKTI}")
    if sorun == 0:
        print("Kontrol: bütün rotalar geçerli, Dijkstra ve A* her haritada aynı maliyeti buldu.")
    else:
        print(f"Kontrol: {sorun} sorun bulundu, yukarıdaki uyarılara bak.")


if __name__ == "__main__":
    main()