# Deney sonuçlarından rapor grafiklerini çizer (Üye B)
# Girdi : results/deney_sonuclari.csv  (experiments.py üretir)
# Çıktı : results/grafik_1_genisletilen.png ... grafik_4_senaryo.png
# Çalıştırma: uv run grafikler.py
import csv
import statistics
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")              # pencere açmadan dosyaya çiz
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter


def sayi(v, _konum=None):
    # Log eksendeki 10^3 gibi yazıları 1.000 gibi düz sayıya çevirir
    if v >= 1:
        return f"{v:,.0f}".replace(",", ".")
    return f"{v:g}".replace(".", ",")

GIRDI = "results/deney_sonuclari.csv"

# Renkler: arayüzle aynı mantık (Dijkstra mavi, A* turuncu)
RENK = {"Dijkstra": "#257de0", "A*": "#f47230"}
# Harita boyutları için tek renk tonunun açıktan koyuya üç adımı
BOYUT_RENK = {20: "#84b9f3", 50: "#257de0", 100: "#0f4a96"}
YAZI = "#191919"
SOLUK = "#666666"

plt.rcParams.update({
    "font.size": 10,
    "axes.edgecolor": "#bbbbbb",
    "axes.labelcolor": YAZI,
    "xtick.color": SOLUK,
    "ytick.color": SOLUK,
    "axes.spines.top": False,
    "axes.spines.right": False,
})


def oku():
    # CSV'deki her satırı bir sözlük olarak oku, sayıları sayıya çevir
    satirlar = []
    with open(GIRDI, encoding="utf-8") as dosya:
        for s in csv.DictReader(dosya):
            s["rows"] = int(s["rows"])
            s["mode"] = int(s["mode"])
            s["tekrar"] = int(s["tekrar"])
            s["bulundu"] = s["bulundu"] == "True"
            s["genisletilen"] = int(s["genisletilen"])
            s["sure_ms"] = float(s["sure_ms"])
            s["engel_orani"] = float(s["engel_orani"])
            satirlar.append(s)
    return satirlar


def boyuta_gore(satirlar, alan, mode, algoritma):
    # Rastgele haritalarda, rotası bulunan çalıştırmaların "alan" ortalaması (boyut başına)
    # Genişletilen düğüm her tekrarda aynıdır; süre ise 5 tekrarın hepsiyle ortalanır
    degerler = defaultdict(list)
    for s in satirlar:
        if (s["grup"] == "rastgele" and s["bulundu"] and s["mode"] == mode
                and s["algoritma"] == algoritma):
            degerler[s["rows"]].append(s[alan])
    boyutlar = sorted(degerler)
    return boyutlar, [statistics.mean(degerler[n]) for n in boyutlar]


