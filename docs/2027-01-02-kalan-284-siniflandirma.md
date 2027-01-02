# Gezi Atlası — Kalan 284 ilçesi boş kaydın işlem türü sınıflandırması (02.01.2027)

Taban commit: `01bc1ecf06de1a4d7960a95da6f44f012de633f5`; veri SHA256: `b5a6e872dbd6e6ccdf83af0d6ad8a0911661c79c05e0a996c56d8d86e418584d`. 8.796 kayıt, 8.512 ilçesi dolu, 284 ilçesi boş. [Makinece okunabilir 284 ID defteri](2027-01-02-kalan-284-siniflandirma.json). Her ID tek işlem sınıfında; isim/il/ilçe/koordinat/puan/yorum/favori değişmedi. Bu PR yalnız belgeler, canlı filtre ve görünüm değişikliği yok.

## Sayılar ve sonraki işlemler

| Sınıf | Sayı | Sonraki adım |
|---|---:|---|
| Tekil yer adayı; yeterli ilçe/kimlik/pin kanıtı yok | 47 | Aynı tekil nesne ve güncel resmî ilçe kanıtı bulunmadan boş bırak. |
| Pin/konum/il uyuşmazlığı; düzeltme incelemesi | 69 | Resmî parsel/adres/koordinat kanıtıyla ayrı konum düzeltme önerisi; pin değişikliği onaylanmadan ilçe ekleme. |
| Mükerrer/alias veya ana-alt varlık ilişkisi adayı | 11 | Ayrı alias/kompleks kimlik planı; mevcut ID, puan ve favoriyi koru; kesin eşleşme olmadan birleştirme. |
| Tek belediye/ilçe bağlamında topluluk veya alan tanıtımı | 25 | Tekil yer değil; ayrı kapsam/rehber etiketi önerisi; kesin tek ilçe tanımı yoksa ilçeye zorlama. |
| Birden çok ilçe/il kapsamlı alan veya topluluk | 58 | Çoklu idari kapsamı rehber/alan olarak modelle; tek ilçeye zorlamama. |
| Rota/güzergâh (tek nokta değil) | 4 | Rota katmanı ve başlangıç/bitiş kapsamı; ayrı pin/ilçe atama yok. |
| Türkiye kapsamı dışı veya taşınmış varlık | 5 | Taşınma veya kapsam dışı kayıt için ayrı görünürlük/kimlik kararı; silme/gizleme yok. |
| Çözülememiş kimlik, kapsam veya bağımsız kaynak çelişkisi | 65 | Çelişki çözülmeden boş bırak. Yeniden inceleme yalnız yeni bağlayıcı kanıtla. |

**Toplam: 284.** Sınıflar işlem önceliği için; pin şüphesi veya alt kapsam gibi ikinci sorunlar ayrı notta durur. 47 tekil yer adayı gerçekten ilçesi bilinmeyen ve yeniden arama gerektirebilen kayıt; bunların her birinin tekil kimliği kesinleşmiş sayılmaz. 65 çözülemeyen çelişki ayrı.

## İlçe kapsamı, alias ve konum ayrımı

- 58 çoklu alan: 22 açık tam ilçe listesi, 13 doğrulanmış fakat kısmi üyelik, 14 yalnız il kapsamı ve 9 geniş/belirsiz alan. İlçe alanına tek etiket yazılmaz. Kısmi liste tamamlanmış varsayılmaz; ilçe filtresinde ancak kanıtlı üyeler için ayrı kapsam eşlemesi önerilebilir.
- 25 tek ilçe kapsamındaki topluluk: ilçe üyeliği önerisi açık; tekil POI/değişmez pin değildir. Ayrı kapsam etiketiyle filtreleme önerisi, kullanıcı kararı ve uygulama testi gerektirir.
- 4 rota: 1 tam üye listesi, 2 kısmi liste ve 1 yalnız il kapsamı; rota son noktası, başlangıç, varış pini veya yol tarifi bu belgeyle doğrulanmaz.
- 11 alias adayı: 9 güçlü aynı varlık kimliği adayı, 2 koşullu (Van Kedisi Evi ve Bayramoğlu). 13 eski mükerrer şüphesi ayrı kapsam/alt nesne olarak ayrıştırıldı, Nagidussa/Paşabeleni 2 ayrı konum incelemesi. Bursa Daskyleion ve Afrodisias için alias adayında pin/kimlik çelişkisi ayrıca tutulur; hiçbir ID silinmez, favoriler korunur.
- 69 pin/il/konum uyuşmazlığı: ayrı resmî konum kanıtı ve lisans/yeniden kullanım incelemesiyle öneri hazırlanır. Tirebolu Selimağa, Piraziz iki yapı, Kalkandere Hüseyin Hoca, Borçka Çavuşlu ve Ardeşen Kulaber için altı yeni resmî DOKAP kaynak adayı; canlı pin değişikliği yapılmadı, izin/yeniden kullanım incelemesi ayrı. 5 taşınmış veya Türkiye kapsam dışı kayıt ayrı karar gerektirir.

## Önceki izlenebilir belgeler

- [89 kanıt yetersiz kayıt denetimi](2027-01-02-ilce-dogrulama-21.md), [55 çelişkinin raporu](2027-01-02-ilce-dogrulama-22.md), [100 Muse kaydı](2027-01-02-ilce-dogrulama-23.md).
- [29 kapsam](2027-01-02-kapsam-29.md), [30 pin/il çelişkisi](2027-01-02-pin-il-celiskisi-30.md), [10 önceki mükerrer aday](2027-01-02-mukerrer-kimlik-10.md).
- [24+2 kimlik/alias denetimi](2027-01-02-kalan-284-alias-inceleme.md), [90 kapsam kararı](2027-01-02-kalan-284-kapsam-inceleme.json). [4 ek kapsam adayı](2027-01-02-kalan-284-kapsam-ek.json); ayrı Anadolu Aslanı ek incelemesi ana JSON içinde.
- Yeni ayrı kapsam/alias/pin incelemelerinin birebir ID, gerekçe ve kaynakları JSON `supplementary_review` alanında; önceki rapor/satır ve erişim ayrımları korunur. Yeni kaynak bağlantısı varsa ayrı verilir, önceki kaynak açılmış gibi sunulmaz.

## 284 ID karar listesi

