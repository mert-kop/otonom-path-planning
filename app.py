# Pygame arayüzü (Üye B)
import sys
import pygame
from map_io import load_map, save_map

# Renkler (kırmızı, yeşil, mavi) – her biri 0–255
BEYAZ = (255, 255, 255)
SIYAH = (40, 40, 40)
GRI = (200, 200, 200)
YESIL = (50, 180, 80)     # başlangıç
KIRMIZI = (220, 60, 60)   # hedef
PANEL = (235, 235, 235)   # alttaki bilgi şeridi

PANEL_YUKSEKLIK = 40       # bilgi şeridinin yüksekliği (piksel)


def hucre_boyutu(grid):
    # Pencere çok büyümesin: büyük haritada hücreler küçülür
    # En büyük kenar yaklaşık 800 piksel, hücre 4–40 piksel arası
    return max(4, min(40, 800 // max(grid.rows, grid.cols)))


def ciz(ekran, grid, hucre, font, yazi):
    ekran.fill(BEYAZ)
    # Her hücreyi bir kare olarak çiz
    for r in range(grid.rows):
        for c in range(grid.cols):
            # Karenin sol üst köşesi: x = sütun, y = satır
            kare = pygame.Rect(c * hucre, r * hucre, hucre, hucre)
            if (r, c) == grid.start:
                renk = YESIL
            elif (r, c) == grid.goal:
                renk = KIRMIZI
            elif grid.cells[r][c] == 1:
                renk = SIYAH
            else:
                renk = BEYAZ
            pygame.draw.rect(ekran, renk, kare)        # içini boya
            pygame.draw.rect(ekran, GRI, kare, 1)      # 1 piksel kenar çizgisi

    # Alttaki bilgi şeridi
    alt = grid.rows * hucre
    pygame.draw.rect(ekran, PANEL, (0, alt, ekran.get_width(), PANEL_YUKSEKLIK))
    ekran.blit(font.render(yazi, True, SIYAH), (8, alt + 10))


def main():
    # Komutta harita verildiyse onu, verilmediyse basit.json'ı aç
    path = sys.argv[1] if len(sys.argv) > 1 else "maps/basit.json"
    grid = load_map(path)
    hucre = hucre_boyutu(grid)

    pygame.init()
    genislik = max(grid.cols * hucre, 520)   # yazı sığsın diye en az 520
    yukseklik = grid.rows * hucre + PANEL_YUKSEKLIK
    ekran = pygame.display.set_mode((genislik, yukseklik))
    pygame.display.set_caption(f"Path Planning – {path}")
    font = pygame.font.SysFont("arial", 16)
    saat = pygame.time.Clock()

    mod = "engel"   # farenin ne yerleştireceği: engel, baslangic, hedef
    mesaj = ""

    calisiyor = True
    while calisiyor:
        # Kullanıcının yaptığı her şey (tuş, tıklama, pencereyi kapatma)
        for olay in pygame.event.get():
            if olay.type == pygame.QUIT:
                calisiyor = False

            elif olay.type == pygame.KEYDOWN:
                if olay.key == pygame.K_e:
                    mod = "engel"
                elif olay.key == pygame.K_b:
                    mod = "baslangic"
                elif olay.key == pygame.K_h:
                    mod = "hedef"
                elif olay.key == pygame.K_k:
                    save_map(path, grid)
                    mesaj = "Kaydedildi"

            elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                x, y = olay.pos                     # tıklanan piksel
                r, c = y // hucre, x // hucre       # pikseli hücreye çevir
                if not grid.in_bounds(r, c):
                    continue                        # alttaki şeride tıklandı
                if mod == "engel":
                    # Başlangıç ve hedefin üstüne engel konmaz
                    if (r, c) != grid.start and (r, c) != grid.goal:
                        grid.cells[r][c] = 1 - grid.cells[r][c]   # 0↔1
                        mesaj = ""
                elif mod == "baslangic":
                    if grid.is_free(r, c) and (r, c) != grid.goal:
                        grid.start = (r, c)
                        mesaj = ""
                elif mod == "hedef":
                    if grid.is_free(r, c) and (r, c) != grid.start:
                        grid.goal = (r, c)
                        mesaj = ""

        yazi = f"Mod: {mod}  |  E engel, B başlangıç, H hedef, K kaydet  {mesaj}"
        ciz(ekran, grid, hucre, font, yazi)
        pygame.display.flip()    # çizileni ekrana yansıt
        saat.tick(30)            # saniyede en fazla 30 kez çiz

    pygame.quit()


# Bu dosya doğrudan çalıştırıldığında main() başlasın
if __name__ == "__main__":
    main()