# Harita dosyalarını okuma ve kaydetme (Üye B)
import json
from grid import Grid   # A'nın Grid sınıfı


def icinde_mi(r, c, rows, cols):
    # (r, c) haritanın içindeyse True döndürür
    return 0 <= r < rows and 0 <= c < cols


def load_map(path):
    # 1) Dosyayı aç. Sorun çıkarsa anlaşılır bir mesaj ver
    # try: "şunu dene", except: "şu hata olursa bunu yap"
    try:
        with open(path, encoding="utf-8") as dosya:
            veri = json.load(dosya)
    except FileNotFoundError:
        raise ValueError(f"Harita dosyası bulunamadı: {path}")
    except json.JSONDecodeError:
        raise ValueError(f"Harita dosyası bozuk, JSON okunamadı: {path}")

    # 2) Gerekli alanların hepsi dosyada var mı?
    for alan in ["rows", "cols", "start", "goal", "obstacles"]:
        if alan not in veri:
            raise ValueError(f"Harita dosyasında '{alan}' alanı eksik")

    rows = veri["rows"]
    cols = veri["cols"]
    start = tuple(veri["start"])
    goal = tuple(veri["goal"])

    if rows <= 0 or cols <= 0:
        raise ValueError("Harita boyutu pozitif olmalı")

    # 3) Boş haritayı kur, engelleri yerleştir
    cells = []
    for r in range(rows):
        cells.append([0] * cols)
    for r, c in veri["obstacles"]:
        if not icinde_mi(r, c, rows, cols):
            raise ValueError(f"Engel harita dışında: {(r, c)}")
        cells[r][c] = 1

    # 4) Başlangıç ve hedef kontrolleri
    if not icinde_mi(start[0], start[1], rows, cols):
        raise ValueError(f"Başlangıç harita dışında: {start}")
    if cells[start[0]][start[1]] == 1:
        raise ValueError(f"Başlangıç engelin üstünde: {start}")
    if not icinde_mi(goal[0], goal[1], rows, cols):
        raise ValueError(f"Hedef harita dışında: {goal}")
    if cells[goal[0]][goal[1]] == 1:
        raise ValueError(f"Hedef engelin üstünde: {goal}")

    # 5) Hepsini tek bir Grid nesnesi olarak geri ver
    return Grid(rows, cols, cells, start, goal)


def save_map(path, grid):
    # Grid'deki engelleri [r, c] listesine çevir
    obstacles = []
    for r in range(grid.rows):
        for c in range(grid.cols):
            if grid.cells[r][c] == 1:
                obstacles.append([r, c])

    # JSON'a yazılacak bilgiler (tuple'lar tekrar listeye çevrilir)
    veri = {
        "rows": grid.rows,
        "cols": grid.cols,
        "start": list(grid.start),
        "goal": list(grid.goal),
        "obstacles": obstacles,
    }

    # Dosyaya yaz. indent=2: dosya okunaklı, alt alta olsun
    with open(path, "w", encoding="utf-8") as dosya:
        json.dump(veri, dosya, indent=2)