| ID | İl | Mekân | İşlem sınıfı | Güven | Önceki kanıt |
|---|---|---|---|---|---|
| kultur-85119e650cdb9160 | Afyonkarahisar | Tarihi Afyon Evi | C | yüksek | [2027-01-02-ilce-dogrulama-23.md:27](2027-01-02-ilce-dogrulama-23.md#L27) |
| kultur-7e58486234bc6903 | Amasya | Magdinus Ve Helkıs Köprüleri | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:74](2027-01-02-ilce-dogrulama-21.md#L74) |
| kultur-1976b63f91ed896e | Balıkesir | Ören | C | yüksek | [2027-01-02-pin-il-celiskisi-30.md:38](2027-01-02-pin-il-celiskisi-30.md#L38) |
| kultur-9b41cc63be3dc693 | Gümüşhane | Gümüşhane Konakları | C | yüksek | [2027-01-02-ilce-dogrulama-23.md:60](2027-01-02-ilce-dogrulama-23.md#L60) |
| kultur-b72f369ae6a2b70a | Hatay | Arsuz | C | yüksek | [2027-01-02-kapsam-29.md:19](2027-01-02-kapsam-29.md#L19) |
| kultur-6ea1f16d72dbe4a7 | Isparta | Kirazlıdere Ve Gökçay Mesireliği | C | yüksek | [2027-01-02-kapsam-29.md:13](2027-01-02-kapsam-29.md#L13) |
| kultur-ff1f7614f48c858e | Isparta | Tarihi Isparta Evleri | C | yüksek | [2027-01-02-kapsam-29.md:25](2027-01-02-kapsam-29.md#L25) |
| kultur-48e65a5dea6fa02f | Kahramanmaraş | Tarihi Maraş Çarşıları | C | yüksek | [2027-01-02-kapsam-29.md:20](2027-01-02-kapsam-29.md#L20) |
| kultur-34f8901035f893a3 | Kastamonu | İnebolu Evleri Ve Konakları | C | yüksek | [2027-01-02-kapsam-29.md:26](2027-01-02-kapsam-29.md#L26) |
| kultur-653de71970089c9f | Kocaeli | Sarısu,Bağırganlı-Kandıra | C | yüksek | [2027-01-02-kapsam-29.md:16](2027-01-02-kapsam-29.md#L16) |
| kultur-8c397cf5f38219d2 | Kütahya | Tarihi Kütahya Konakları | C | yüksek | [2027-01-02-kapsam-29.md:15](2027-01-02-kapsam-29.md#L15) |
| kultur-1808a672e45d065a | Kırklareli | Kırklareli'nin Tarihi Çeşmeleri | C | yüksek | [2027-01-02-kapsam-29.md:34](2027-01-02-kapsam-29.md#L34) |
| kultur-e8b9cdff13a274f8 | Kırklareli | Kıyıköy | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:100](2027-01-02-ilce-dogrulama-21.md#L100) |
| kultur-7b7eb4820ce841bc | Muğla | Ören (Keramos) | C | yüksek | [2027-01-02-mukerrer-kimlik-10.md:14](2027-01-02-mukerrer-kimlik-10.md#L14) |
| kultur-9fda6f2b05e46725 | Muğla | Kızılbük Ve Hayıtbük Koyları | C | yüksek | [2027-01-02-kapsam-29.md:33](2027-01-02-kapsam-29.md#L33) |
| kultur-43730f434d84a3fc | Muş | Geleneksel Muş Evleri | C | yüksek | [2027-01-02-kapsam-29.md:30](2027-01-02-kapsam-29.md#L30) |
| kultur-58909211f58d863a | Ordu | Perşembe - Sakin Şehir | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:58](2027-01-02-ilce-dogrulama-21.md#L58) |
| kultur-68d3421603e710dd | Samsun | Anadolu Aslanı | C | orta | [2027-01-02-ilce-dogrulama-21.md:65](2027-01-02-ilce-dogrulama-21.md#L65) |
| kultur-a296bfd8d296f26c | Sivas | Çiğdemli Tuğut Köyü | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:84](2027-01-02-ilce-dogrulama-21.md#L84) |
| kultur-022513159556cf58 | Uşak | Eski Uşak Evleri | C | yüksek | [2027-01-02-kapsam-29.md:27](2027-01-02-kapsam-29.md#L27) |
| kultur-599a077086f2b69d | İzmir | Selçuk– Şirince Köyü | C | yüksek | [2027-01-02-pin-il-celiskisi-30.md:97](2027-01-02-pin-il-celiskisi-30.md#L97) |
| kultur-5f27d4ce13fe2e65 | İzmir | Bornova | C | yüksek | [2027-01-02-pin-il-celiskisi-30.md:106](2027-01-02-pin-il-celiskisi-30.md#L106) |
| kultur-bb30950c9b0d6b78 | İzmir | Alsancak Kordonboyu | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:89](2027-01-02-ilce-dogrulama-21.md#L89) |
| kultur-c3a15a1007e0eae4 | İzmir | Havra Sokağı Ve Havralar | C | yüksek | [2027-01-02-ilce-dogrulama-21.md:90](2027-01-02-ilce-dogrulama-21.md#L90) |
| kultur-84ba4ff7be6f39b6 | Şanlıurfa | Halfeti | C | yüksek | [2027-01-02-ilce-dogrulama-22.md:57](2027-01-02-ilce-dogrulama-22.md#L57) |
| kultur-cfd60d1b2ba34b95 | Adana | Adana Tarihi Kız Lisesi | D | yüksek | [2027-01-02-mukerrer-kimlik-10.md:17](2027-01-02-mukerrer-kimlik-10.md#L17) |
| kultur-7eebd621b464e954 | Antalya | Aperlai Antik Kenti | D | yüksek | [2027-01-02-ilce-dogrulama-21.md:75](2027-01-02-ilce-dogrulama-21.md#L75) |
| kultur-630a3132aec2b8b6 | Aydın | Afrodisias Antik Kenti | D | yüksek | [2027-01-02-pin-il-celiskisi-30.md:125](2027-01-02-pin-il-celiskisi-30.md#L125) |
| kultur-fe3b8d6bf0b1e7a1 | Burdur | Piribaşlar Kültür Ve Sanat Evi | D | yüksek | [2027-01-02-mukerrer-kimlik-10.md:18](2027-01-02-mukerrer-kimlik-10.md#L18) |
| 5220 | Bursa | Daskyleion | D | yüksek | [2027-01-02-pin-il-celiskisi-30.md:10](2027-01-02-pin-il-celiskisi-30.md#L10) |
| kultur-670ed3b58cd7ec11 | Eskişehir | Tülomsaş Müzesi / Devrim Ve Karakurt | D | yüksek | [2027-01-02-ilce-dogrulama-21.md:63](2027-01-02-ilce-dogrulama-21.md#L63) |
| 3987 | Kocaeli | TCG Gayret | D | yüksek | [2027-01-02-mukerrer-kimlik-10.md:9](2027-01-02-mukerrer-kimlik-10.md#L9) |
| kultur-5a5c9b54e80d79b0 | Kocaeli | Bayramoğlu Adası | D | orta | [2027-01-02-mukerrer-kimlik-10.md:11](2027-01-02-mukerrer-kimlik-10.md#L11) |
| kultur-556786727dbf7fbd | Malatya | Etnoğrafya Müzesi | D | yüksek | [2027-01-02-mukerrer-kimlik-10.md:10](2027-01-02-mukerrer-kimlik-10.md#L10) |
| kultur-2d8f9b6130f78477 | Sivas | Ahi Emir Ahmed Kümbeti | D | yüksek | [2027-01-02-ilce-dogrulama-21.md:47](2027-01-02-ilce-dogrulama-21.md#L47) |
| kultur-13ab80a336e8ab3b | Van | Van Kedisi Evi | D | düşük | [2027-01-02-ilce-dogrulama-21.md:43](2027-01-02-ilce-dogrulama-21.md#L43) |
| kultur-cf89f12c97e6c9bc | Afyonkarahisar | Yunus Emre Türbeleri | M | orta | [2027-01-02-kapsam-29.md:23](2027-01-02-kapsam-29.md#L23) |
| kultur-213420773218ce94 | Aksaray | Tuz Gölü | M | orta | [2027-01-02-ilce-dogrulama-23.md:29](2027-01-02-ilce-dogrulama-23.md#L29) |
| kultur-ff78eb16a4105358 | Aksaray | Narlıgöl | M | orta | [2027-01-02-ilce-dogrulama-23.md:28](2027-01-02-ilce-dogrulama-23.md#L28) |
| kultur-0d94bddb8561cad1 | Ankara | Sarıyar Barajı | M | orta | [2027-01-02-kapsam-29.md:14](2027-01-02-kapsam-29.md#L14) |
| kultur-7d696eefe58c6549 | Ankara | Kurtboğazı Barajı | M | orta | [2027-01-02-ilce-dogrulama-21.md:73](2027-01-02-ilce-dogrulama-21.md#L73) |
| kultur-eb69daf0760490b8 | Ankara | Kesikköprü Baraj Gölü | M | orta | [2027-01-02-kapsam-29.md:11](2027-01-02-kapsam-29.md#L11) |
| kultur-425cda479fe1c32a | Ardahan | Çıldır Gölü | M | orta | [2027-01-02-pin-il-celiskisi-30.md:78](2027-01-02-pin-il-celiskisi-30.md#L78) |
| kultur-61d64e2f7adc1e51 | Artvin | Bilbilan Yaylası | M | orta | [2027-01-02-ilce-dogrulama-23.md:37](2027-01-02-ilce-dogrulama-23.md#L37) |
| kultur-bdb548682375b542 | Artvin | Karçal Dağları | M | orta | [2027-01-02-ilce-dogrulama-23.md:38](2027-01-02-ilce-dogrulama-23.md#L38) |
| kultur-c8f51b803f547600 | Artvin | Salikvan Yaylası | M | orta | [2027-01-02-ilce-dogrulama-22.md:70](2027-01-02-ilce-dogrulama-22.md#L70) |
| kultur-d841e67dc8a87643 | Artvin | Kaçkar Yaylası Ve Kaçkar Dağları-Kaçkar Turizm Merkezi | M | orta | [2027-01-02-pin-il-celiskisi-30.md:257](2027-01-02-pin-il-celiskisi-30.md#L257) |
| kultur-82c9854e4e1810c8 | Aydın | Arapapıştı Kanyonu | M | orta | [2027-01-02-kapsam-29.md:21](2027-01-02-kapsam-29.md#L21) |
| kultur-a56f43fccd10182b | Aydın | Latmos - Beşparmak Dağları | M | orta | [2027-01-02-ilce-dogrulama-23.md:39](2027-01-02-ilce-dogrulama-23.md#L39) |
| kultur-1c6134c56085f103 | Ağrı | Balık Gölü | M | orta | [2027-01-02-ilce-dogrulama-23.md:40](2027-01-02-ilce-dogrulama-23.md#L40) |
| kultur-8b321bbc43328b8d | Ağrı | Ağrı Dağı | M | orta | [2027-01-02-pin-il-celiskisi-30.md:201](2027-01-02-pin-il-celiskisi-30.md#L201) |
| kultur-dc59ae0e47e21df5 | Balıkesir | Mıhlı Çayı | M | orta | [2027-01-02-kapsam-29.md:31](2027-01-02-kapsam-29.md#L31) |
| kultur-6d40e442a0a437ea | Batman | On Kemerli Ddy Köprüsü | M | orta | [2027-01-02-kapsam-29.md:36](2027-01-02-kapsam-29.md#L36) |
| kultur-d76a91dabb3a8907 | Bilecik | Harmankaya Kanyonu | M | orta | [2027-01-02-ilce-dogrulama-23.md:42](2027-01-02-ilce-dogrulama-23.md#L42) |
| kultur-21311e37ae9583f8 | Bitlis | Nemrut Krater Gölü | M | orta | [2027-01-02-ilce-dogrulama-23.md:43](2027-01-02-ilce-dogrulama-23.md#L43) |
| kultur-ba343b0d0fe5cb26 | Bursa | Uludağ Milli Parkı | M | düşük | [2027-01-02-ilce-dogrulama-22.md:66](2027-01-02-ilce-dogrulama-22.md#L66) |
| kultur-d63de2a6ea4c2c64 | Denizli | Honaz Dağı Milli Parkı | M | orta | [2027-01-02-ilce-dogrulama-23.md:46](2027-01-02-ilce-dogrulama-23.md#L46) |
| kultur-141e69fe88d25668 | Düzce | Sakarca Yaylası | M | orta | [2027-01-02-ilce-dogrulama-23.md:53](2027-01-02-ilce-dogrulama-23.md#L53) |
| kultur-c6f879b8c5fe6cfc | Düzce | Düzce'nin Yaylaları | M | orta | [2027-01-02-ilce-dogrulama-23.md:49](2027-01-02-ilce-dogrulama-23.md#L49) |
| kultur-db472dfdb9b7bbb9 | Düzce | Düzce Şelaleleri | M | orta | [2027-01-02-ilce-dogrulama-23.md:48](2027-01-02-ilce-dogrulama-23.md#L48) |
| kultur-66e01152579f4673 | Elazığ | Hazar Gölü | M | orta | [2027-01-02-ilce-dogrulama-22.md:51](2027-01-02-ilce-dogrulama-22.md#L51) |
| kultur-4c8869ee2110a63b | Erzurum | Tabyalar | M | orta | [2027-01-02-kapsam-29.md:12](2027-01-02-kapsam-29.md#L12) |
| kultur-42346d7f9ee5cf41 | Eskişehir | Dağlık Frigya Porsuk Vadisi | M | orta | [2027-01-02-kapsam-29.md:35](2027-01-02-kapsam-29.md#L35) |
| kultur-89231ba629469641 | Gaziantep | 100. Yıl Atatürk Kültür Parkı | M | orta | [2027-01-02-kapsam-29.md:18](2027-01-02-kapsam-29.md#L18) |
| kultur-7c3fb0147ef92716 | Giresun | Sis Dağı Yaylası | M | orta | [2027-01-02-ilce-dogrulama-23.md:57](2027-01-02-ilce-dogrulama-23.md#L57) |
| kultur-de00048907650941 | Isparta | Dedegöl Dağı | M | orta | [2027-01-02-ilce-dogrulama-22.md:76](2027-01-02-ilce-dogrulama-22.md#L76) |
| kultur-f7d9d1f082f93ee6 | Isparta | Karacaören Barajı | M | orta | [2027-01-02-ilce-dogrulama-23.md:61](2027-01-02-ilce-dogrulama-23.md#L61) |
| kultur-ba1ad18b5f612e1f | Kastamonu | Ilgaz Dağı Milli Parkı | M | orta | [2027-01-02-kapsam-29.md:10](2027-01-02-kapsam-29.md#L10) |
| kultur-118b92e3931ada53 | Kayseri | Germir-Tavlusun Ve Derevenk Vadisi | M | orta | [2027-01-02-kapsam-29.md:17](2027-01-02-kapsam-29.md#L17) |
| kultur-515c78ec0a129de3 | Kayseri | Kayseri Mesire Yerleri | M | orta | [2027-01-02-ilce-dogrulama-23.md:67](2027-01-02-ilce-dogrulama-23.md#L67) |
| kultur-56cf899993ab6e08 | Kocaeli | Serindere Kanyonu | M | orta | [2027-01-02-kapsam-29.md:9](2027-01-02-kapsam-29.md#L9) |
| kultur-c6cee915d7c4e83b | Kocaeli | Sapanca Gölü | M | orta | [2027-01-02-ilce-dogrulama-23.md:68](2027-01-02-ilce-dogrulama-23.md#L68) |
| kultur-3ebb26eb510e281f | Kırklareli | Tümülüsler | M | orta | [2027-01-02-ilce-dogrulama-23.md:70](2027-01-02-ilce-dogrulama-23.md#L70) |
| kultur-f97e8e0690f3b0ba | Kırıkkale | Tarihi Evler | M | orta | [2027-01-02-ilce-dogrulama-23.md:71](2027-01-02-ilce-dogrulama-23.md#L71) |
| kultur-76257d4c5059ec09 | Malatya | Sarıçiçek Yaylası | M | orta | [2027-01-02-pin-il-celiskisi-30.md:153](2027-01-02-pin-il-celiskisi-30.md#L153) |
| kultur-133e7a236c8f2b09 | Manisa | Bin Tepeler | M | orta | [2027-01-02-ilce-dogrulama-23.md:73](2027-01-02-ilce-dogrulama-23.md#L73) |
| kultur-db3d7d344f250123 | Mardin | Beyazsu | M | orta | [2027-01-02-ilce-dogrulama-21.md:95](2027-01-02-ilce-dogrulama-21.md#L95) |
| kultur-419d89ec403e0c60 | Muğla | Muğla Yaylaları | M | orta | [2027-01-02-ilce-dogrulama-23.md:79](2027-01-02-ilce-dogrulama-23.md#L79) |
| kultur-eded1105595f7732 | Muğla | Bafa Gölü | M | orta | [2027-01-02-ilce-dogrulama-23.md:75](2027-01-02-ilce-dogrulama-23.md#L75) |
| kultur-464cf0b32c33fec5 | Nevşehir | Göreme Milli Parkı Ve Kapadokya | M | orta | [2027-01-02-ilce-dogrulama-23.md:83](2027-01-02-ilce-dogrulama-23.md#L83) |
| kultur-9853a49e4b3972e5 | Rize | Rize'nin Köprüleri | M | orta | [2027-01-02-ilce-dogrulama-23.md:90](2027-01-02-ilce-dogrulama-23.md#L90) |
| kultur-76841da71b635f44 | Sakarya | Acarlar Longozu | M | orta | [2027-01-02-ilce-dogrulama-23.md:93](2027-01-02-ilce-dogrulama-23.md#L93) |
| kultur-9d44c04aafe16962 | Sakarya | Maden Deresi Ve Şelalesi | M | orta | [2027-01-02-ilce-dogrulama-23.md:94](2027-01-02-ilce-dogrulama-23.md#L94) |
| kultur-1e515b6124ed451c | Samsun | Samsun Plajları | M | orta | [2027-01-02-ilce-dogrulama-23.md:100](2027-01-02-ilce-dogrulama-23.md#L100) |
| kultur-61b5a08b10a821b0 | Samsun | Sahiller | M | orta | [2027-01-02-ilce-dogrulama-23.md:99](2027-01-02-ilce-dogrulama-23.md#L99) |
| kultur-2cc3584c6e3d4794 | Siirt | Cas Evleri | M | orta | [2027-01-02-pin-il-celiskisi-30.md:48](2027-01-02-pin-il-celiskisi-30.md#L48) |
| kultur-af55c41c937da1a3 | Tekirdağ | Ganos Dağları | M | orta | [2027-01-02-ilce-dogrulama-23.md:102](2027-01-02-ilce-dogrulama-23.md#L102) |
| kultur-472565a002563fda | Tunceli | At-Koç-Koyun Biçimli Mezar Taşları | M | orta | [2027-01-02-ilce-dogrulama-23.md:104](2027-01-02-ilce-dogrulama-23.md#L104) |
| kultur-8a0c546e3bae67d7 | Tunceli | Pülümür Vadisi | M | orta | [2027-01-02-ilce-dogrulama-23.md:106](2027-01-02-ilce-dogrulama-23.md#L106) |
| kultur-0bb442b13f7f2753 | Uşak | Taşyaran Vadisi | M | düşük | [2027-01-02-ilce-dogrulama-22.md:28](2027-01-02-ilce-dogrulama-22.md#L28) |
| kultur-46679be3df6c696b | Yozgat | Bozok Yaylası | M | orta | [2027-01-02-ilce-dogrulama-23.md:108](2027-01-02-ilce-dogrulama-23.md#L108) |
| kultur-7f183f06fdf7b543 | Çanakkale | Kaz Dağı / İda Dağı | M | orta | [2027-01-02-ilce-dogrulama-23.md:113](2027-01-02-ilce-dogrulama-23.md#L113) |
| kultur-217387f4e573bca7 | İzmir | Nif Dağı | M | orta | [2027-01-02-ilce-dogrulama-23.md:119](2027-01-02-ilce-dogrulama-23.md#L119) |
| kultur-4cb68d2f057d0262 | İzmir | İzmir Kuş Cenneti | M | orta | [2027-01-02-ilce-dogrulama-23.md:123](2027-01-02-ilce-dogrulama-23.md#L123) |
| osm-node-3423637764 | Iğdır | Hor Virap Kilisesi | O | orta | [2027-01-02-ilce-dogrulama-23.md:64](2027-01-02-ilce-dogrulama-23.md#L64) |
| kultur-8642f19d640f8496 | Kocaeli | Kilezdere Köprüsü | O | orta | [2027-01-02-pin-il-celiskisi-30.md:192](2027-01-02-pin-il-celiskisi-30.md#L192) |
| kultur-8b05f776dbacf313 | Rize | Hüseyin Hoca Köyü Sahil Camii | O | orta | [2027-01-02-ilce-dogrulama-22.md:58](2027-01-02-ilce-dogrulama-22.md#L58) |
| osm-relation-4297528 | İstanbul | TCG Uluçalireis | O | orta | [2027-01-02-ilce-dogrulama-23.md:117](2027-01-02-ilce-dogrulama-23.md#L117) |
| osm-way-1124859191 | Şanlıurfa | Süleyman Şah Türbesi Mezarı | O | orta | [2027-01-02-ilce-dogrulama-23.md:124](2027-01-02-ilce-dogrulama-23.md#L124) |
| kultur-adc48600ba486e28 | Adana | Pozantı-Aşar Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:25](2027-01-02-ilce-dogrulama-23.md#L25) |
| kultur-f47bdbe2e466bd96 | Adana | Kızıldağ Yaylası | P | orta | [2027-01-02-ilce-dogrulama-22.md:79](2027-01-02-ilce-dogrulama-22.md#L79) |
| kultur-263684a3273989d1 | Afyonkarahisar | Çay Taş Medrese | P | orta | [2027-01-02-ilce-dogrulama-22.md:34](2027-01-02-ilce-dogrulama-22.md#L34) |
| kultur-bf00175a18ae2525 | Afyonkarahisar | Urumkuş Kayalıkları | P | orta | [2027-01-02-pin-il-celiskisi-30.md:230](2027-01-02-pin-il-celiskisi-30.md#L230) |
| kultur-da758dea80a0c673 | Afyonkarahisar | Anıtkaya Şehitliği | P | düşük | [2027-01-02-ilce-dogrulama-22.md:72](2027-01-02-ilce-dogrulama-22.md#L72) |
| kultur-1a114e9d43436c17 | Ankara | Altınpark | P | düşük | [2027-01-02-ilce-dogrulama-22.md:31](2027-01-02-ilce-dogrulama-22.md#L31) |
| kultur-3bb6dd105aee4161 | Ankara | Atatürk Vagonu Müzesi | P | orta | [2027-01-02-ilce-dogrulama-23.md:31](2027-01-02-ilce-dogrulama-23.md#L31) |
| kultur-5522f13d5e6cdbc2 | Ankara | Rahmi M. Koç Müzesi | P | orta | [2027-01-02-ilce-dogrulama-22.md:44](2027-01-02-ilce-dogrulama-22.md#L44) |
| 5377 | Antalya | Augai | P | orta | [2027-01-02-ilce-dogrulama-23.md:35](2027-01-02-ilce-dogrulama-23.md#L35) |
| kultur-6c33044861841df5 | Antalya | Trysa Antik Kenti | P | orta | [2027-01-02-ilce-dogrulama-22.md:52](2027-01-02-ilce-dogrulama-22.md#L52) |
| kultur-915e8ce9f1180450 | Artvin | Çavuşlu Köyü Cami | P | orta | [2027-01-02-ilce-dogrulama-22.md:61](2027-01-02-ilce-dogrulama-22.md#L61) |
| kultur-97f56aeaea8ea668 | Artvin | Mersivan Kayak Merkezi | P | orta | [2027-01-02-mukerrer-kimlik-10.md:15](2027-01-02-mukerrer-kimlik-10.md#L15) |
| kultur-0816693657423043 | Balıkesir | Şadırvan | P | orta | [2027-01-02-pin-il-celiskisi-30.md:29](2027-01-02-pin-il-celiskisi-30.md#L29) |
| kultur-661af263ed023071 | Balıkesir | Eybek Kulesi | P | orta | [2027-01-02-pin-il-celiskisi-30.md:134](2027-01-02-pin-il-celiskisi-30.md#L134) |
| kultur-bb2c35855b581893 | Balıkesir | Aya Nikola Kilisesi | P | orta | [2027-01-02-ilce-dogrulama-22.md:67](2027-01-02-ilce-dogrulama-22.md#L67) |
| kultur-dba09536436bb010 | Balıkesir | Değirmenboğazı Tabiat Parkı | P | orta | [2027-01-02-ilce-dogrulama-22.md:73](2027-01-02-ilce-dogrulama-22.md#L73) |
| kultur-c6a72f24a6cbd76a | Bilecik | Kömürsu Yaylası | P | orta | [2027-01-02-pin-il-celiskisi-30.md:239](2027-01-02-pin-il-celiskisi-30.md#L239) |
| kultur-e73dff48bc69f683 | Bilecik | Çiçekli Yayla | P | orta | [2027-01-02-pin-il-celiskisi-30.md:285](2027-01-02-pin-il-celiskisi-30.md#L285) |
| kultur-e2e99b0e7849ab77 | Bolu | Anıt Çınar Ağacı | P | orta | [2027-01-02-ilce-dogrulama-23.md:44](2027-01-02-ilce-dogrulama-23.md#L44) |
| kultur-637f654e5ef3b18e | Düzce | Balıklı Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:47](2027-01-02-ilce-dogrulama-23.md#L47) |
| kultur-6b86a53b9f244714 | Düzce | Kocayayla | P | orta | [2027-01-02-pin-il-celiskisi-30.md:144](2027-01-02-pin-il-celiskisi-30.md#L144) |
| kultur-7251007cd7a0eb0a | Düzce | Hera Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:50](2027-01-02-ilce-dogrulama-23.md#L50) |
| kultur-d2e2dcbb7045591e | Düzce | Şehirli Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:54](2027-01-02-ilce-dogrulama-23.md#L54) |
| kultur-dc19e691fe565005 | Düzce | Efteni Gölü | P | orta | [2027-01-02-ilce-dogrulama-22.md:74](2027-01-02-ilce-dogrulama-22.md#L74) |
| kultur-f1619702e6177173 | Düzce | Kütüklü Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:52](2027-01-02-ilce-dogrulama-23.md#L52) |
| kultur-a227f4a8719b7fb8 | Erzincan | Altıntepe Ören Yeri | P | orta | [2027-01-02-ilce-dogrulama-22.md:62](2027-01-02-ilce-dogrulama-22.md#L62) |
| kultur-362977f3f63b38c7 | Eskişehir | Hoşkadem Camii | P | orta | [2027-01-02-ilce-dogrulama-22.md:39](2027-01-02-ilce-dogrulama-22.md#L39) |
| kultur-9d29d0b52a916b99 | Giresun | Tiralizade Hasan Bey Konağı | P | yüksek | [2027-01-02-pin-il-celiskisi-30.md:212](2027-01-02-pin-il-celiskisi-30.md#L212) |
| kultur-b43ee2fa23357867 | Giresun | Piraziz Şeyh İdris Camii Ve Türbesi | P | yüksek | [2027-01-02-pin-il-celiskisi-30.md:221](2027-01-02-pin-il-celiskisi-30.md#L221) |
| kultur-d588866d8fbd90a0 | Giresun | Tirebolu Selimağa Çeşmesi | P | yüksek | [2027-01-02-ilce-dogrulama-23.md:59](2027-01-02-ilce-dogrulama-23.md#L59) |
| kultur-30a964d8cbb1d25d | Isparta | Kuyucak Köyü Lavanta Tarlaları | P | orta | [2027-01-02-pin-il-celiskisi-30.md:58](2027-01-02-pin-il-celiskisi-30.md#L58) |
| kultur-67420b869513fb5a | Karaman | Mahallaç Kilisesi | P | orta | [2027-01-02-ilce-dogrulama-23.md:66](2027-01-02-ilce-dogrulama-23.md#L66) |
| kultur-ddafff6d201dd848 | Kars | Kümbet Camisi | P | orta | [2027-01-02-pin-il-celiskisi-30.md:267](2027-01-02-pin-il-celiskisi-30.md#L267) |
| kultur-27347c92712c6ddf | Kayseri | Yaman Dede Camii / Panaya Kilisesi | P | orta | [2027-01-02-ilce-dogrulama-22.md:35](2027-01-02-ilce-dogrulama-22.md#L35) |
| kultur-030f64f548965278 | Kilis | Şurahbil Bin Hasene (Şör Habil Hasene) Türbe Ve Zaviyesi | P | orta | [2027-01-02-pin-il-celiskisi-30.md:19](2027-01-02-pin-il-celiskisi-30.md#L19) |
| kultur-c466b9add8eba211 | Kocaeli | Mimar Sinan Köprüsü-Gebze | P | orta | [2027-01-02-ilce-dogrulama-22.md:69](2027-01-02-ilce-dogrulama-22.md#L69) |
| kultur-f00daeea002e9fc1 | Kırşehir | Yunus Emre Türbesi | P | orta | [2027-01-02-ilce-dogrulama-21.md:102](2027-01-02-ilce-dogrulama-21.md#L102) |
| kultur-aa7e25b0944b075f | Manisa | Spil Dağı Milli Parkı | P | orta | [2027-01-02-ilce-dogrulama-23.md:74](2027-01-02-ilce-dogrulama-23.md#L74) |
| kultur-0a194e0a95e9d929 | Mardin | Firdevs Köşkü | P | orta | [2027-01-02-ilce-dogrulama-22.md:27](2027-01-02-ilce-dogrulama-22.md#L27) |
| kultur-379cc85e72c1d513 | Mardin | Surur Hanı | P | orta | [2027-01-02-ilce-dogrulama-22.md:40](2027-01-02-ilce-dogrulama-22.md#L40) |
| kultur-668239f95a3868a5 | Mardin | Şeyh Çabuk Camii | P | orta | [2027-01-02-ilce-dogrulama-22.md:50](2027-01-02-ilce-dogrulama-22.md#L50) |
| kultur-ab1fa4e2497df513 | Mardin | Mor Behnam (Kırklar) Kilisesi | P | orta | [2027-01-02-ilce-dogrulama-22.md:64](2027-01-02-ilce-dogrulama-22.md#L64) |
| kultur-dc758c96d8504ca1 | Mardin | Gazipaşa İlkokulu | P | orta | [2027-01-02-ilce-dogrulama-22.md:75](2027-01-02-ilce-dogrulama-22.md#L75) |
| 3441 | Mersin | Nagidussa Ören Yeri | P | orta | [2027-01-02-ilce-dogrulama-21.md:21](2027-01-02-ilce-dogrulama-21.md#L21) |
| 5048 | Mersin | Paşabeleni | P | orta | [2027-01-02-ilce-dogrulama-21.md:25](2027-01-02-ilce-dogrulama-21.md#L25) |
| kultur-65d25a62de83f447 | Muğla | Gebekum | P | orta | [2027-01-02-ilce-dogrulama-21.md:61](2027-01-02-ilce-dogrulama-21.md#L61) |
| kultur-560447760a215208 | Ordu | Karaoluk Şelalesi | P | orta | [2027-01-02-ilce-dogrulama-21.md:57](2027-01-02-ilce-dogrulama-21.md#L57) |
| kultur-6384dc5bafb5615e | Osmaniye | Karatepe Kilim Kooperatifi | P | orta | [2027-01-02-ilce-dogrulama-22.md:49](2027-01-02-ilce-dogrulama-22.md#L49) |
| kultur-cf8e6aa61fff73b1 | Osmaniye | Zorkun Yaylası | P | orta | [2027-01-02-pin-il-celiskisi-30.md:248](2027-01-02-pin-il-celiskisi-30.md#L248) |
| kultur-574f4fa53968cbd7 | Rize | Yukarı Kaçkar Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:92](2027-01-02-ilce-dogrulama-23.md#L92) |
| kultur-60db7e7507fd136b | Rize | Gürcüdüzü Yaylası | P | orta | [2027-01-02-ilce-dogrulama-22.md:48](2027-01-02-ilce-dogrulama-22.md#L48) |
| kultur-7efd78eea345a5da | Rize | Deli Göl | P | orta | [2027-01-02-ilce-dogrulama-23.md:88](2027-01-02-ilce-dogrulama-23.md#L88) |
| kultur-a95dbb47bbcc6d97 | Rize | Kulaber Köprüsü / Aşağı Durak Köprüsü | P | orta | [2027-01-02-ilce-dogrulama-23.md:89](2027-01-02-ilce-dogrulama-23.md#L89) |
| kultur-cbdf4ba0f6193023 | Rize | At Gölü | P | orta | [2027-01-02-ilce-dogrulama-23.md:87](2027-01-02-ilce-dogrulama-23.md#L87) |
| kultur-2132309c15caf4ca | Sakarya | Turnalı Yaylası | P | orta | [2027-01-02-ilce-dogrulama-22.md:33](2027-01-02-ilce-dogrulama-22.md#L33) |
| kultur-54b1a679a9ea1e5f | Sakarya | İnönü Yaylası | P | orta | [2027-01-02-pin-il-celiskisi-30.md:88](2027-01-02-pin-il-celiskisi-30.md#L88) |
| kultur-59bd6923741848e8 | Sakarya | Yanık Yaylası | P | orta | [2027-01-02-ilce-dogrulama-22.md:46](2027-01-02-ilce-dogrulama-22.md#L46) |
| kultur-f6097a39936ddab9 | Sakarya | Sultanpınar Yaylası | P | orta | [2027-01-02-ilce-dogrulama-22.md:80](2027-01-02-ilce-dogrulama-22.md#L80) |
| kultur-c0274a8075965191 | Sinop | Akgöl Tabiat Parkı | P | orta | [2027-01-02-ilce-dogrulama-22.md:68](2027-01-02-ilce-dogrulama-22.md#L68) |
| kultur-de0c1842539a5260 | Sivas | Lota Gölleri | P | orta | [2027-01-02-pin-il-celiskisi-30.md:276](2027-01-02-pin-il-celiskisi-30.md#L276) |
| kultur-846e0d2e0b6c3da1 | Tekirdağ | Çamlıkoy (Kastro) Tabiat Parkı | P | orta | [2027-01-02-pin-il-celiskisi-30.md:182](2027-01-02-pin-il-celiskisi-30.md#L182) |
| kultur-e8aa7c7d0815ce16 | Tekirdağ | Gazibey Bulgar Kilisesi | P | orta | [2027-01-02-ilce-dogrulama-22.md:78](2027-01-02-ilce-dogrulama-22.md#L78) |
| kultur-798f51c064c451e6 | Tokat | Esentimur Türbesi | P | orta | [2027-01-02-pin-il-celiskisi-30.md:161](2027-01-02-pin-il-celiskisi-30.md#L161) |
| kultur-7beff837aa337da6 | Van | Hamurkesen Camii | P | düşük | [2027-01-02-ilce-dogrulama-22.md:55](2027-01-02-ilce-dogrulama-22.md#L55) |
| kultur-e26eb53e892a275b | Yalova | Sudüşen Şelalesi | P | orta | [2027-01-02-ilce-dogrulama-23.md:107](2027-01-02-ilce-dogrulama-23.md#L107) |
| kultur-c41214d7930ba7c2 | Yozgat | Şebekpınarı Yaylası | P | orta | [2027-01-02-ilce-dogrulama-23.md:110](2027-01-02-ilce-dogrulama-23.md#L110) |
| kultur-4b3f4f24e8cbd450 | İzmir | İzmir Kent Ormanı | P | orta | [2027-01-02-ilce-dogrulama-21.md:55](2027-01-02-ilce-dogrulama-21.md#L55) |
| kultur-3c7cab2355f1fa24 | Şanlıurfa | Karacadağ Kayak Merkezi | P | orta | [2027-01-02-pin-il-celiskisi-30.md:68](2027-01-02-pin-il-celiskisi-30.md#L68) |
| kultur-902cdeeaf7f71486 | Şırnak | Hamidiye Kışla Binası | P | orta | [2027-01-02-ilce-dogrulama-22.md:60](2027-01-02-ilce-dogrulama-22.md#L60) |
| kultur-e37567e9380a45a5 | Bingöl | Urartu Yolu | R | orta | [2027-01-02-kapsam-29.md:37](2027-01-02-kapsam-29.md#L37) |
| kultur-7f0f0c76f44c0261 | Düzce | Yığılca'dan Yedigöller'e | R | orta | [2027-01-02-kapsam-29.md:29](2027-01-02-kapsam-29.md#L29) |
| kultur-e33b55250ba5e1bd | Ordu | Turnasuyu Vadisi (Yürüyüş Parkuru) | R | orta | [2027-01-02-ilce-dogrulama-22.md:77](2027-01-02-ilce-dogrulama-22.md#L77) |
| kultur-80c57e7476c29948 | Samsun | Sahil Yolu | R | orta | [2027-01-02-ilce-dogrulama-23.md:98](2027-01-02-ilce-dogrulama-23.md#L98) |
| kultur-94b2d1fa68d6670a | Afyonkarahisar | Zafer Kent Ormanı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:78](2027-01-02-ilce-dogrulama-21.md#L78) |
| kultur-ab841c291233d8d4 | Afyonkarahisar | Cumhuriyet Şehitliği | S | düşük | [2027-01-02-ilce-dogrulama-21.md:88](2027-01-02-ilce-dogrulama-21.md#L88) |
| kultur-c821d8f7dc6bd80d | Ankara | Mimar Sinan Anıtı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:93](2027-01-02-ilce-dogrulama-21.md#L93) |
| kultur-e56c9549fa27cdff | Ankara | Ankara Devlet Güzel Sanatlar Galerisi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:99](2027-01-02-ilce-dogrulama-21.md#L99) |
| 4825 | Antalya | Faselis | S | düşük | [2027-01-02-ilce-dogrulama-21.md:24](2027-01-02-ilce-dogrulama-21.md#L24) |
| 7585 | Antalya | Uluburun batığı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:34](2027-01-02-ilce-dogrulama-21.md#L34) |
| 6239 | Aydın | Tavşan Adası, Didim | S | düşük | [2027-01-02-ilce-dogrulama-21.md:31](2027-01-02-ilce-dogrulama-21.md#L31) |
| 6241 | Aydın | Saplı Adası | S | düşük | [2027-01-02-ilce-dogrulama-21.md:32](2027-01-02-ilce-dogrulama-21.md#L32) |
| osm-relation-21111765 | Balıkesir | Şirinçavuş Antik Limanı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:106](2027-01-02-ilce-dogrulama-21.md#L106) |
| kultur-99aeeccbfd35c143 | Bilecik | Osmanlı Devlet Arması | S | düşük | [2027-01-02-ilce-dogrulama-21.md:82](2027-01-02-ilce-dogrulama-21.md#L82) |
| 5296 | Düzce | Kelesa | S | düşük | [2027-01-02-ilce-dogrulama-23.md:51](2027-01-02-ilce-dogrulama-23.md#L51) |
| kultur-696776ba9ae8b6fb | Düzce | Çiçekli Yaylası | S | düşük | [2027-01-02-ilce-dogrulama-21.md:66](2027-01-02-ilce-dogrulama-21.md#L66) |
| 5194 | Kastamonu | Cinolis | S | düşük | [2027-01-02-ilce-dogrulama-21.md:29](2027-01-02-ilce-dogrulama-21.md#L29) |
| kultur-c619ee853243f5c6 | Kastamonu | Sepetçioğlu Konağı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:91](2027-01-02-ilce-dogrulama-21.md#L91) |
| kultur-a521931c4a997489 | Kilis | Talha Ve Zübeyr Türbesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:85](2027-01-02-ilce-dogrulama-21.md#L85) |
| kultur-9889d312e51da7a0 | Kocaeli | Üç Tepeler Tümülüsü - İzmit | S | düşük | [2027-01-02-ilce-dogrulama-21.md:81](2027-01-02-ilce-dogrulama-21.md#L81) |
| kultur-1525194e63d53656 | Kütahya | Celaleddin Çelebi Türbesi | S | orta | [2027-01-02-ilce-dogrulama-21.md:45](2027-01-02-ilce-dogrulama-21.md#L45) |
| kultur-42dc603a7447384d | Kütahya | Tabip Yüzbaşı Hamdi Bey Anıtı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:51](2027-01-02-ilce-dogrulama-21.md#L51) |
| kultur-5dd63adb78167e1f | Kütahya | Ana Sultan Türbesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:59](2027-01-02-ilce-dogrulama-21.md#L59) |
| kultur-6bed30efa59253eb | Kütahya | Kütahya Şehitler Anıtı Ve Parkı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:67](2027-01-02-ilce-dogrulama-21.md#L67) |
| kultur-710998ae4ba9ede2 | Kırklareli | Kapan Çeşmesi / Salı Yeri Çeşmesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:68](2027-01-02-ilce-dogrulama-21.md#L68) |
| 5062 | Muğla | Karyanda | S | düşük | [2027-01-02-ilce-dogrulama-21.md:26](2027-01-02-ilce-dogrulama-21.md#L26) |
| 5601 | Muğla | Larymna (Karya) | S | düşük | [2027-01-02-ilce-dogrulama-23.md:78](2027-01-02-ilce-dogrulama-23.md#L78) |
| 8704 | Muğla | Kızkumu Kalesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:38](2027-01-02-ilce-dogrulama-21.md#L38) |
| osm-way-239173052 | Muğla | Kıstak Kilisesi | S | orta | [2027-01-02-ilce-dogrulama-21.md:107](2027-01-02-ilce-dogrulama-21.md#L107) |
| 8579 | Ordu | Hoynat Kalesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:37](2027-01-02-ilce-dogrulama-21.md#L37) |
| kultur-9ec7271963a1ca6b | Ordu | Yalı Hamamı | S | düşük | [2027-01-02-ilce-dogrulama-23.md:85](2027-01-02-ilce-dogrulama-23.md#L85) |
| kultur-79b2b21d0f69e312 | Sakarya | U20 Batık Denizaltı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:72](2027-01-02-ilce-dogrulama-21.md#L72) |
| 5309 | Samsun | Eusene | S | düşük | [2027-01-02-ilce-dogrulama-23.md:97](2027-01-02-ilce-dogrulama-23.md#L97) |
| 5089 | Sinop | Colussa | S | düşük | [2027-01-02-ilce-dogrulama-23.md:101](2027-01-02-ilce-dogrulama-23.md#L101) |
| kultur-10227df1547fe8bb | Sinop | Saray Mescidi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:41](2027-01-02-ilce-dogrulama-21.md#L41) |
| kultur-dc47e4161a6de14a | Sinop | Kaleyazısı Cami / Mehmed Ağa Cami | S | düşük | [2027-01-02-ilce-dogrulama-21.md:96](2027-01-02-ilce-dogrulama-21.md#L96) |
| kultur-0483a1269dcf2164 | Sivas | Çevre Kültür Sanat Evi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:40](2027-01-02-ilce-dogrulama-21.md#L40) |
| kultur-94b50964bdcaa6b0 | Tekirdağ | Dut Limanı Koyu | S | düşük | [2027-01-02-ilce-dogrulama-21.md:79](2027-01-02-ilce-dogrulama-21.md#L79) |
| kultur-f5ffd76ac36b9b5e | Tokat | Abdulmuttalip Zaviyesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:104](2027-01-02-ilce-dogrulama-21.md#L104) |
| kultur-eac0dcd7d7160793 | Van | Abbas Ağa Camii | S | düşük | [2027-01-02-ilce-dogrulama-21.md:101](2027-01-02-ilce-dogrulama-21.md#L101) |
| 5298 | Zonguldak | Metroon | S | düşük | [2027-01-02-ilce-dogrulama-23.md:111](2027-01-02-ilce-dogrulama-23.md#L111) |
| 4813 | Çanakkale | Abidos | S | düşük | [2027-01-02-ilce-dogrulama-21.md:23](2027-01-02-ilce-dogrulama-21.md#L23) |
| 5074 | Çanakkale | Kressa (Traakya) | S | düşük | [2027-01-02-ilce-dogrulama-23.md:114](2027-01-02-ilce-dogrulama-23.md#L114) |
| 5133 | Çanakkale | Paktye | S | düşük | [2027-01-02-ilce-dogrulama-21.md:28](2027-01-02-ilce-dogrulama-21.md#L28) |
| 7579 | Çanakkale | Lysimachia | S | düşük | [2027-01-02-ilce-dogrulama-21.md:33](2027-01-02-ilce-dogrulama-21.md#L33) |
| 13236 | İstanbul | Sahilhane 132, Rumelihisarı | S | düşük | [2027-01-02-ilce-dogrulama-21.md:20](2027-01-02-ilce-dogrulama-21.md#L20) |
| 5340 | İstanbul | Kalos Agros | S | düşük | [2027-01-02-ilce-dogrulama-23.md:116](2027-01-02-ilce-dogrulama-23.md#L116) |
| 3826 | İzmir | Myonnesos | S | düşük | [2027-01-02-ilce-dogrulama-21.md:22](2027-01-02-ilce-dogrulama-21.md#L22) |
| 5496 | İzmir | Kane (Dikili) | S | düşük | [2027-01-02-ilce-dogrulama-21.md:30](2027-01-02-ilce-dogrulama-21.md#L30) |
| kultur-979c11d86a88338c | İzmir | İzmir Fuar Alanı (İeff) | S | düşük | [2027-01-02-ilce-dogrulama-21.md:80](2027-01-02-ilce-dogrulama-21.md#L80) |
| kultur-025ec68ae10e1826 | Şanlıurfa | Nebih Efendi Türbesi | S | düşük | [2027-01-02-ilce-dogrulama-21.md:39](2027-01-02-ilce-dogrulama-21.md#L39) |
| kultur-b4dc548b9048e80b | Afyonkarahisar | Dört Göz Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-23.md:26](2027-01-02-ilce-dogrulama-23.md#L26) |
| kultur-6aeb8483edd12e75 | Amasya | Gülbaba Türbesi | U | düşük | [2027-01-02-ilce-dogrulama-23.md:30](2027-01-02-ilce-dogrulama-23.md#L30) |
| kultur-0e9380ed4eb0b1a5 | Ankara | Toprak Mahsulleri Ofisi Müzesi | U | düşük | [2027-01-02-ilce-dogrulama-23.md:34](2027-01-02-ilce-dogrulama-23.md#L34) |
| 1275 | Antalya | Kaş su altı müzesi | U | düşük | [2027-01-02-ilce-dogrulama-21.md:19](2027-01-02-ilce-dogrulama-21.md#L19) |
| 1309 | Antalya | Batık Liman | U | düşük | [2027-01-02-ilce-dogrulama-23.md:36](2027-01-02-ilce-dogrulama-23.md#L36) |
| kultur-432af966e691ed1e | Antalya | Kyaenai Antik Kenti | U | düşük | [2027-01-02-ilce-dogrulama-22.md:43](2027-01-02-ilce-dogrulama-22.md#L43) |
| kultur-5ff8d7308327bd0d | Artvin | Papart Yaylaları | U | düşük | [2027-01-02-ilce-dogrulama-22.md:47](2027-01-02-ilce-dogrulama-22.md#L47) |
| kultur-701a67a4f6733375 | Artvin | Bilbilan Karagöl | U | düşük | [2027-01-02-ilce-dogrulama-22.md:53](2027-01-02-ilce-dogrulama-22.md#L53) |
| kultur-7f9fbd25889678cb | Artvin | Berta Yaylaları | U | düşük | [2027-01-02-ilce-dogrulama-21.md:76](2027-01-02-ilce-dogrulama-21.md#L76) |
| 2185 | Balıkesir | Boğaz Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-23.md:41](2027-01-02-ilce-dogrulama-23.md#L41) |
| kultur-7461360165214682 | Bolu | Kartalkaya Kayak Merkezi | U | düşük | [2027-01-02-ilce-dogrulama-21.md:69](2027-01-02-ilce-dogrulama-21.md#L69) |
| kultur-14aacaf58d18afab | Bursa | Mihraplı Park | U | düşük | [2027-01-02-ilce-dogrulama-23.md:45](2027-01-02-ilce-dogrulama-23.md#L45) |
| kultur-3e70664a220cace2 | Denizli | Eşen Göleti | U | düşük | [2027-01-02-ilce-dogrulama-22.md:41](2027-01-02-ilce-dogrulama-22.md#L41) |
| kultur-61001a3c23f4b6da | Denizli | Beyağaç Kartal Gölü Tabiatı Koruma Alanı | U | orta | [2027-01-02-pin-il-celiskisi-30.md:115](2027-01-02-pin-il-celiskisi-30.md#L115) |
| kultur-b40c6d25b8fdc39c | Diyarbakır | Diyarbakır Kalesi Ve Hevsel Bahçeleri | U | düşük | [2027-01-02-ilce-dogrulama-22.md:65](2027-01-02-ilce-dogrulama-22.md#L65) |
| kultur-fff4699982d96ec2 | Edirne | İlhan Koman Konağı | U | düşük | [2027-01-02-ilce-dogrulama-21.md:105](2027-01-02-ilce-dogrulama-21.md#L105) |
| kultur-14cd62cf22ef5935 | Gaziantep | Tarihi Antep Evleri | U | düşük | [2027-01-02-ilce-dogrulama-21.md:44](2027-01-02-ilce-dogrulama-21.md#L44) |
| kultur-7d1958945019ca8c | Gaziantep | Kasteller | U | orta | [2027-01-02-kapsam-29.md:22](2027-01-02-kapsam-29.md#L22) |
| 5138 | Giresun | Cerasus | U | düşük | [2027-01-02-ilce-dogrulama-23.md:56](2027-01-02-ilce-dogrulama-23.md#L56) |
| kultur-b0f0ba7cc9172701 | Giresun | Tekke Köyü Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-23.md:58](2027-01-02-ilce-dogrulama-23.md#L58) |
| kultur-47c4c40727bd069b | Isparta | Dalboyunoğlu Camii | U | düşük | [2027-01-02-ilce-dogrulama-21.md:53](2027-01-02-ilce-dogrulama-21.md#L53) |
| kultur-33a98d9c128ae1bf | Kahramanmaraş | Savruk Mağarası | U | düşük | [2027-01-02-ilce-dogrulama-23.md:65](2027-01-02-ilce-dogrulama-23.md#L65) |
| kultur-7dd4395eb47336f0 | Kahramanmaraş | Katip Han / Cumhuriyet Hanı | U | düşük | [2027-01-02-ilce-dogrulama-22.md:56](2027-01-02-ilce-dogrulama-22.md#L56) |
| kultur-3d22edb46279663e | Kayseri | Hacer Vadisi Ve Ormanı | U | düşük | [2027-01-02-ilce-dogrulama-21.md:50](2027-01-02-ilce-dogrulama-21.md#L50) |
| kultur-7f0e5b2643fb9f14 | Kayseri | Yedi Göller | U | orta | [2027-01-02-pin-il-celiskisi-30.md:172](2027-01-02-pin-il-celiskisi-30.md#L172) |
| kultur-a42bd7556c21d87c | Kayseri | İmam Kulu Kaya Kabartması | U | düşük | [2027-01-02-ilce-dogrulama-22.md:63](2027-01-02-ilce-dogrulama-22.md#L63) |
| kultur-10bc223bedc1b049 | Kocaeli | İzmit Sahili | U | düşük | [2027-01-02-ilce-dogrulama-21.md:42](2027-01-02-ilce-dogrulama-21.md#L42) |
| kultur-74224f949b4be385 | Kocaeli | İzmit Eski Gar Binaları | U | orta | [2027-01-02-mukerrer-kimlik-10.md:12](2027-01-02-mukerrer-kimlik-10.md#L12) |
| kultur-74a5b5f8906a401c | Kocaeli | Çerkez Mehmet Efendi Cami / Atalar Cami | U | düşük | [2027-01-02-ilce-dogrulama-21.md:70](2027-01-02-ilce-dogrulama-21.md#L70) |
| kultur-ab55457ea75a0439 | Kocaeli | Tarihi Tren İstasyonu-izmit | U | orta | [2027-01-02-ilce-dogrulama-21.md:86](2027-01-02-ilce-dogrulama-21.md#L86) |
| kultur-634d85afb6d2c3ca | Konya | Alâaddin Kümbeti | U | orta | [2027-01-02-ilce-dogrulama-21.md:60](2027-01-02-ilce-dogrulama-21.md#L60) |
| kultur-9efd077e0ca99394 | Konya | Alâeddin Camisi | U | düşük | [2027-01-02-ilce-dogrulama-21.md:83](2027-01-02-ilce-dogrulama-21.md#L83) |
| kultur-f8fe2845df06c963 | Kırklareli | Kastros Plajları | U | düşük | [2027-01-02-ilce-dogrulama-23.md:69](2027-01-02-ilce-dogrulama-23.md#L69) |
| kultur-1767354c3406a4a4 | Malatya | Malatya Konakları | U | orta | [2027-01-02-ilce-dogrulama-21.md:46](2027-01-02-ilce-dogrulama-21.md#L46) |
| 5131 | Muğla | Cedrae | U | orta | [2027-01-02-ilce-dogrulama-21.md:27](2027-01-02-ilce-dogrulama-21.md#L27) |
| 570 | Muğla | cave | U | düşük | [2027-01-02-ilce-dogrulama-23.md:82](2027-01-02-ilce-dogrulama-23.md#L82) |
| 571 | Muğla | Hamam Bay | U | düşük | [2027-01-02-ilce-dogrulama-23.md:77](2027-01-02-ilce-dogrulama-23.md#L77) |
| 7867 | Muğla | Sedir Adası | U | orta | [2027-01-02-ilce-dogrulama-21.md:35](2027-01-02-ilce-dogrulama-21.md#L35) |
| kultur-0c175caa3e49287e | Muğla | Yassıca Adaları | U | düşük | [2027-01-02-ilce-dogrulama-23.md:80](2027-01-02-ilce-dogrulama-23.md#L80) |
| kultur-2524cb51d3c6646d | Muğla | Zeytin Ada | U | düşük | [2027-01-02-ilce-dogrulama-23.md:81](2027-01-02-ilce-dogrulama-23.md#L81) |
| kultur-4bff3fef72028355 | Muğla | Çamur Banyoları | U | düşük | [2027-01-02-ilce-dogrulama-21.md:56](2027-01-02-ilce-dogrulama-21.md#L56) |
| kultur-ca7b5891a6bb17fb | Muğla | Telmissos Antik Kenti | U | orta | [2027-01-02-mukerrer-kimlik-10.md:16](2027-01-02-mukerrer-kimlik-10.md#L16) |
| kultur-2df377b33009a18a | Nevşehir | Rahibeler Ve Rahipler Manastırı | U | orta | [2027-01-02-ilce-dogrulama-21.md:48](2027-01-02-ilce-dogrulama-21.md#L48) |
| kultur-4aa49048b56297a0 | Ordu | Başkotanı Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-21.md:54](2027-01-02-ilce-dogrulama-21.md#L54) |
| kultur-22919f88cef00254 | Rize | Yedi Göller | U | düşük | [2027-01-02-ilce-dogrulama-23.md:91](2027-01-02-ilce-dogrulama-23.md#L91) |
| kultur-d556f607e7a6a043 | Rize | Ambarlı Gölü / Balıklı Gölü | U | düşük | [2027-01-02-ilce-dogrulama-22.md:71](2027-01-02-ilce-dogrulama-22.md#L71) |
| kultur-6805ebf9dd1c5d82 | Sakarya | Çark Mesire | U | düşük | [2027-01-02-ilce-dogrulama-21.md:64](2027-01-02-ilce-dogrulama-21.md#L64) |
| 5311 | Samsun | Ancon (Pontus) | U | düşük | [2027-01-02-ilce-dogrulama-23.md:96](2027-01-02-ilce-dogrulama-23.md#L96) |
| kultur-788932b9ebe2f4a8 | Samsun | Havza 25 Mayıs Termal Ve Kaplıcalar Bölgesi İmaret Mahallesi Turizm Merkezleri | U | düşük | [2027-01-02-ilce-dogrulama-21.md:71](2027-01-02-ilce-dogrulama-21.md#L71) |
| kultur-8cd01fb89da84de7 | Samsun | 19 Mayıs Turizm Merkezi | U | düşük | [2027-01-02-kapsam-29.md:32](2027-01-02-kapsam-29.md#L32) |
| kultur-c6271d757e6958e7 | Sinop | Dıranaz Soğuksu Mevkii | U | düşük | [2027-01-02-ilce-dogrulama-21.md:92](2027-01-02-ilce-dogrulama-21.md#L92) |
| kultur-30be306acb03b23d | Sivas | Yıldız Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-22.md:36](2027-01-02-ilce-dogrulama-22.md#L36) |
| kultur-7a4b996863b2973f | Tekirdağ | Bisanthe (Barbaros) Yerleşim Alanı | U | orta | [2027-01-02-mukerrer-kimlik-10.md:13](2027-01-02-mukerrer-kimlik-10.md#L13) |
| kultur-40f75562e282c7ee | Tokat | Yeşilırmak Köprüsü | U | düşük | [2027-01-02-ilce-dogrulama-22.md:42](2027-01-02-ilce-dogrulama-22.md#L42) |
| kultur-1ce0094c683f4c21 | Tunceli | Buyer Dağı Buzul Gölü | U | düşük | [2027-01-02-ilce-dogrulama-22.md:32](2027-01-02-ilce-dogrulama-22.md#L32) |
| kultur-19bdaa1f100ee5b7 | Van | Aşağı Ve Yukarı Anzaf Kaleleri | U | düşük | [2027-01-02-ilce-dogrulama-22.md:30](2027-01-02-ilce-dogrulama-22.md#L30) |
| 4817 | Çanakkale | Aegospotami | U | düşük | [2027-01-02-ilce-dogrulama-23.md:112](2027-01-02-ilce-dogrulama-23.md#L112) |
| 1584 | İstanbul | 2. Abdülhamit Anıtı | U | düşük | [2027-01-02-ilce-dogrulama-23.md:115](2027-01-02-ilce-dogrulama-23.md#L115) |
| kultur-ab6c4e5b6d7bb4ff | İstanbul | Ihlamur Kasırları | U | orta | [2027-01-02-ilce-dogrulama-21.md:87](2027-01-02-ilce-dogrulama-21.md#L87) |
| 270 | İzmir | Zübeyde Hanım Eğitim ve Müze Gemisi | U | düşük | [2027-01-02-ilce-dogrulama-23.md:121](2027-01-02-ilce-dogrulama-23.md#L121) |
| 2974 | İzmir | Çeşme Deniz Savaşı | U | düşük | [2027-01-02-ilce-dogrulama-23.md:122](2027-01-02-ilce-dogrulama-23.md#L122) |
| 3235 | İzmir | Old bridge | U | düşük | [2027-01-02-ilce-dogrulama-23.md:120](2027-01-02-ilce-dogrulama-23.md#L120) |
| kultur-3893a677f08fa590 | İzmir | Bin Yıllık Tarihi Çınarlar | U | düşük | [2027-01-02-ilce-dogrulama-21.md:49](2027-01-02-ilce-dogrulama-21.md#L49) |
| kultur-8e5793690891cdf2 | İzmir | İnciraltı | U | düşük | [2027-01-02-ilce-dogrulama-22.md:59](2027-01-02-ilce-dogrulama-22.md#L59) |
| kultur-e2e5011b15f7b5d4 | Şanlıurfa | Jüstinyen Su Kemeri | U | düşük | [2027-01-02-ilce-dogrulama-21.md:98](2027-01-02-ilce-dogrulama-21.md#L98) |

S=tekil aday, P=pin, D=alias, C=tek ilçe kapsamı, M=çoklu alan, R=rota, O=taşınmış/kapsam dışı, U=çelişki. Tam kanıt ve kaynaklar JSON defterinde.
