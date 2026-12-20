import math


def validate_path(grid, path, mode=4):
    if mode not in (4, 8):
        raise ValueError("mode 4 veya 8 olmalı")

    # 1) Rota var mı, doğru yerde başlayıp doğru yerde bitiyor mu?
    if not path:
        return False, None, "Rota yok"
    if path[0] != grid.start:
        return False, None, f"Rota başlangıçtan başlamıyor: {path[0]}"
    if path[-1] != grid.goal:
        return False, None, f"Rota hedefte bitmiyor: {path[-1]}"

    # 2) Rotadaki her hücre harita içinde ve boş mu?
    for r, c in path:
        if not grid.is_free(r, c):
            return False, None, f"Rota engelden ya da harita dışından geçiyor: {(r, c)}"

    # 3) Her adım kurallara uygun mu? Uygunsa maliyetini topla
    maliyet = 0
    for i in range(len(path) - 1):
        r1, c1 = path[i]
        r2, c2 = path[i + 1]
        dr = r2 - r1
        dc = c2 - c1
        if abs(dr) + abs(dc) == 1:
            maliyet += 1                       # düz adım
        elif mode == 8 and abs(dr) == 1 and abs(dc) == 1:
            if not (grid.is_free(r1 + dr, c1) and grid.is_free(r1, c1 + dc)):
                return False, None, f"Köşe kesme: {(r1, c1)} -> {(r2, c2)}"
            maliyet += math.sqrt(2)            # çapraz adım
        else:
            return False, None, f"Geçersiz adım: {(r1, c1)} -> {(r2, c2)}"

    return True, maliyet, ""


if __name__ == "__main__":
    from map_io import load_map
    from search import dijkstra

    grid = load_map("maps/basit.json")

    # Dijkstra'nın bulduğu rotalar geçerli olmalı, maliyetler de aynı çıkmalı
    for mode in (4, 8):
        sonuc = dijkstra(grid, mode)
        gecerli, maliyet, hata = validate_path(grid, sonuc["path"], mode)
        print(f"mode={mode}: geçerli={gecerli}  doğrulayıcı maliyeti={maliyet:.3f}  "
              f"arama maliyeti={sonuc['cost']:.3f}")

    # Bilerek bozulmuş rotalar: doğrulayıcı hepsini yakalamalı
    print(validate_path(grid, None, 4))
    print(validate_path(grid, [(0, 5), (0, 4), (0, 3), (1, 3), (1, 2), (1, 1), (2, 1), (3, 1), (4, 1)], 4))
    print(validate_path(grid, [(0, 5), (0, 3), (0, 2), (0, 1), (1, 1), (2, 1), (3, 1), (4, 1)], 4))
    print(validate_path(grid, [(0, 5), (0, 4), (0, 3), (0, 2), (0, 1), (0, 0), (1, 0), (2, 0), (3, 0), (4, 1)], 8))
    print(validate_path(grid, dijkstra(grid, 8)["path"], 4))