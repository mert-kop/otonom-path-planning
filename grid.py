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


if __name__ == "__main__":
    cells = [[0, 0, 0],
             [0, 1, 0],
             [0, 0, 0]]
    g = Grid(3, 3, cells, (0, 0), (2, 2))
    print(g.in_bounds(1, 1))  # True: harita içinde
    print(g.is_free(1, 1))    # False: engel var
    print(g.is_free(3, 0))    # False: harita dışında