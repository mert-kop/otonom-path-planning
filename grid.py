# YENİ: 4 komşuluk -> (satır değişimi, sütun değişimi): yukarı, aşağı, sol, sağ
MOVES_4 = [(-1, 0), (1, 0), (0, -1), (0, 1)]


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

    # YENİ
    def neighbors(self, r, c, mode=4):
        if mode != 4:
            raise ValueError("Şimdilik yalnızca mode=4 destekleniyor")
        result = []
        for dr, dc in MOVES_4:
            r2 = r + dr
            c2 = c + dc
            if self.is_free(r2, c2):
                result.append((r2, c2, 1))
        return result


if __name__ == "__main__":
    cells = [[0, 0, 0],
             [0, 1, 0],
             [0, 0, 0]]
    g = Grid(3, 3, cells, (0, 0), (2, 2))
    print(g.in_bounds(1, 1))   # True
    print(g.is_free(1, 1))     # False
    print(g.is_free(3, 0))     # False
    print(g.neighbors(0, 0))   # YENİ: sol üst köşe
    print(g.neighbors(0, 1))   # YENİ: üst kenarın ortası, altında engel var