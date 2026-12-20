import heapq
import time


def arama(grid, mode, heuristic):
    start, goal = grid.start, grid.goal

    # Geçersiz başlangıç/hedef: "rota yok" değil, hata
    if not grid.is_free(start[0], start[1]):
        raise ValueError(f"Başlangıç geçersiz (harita dışında ya da engel üstünde): {start}")
    if not grid.is_free(goal[0], goal[1]):
        raise ValueError(f"Hedef geçersiz (harita dışında ya da engel üstünde): {goal}")

    t0 = time.perf_counter()

    g = {start: 0}           # başlangıçtan her hücreye şimdiye kadar bilinen en ucuz maliyet
    parent = {start: None}   # her hücreye hangi hücreden gelindi (rotayı geri izlemek için)
    # Kuyruktaki her kayıt: (öncelik, -maliyet, hücre). Öncelik eşitse
    # maliyeti büyük olan, yani hedefe daha çok ilerlemiş hücre önce çıkar.
    kuyruk = [(heuristic(start, goal), 0, start)]
    kapali = set()           # genişletilmiş, maliyeti kesinleşmiş hücreler
    expanded_order = []      # genişletme sırası (animasyon için)

    while kuyruk:
        oncelik, _, cell = heapq.heappop(kuyruk)      # önceliği en küçük olanı çıkar
        if cell in kapali:
            continue                                   # eski, daha pahalı bir kayıt: atla
        kapali.add(cell)
        cost = g[cell]                                 # bu hücrenin kesinleşmiş maliyeti
        expanded_order.append(cell)
        if cell == goal:
            break                                      # hedef kesinleşti, arama bitti
        for r2, c2, adim in grid.neighbors(cell[0], cell[1], mode):
            komsu = (r2, c2)
            yeni = cost + adim
            if komsu not in g or yeni < g[komsu]:      # daha ucuz bir yol bulundu mu?
                g[komsu] = yeni
                parent[komsu] = cell
                heapq.heappush(kuyruk, (yeni + heuristic(komsu, goal), -yeni, komsu))

    elapsed_ms = (time.perf_counter() - t0) * 1000

    if goal in kapali:
        path = []
        cell = goal
        while cell is not None:      # hedeften başlangıca doğru geri yürü
            path.append(cell)
            cell = parent[cell]
        path.reverse()
        cost = g[goal]
    else:
        path = None
        cost = None

    return {
        "path": path,
        "cost": cost,
        "expanded_order": expanded_order,
        "expanded_count": len(expanded_order),
        "elapsed_ms": elapsed_ms,
    }


def sifir_sezgi(cell, goal):
    return 0


def dijkstra(grid, mode=4):
    return arama(grid, mode, sifir_sezgi)


def astar(grid, heuristic, mode=4):
    # A*: Dijkstra ile aynı arama; tek fark sezginin 0 değil,
    # hedefe kalan mesafenin tahmini olması (Manhattan veya Octile)
    return arama(grid, mode, heuristic)

if __name__ == "__main__":
    import sys
    from map_io import load_map
    path = sys.argv[1] if len(sys.argv) > 1 else "maps/basit.json"
    grid = load_map(path)
    for mode in (4, 8):
        s = dijkstra(grid, mode)
        maliyet = "rota yok" if s["cost"] is None else round(s["cost"], 3)
        print(f"mode={mode}  maliyet={maliyet}  genişletilen={s['expanded_count']}  "
              f"süre={s['elapsed_ms']:.2f} ms  rota={s['path']}")
