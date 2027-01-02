# Gezi Atlası — ilçe eşleştirme adayı, 2 Ocak 2027

**Taslak; canlı veri henüz değiştirilmedi.**

Kaynak: Topografya v2026.10.0, ayrıntılı 30 m; 81 il/973 ilçe, 1.206 polygon parçası. ODbL 1.0, © OpenStreetMap katkıcıları. [Lisans](https://github.com/topografya/veri/blob/v2026.10.0/LISANS.md) · [OSMF geocoding ilkeleri](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Geocoding_-_Guideline). Poligonlar yeniden yayımlanmaz; yalnız doğrulanmış ilçe adı eşleştirmesi tutulur. Bu, hukuki kesinlik veya konum/pin doğruluğu garantisi değildir.

8.796 mevcut görünür kaydın 2.381 ilçe alanı boştu. 1.366 mevcut kayıt aynı ilde tek polygon içinde, 150 m sınır payının dışında ve saklanan açık adres ilçe kanıtıyla uyumlu. 1.015 kayıt korunarak boş bırakıldı (686 yalnız geometri, 164 sınır yakın, 68 polygon yok, 55 adres çelişkisi, 40 il çelişkisi, 2 önceden tespit edilen pin çelişkisi). Giresun 57 → 28, aday 29. Eski dolu ilçeler, kimlikler, koordinatlar, puan/oy, tür ve tüm diğer alanlar aynı. Kod ve yerel oluşturulan 81 il/842 ilçe/1 dizin (924 HTML) test edildi.

Üretim notu: Taslak PR'da yalnız kod, fingerprint'li aday eşleştirmesi ve testler bulunur. CI içinde mevcut data/yerler.json kopyalanır, python district_assignment.py --apply ve python rehber_uret.py çalıştırılır. Canlıya geçmeden önce üretilen data/yerler.json ve rehberler ayrıca commit edilmeli, tüm CI ve canlı doğrulama geçmelidir. Kültür Portalı veya Google üzerinden yeni kayıt taranmadı.

| İl | Önce boş | Aday | Sonra boş |
|---|---:|---:|---:|
| Adana | 30 | 25 | 5 |
| Adıyaman | 16 | 13 | 3 |
| Afyonkarahisar | 64 | 40 | 24 |
| Aksaray | 9 | 6 | 3 |
| Amasya | 43 | 33 | 10 |
| Ankara | 54 | 31 | 23 |
| Antalya | 28 | 15 | 13 |
| Ardahan | 1 | 0 | 1 |
| Artvin | 69 | 46 | 23 |
| Aydın | 18 | 4 | 14 |
| Ağrı | 9 | 7 | 2 |
| Balıkesir | 29 | 6 | 23 |
| Bartın | 5 | 2 | 3 |
| Batman | 12 | 8 | 4 |
| Bayburt | 5 | 5 | 0 |
| Bilecik | 20 | 12 | 8 |
| Bingöl | 13 | 6 | 7 |
| Bitlis | 12 | 11 | 1 |
| Bolu | 41 | 18 | 23 |
| Burdur | 21 | 14 | 7 |
| Bursa | 111 | 92 | 19 |
| Denizli | 46 | 40 | 6 |
| Diyarbakır | 14 | 10 | 4 |
| Düzce | 48 | 29 | 19 |
| Edirne | 32 | 5 | 27 |
| Elazığ | 19 | 10 | 9 |
| Erzincan | 7 | 3 | 4 |
| Erzurum | 18 | 16 | 2 |
| Eskişehir | 59 | 46 | 13 |
| Gaziantep | 28 | 17 | 11 |
| Giresun | 57 | 29 | 28 |
| Gümüşhane | 8 | 1 | 7 |
| Hakkâri | 9 | 7 | 2 |
| Hatay | 8 | 3 | 5 |
| Isparta | 84 | 55 | 29 |
| Iğdır | 5 | 4 | 1 |
| Kahramanmaraş | 33 | 20 | 13 |
| Karabük | 6 | 5 | 1 |
| Karaman | 18 | 2 | 16 |
| Kars | 34 | 13 | 21 |
| Kastamonu | 15 | 3 | 12 |
| Kayseri | 27 | 12 | 15 |
| Kilis | 23 | 6 | 17 |
| Kocaeli | 83 | 25 | 58 |
| Konya | 22 | 12 | 10 |
| Kütahya | 33 | 13 | 20 |
| Kırklareli | 31 | 8 | 23 |
| Kırıkkale | 10 | 8 | 2 |
| Kırşehir | 18 | 16 | 2 |
| Malatya | 43 | 26 | 17 |
| Manisa | 16 | 8 | 8 |
| Mardin | 26 | 19 | 7 |
| Mersin | 34 | 29 | 5 |
| Muğla | 54 | 18 | 36 |
| Muş | 20 | 17 | 3 |
| Nevşehir | 8 | 6 | 2 |
| Niğde | 29 | 29 | 0 |
| Ordu | 65 | 30 | 35 |
| Osmaniye | 7 | 2 | 5 |
| Rize | 29 | 11 | 18 |
| Sakarya | 53 | 15 | 38 |
| Samsun | 28 | 14 | 14 |
| Siirt | 7 | 6 | 1 |
| Sinop | 25 | 17 | 8 |
| Sivas | 62 | 41 | 21 |
| Tekirdağ | 59 | 39 | 20 |
| Tokat | 25 | 22 | 3 |
| Trabzon | 21 | 8 | 13 |
| Tunceli | 39 | 21 | 18 |
| Uşak | 8 | 4 | 4 |
| Van | 33 | 17 | 16 |
| Yalova | 7 | 4 | 3 |
| Yozgat | 62 | 56 | 6 |
| Zonguldak | 17 | 6 | 11 |
| Çanakkale | 16 | 7 | 9 |
| Çankırı | 17 | 15 | 2 |
| Çorum | 18 | 12 | 6 |
| İstanbul | 39 | 17 | 22 |
| İzmir | 43 | 17 | 26 |
| Şanlıurfa | 46 | 10 | 36 |
| Şırnak | 20 | 11 | 9 |

İki örnek: kultur-9d29d0b52a916b99 (Tiralizade Hasan Bey Konağı), kultur-b43ee2fa23357867 (Piraziz Şeyh İdris Camii ve Türbesi) boş bırakıldı. Adres Piraziz, saklı koordinatlar farklı ilçeye düşüyor. [Kaymakamlık kaynağı](https://www.piraziz.gov.tr/tiralizade-hasan-bey-konagi).

Mevcut main üzerinde district çalışması öncesi bağımsız güvenlik testlerinde sabit 15.780 link sayısı beklenirken 15.777 bulundu; bu adayın yaptığı değişiklik değildir. Kaynak link alanlarının birebir korunduğu veri karşılaştırması başarılı.
