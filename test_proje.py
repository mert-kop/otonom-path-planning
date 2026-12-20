# Otomatik testler: harita modeli, arama algoritmaları, doğrulayıcı ve sınır durumlar (Üye A)
# Çalıştırma: uv run test_proje.py
import glob
import math

from grid import Grid
from map_io import load_map
from search import astar, dijkstra
from sezgiler import sezgi_sec
from validator import validate_path


def a_yildiz(grid, mode):
    # A*'ı moda uygun sezgiyle çağırır: 4 yönde Manhattan, 8 yönde Octile
    return astar(grid, sezgi_sec(mode), mode)


def bos_harita(n, start, goal):
    # n x n, hiç engeli olmayan harita
    cells = []
    for r in range(n):
        cells.append([0] * n)
    return Grid(n, n, cells, start, goal)


# --- grid.py ---

def test_sinir_ve_bos_hucre():
    g = Grid(3, 3, [[0, 0, 0], [0, 1, 0], [0, 0, 0]], (0, 0), (2, 2))
    assert g.in_bounds(2, 2) and not g.in_bounds(3, 0) and not g.in_bounds(0, -1)
    assert g.is_free(0, 0)
    assert not g.is_free(1, 1), "engelli hücre boş sayılmamalı"
    assert not g.is_free(3, 0), "harita dışı boş sayılmamalı"


def test_komsu_sayilari():
    g = bos_harita(3, (0, 0), (2, 2))
    assert len(g.neighbors(1, 1, 4)) == 4, "ortadaki hücrenin 4 düz komşusu olmalı"
    assert len(g.neighbors(1, 1, 8)) == 8, "ortadaki hücrenin 8 komşusu olmalı"
    assert len(g.neighbors(0, 0, 4)) == 2, "köşedeki hücrenin 2 düz komşusu olmalı"
    assert len(g.neighbors(0, 0, 8)) == 3, "köşedeki hücrenin 3 komşusu olmalı"


def test_kose_kesme_yasak():
    # Ortada engel var: (0, 1)'den aşağı çaprazlara geçilememeli
    g = Grid(3, 3, [[0, 0, 0], [0, 1, 0], [0, 0, 0]], (0, 0), (2, 2))
    komsular = g.neighbors(0, 1, 8)
    assert (1, 0, math.sqrt(2)) not in komsular and (1, 2, math.sqrt(2)) not in komsular
    gecerli, _, hata = validate_path(g, [(0, 0), (0, 1), (1, 2), (2, 2)], 8)
    assert not gecerli and "Köşe kesme" in hata


# --- search.py: sınır durumlar ---

def test_baslangic_hedef_ayni():
    g = bos_harita(5, (2, 2), (2, 2))
    for algoritma in (dijkstra, a_yildiz):
        for mode in (4, 8):
            s = algoritma(g, mode)
            assert s["path"] == [(2, 2)] and s["cost"] == 0 and s["expanded_count"] == 1


def test_rota_yok():
    # Hedefin dört yanı engel: hiçbir modda ulaşılamaz
    g = bos_harita(5, (0, 0), (2, 2))
    for r, c in [(1, 2), (3, 2), (2, 1), (2, 3)]:
        g.cells[r][c] = 1
    for algoritma in (dijkstra, a_yildiz):
        for mode in (4, 8):
            s = algoritma(g, mode)
            assert s["path"] is None and s["cost"] is None, "rota olmamalı"


def test_gecersiz_baslangic_hata_verir():
    g = Grid(2, 2, [[1, 0], [0, 0]], (0, 0), (1, 1))     # başlangıç engel üstünde
    for algoritma in (dijkstra, a_yildiz):
        hata_verdi = False
        try:
            algoritma(g, 4)
        except ValueError:
            hata_verdi = True
        assert hata_verdi, f"{algoritma.__name__}: ValueError bekleniyordu"


def test_bilinen_maliyetler():
    g = load_map("maps/basit.json")
    assert dijkstra(g, 4)["cost"] == 8
    assert math.isclose(dijkstra(g, 8)["cost"], 4 + 2 * math.sqrt(2))   # 4 düz + 2 çapraz


# --- İki algoritmanın karşılaştırması (bütün haritalar) ---

def test_dijkstra_ve_astar_ayni_maliyet():
    for yol in sorted(glob.glob("maps/*.json")):
        g = load_map(yol)
        for mode in (4, 8):
            d = dijkstra(g, mode)
            a = a_yildiz(g, mode)
            if d["cost"] is None:
                assert a["cost"] is None, f"{yol} mode={mode}: biri rota buldu, diğeri bulamadı"
            else:
                assert math.isclose(d["cost"], a["cost"]), f"{yol} mode={mode}: maliyetler farklı"
                assert validate_path(g, d["path"], mode)[0], f"{yol}: Dijkstra rotası geçersiz"
                assert validate_path(g, a["path"], mode)[0], f"{yol}: A* rotası geçersiz"


def test_astar_daha_fazla_genisletmez():
    for yol in sorted(glob.glob("maps/*.json")):
        g = load_map(yol)
        for mode in (4, 8):
            assert a_yildiz(g, mode)["expanded_count"] <= dijkstra(g, mode)["expanded_count"], yol


# --- validator.py ve map_io.py ---

def test_dogrulayici_hatalari_yakalar():
    g = load_map("maps/basit.json")
    assert validate_path(g, None, 4)[2] == "Rota yok"
    assert not validate_path(g, [(0, 5), (0, 3), (0, 2), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1)], 4)[0]
    assert not validate_path(g, [(0, 5), (0, 4), (0, 3), (1, 3), (1, 2), (1, 1), (2, 1), (3, 1), (4, 1)], 4)[0]
    assert not validate_path(g, dijkstra(g, 8)["path"], 4)[0], "4 yönde çapraz adım geçersiz olmalı"


def test_olmayan_harita_dosyasi():
    hata_verdi = False
    try:
        load_map("maps/boyle_bir_dosya_yok.json")
    except ValueError:
        hata_verdi = True
    assert hata_verdi, "olmayan dosyada ValueError bekleniyordu"


if __name__ == "__main__":
    testler = [
        test_sinir_ve_bos_hucre,
        test_komsu_sayilari,
        test_kose_kesme_yasak,
        test_baslangic_hedef_ayni,
        test_rota_yok,
        test_gecersiz_baslangic_hata_verir,
        test_bilinen_maliyetler,
        test_dijkstra_ve_astar_ayni_maliyet,
        test_astar_daha_fazla_genisletmez,
        test_dogrulayici_hatalari_yakalar,
        test_olmayan_harita_dosyasi,
    ]
    gecen = 0
    for test in testler:
        try:
            test()
            print("GEÇTİ :", test.__name__)
            gecen += 1
        except AssertionError as hata:
            print("KALDI :", test.__name__, "->", hata)
        except Exception as hata:
            print("HATA  :", test.__name__, "->", type(hata).__name__, hata)
    print(f"\n{gecen}/{len(testler)} test geçti")