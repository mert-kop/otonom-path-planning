# Pygame arayüzü (Üye B)
# Harita düzenleme, A* / Dijkstra çalıştırma, arama animasyonu,
# rota çizimi, karşılaştırma ve ekran görüntüsü kaydı
import os
import sys
import time
import pygame
from map_io import load_map, save_map
from search import dijkstra, astar
from sezgiler import sezgi_sec
from validator import validate_path

# ---------- Renkler (kırmızı, yeşil, mavi; her biri 0–255) ----------
BEYAZ = (255, 255, 255)
SIYAH = (40, 40, 40)
GRI = (200, 200, 200)
YESIL = (50, 180, 80)        # başlangıç
KIRMIZI = (220, 60, 60)      # hedef
YOL_RENGI = (235, 175, 0)    # bulunan rota
PANEL = (235, 235, 235)      # alttaki bilgi şeridi
UYARI = (200, 30, 30)        # "rota bulunamadı" yazısı
# Aranan (genişletilen) hücrelerin rengi, algoritmaya göre
ZIYARET_RENGI = {"Dijkstra": (170, 210, 240), "A*": (255, 205, 140)}

PANEL_YUKSEKLIK = 104        # bilgi şeridi: 4 satır yazı
ANIMASYON_KARE = 120         # animasyon yaklaşık kaç karede bitsin (60 kare = 1 sn)