def iki_panel(satirlar, alan, baslik, eksen, dosya_adi, bicim):
    # Solda 4 yön, sağda 8 yön; iki panel aynı y ölçeğini paylaşır
    fig, eksenler = plt.subplots(1, 2, figsize=(9, 4), sharey=True)
    for ax, mode in zip(eksenler, (4, 8)):
        for algoritma in ("Dijkstra", "A*"):
            x, y = boyuta_gore(satirlar, alan, mode, algoritma)
            ax.plot(x, y, color=RENK[algoritma], linewidth=2, marker="o",
                    markersize=6, label=algoritma)
            # Çizginin ucuna son değeri yaz (doğrudan etiket)
            ax.annotate(f"{algoritma}: {bicim(y[-1])}", (x[-1], y[-1]),
                        xytext=(6, 0), textcoords="offset points",
                        va="center", color=YAZI, fontsize=9)
        ax.set_yscale("log")           # değerler 10'un katlarıyla büyüyor
        ax.yaxis.set_major_formatter(FuncFormatter(sayi))
        ax.set_title(f"{mode} yön", color=YAZI)
        ax.set_xticks([20, 50, 100], ["20×20", "50×50", "100×100"])
        ax.set_xlim(10, 150)
        ax.set_xlabel("Harita boyutu")
        ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
    eksenler[0].set_ylabel(eksen)
    eksenler[0].legend(frameon=False, loc="upper left")
    fig.suptitle(baslik, x=0.02, ha="left", color=YAZI, fontsize=12, fontweight="bold")
    fig.text(0.02, 0.005, "Rastgele haritalar, %10–30 engel, 10 seed; yalnızca rotası bulunan haritalar.",
             color=SOLUK, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(dosya_adi, dpi=150)
    plt.close(fig)
    print("Çizildi:", dosya_adi)


def cozum_orani(satirlar):
    # Engel oranı arttıkça rotası olan haritaların yüzdesi (boyut başına bir çizgi)
    # Bulunabilirlik algoritmaya ve moda bağlı değil: Dijkstra, 4 yön, tekrar 1 yeterli
    sayac = defaultdict(list)
    for s in satirlar:
        if (s["grup"] == "rastgele" and s["algoritma"] == "Dijkstra"
                and s["mode"] == 4 and s["tekrar"] == 1):
            sayac[(s["rows"], s["engel_orani"])].append(s["bulundu"])
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for n in (20, 50, 100):
        oranlar = sorted(o for (b, o) in sayac if b == n)
        yuzde = [100 * sum(sayac[(n, o)]) / len(sayac[(n, o)]) for o in oranlar]
        ax.plot([100 * o for o in oranlar], yuzde, color=BOYUT_RENK[n], linewidth=2,
                marker="o", markersize=6, label=f"{n}×{n}")
    ax.set_xticks([10, 20, 30], ["%10", "%20", "%30"])
    ax.set_xlabel("Engel oranı")
    ax.set_ylabel("Rotası bulunan haritalar (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", color="#eeeeee", linewidth=0.8)
    ax.legend(frameon=False, title="Harita boyutu", loc="lower left")
    ax.set_title("Engel oranı arttıkça rotası olan harita azalıyor",
                 loc="left", color=YAZI, fontsize=12, fontweight="bold")
    fig.text(0.02, 0.005, "Her nokta 10 seed. Dijkstra ve A*, 4 ve 8 yön aynı sonucu verdi.",
             color=SOLUK, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("results/grafik_3_cozum_orani.png", dpi=150)
    plt.close(fig)
    print("Çizildi: results/grafik_3_cozum_orani.png")


def senaryo(satirlar):
    # Her senaryo haritasında A*'ın genişlettiği düğüm, Dijkstra'nınkinin yüzde kaçı? (4 yön)
    genis = {}
    for s in satirlar:
        if s["grup"] == "senaryo" and s["mode"] == 4 and s["tekrar"] == 1:
            genis[(s["harita"], s["algoritma"])] = s["genisletilen"]
    haritalar = sorted(h for (h, a) in genis if a == "A*" and h[:2].isdigit())
    yuzde = [100 * genis[(h, "A*")] / genis[(h, "Dijkstra")] for h in haritalar]

    fig, ax = plt.subplots(figsize=(7, 4))
    konum = range(len(haritalar))
    ax.barh(list(konum), yuzde, color=RENK["A*"], height=0.6)
    for i, (h, y) in enumerate(zip(haritalar, yuzde)):
        ax.text(y + 1.5, i, f"%{y:.0f}  ({genis[(h, 'A*')]} / {genis[(h, 'Dijkstra')]})",
                va="center", color=YAZI, fontsize=9)
    ax.set_yticks(list(konum), haritalar)
    ax.invert_yaxis()                  # 01 en üstte
    ax.set_xlim(0, 130)
    ax.set_xticks([0, 25, 50, 75, 100], ["%0", "%25", "%50", "%75", "%100"])
    ax.axvline(100, color="#bbbbbb", linewidth=1)
    ax.set_xlabel("A*'ın genişlettiği düğüm / Dijkstra'nın genişlettiği düğüm")
    fig.suptitle("A* açık haritalarda çok daha az, labirent ve koridorda neredeyse aynı arıyor",
                 x=0.02, ha="left", color=YAZI, fontsize=11, fontweight="bold")
    fig.text(0.02, 0.005, "Senaryo haritaları, 4 yön. Parantez içi: A* / Dijkstra genişletilen düğüm.",
             color=SOLUK, fontsize=8)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig("results/grafik_4_senaryo.png", dpi=150)
    plt.close(fig)
    print("Çizildi: results/grafik_4_senaryo.png")


if __name__ == "__main__":
    veri = oku()
    iki_panel(veri, "genisletilen", "A* çok daha az düğüm genişletiyor; fark harita büyüdükçe artıyor",
              "Ortalama genişletilen düğüm (log)", "results/grafik_1_genisletilen.png",
              lambda v: f"{v:.0f}")
    iki_panel(veri, "sure_ms", "A* daha hızlı; 8 yönde fark azalıyor",
              "Ortalama süre, ms (log)", "results/grafik_2_sure.png",
              lambda v: f"{v:.1f} ms".replace(".", ","))
    cozum_orani(veri)
    senaryo(veri)
