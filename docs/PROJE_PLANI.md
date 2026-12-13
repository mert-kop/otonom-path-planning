# Otonom Path Planning Simülatörü – Proje Planı

Bu dosya ekibin ortak referansıdır. Bir karar değişirse önce bu dosya güncellenir ve commit edilir. Yapay zekâ asistanıyla çalışırken bu dosyayı bağlam olarak verin.

## Proje

- **Ders / proje:** Otonom dersi, P1 – Autonomous Path Planning Simulator (2 kişilik ekip)
- **Konu:** Grid harita üzerinde A* ve Dijkstra ile yol planlama. Pygame arayüzü, haritayı dosyadan yükleme ve düzenleme, arama animasyonu, iki algoritmanın karşılaştırması, en az 5 senaryoda otomatik sonuç kaydı.
- **Son teslim:** 23 Aralık 2026, zip olarak. **Hedef yükleme:** 22 Aralık (23'ü yedek gün).
- **Repo:** github.com/mert-kop/otonom-path-planning (private)
- **Ortam:** Python (uv ile), Pygame, Matplotlib. Kurulum adımları README'ye yazılacak.

## Ekip ve roller

| Üye | Kim | Sorumluluk |
|---|---|---|
| A | Mert Kop | Çekirdek: grid modeli, rota doğrulayıcı, ortak arama yapısı, Dijkstra, 8 komşuluk, testler, toplu deneyler, README |
| B | (ekip arkadaşı) | Harita dosya formatı ve yükleme/kaydetme, Pygame arayüzü, sezgiler ve A*, animasyon, karşılaştırma ekranı, senaryo haritaları, grafikler, demo videosu |

Savunmada ikimize de her şey sorulabilir. Her hafta birbirimizin kodunu okuyoruz.

## Yönergeden bağlayıcı kurallar

- A* ve Dijkstra'yı kendimiz yazıyoruz. Hazır bir kütüphanenin yol bulma fonksiyonu kullanılmaz.
- Rota engelden geçmez. Rota yoksa program bunu açıkça bildirir.
- Haritalar dosyadan okunur. Hoca kendi haritalarıyla, kodu değiştirmeden test edebilir.
- Süre ölçümüne çizim dahil edilmez.
- Rastgele harita üretilirse seed kaydedilir. Süreler birkaç tekrarın ortalamasıdır.
- Zorunlu senaryolar: boş harita, dar koridor, labirent, yoğun engel, ulaşılamayan hedef. Ayrıca başlangıç = hedef ve farklı harita boyutları.
- Metrikler: rota geçerliliği, yol maliyeti, süre (ms), genişletilen düğüm sayısı, çözüm bulma oranı.
- AI kullanmak serbest. Raporda en fazla 1 sayfalık AI kullanım özeti ve ekip katkı tablosu olacak.

## Arayüz sözleşmesi

### Temel kurallar
- Koordinat: kod içinde hep `(r, c)` tuple (satır, sütun). (0, 0) sol üst köşe. JSON'da `[r, c]` listesi olarak durur, okunurken tuple'a çevrilir.
- Hücre: `0` = boş, `1` = engel. Erişim `cells[r][c]`.
- Hareket modu: `mode` = 4 veya 8. Düz adım maliyeti 1, çapraz adım √2.

### Grid – `grid.py` (A)
- `Grid(rows, cols, cells, start, goal)`. B'nin `load_map` fonksiyonu bu nesneyi üretir.
- `in_bounds(r, c)`, `is_free(r, c)`
- `neighbors(r, c, mode=4)` → `[(r2, c2, maliyet), ...]`

### Rota doğrulayıcı – `validator.py` (A)
- `validate_path(grid, path, mode)` → `(gecerli_mi, maliyet, hata_mesaji)`

### Arama – `search.py`
- Ortak arama yapısı ve `dijkstra(grid, mode)`: A
- `astar(grid, heuristic, mode)` ve sezgiler: B
- Sezgi biçimi: `heuristic(cell, goal)` bir sayı döndürür. 4 yönde Manhattan, 8 yönde Octile. (8 yönde Manhattan kullanılırsa en kısa yol garantisi bozulur.)
- Dönüş alanları: `path`, `cost`, `expanded_order` (animasyon için), `expanded_count`, `elapsed_ms` (çizim süresi dahil değil)

### Sınır durumlar
- Rota yok: `path = None`, `cost = None`. İki algoritma da aynı davranır.
- Başlangıç = hedef: `path = [start]`, `cost = 0`.
- Geçersiz başlangıç veya hedef (harita dışında ya da engel üstünde): anlaşılır mesajlı `ValueError`. Bu durum "rota yok" ile karıştırılmaz.

## Önerilen klasör yapısı (B onaylayınca kesinleşir)

```
otonom-path-planning/
├── grid.py          A
├── validator.py     A
├── search.py        A (ortak arama, dijkstra) + B (astar, sezgiler)
├── map_io.py        B (load_map, save_map)
├── app.py           B (Pygame arayüzü, giriş noktası)
├── experiments.py   A (toplu deney, CSV)
├── maps/            B (senaryo haritaları, JSON)
├── tests/           A (grid, doğrulayıcı, dijkstra) + B (sezgiler, astar)
├── results/         A (CSV) + B (PNG grafikler)
└── docs/            plan, rapor taslağı
```

## İş planı

| Dönem | A | B | Ortak kontrol |
|---|---|---|---|
| 1–7 Ara | Repo kurulumu; `grid.py` (4 komşuluk), `validator.py`, ilk testler | JSON harita formatı, `load_map`/`save_map`, Pygame'de harita çizimi; başlangıç, hedef, engel yerleştirme | Yüklenen harita doğru `Grid`'e dönüşüyor ve ekranda doğru görünüyor mu? |
| 8–14 Ara | Ortak arama + Dijkstra (**en geç 9 Ara**, B'nin A*'ı buna bağlı); 8 komşuluk, köşe kesme kuralı, kenar durum testleri | Sezgiler, `astar`, animasyon, karşılaştırma ekranı, uyarılar; **hafta sonuna kadar en az 5 senaryo haritası** | İki algoritmanın maliyetleri eşit mi? Zorunlu işlevlerin hepsi çalışıyor mu? |
| 15–21 Ara | Toplu deneyler (tekrar ortalaması, seed), CSV; README ve test çalıştırma yönergesi | Grafikler (PNG), 3–5 dakikalık ekran kaydı | Sonuçlar ve başarısız durumlar |
| 22–23 Ara | Başka bilgisayarda temiz kurulum denemesi, PDF son hali, zip (`.venv` hariç), yükleme | | Son teslim kontrolü |

## Rapor (4–6 sayfa, PDF)

| Bölüm | Sorumlu | Ne zaman |
|---|---|---|
| Problem | B | 8–14 Ara |
| Sistem akışı ve arayüz | B | 8–14 Ara |
| Yöntem | A (A* kısmının taslağını B verir) | 8–14 Ara |
| Deney tasarımı ve metrikler | A | 15–21 Ara |
| Bulgular ve başarısızlıklar | A sayısal sonuçlar, B grafikler ve görseller | 15–21 Ara |
| Kaynaklar ve lisans bilgileri | İkisi de kendi kullandıklarını ekler | Her hafta |
| Son düzenleme ve PDF | B düzenler, A kontrol eder | 22 Ara |

**Ekler:** AI kullanım özeti (en fazla 1 sayfa; araçlar, aşamalar, doğrulama yöntemi, yakalanan hatalar; A birleştirir) ve ekip katkı tablosu (herkes kendi işini, karşılaştığı sorunları ve çözümlerini yazar).

## Repo ve Git rehberi

Yeni bir bilgisayarda repoyu kurmak için adımlar sırasıyla aşağıda. 1–3. adımlar her bilgisayarda yalnızca bir kez yapılır.

### 1. Daveti kabul et
Repo private olduğu için davet kabul edilmeden görünmez. Davet e-postayla ve github.com/notifications sayfasına gelir. **Accept invitation** ile kabul edilir. Davet 7 gün içinde kabul edilmezse geçersiz olur.

### 2. Git kurulu mu?
```
git --version
```
Sürüm yazmıyorsa Git, git-scm.com adresinden kurulur. Kurulumda varsayılan ayarlar yeterli.

### 3. Kimlik ayarı (bilgisayar başına bir kez)
Git her commit'e yazanın adını ve e-postasını ekler. Katkı tablosunda kimin ne yaptığı buradan görünür. Commit'in GitHub hesabına bağlanması için e-postanın hesaptaki bir adresle eşleşmesi gerekir. Eşleşmezse commit'ler profil fotoğrafı olmadan, kimsesiz görünür.

**GitHub'ın verdiği gizli e-posta (noreply):** Commit'teki e-posta adresi, repoyu gören herkese açıktır. Gerçek adresini göstermek istemiyorsan GitHub'ın verdiği adresi kullan:
1. GitHub → sağ üstte profil fotoğrafı → **Settings → Emails**
2. **Keep my email addresses private** seçeneğini işaretle.
3. Bu seçeneğin altında `12345678+kullaniciadi@users.noreply.github.com` biçiminde bir adres görünür. Bu adres hesabına bağlıdır ama gelen kutusu yoktur, yalnızca commit'leri hesaba bağlamaya yarar.
4. Aynı sayfadaki **Block command line pushes that expose my email** seçeneği açıksa, gerçek e-postayla yapılan commit'lerin push'u reddedilir. Bu yüzden Git'te noreply adresini kullanmak gerekir.

Ayarlar (terminalde):
```
git config --global user.name "Ad Soyad"
git config --global user.email "12345678+kullaniciadi@users.noreply.github.com"
git config --global pull.rebase true
```
- `--global`: Ayarın bu bilgisayardaki bütün repolarda geçerli olmasını sağlar.
- `pull.rebase true`: İkimiz de aynı anda commit atmışsak `git pull`, senin yerel commit'lerini arkadaşının commit'lerinin arkasına dizer. Geçmiş düz bir çizgi halinde kalır ve fazladan "merge" commit'i oluşmaz.

Kontrol: `git config --global --list` komutu bu üç satırı göstermeli.

### 4. Repoyu bilgisayara indir (clone)
VS Code: **File → New Window**, ardından `Ctrl+Shift+P` → **Git: Clone** → **Clone from GitHub** → `mert-kop/otonom-path-planning`.
- Hedef olarak projelerin durduğu **üst klasörü** seç. Clone, onun içinde `otonom-path-planning` klasörünü kendisi açar.
- Başka bir Git reposunun içine ya da OneDrive ile senkronlanan bir klasöre (Belgeler, Masaüstü) koyma.
- İndirme bitince çıkan soruda **Open** seç. **Add to Workspace** seçme, yoksa iki klasör iç içe görünür.

Kontrol (terminal reponun içinde açık olmalı):
```
git status       # "On branch main", "up to date with 'origin/main'"
git remote -v    # origin → https://github.com/mert-kop/otonom-path-planning.git
```

### 5. Python ortamı
### 5. Python ortamı (uv)
Python'u ayrıca kurmaya gerek yok, uv gerekli sürümü kendisi indirir.

uv kurulu mu kontrol et: `uv --version`. Kurulu değilse kurulum adımları için: https://docs.astral.sh/uv/getting-started/installation/

Repo klasöründe (terminal `...\otonom-path-planning>` ile başlamalı):
```
uv sync
```
Bu komut `pyproject.toml` ve `uv.lock` dosyalarını okur. Gerekirse Python 3.12'yi indirir, `.venv` klasörünü oluşturur ve Pygame ile Matplotlib'i birebir aynı sürümlerle kurar. Kütüphane listesi değiştikten sonra (`git pull` ile yeni `uv.lock` geldiğinde) tekrar çalıştırılır.

Dosya çalıştırmak için: `uv run grid.py`. `uv run`, dosyayı projenin `.venv` ortamıyla çalıştırır, ortamı elle açmaya gerek kalmaz.

Projeye yeni kütüphane eklemek için `uv add paket_adi` kullanılır. Ardından değişen `pyproject.toml` ve `uv.lock` commit edilir ve ekip arkadaşına haber verilir.

### 6. Günlük çalışma döngüsü
```
git pull                                   # 1. işe başlamadan: arkadaşının değişikliklerini al
git status                                 # 2. ne değişti? (istediğin zaman çalıştırabilirsin)
git add grid.py                            # 3. kaydedilecek dosyayı seç (stage)
git commit -m "Grid sınıfı eklendi"        # 4. bilgisayarında kalıcı kayıt
git push                                   # 5. GitHub'a gönder
```
- `commit` yalnızca senin bilgisayarına kaydeder. Arkadaşın değişikliği `push`'tan sonra görür.
- `git log --oneline` geçmişi kısa haliyle gösterir.

### 7. Sık karşılaşılan durumlar
- **`LF will be replaced by CRLF` uyarısı:** Windows'ta zararsızdır. Git satır sonlarını işletim sistemine göre ayarlıyor, bir şey yapmana gerek yok.
- **Push reddedildi (`Updates were rejected ... fetch first`):** Arkadaşın senden önce push etmiş demektir. Önce `git pull`, sonra tekrar `git push`.
- **Çakışma (conflict):** İkimiz aynı dosyanın aynı satırlarını değiştirdiysek olur. VS Code çakışan satırları renkli gösterir. Hangi tarafın kalacağına birlikte karar verin. Pull sırasında olduysa `git rebase --abort` her şeyi pull öncesine döndürür.
- **Yanlış dosyayı `add` ettim:** `git restore --staged dosya_adi`. Dosya commit listesinden çıkar, içeriği değişmez.
- **Commit etmediğim değişiklikleri çöpe atmak:** `git restore dosya_adi`. Dikkat: bu değişiklikler geri gelmez.

### Çalışma kuralları
- İşe başlamadan önce `git pull`, bitirince `add` → `commit` → `push`.
- Herkes kendi dosyasında çalışır. Başkasının dosyasında değişiklik gerekiyorsa önce haber verilir.
- Commit mesajları kısa olur ve ne yapıldığını anlatır (ör. "Grid sınıfına sınır kontrolü eklendi").
- `.venv`, `__pycache__` ve kişisel ayar dosyaları repoya girmez (`.gitignore`).
- Çalışmayan kod `main`'e push edilmez. En azından dosya hatasız çalışmalı.

## Açık konular

- Başlangıç = hedef durumunda `expanded_count` 0 mı 1 mi olacak? İki algoritmada aynı olmalı.
- 8 yönde köşe kesme kuralı (8–14 Ara): `neighbors` ve `validate_path` aynı kuralı kullanmalı.
- Dijkstra ve A* karşılaştırmasında rotalar değil maliyetler karşılaştırılır. √2 nedeniyle küçük tolerans kullanılır (`math.isclose`).
- Klasör yapısı ve dosya adları B'nin onayını bekliyor.
