# Gaziantep: ilçe eşleştirmesi ikinci geçişi (2 Ocak 2027)

Ana dal başlangıcı `176738913ca88abdd8efd2a73501a1eb92e7b3aa`. Önceki 1.366 uygulanan eşleşmeden sonra 8.796 görünür kayıtta 1.015 eksik ilçe vardı. Gaziantep'in 92 kaydında 11 boş vardı. Bu geçişte sadece 8 değeri ilçe alanına yazıldı; **Gaziantep 11 → 3, ülke 1.015 → 1.007**. Düşük öncelik/gizli dosyası, koordinatlar, Google kimliği, puan/yorum, tür, kayıt sırası ve diğer alanlar değişmez. 924 rehber yeniden üretildi, yalnız Gaziantep rehberleri ve ortak dizin değişti. Yeni yer taraması yapılmadı; önceden kayıtlı 11 yerin adresi, kendi Kültür Portalı kaydı ve bağımsız kaynaklarla incelendi.

## Onaylanan eşleşmeler

Her kayıt ve mevcut kaynak URL/adresi/koordinatı `district_assignments.json` içindeki fingerprint'e bağlıdır. Önceki sabit Topografya v2026.10.0 poligon raporu aday ilçe ile uyumludur. Sınıra 150 m'den yakın üç kayıt için genel otomatik eşleştirme kuralı **değişmedi**; bunlar açık karşılıklı adres kanıtı bulunan elle incelenmiş tekil istisnalardır. Sınır uzaklığı pinin giriş noktası veya yer doğruluğu garantisi değildir.

| Yer | İlçe | Sınıra mesafe | Esas ilçe/adres kanıtı |
|---|---|---:|---|
| Ökkeşiye Hazretleri Türbesi | Nurdağı | 4.945,2 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/okkesiye-hazretleri-turbesi), [Nurdağı Kaymakamlığı](https://www.nurdagi.gov.tr/hz-ukkase-turbesi): Durmuşlar köyü |
| Pirsefa Hazretleri ve Yuşa Peygamber Türbesi | Şahinbey | 723,6 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/pirsefa-hazretleri-ve-turbesi), [İl KTB](https://gaziantep.ktb.gov.tr/TR-52313/gaziantepte-inanc-turizmi.html), [İKA raporu s.25](https://ika.org.tr/assets/upload/dosyalar/trc1-bolgesi-turizm-raporu.pdf#page=25): Pirsefa, Şahinbey |
| Yeni Han | Şahinbey | 475,9 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/yeni-han), [Visit Gaziantep](https://kiosk.visit-gaziantep.com/mekanlar/yeni-hani): Uzun Çarşı'da Tarihi Yeni Han |
| Şehitler Abidesi | Şahinbey | 118,8 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/sehitler-abidesi), [Visit Gaziantep](https://kiosk.visit-gaziantep.com/mekanlar/antep-savunmasi-sehitligi-ve-saygi-muzesi): Çınarlı/Bey Mahallesi; iki adres aynı ilçe |
| Elif Anıt Mezarı | Araban | 2.050,2 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/elif-anit-mezari), [MEB](https://okuldisiogrenme.eba.gov.tr/mekan-detay/araban-elif-anit-mezari-7053), [Araban Kaymakamlığı](https://www.araban.gov.tr/kulturel-miraslarimiz): Elif mahallesi |
| Hisar Anıt Mezarı | Araban | 819,7 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/hisar-anit-mezari), [MEB](https://okuldisiogrenme-cdn-small.eba.gov.tr/mekan-detay/araban-hisar-anit-mezari-7303), [Araban Kaymakamlığı](https://www.araban.gov.tr/kulturel-miraslarimiz): Hisar mahallesi |
| Saklı Konak Ali Atalar Koleksiyonu | Şehitkamil | 78,8 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/sakli-konak-bakir-eserleri-muzesi), [İşletme sayfası](https://saklikonakmuseumcafe.eatbu.com/?lang=tr): Hasan Balta Sokak 30; iki adres aynı ilçe |

| Ali Nacar Camii | Şehitkamil | 40,7 m | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/ali-nacar-camii) adresinde Şahinbey yazıyor; [Bakanlık TBMM cevabı](https://cdn.tbmm.gov.tr/KKBSPublicFile/D28/Y2/T7/WebOnergeMetni/1a0c3135-8a5f-4156-ad44-ed37f717a0cb.pdf#page=3) doğrudan camiyi Şehitkamil/Yaprak olarak belirtir. [Şehitkamil Belediyesi/Vakıflar tablosu](https://sehitkamil.bel.tr/Duyurular/detay/gaziantep_vakiflar___bolge_mudurlugu_kiralik_gayrimenkuller_1613639491) aynı cami WC taşınmazı Şehitkamil/Yaprak/Kepkep, ada 464 parsel 97; bağımsız resmî adres + pin Şehitkamil. Eski Portal etiketi çelişkili, olduğu gibi kaynak kaydında kalır. |

## Açık kayıtlar

| Yer | Önceki poligon adayı | Neden boş |
|---|---|---|
| Tarihi Antep Evleri | Şahinbey | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/tarihi-atep-eleri) tek bina değil, genel mimari ve şehir merkezi; [Visit Gaziantep](https://visit-gaziantep.com/mekanlar/bey-mahallesi) Bey Mahallesi'ndeki örnekleri doğruluyor ama bu genel kaydın tam pin adresini doğrulamıyor. |
| Kasteller | Şahinbey | [Portal](https://beta.kulturportali.gov.tr/turkiye/gaziantep/gezilecekyer/kasteller) birden çok kasteli kapsar. [Şahinbey Belediyesi](https://sahinbey.bel.tr/idet/357/1277/kasteller) Pişirici Kasteli gibi örnekler verir; kaydın pininin hangi tekil kastel olduğu açık değil. |
| 100. Yıl Atatürk Kültür Parkı | Şehitkamil | [Büyükşehir Belediyesi](https://www.gaziantep.bel.tr/tr/haberler/100-yil-ataturk-kultur-parki-parkantep-dunyanin-en-ilgi-cekici-parki-secildi) parkı 14 km yeşil koridor olarak tanımlıyor. [KTB iletişim adresi](https://gaziantep.ktb.gov.tr/TR-52415/iletisim.html) park içindeki kurumun Şehitkamil'deki adresi, parkın tamamının ilçesi değil; pin 49,6 m sınır yakınında. |

Kalan 1.007 görünür kayıt için önceki sınıflandırmanın geri kalanı: 681 yalnız geometri, 161 sınır yakın, 68 poligon yok, 55 adres çelişkisi, 40 il çelişkisi, 2 bilinen pin çelişkisi. Bu sayılar yeni toplu tarama sonucu değildir; önceki sınıflardan onaylanan 5 yalnız geometri + 3 sınır yakını çıkarıldı. Sıradaki adaylarda kayıt kimliği, resmî adres/ilçe ve bağımsız kanıt ile mevcut sabit koordinat beraber incelenir. Salt geometri, en yakın yer veya genel il bilgisiyle atama yapılmaz.