def hucre_boyutu(grid):
    # Pencere çok büyümesin: büyük haritada hücreler küçülür (4–40 piksel)
    return max(4, min(40, 800 // max(grid.rows, grid.cols)))


def calistir(grid, ad, hareket):
    # Seçilen algoritmayı ÇİZİM YAPMADAN çalıştırır; süre ölçümüne çizim girmez
    if ad == "A*":
        sonuc = astar(grid, sezgi_sec(hareket), hareket)
    else:
        sonuc = dijkstra(grid, hareket)
    # Bulunan rotayı A'nın doğrulayıcısıyla bağımsız olarak kontrol et
    if sonuc["path"] is not None:
        gecerli, _, hata = validate_path(grid, sonuc["path"], hareket)
    else:
        gecerli, hata = False, ""
    sonuc["gecerli"] = gecerli
    sonuc["hata"] = hata
    return sonuc


def ozet(ad, s):
    # Bir algoritmanın sonucunu tek satırlık yazıya çevirir
    sure = f"{s['elapsed_ms']:.2f} ms"
    if s["path"] is None:
        return f"{ad}: ROTA BULUNAMADI | genişletilen {s['expanded_count']} | {sure}"
    durum = "rota geçerli" if s["gecerli"] else f"GEÇERSİZ: {s['hata']}"
    return (f"{ad}: maliyet {s['cost']:.2f} | adım {len(s['path']) - 1} | "
            f"genişletilen {s['expanded_count']} | {sure} | {durum}")


def kare(r, c, hucre):
    # (satır, sütun) hücresinin ekrandaki karesi: x = sütun, y = satır
    return pygame.Rect(c * hucre, r * hucre, hucre, hucre)


def ciz(ekran, grid, hucre, font, sonuclar, gosterilen, ilerleme, satirlar):
    ekran.fill(BEYAZ)

    # 1) Boş ve engelli hücreler
    for r in range(grid.rows):
        for c in range(grid.cols):
            renk = SIYAH if grid.cells[r][c] == 1 else BEYAZ
            pygame.draw.rect(ekran, renk, kare(r, c, hucre))

    # 2) Aranan hücreler: animasyonda şimdiye kadar "ilerleme" kadarı
    #    Önce Dijkstra, sonra A* çizilir; karşılaştırmada A* üstte görünür
    for ad in gosterilen:
        for (r, c) in sonuclar[ad]["expanded_order"][:ilerleme]:
            pygame.draw.rect(ekran, ZIYARET_RENGI[ad], kare(r, c, hucre))

    # 3) Animasyon bittiyse rota (karşılaştırmada son algoritmanınki, yani A*)
    if gosterilen:
        son = sonuclar[gosterilen[-1]]
        en_uzun = max(len(sonuclar[ad]["expanded_order"]) for ad in gosterilen)
        if ilerleme >= en_uzun and son["path"] is not None:
            for (r, c) in son["path"]:
                # Rota hücresini biraz küçük çiz; altındaki renk kenarda görünsün
                pygame.draw.rect(ekran, YOL_RENGI, kare(r, c, hucre).inflate(-hucre // 4, -hucre // 4))

    # 4) Izgara çizgileri (hücre çok küçükse çizme, ekran kararmasın)
    if hucre >= 8:
        for r in range(grid.rows):
            for c in range(grid.cols):
                pygame.draw.rect(ekran, GRI, kare(r, c, hucre), 1)

    # 5) Başlangıç ve hedef her şeyin üstünde
    pygame.draw.rect(ekran, YESIL, kare(grid.start[0], grid.start[1], hucre))
    pygame.draw.rect(ekran, KIRMIZI, kare(grid.goal[0], grid.goal[1], hucre))

    # 6) Alttaki bilgi şeridi: (yazı, renk) satırları
    alt = grid.rows * hucre
    pygame.draw.rect(ekran, PANEL, (0, alt, ekran.get_width(), PANEL_YUKSEKLIK))
    for i, (yazi, renk) in enumerate(satirlar):
        ekran.blit(font.render(yazi, True, renk), (8, alt + 6 + i * 24))


def main():
    # Komutta harita verildiyse onu, verilmediyse basit.json'ı aç
    path = sys.argv[1] if len(sys.argv) > 1 else "maps/basit.json"
    grid = load_map(path)
    hucre = hucre_boyutu(grid)

    pygame.init()
    genislik = max(grid.cols * hucre, 760)   # yazılar sığsın diye en az 760 piksel
    yukseklik = grid.rows * hucre + PANEL_YUKSEKLIK
    ekran = pygame.display.set_mode((genislik, yukseklik))
    pygame.display.set_caption(f"Path Planning – {path}")
    font = pygame.font.SysFont("arial", 15)
    saat = pygame.time.Clock()

    mod = "engel"      # farenin ne yerleştireceği: engel, baslangic, hedef
    hareket = 4        # komşuluk: 4 veya 8 yön
    mesaj = ""         # kısa bilgi ("Kaydedildi" gibi)
    sonuclar = {}      # algoritma adı -> arama sonucu
    gosterilen = []    # ekranda gösterilen algoritmalar (sırasıyla)
    ilerleme = 0       # animasyonda kaç hücrenin gösterildiği
    hiz = 1            # her karede kaç hücre ilerlensin

    def temizle():
        # Harita değişince eski arama sonuçları artık geçerli değil
        nonlocal sonuclar, gosterilen, ilerleme
        sonuclar, gosterilen, ilerleme = {}, [], 0

    def baslat(adlar):
        # Algoritmaları çalıştır, animasyonu baştan başlat
        nonlocal sonuclar, gosterilen, ilerleme, hiz, mesaj
        sonuclar = {ad: calistir(grid, ad, hareket) for ad in adlar}
        gosterilen = adlar
        ilerleme = 0
        en_uzun = max(len(sonuclar[ad]["expanded_order"]) for ad in adlar)
        hiz = max(1, en_uzun // ANIMASYON_KARE)
        mesaj = ""

    calisiyor = True
    while calisiyor:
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
                elif olay.key == pygame.K_m:
                    hareket = 8 if hareket == 4 else 4
                    temizle()
                elif olay.key == pygame.K_a:
                    baslat(["A*"])
                elif olay.key == pygame.K_d:
                    baslat(["Dijkstra"])
                elif olay.key == pygame.K_c:
                    baslat(["Dijkstra", "A*"])     # karşılaştırma
                elif olay.key == pygame.K_SPACE:
                    ilerleme = 10 ** 9             # animasyonu atla, sonucu hemen göster
                elif olay.key == pygame.K_p:
                    # Ekran görüntüsünü results/ klasörüne kaydet
                    os.makedirs("results", exist_ok=True)
                    harita_adi = os.path.splitext(os.path.basename(path))[0]
                    dosya = f"results/{harita_adi}_{time.strftime('%H%M%S')}.png"
                    pygame.image.save(ekran, dosya)
                    mesaj = f"Kaydedildi: {dosya}"
                elif olay.key == pygame.K_k:
                    save_map(path, grid)
                    mesaj = "Harita kaydedildi"

            elif olay.type == pygame.MOUSEBUTTONDOWN and olay.button == 1:
                x, y = olay.pos
                r, c = y // hucre, x // hucre        # pikseli hücreye çevir
                if not grid.in_bounds(r, c):
                    continue                         # şeride ya da boş alana tıklandı
                if mod == "engel":
                    if (r, c) != grid.start and (r, c) != grid.goal:
                        grid.cells[r][c] = 1 - grid.cells[r][c]   # 0 <-> 1
                        temizle()
                elif mod == "baslangic":
                    if grid.is_free(r, c) and (r, c) != grid.goal:
                        grid.start = (r, c)
                        temizle()
                elif mod == "hedef":
                    if grid.is_free(r, c) and (r, c) != grid.start:
                        grid.goal = (r, c)
                        temizle()

        # Animasyonu bir adım ilerlet
        if gosterilen:
            ilerleme += hiz

        # Bilgi şeridi satırları
        satirlar = [(f"Mod: {mod} | Yön: {hareket} | E/B/H düzenle, M yön, "
                     f"A: A*, D: Dijkstra, C: karşılaştır, Boşluk atla, P görüntü, K kaydet", SIYAH)]
        for ad in gosterilen:
            s = sonuclar[ad]
            satirlar.append((ozet(ad, s), UYARI if s["path"] is None else SIYAH))
        if mesaj:
            satirlar.append((mesaj, SIYAH))

        ciz(ekran, grid, hucre, font, sonuclar, gosterilen, ilerleme, satirlar[:4])
        pygame.display.flip()
        saat.tick(60)          # saniyede en fazla 60 kare

    pygame.quit()


# Bu dosya doğrudan çalıştırıldığında main() başlasın
if __name__ == "__main__":
    main()
