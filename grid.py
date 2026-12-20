import math  # YENİ

MOVES_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]
MOVES_DIAG = [(-1, -1), (-1, 1), (1, -1), (1, 1)]  # YENİ: sol üst, sağ üst, sol alt, sağ alt
DIAG_COST = math.sqrt(2)                            # YENİ: çapraz adım maliyeti ≈ 1.414


class Grid:
    def __init__(self, rows, cols, cells, start, goal):
        self.rows = rows      # satır sayısı
        self.cols = cols      # sütun sayısı
        self.cells = cells    # 0 = boş, 1 = engel; erişim cells[r][c]
        self.start = start    # (r, c)
        self.goal = goal      # (r, c)

    def in_bounds(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols

    def is_free(self, r, c):
        return self.in_bounds(r, c) and self.cells[r][c] == 0

    def neighbors(self, r, c, mode=4):
        if mode not in (4, 8):                       # YENİ
            raise ValueError("mode 4 veya 8 olmalı")  # YENİ
        result = []
        for dr, dc in MOVES_4:
            r2 = r + dr
            c2 = c + dc
            if self.is_free(r2, c2):
                result.append((r2, c2, 1))
        if mode == 8:                                # YENİ (bu bloğun tamamı)
            for dr, dc in MOVES_DIAG:
                r2 = r + dr
                c2 = c + dc
                # köşe kesme yasak: hedef boş olmalı, çaprazın iki yanındaki düz hücre de
                if (self.is_free(r2, c2)
                        and self.is_free(r + dr, c)
                        and self.is_free(r, c + dc)):
                    result.append((r2, c2, DIAG_COST))
        return result


if __name__ == "__main__":
    cells = [[0, 0, 0],
             [0, 1, 0],
             [0, 0, 0]]
    g = Grid(3, 3, cells, (0, 0), (2, 2))
    print(g.neighbors(0, 1))           # 4 yön
    print(g.neighbors(0, 1, mode=8))   # 8 yön: köşe kuralı çaprazları engelliyor
    bos = Grid(3, 3, [[0, 0, 0], [0, 0, 0], [0, 0, 0]], (0, 0), (2, 2))
    print(bos.neighbors(1, 1, mode=8))  # boş haritanın ortası: 8 komşu