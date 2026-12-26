# Bağımsız denetim düzeltmeleri — 26 Aralık 2026

Temel commit: `3c7e146d72ce73947d464a7ca1a54d45e95c1baa`. Denetim G01–G16 bulgularını hedefler. Kaynak ve yayımlanan veri ayrı süreçlerdir: bu dalda veri JSON dosyaları, site dışı kimlikler, gerçek koordinatlar, sınıflandırma değerleri ve favori depolama anahtarları **değiştirilmez**. Hiçbir gerçek Google isteği, yeni harita veri toplama ya da ücretli servis çalıştırılmadı.

| ID | Bu paketteki durum | Sınır |
|---|---|---|
| G01 | Gelecekteki derleyicide asıl ve gizlenen kaydın özgün koordinatı korunuyor; puan denetimi tekilleştirmeden önce. | Eski koordinat kaymalarının kaç kaydı etkilediği ham kaynak ve inceleme olmadan bilinmiyor. |
| G02 | URL, sayısal değer, kart kimliği, ad, mesafe ve çelişkili koordinat denetimleri; sorgu koordinatı tek başına kanıt değil. Açık tarihî manuel onay yalnız tam kimlikle sınırlı. | Eski puan verileri tekrar üretilmedi; derlemeden önce aday farkı ve kullanım dayanağı ayrı kontrol edilmeli. |
| G03 | Ana kart ve rehberde görünür Arşiv puanı etiketi. Kaynak/izin kontrol listesi aşağıda. | Kayıt düzeyinde puan tarihleri, özgün kart ve görsel eser sahibi/lisansı tamamlanmadı. İhlal veya lisans izni iddiası yok. |
| G04 | Derleyici il bilgili, tekil ve sınırda olmayan poligona, tüm portal eklemelerinden sonra bakıyor. İlçesi belirsiz kayıtlar arayüz/rehberde seçilebiliyor. | Mevcut 2.381 ilçesizin ataması yapılmadı. Yetkili, güncel, il etiketli ADM2 girdisi gerekli. |
| G05 | Gelecekteki portal girdisi Sinagog / Havra ve Mevlevihane alt türlerini ayrı saklıyor; özgün kaynak türü korunuyor. | Mevcut dört sinagog ve diğer geçmiş sınıflandırmalar değiştirilmedi; kontrollü veri farkı gerekli. |
| G06 | Kısa yatay masaüstü görünümü kaydırılabilir, liste erişilebilir. | Gerçek telefon ve iOS Safari ayrıca sınanmalı. |
| G07 | Otomatik sınırlar boyut geçişinde tekrar uygulanıyor, kullanıcı yakınlaştırması/kaydırması korunuyor. İl ve ilçe sınırı tüm filtreli koordinatları kapsıyor. | Harita karoları, fiziksel konum ve giriş doğruluğu sınanmadı. |
| G08 | Seçili kategori/alt tür sıfır sayısı ile görünür, kullanıcı temizleyebilir. | Paylaşım hash'i mevcut seçimi gösterir. |
| G09 | Tek aşağı çekiş ağ öncelikli; seçimler korunuyor, başarısızlık uyarısı gösteriliyor. Arka plan cache işlemi waitUntil ile sürüyor; normal çevrimdışı açılış ayrı. | Ağ ve veri değişimi yerel sentetik fixture; gerçek servis değil. |
| G10 | Gizli favoriler Beğendiklerim'de etiketli görünür, yıldız kaldırılabilir; plana dahil etme açık seçeneğe bağlı. | Eski favori ve diğer depolama verileri silinmedi. |
| G11 | 846 rehberde canonical/og:url meta değerleri güncel köke alındı. | Rehber gövdesi ve noindex aynı; canlı yönlendirme yayın sonrası doğrulanmalı. |
| G12 | Toplu filtre sıfırlama arama zamanlayıcısını iptal eder. | Gerçek tarayıcı olay testi. |
| G13 | Filtre/sıralama değişiminde liste başa, daha fazla göster ve oy güncellemede önceki konum. | Gerçek tarayıcı olay testi. |
| G14 | İl sayaçları görünür kayıtlarla güncellenir, il/ilçe kontrolü senkron. | Gerçek tarayıcı olay testi. |
| G15 | Yıldız değişince kart aynı bileşenle yeniden çizilir ve eski oy etiketi kalkar. | Gerçek tarayıcı olay testi. |
| G16 | Önbelleksiz rehber ayrı 503 çevrimdışı sayfa; JS/CSS'e HTML kabuk dönülmez. | Yerel servis çalışanı testi. |

## Kaynak ve izin kontrolü (G03/G04/G05)

| Veri ailesi | Bilinen kaynak kodu / bağlantı | Tamamlanması gereken |
|---|---|---|
| Ana yerler/ek yerler/Müzekart | Mevcut depo ve harici yerel girdiler | Kaynak dosyası, sürümü, edinim tarihi, yeniden kullanım dayanağı ve kayıt kimliği |
| Google puanları / kartlar | Eski yerel arşiv; ayrı Places kimlik eşleştirmesi | Kayıt bazında tarih, gerçek kimlik, edinim ve yayım yetkisi; belirsizleri ayır |
| Kültür Portalı | Portal URL'leri ve mevcut kaynak türü | Kaynak güncelliği, kullanım şartı, mevcut sınıflandırma farkı |
| OSM | OSM katkıcıları atfı | Kaynak sürümü, ODbL yükümlülüğü ve kaynak ayrımı |
| Wikidata / Vikipedi / Wikimedia | Kaynak bağlantısı olan kayıtlar | Lisans ve atıf, görsellerde dosya sayfası / eser sahibi / lisans |
| ADM2 | Bu dalda paketlenmedi | Açık lisans, sürüm, il ve ilçe kimliği; güvenilir geometri |

Güncel derleyici yalnız açıkça sağlanan **il bilgili** GeoJSON sınır dosyasını kullanır. GEZI_ADM2_PATH ortam değişkeni isteğe bağlıdır; her Polygon/MultiPolygon özelliği shapeName (ilçe) ve shapeProvince veya province (il) alanı taşır. Eksik, sınırda, çakışan veya il ile uyuşmayan kayıtlar boş kalır. Eski sabit bilgisayar yolu kaldırıldı. Yalnız adres metninden resmî ilçe veya giriş varsayılmaz.

Bu değişiklikler gelecekteki kaynak derlemesini güvenli hale getirir, mevcut veri arşivinin doğruluğunu ya da yeniden yayın iznini kanıtlamaz. Yeni derleme için önce ayrı kuru çalışma/diff, görünürlük ve kimlik fark listesi, sonra kullanıcı onayı gerekir.

## Çalıştırma

python -B -m unittest discover -s tests -p test_audit_builder.py -v (yerel sentetik veri ve statik meta).

Tarayıcı testi: python -m pip install playwright==1.64.0, python -m playwright install chromium, python -B -m unittest discover -s tests -p test_browser.py -v. Yüklü yerel Chrome için isteğe bağlı GEZI_CHROME çalıştırılabilir dosya yolu. Dış ağ uygulama testinde engellenir; tarayıcı profilinde gerçek kişisel veri yoktur. Testler mobil ve masaüstü açık/koyu, harita boyut geçişi, gerçek arayüz filtreleri, gizli favori, tek çekiş ve ilk çevrimdışı açılışı kapsar. Linux CI yalnız test çalıştırır, dağıtım yapmaz.
