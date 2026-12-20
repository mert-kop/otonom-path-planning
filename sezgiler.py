# Sezgi (heuristic) fonksiyonları – A* için (Üye B)
# Biçim (sözleşme): heuristic(cell, goal) -> sayı
import math


def manhattan(cell, goal):
    # 4 yönlü hareket için: satır farkı + sütun farkı
    # Örnek: (0, 0) -> (4, 5) için 4 + 5 = 9
    dr = abs(cell[0] - goal[0])   # abs: mutlak değer, eksi işareti atılır
    dc = abs(cell[1] - goal[1])
    return dr + dc


def octile(cell, goal):
    # 8 yönlü hareket için: önce çapraz, kalan mesafe düz gidilir
    # min(dr, dc) kadar çapraz adım (her biri √2),
    # geri kalan max(dr, dc) - min(dr, dc) kadar düz adım (her biri 1)
    # Bu ikisinin toplamı aşağıdaki kısa formüle eşittir
    dr = abs(cell[0] - goal[0])
    dc = abs(cell[1] - goal[1])
    return max(dr, dc) + (math.sqrt(2) - 1) * min(dr, dc)


def sezgi_sec(mode):
    # Hareket moduna uygun sezgiyi döndürür
    # 8 yönde Manhattan kullanılırsa en kısa yol garantisi bozulur
    if mode == 4:
        return manhattan
    if mode == 8:
        return octile
    raise ValueError("mode 4 veya 8 olmalı")


# Doğrudan çalıştırılınca birkaç kontrol yap
if __name__ == "__main__":
    print(manhattan((0, 0), (4, 5)))   # 9 beklenir
    print(manhattan((2, 3), (2, 3)))   # 0 beklenir (hedefin üstündeyiz)
    print(octile((0, 0), (3, 3)))      # 3 * 1.414... = 4.2426... beklenir
    print(octile((0, 0), (4, 5)))      # 4 çapraz + 1 düz = 6.6568... beklenir
