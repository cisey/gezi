# 🗺️ Gezi Atlası

**Dil / Language:** [Türkçe](#tr) | [English](#en)

---

<a id="tr"></a>

## Türkçe

**Kod lisansı:** [MIT](LICENSE), yalnızca `cisey` tarafından yazılan özgün kodu kapsar. Mekân verileri, puan ve yorum sayıları, harita, görseller ve üçüncü taraf kütüphaneler kendi kaynak koşullarına tabidir.

**Türkiye genelinde 81 il ve 769 ilçeyi kapsayan, etkileşimli harita tabanlı gezi rehberi, puanlı keşif aracı ve günlük rota planlayıcısı.**

Tamamen statik olarak çalışır — sunucu, veritabanı veya harita API anahtarı gerektirmez. Masaüstü ve mobil cihazlarda çevrimdışı PWA desteğiyle kullanılabilir.

### 🌐 Canlı Site

- 👉 **Ana Uygulama & Planlayıcı:** [https://cisey.github.io/gezi/](https://cisey.github.io/gezi/)
- 📚 **81 İl & 769 İlçe Rehberleri:** [https://cisey.github.io/gezi/rehberler/](https://cisey.github.io/gezi/rehberler/)

### 29 Aralık 2026 · Seçili filtreler

Ana uygulamada etkin filtrelerin kaldırılabilir etiketleri ve mevcut sıfırlama kontrolü; il/ilçe, kategori, arama, durum, puan ve diğer süzgeçler mevcut filtreleme işlevini kullanır. Konum modu ayrı kaldırılır. Harita, kayıt ve favori/veri sözleşmesi değişmedi.

### ✨ Öne Çıkan Özellikler

- 🗺️ **Etkileşimli Kümelenmiş Harita:** Leaflet + MarkerCluster + OpenStreetMap altyapısı ile kategori renkli işaretçiler ve yakınlaşmaya göre otomatik kümeleme.
- ☰ **Sol Rehber Menüsü:** Ana sayfanın solundan açılan menü ile 81 il ve 769 ilçe rehberine anlık arama, bağlamsal kısayol ve hızlı araçlarla tek tıkla erişim.
- ⭐ **Google Haritalar puanı ve yorum sayısı** ile yerleri en yüksek puana veya en çok yoruma göre sıralama.
- 🎛️ **Kapsamlı Süzgeçler:** İl/ilçe, kategori, alt tür, ziyaret süresi, dönem, minimum puan/yorum sayısı, **🎫 Müzekart**, **📍 Yakınımda** mesafe süzgeci ve oylama durumu (⭐ / 🤔 / ✖).
- 🚶 **471 Yürünebilir Gezi Kümesi:** Birbirine yaklaşık 10 dakikalık yürüme mesafesindeki tarihi ve kültürel yoğunluk bölgelerini tek dokunuşla listeleme.
- 🗓️ **Günlük Rota Planlayıcı & Dışa Aktarım:** Seçili yerleri gün sayısına ve günlük gezi süresine göre en yakın komşu rotasına bölme; **KML**, **CSV** ve metin olarak dışa aktarma.
- 👥 **Sunucusuz Arkadaş Paylaşımı:** Beğenileri URL hash (`#k=...`) üzerinden kodlayarak arkadaşlarla birleştirme ve ortak liste planlama.
- 📚 **851 Bağımsız İl & İlçe Rehberi:** Koyu/açık tema destekli, `En İyi` öneri kutulu, rastgele durak (`🎲 Nereye gitsem?`) ve harita sekmeli statik rehber sayfaları.
- 📱 **Mobil Odaklı & Çevrimdışı PWA:** Service Worker önbelleği (`sw.js`) ve ayrıştırılmış veri yüklemesiyle hızlı açılış.

- **Kültür Portalı** ile 3.534 resmî yer sayfasının aranabilir dizini. Haritada 2.324 yeni durak ve mevcut kayıtlarla 640 eşleşme bulunur. 535 eşleşme inceleme bekler, daha önce kaldırılan 35 kayıt dizinden açılabilir. [Kültür Portalı dizini](https://cisey.github.io/gezi/kultur-portali.html)

### 📊 Veri Kapsamı

| Kapsam | Adet |
|---|---:|
| Varsayılan görünen gezilecek yer ([yerler.json](data/yerler.json)) | **8.799** |
| Toplam veri havuzu ([yerler_diger.json](data/yerler_diger.json) dahil) | **15.780** |
| Google puanlı görünen yer | **4.866 (%55,3)** |
| Doğrudan Google mekân kartı olan görünen yer | **1.622** |
| Müzekartlı yerler (puanlı / toplam) | **377 / 414** |
| Statik HTML rehberleri (`81 il + 769 ilçe + 1 dizin`) | **851** |
| Yürünebilir gezi kümesi ([kumeler.json](data/kumeler.json)) | **471** |

Ana uygulama ve il/ilçe rehberleri Google bağlantısı için aynı veriyi kullanır. Sabit mekân kimliği bulunmadığında bağlantı yerin koordinatını açar. Birden çok durak aynı Google kartına bağlandığında puan yalnızca kartın hangi durağa ait olduğu belirlenebiliyorsa yayımlanır. Kalan eski puanlar derleme girdisindeki anlık görüntülerdir.

### 📁 Proje Yapısı

```text
gezi-planlayici/
├── index.html             # Ana uygulama kabuğu (harita, liste, modallar ve sol menü)
├── app.js                 # Filtreleme, sıralama, harita kümeleme, planlayıcı, paylaşım ve sol menü
├── style.css              # Masaüstü/mobil duyarlı stil kuralları
├── sw.js                  # PWA Service Worker (Stale-While-Revalidate + çevrimdışı destek)
├── manifest.webmanifest   # PWA uygulama manifestosu
├── data/
│   ├── yerler.json        # Varsayılan görünen 8.799 yer
│   ├── yerler_diger.json  # Tembel yüklenen gizli / düşük önemli 6.981 kayıt
│   └── kumeler.json       # 471 yürünebilir küme
├── rehberler/
│   ├── index.html         # 81 il & 769 ilçe dizin sayfası
│   ├── <Il>.html          # 81 il rehber sayfası
│   ├── <Il>-<Ilce>.html   # 769 ilçe rehber sayfası
│   ├── rehber.css         # Rehber sayfaları koyu/açık tema stili
│   └── rehber.js          # Rehber filtreleme, sıralama ve Leaflet harita mantığı
├── vendor/                # Leaflet ve MarkerCluster yerel kütüphaneleri
├── site_haric_yerler.json # Siteye dahil edilmeyen 4.819 kaydın kimliği
├── build_data.py          # Ham kaynakları birleştiren, temizleyen ve tekilleştiren veri derleyici
├── kume.py                # Yürünebilir gezi kümelerini hesaplayan modül
├── rehber_uret.py         # Statik il ve ilçe rehberlerinin üreteci
└── robots.txt
```

### 🚀 Yerel Olarak Çalıştırma & Veri Derleme

Tarayıcı güvenlik kuralları (`fetch` ve `Service Worker`) nedeniyle dosyaları yerel bir HTTP sunucusu üzerinden açın:

```bash
python -m http.server 8000
```

Ardından tarayıcıda `http://localhost:8000/` adresini ziyaret edin.

Kaynak verileri yeniden derlemek için depo üstünde `gezi_veri_turkiye.json` gerekir. OpenStreetMap, ek yer, Müzekart, Google puan ve onaylanmış Google aday dosyaları varsa derleyici bunları da okur. Statik rehberler doğrudan `data/yerler.json` üzerinden üretilebilir.

```bash
python build_data.py
python rehber_uret.py
```

### Google Haritalar kart kimliği

Depo kökünden aşağıdaki komutla kuyruk büyüklüğünü ve seçilen sorgu sınırını görebilirsin. Bu komut ağ isteği göndermez.

```powershell
python google_places_eslestir.py --il Ankara --limit 20
```

İlk canlı deneme için Google Cloud projesinde Places API (New) etkin olmalı. API anahtarını `GOOGLE_PLACES_API_KEY` ortam değişkenine tanımladıktan sonra `--calistir` ekle. Her yer için en fazla bir Text Search Pro sorgusu yapılır. Komut kota veya erişim hatasında durur ve işlenen yerleri kaydeder. `--yer-id` ile tek bir yeri seçebilir, `--tekrar-incele` ile daha önce onaylanmayanları yeniden deneyebilirsin.

`../veri/google_yer_kimlikleri.json` dosyasında Place ID'ler ve yerel eşleşme durumları saklanır. Derleyici onaylanmış kimlikleri Google Haritalar bağlantılarında kullanır. Birden fazla uygun kart veya aynı kimliği isteyen birden fazla yer varsa sonuç incelemeye kalır. Bu akış Google puanı ve yorum sayısı toplamaz. Bunları göstermek için Place Details ve Google atfıyla çalışan ayrı bir ziyaretçi görünümü gerekir.

### 🙏 Veri Kaynakları

- OpenStreetMap, Wikidata ve Türkçe Vikipedi
- T.C. Kültür ve Turizm Bakanlığı Kültür Portalı
- T.C. Kültür ve Turizm Bakanlığı Müzekart listesi
- Google Haritalar puan ve yorum verileri

#### Denetim düzeltmeleri

[G01–G16 teknik durum ve kaynak kontrolü](docs/AUDIT_FIXES_20261226.md). Yeni veri derlemesi veya yayın, mevcut arşivden ayrı değerlendirilir.

---

<a id="en"></a>

## English

**Code license:** [MIT](LICENSE), covering only original code written by `cisey`. Place data, ratings and review counts, maps, images and third-party libraries remain subject to their respective source terms.

**An interactive map-based travel guide, rated discovery tool and daily route planner covering 81 provinces and 769 districts across Türkiye.**

Works entirely as a static application — no server, database or map API key is required. Can be used on desktop and mobile devices with offline PWA support.

### 🌐 Live site

- 👉 **Main application & planner:** [https://cisey.github.io/gezi/](https://cisey.github.io/gezi/)
- 📚 **81 province & 769 district guides:** [https://cisey.github.io/gezi/rehberler/](https://cisey.github.io/gezi/rehberler/)

### 29 December 2026 · Selected filters

The main application shows removable tags for active filters and the existing reset control; province/district, category, search, status, rating and other filters use the existing filtering function. Location mode is removed separately. The map, record and favorites/data contract has not changed.

### ✨ Highlights

- 🗺️ **Interactive clustered map:** Category-colored markers and automatic clustering according to zoom level using Leaflet + MarkerCluster + OpenStreetMap.
- ☰ **Left guide menu:** Instant search, contextual shortcuts and quick tools in a menu opening from the left side of the homepage, giving one-click access to 81 province and 769 district guides.
- ⭐ Sort places by highest rating or most reviews with **Google Maps rating and review count**.
- 🎛️ **Comprehensive filters:** Province/district, category, subtype, visit duration, period, minimum rating/review count, **🎫 Müzekart**, **📍 Nearby** distance filter and voting status (⭐ / 🤔 / ✖).
- 🚶 **471 walkable travel clusters:** List historical and cultural concentration areas that are about a 10-minute walk from one another with a single tap.
- 🗓️ **Daily route planner & export:** Divide selected places into nearest-neighbor routes according to the number of days and daily sightseeing duration; export as **KML**, **CSV** and text.
- 👥 **Serverless sharing with friends:** Encode likes in the URL hash (`#k=...`) to combine them with friends' preferences and plan a shared list.
- 📚 **851 independent province & district guides:** Static guide pages supporting dark/light themes, with a `Best` recommendations box, random stop (`🎲 Where should I go?`) and map tab.
- 📱 **Mobile-first & offline PWA:** Fast opening with the Service Worker cache (`sw.js`) and split data loading.

- Searchable directory of 3,534 official place pages through the **Culture Portal**. There are 2,324 new stops on the map and 640 matches with existing records. 535 matches await review; 35 previously removed records can be opened from the directory. [Culture Portal directory](https://cisey.github.io/gezi/kultur-portali.html)

### 📊 Data coverage

| Coverage | Count |
|---|---:|
| Sightseeing places visible by default ([yerler.json](data/yerler.json)) | **8,799** |
| Total data pool (including [yerler_diger.json](data/yerler_diger.json)) | **15,780** |
| Visible places with Google ratings | **4,866 (55.3%)** |
| Visible places with a direct Google place card | **1,622** |
| Places accepting Müzekart (rated / total) | **377 / 414** |
| Static HTML guides (`81 provinces + 769 districts + 1 directory`) | **851** |
| Walkable travel clusters ([kumeler.json](data/kumeler.json)) | **471** |

The main application and province/district guides use the same data for Google links. When a stable place ID is unavailable, the link opens the location's coordinates. When multiple stops link to the same Google card, the rating is published only if it is possible to determine which stop the card belongs to. The remaining old ratings are snapshots from the compilation input.

### 📁 Project structure

```text
gezi-planlayici/
├── index.html             # Main application shell (map, list, modals and left menu)
├── app.js                 # Filtering, sorting, map clustering, planner, sharing and left menu
├── style.css              # Desktop/mobile responsive styling rules
├── sw.js                  # PWA Service Worker (Stale-While-Revalidate + offline support)
├── manifest.webmanifest   # PWA application manifest
├── data/
│   ├── yerler.json        # 8,799 places visible by default
│   ├── yerler_diger.json  # 6,981 lazily loaded hidden / lower-priority records
│   └── kumeler.json       # 471 walkable clusters
├── rehberler/
│   ├── index.html         # 81 province & 769 district directory page
│   ├── <Il>.html          # 81 province guide pages
│   ├── <Il>-<Ilce>.html   # 769 district guide pages
│   ├── rehber.css         # Guide page dark/light theme styling
│   └── rehber.js          # Guide filtering, sorting and Leaflet map logic
├── vendor/                # Local Leaflet and MarkerCluster libraries
├── site_haric_yerler.json # IDs of 4,819 records not included on the site
├── build_data.py          # Data compiler that merges, cleans and deduplicates raw sources
├── kume.py                # Module that calculates walkable travel clusters
├── rehber_uret.py         # Generator for static province and district guides
└── robots.txt
```

### 🚀 Run locally & compile data

Because of browser security rules (`fetch` and `Service Worker`), open the files using a local HTTP server:

```bash
python -m http.server 8000
```

Then visit `http://localhost:8000/` in your browser.

To recompile the source data, `gezi_veri_turkiye.json` is required above the repository directory. If OpenStreetMap, additional place, Müzekart, Google rating and approved Google candidate files are available, the compiler reads them too. Static guides can be generated directly from `data/yerler.json`.

```bash
python build_data.py
python rehber_uret.py
```

### Google Maps card ID

From the repository root, use the following command to see the queue size and selected query limit. This command does not send network requests.

```powershell
python google_places_eslestir.py --il Ankara --limit 20
```

For the first live trial, Places API (New) must be enabled in the Google Cloud project. After defining the API key in the `GOOGLE_PLACES_API_KEY` environment variable, add `--calistir`. At most one Text Search Pro query is made per place. The command stops on quota or access errors and saves the places processed. Use `--yer-id` to choose a single place and `--tekrar-incele` to retry previously unapproved entries.

Place IDs and local matching statuses are stored in `../veri/google_yer_kimlikleri.json`. The compiler uses approved IDs in Google Maps links. If multiple suitable cards or multiple places requesting the same ID are found, the result is held for review. This workflow does not collect Google ratings or review counts. Displaying these requires a separate user-facing view using Place Details and Google attribution.

### 🙏 Data sources

- OpenStreetMap, Wikidata and Turkish Wikipedia
- Republic of Türkiye Ministry of Culture and Tourism Culture Portal
- Republic of Türkiye Ministry of Culture and Tourism Müzekart list
- Google Maps ratings and review data

#### Audit fixes

[G01–G16 technical status and source check](docs/AUDIT_FIXES_20261226.md). A new data compilation or publication is assessed separately from the existing archive.
