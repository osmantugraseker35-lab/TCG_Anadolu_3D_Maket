[English](#english) · [Türkçe](#turkce)

![ön çapraz](render_on_capraz.png)

![sancak](render_yan.png)
![iskele](render_iskele.png)
![üst](render_ust.png)
![ada](render_yakin_ada.png)
![pruva](render_yakin_pruva.png)
![kıç](render_yakin_kic.png)
![borda](render_yakin_borda.png)

![parçalar](render_parcalar.png)
![kesit](render_montaj.png)
![stand kesiti](render_montaj_stand.png)
![stand](render_stand.png)

<a id="english"></a>

# TCG Anadolu (L-400), 1:1000 3D-printable model

> **Before printing** · [Current per-part settings and 3MF files](BASKI.md). If the orientation, support or brim advice below differs, use the current table.

> **Warning:** This is a personal, fan-made model project. It is not connected with the Naval Forces, SSB, the shipyard or any other organisation.
> It is not an exact copy of the real ship. Do not use it as technical data or reference.

A 3D-printable waterline model of TCG Anadolu. Exterior only.
The ship joined the Naval Forces on 10 April 2023
([Naval News](https://www.navalnews.com/naval-news/2023/04/turkish-navy-welcomes-its-new-flagship-tcg-anadolu/),
[Wikipedia](https://en.wikipedia.org/wiki/TCG_Anadolu)).

## Size (1:1000)

| | Real | Model |
|---|---|---|
| Length | 232 m | 232 mm |
| Beam | 32 m | 32 mm |
| Waterline to mast tip | not published | 52 mm |

Stand 172 × 46 mm; total height with the stand is about 59 mm.
Length and beam are [Wikipedia](https://en.wikipedia.org/wiki/TCG_Anadolu) values and could not be confirmed from an official source.
Flight deck height and the positions of island, mast and markings were derived from photos by perspective calculation; expect errors of a metre or two.

## Details

- Ski-jump ramp on the port side of the bow, lower foredeck to starboard, close-in weapon turret and stem platform
- On the flight deck runway lines, yellow dashed centre line, landing lines and numbers 1-6, orange dashed lift outlines, the dark rectangle aft
- Island to starboard: bridge windows, two-row glazed flight control cab overhanging to port, two funnel houses with two thick exhaust pipes each, two domes, middle mast, 3-4-5 stripes, "ROTOR DÖNERKEN DİKKAT" (caution, rotors turning) lettering (colour files only)
- On the forward tower a flat-topped search radar on a cylinder; aft, the main mast with platforms, a thin pole and a small disc on top
- Deck crane and jib rest
- Deep dark boat and platform openings on the sides with boats and equipment inside, large hatch lines, louvres, scuttles, anchor recesses, deck edge net frames
- At the stern a ribbed well deck door with a platform above, mooring deck, corner houses, the deep recess between them, bollards
- L400 at bow and stern on both sides

## Parts

| File | Part | Print orientation | Size (mm) | Suggested colour |
|---|---|---|---|---|
| `1_govde_bas.stl` | forward half of the hull, including crane and bow tower | waterline on the bed | 107.5 × 32 × 31.2 | grey, deck dark grey |
| `2_govde_kic.stl` | aft half of the hull | waterline on the bed | 124.5 × 32 × 23.1 | grey, deck dark grey |
| `3_ada.stl` | island superstructure | deck face on the bed | 84 × 13 × 23.8 | grey, funnel pipe tips bronze |
| `4_radar_kulesi.stl` | forward radar tower | base on the bed | 7.5 × 9 × 11 | grey, antenna light grey |
| `5_ana_direk.stl` | main mast | base on the bed | 11 × 9.6 × 21.5 | grey |
| `6_ek_kamalari.stl` | two keys joining the two hull halves | lying down | 14 × 21 × 5 | any |
| `7_stand.stl` | stand | base on the bed | 172 × 46.4 × 11 | black, lettering white |

The hull halves fit flat on the A1 mini and Ender-3 V3 SE beds.

## Print settings

0.4 mm nozzle, 0.12 mm layers, 3 perimeters, 15% infill, supports on only for `4_radar_kulesi`, off for all other parts ([BASKI.md](BASKI.md)).
The radar tower and mast are small parts; use a brim and print slowly.
The crane jib bridges at most 5.5 mm between its rests. Socket ceilings and the ceilings of side openings and the stern recess also print as short bridges.
Deck lines are grooves 0.25 mm deep; paint the inside of the groove. The L400 lettering on the sides is raised 0.3 mm.
The side louvres are painted beige. The "ROTOR DÖNERKEN DİKKAT" lettering on the port face of the island is too small to print at 1:1000, so it is not in the STL, only in the colour OBJ/GLB and .blend files.
The model has not been test printed yet. If joints are tight, sand the pin edges lightly.

## Joints

Clearance is 0.13 mm on each side, socket mouths are chamfered.

| Connection | Pin | Prevents wrong fitting |
|---|---|---|
| island, forward pin | 6 × 3.6 mm, one corner chamfered | shape differs from the aft pin |
| island, aft pin | D section, diameter 4.4 mm | |
| radar tower | 3.2 × 3.2 mm, one corner chamfered | fits one way only |
| main mast | 4.8 × 2.8 mm, one corner chamfered | fits one way only |
| hull halves | 9 × 5 and 6 × 5 mm keys, top corners chamfered | widths differ |
| stand | 8 × 5 and 6 × 5 mm | the two pins differ |

## Assembly

1. Push the two keys into the slots on the joint face of `2_govde_kic`. The wide key goes to port, chamfered corners up.
2. Slide `1_govde_bas` onto the keys and glue.
3. Glue `3_ada` onto the two pins on the deck. The island covers the top of the joint and holds the two halves together.
4. Glue `4_radar_kulesi` onto the pin at the front end of the island and `5_ana_direk` onto the pin at the rear end.
5. Seat the ship on the two pins of the stand (do not glue).

The joint falls on landing line number 3.

## Uncertainties

- Deck modification for UAVs (roller system at the bow, arresting gear aft): one news report says it was "installed", another writes that it has not appeared yet. No such equipment can be made out on the ramp in Baykar photos from April 2025. This model does not have it.
- Deck layout and markings were taken from aerial photos dated 21 August 2023. They may have changed since. No straight top-down photo was found.
- The orange outline ahead of the island and the dark rectangle aft were interpreted as lifts; no source confirms it.
- The deck lines left on the port side of the island and the positions of numbers 4, 5 and 6 are approximate.
- The width of the island, the door and windows on its port face, and the positions of rooftop cabinets and antennas are approximate.
- Details on the aft mooring deck are simplified.
- The depth of the side openings and the boats and equipment inside are by eye from the photo; the boats are plain volumes.
- The underwater hull and bulbous bow are not in the waterline model.
- Only the forward starboard close-in weapon seen in the photo was made. Most other small weapons and sensors were not.
- There are no aircraft or helicopters on the deck.
- The number, diameter and position of exhaust pipes and the shape of the radar and mast top are by eye from the photo.
- Fine details (antennas, railings, nets) are thicker than true scale or not made.

## Folders

- `renksiz_STL/` print files
- `renkli_OBJ/`, `renkli_GLB/` colour models (`0_anadolu_tamami` and part by part, in assembled position)
- `anadolu.py`, `ortak.py`, `anadolu_blender.py` code that generates the model and images
- `anadolu.blend`, `render_*.png`

## Regenerating

```
python anadolu.py .
blender --background --factory-startup --python anadolu_blender.py -- .
```
Requirements: Python 3, `manifold3d`, `numpy`, Blender 4.2 or later. Lettering is made with Arial Bold; the code looks for the font at `C:\Windows\Fonts\arialbd.ttf`.

## Photo sources

The sources were viewed for appearance only; the files here contain no images or models from them.

- https://commons.wikimedia.org/wiki/Category:TCG_Anadolu_(L-400)
  - Turkish Navy amphibious assault ship TCG Anadolu (L400) (starboard).jpg
  - Turkish Navy amphibious assault ship TCG Anadolu (L400) steams in the Mediterranean Sea.jpg
  - TCG Anadolu (L-400) (3).jpg
  - TCG Anadolu starboard side.jpg
  - TCG Anadolu in İzmir 01.jpg, 02.jpg
  - USS Gerald R. Ford (CVN-78) and TCG Anadolu (L-400) in the Mediterranean Sea 21 August 2023.jpg
- https://commons.wikimedia.org/wiki/Category:Aboard_TCG_Anadolu_(L-400)
  - Ski-jump ramp of TCG Anadolu.jpg
  - Flight deck of the TCG Anadolu.jpg
  - A Phalanx CIWS and ASELSAN STOP on the fore-starboard side of TCG Anadolu.jpg
  - TCG Anadolu Kaptan Köşkü.jpg
- https://www.navalnews.com/naval-news/2025/04/bayraktar-tb3-ucav-completes-four-successful-autonomous-sorties-aboard-tcg-anadolu/
- For the UAV modification: https://aerospaceglobalnews.com/news/the-baykar-bayraktar-tb3-uav-has-successfully-operated-from-the-turkish-carrier-tcg-anadolu/ and https://www.twz.com/air/tb3-drone-lands-takes-off-from-turkeys-drone-carrier-amphibious-assault-ship

## License

Code is MIT (`LICENSE`), models, images and documents are CC BY 4.0 (`LICENSE-MODELS`).

---

<a id="turkce"></a>

# TCG Anadolu (L-400), 1:1000 3D baskı maketi

> **Baskı öncesi** · [Güncel parça ayarları ve 3MF dosyaları](BASKI.md). Aşağıdaki yön, destek veya kenarlık önerileri farklıysa güncel tabloyu kullanın.

> **Uyarı:** Kişisel, hayran yapımı bir maket çalışmasıdır. Deniz Kuvvetleri, SSB, tersane veya başka bir kurumla bağlantısı yoktur.
> Gerçek geminin birebir kopyası değildir. Teknik veri veya referans olarak kullanılmamalıdır.

TCG Anadolu'nun 3D yazıcıda basılabilir su hattı maketi. Yalnız dış görünüş vardır.
Gemi 10 Nisan 2023'te Deniz Kuvvetleri'ne katıldı
([Naval News](https://www.navalnews.com/naval-news/2023/04/turkish-navy-welcomes-its-new-flagship-tcg-anadolu/),
[Wikipedia](https://en.wikipedia.org/wiki/TCG_Anadolu)).

## Ölçüler (1:1000)

| | Gerçek | Maket |
|---|---|---|
| Boy | 232 m | 232 mm |
| En | 32 m | 32 mm |
| Su hattından direk ucuna | yayınlanmadı | 52 mm |

Stand 172 × 46 mm; standla birlikte toplam yükseklik yaklaşık 59 mm.
Boy ve en [Wikipedia](https://en.wikipedia.org/wiki/TCG_Anadolu) değerleridir, resmi bir kaynaktan teyit edilemedi.
Uçuş güvertesi yüksekliği, ada, direk ve işaretlerin yerleri fotoğraflardan perspektif hesabıyla çıkarıldı; bir iki metrelik hata beklenmelidir.

## Ayrıntılar

- Pruvada iskele tarafında ski-jump rampa, sancakta alçak ön güverte, yakın savunma topu kulesi ve bodoslama sahanlığı
- Uçuş güvertesinde pist çizgileri, sarı kesikli orta çizgi, iniş çizgileri ve 1-6 numaraları, turuncu kesikli asansör çerçeveleri, kıçtaki koyu dikdörtgen
- Sancakta ada: köprüüstü camları, iskeleye taşan iki sıra camlı uçuş kontrol kabini, iki baca evi ve ikişer kalın egzoz borusu, iki kubbe, orta direk, 3-4-5 şeritleri, "ROTOR DÖNERKEN DİKKAT" yazısı (yalnız renkli dosyalarda)
- Ön kulede silindir üstünde düz tepeli arama radarı, arkada tepesinde ince direk ve küçük disk olan platformlu ana direk
- Güverte vinci ve bom dayanağı
- Bordada içinde bot ve donanım olan derin, koyu bot ve platform açıklıkları, büyük kapak çizgileri, panjurlar, lumbarlar, çapa yuvaları, güverte kenarı ağ çerçeveleri
- Kıçta kaburgalı havuz kapağı ve üstünde sahanlık, bağlama güvertesi, köşe evleri, aradaki derin girinti, babalar
- Başta ve kıçta iki yanda L400

## Parçalar

| Dosya | Parça | Baskı yönü | Boyut (mm) | Renk önerisi |
|---|---|---|---|---|
| `1_govde_bas.stl` | gövdenin baş yarısı, vinç ve pruva kulesi dahil | su hattı tablada | 107,5 × 32 × 31,2 | gri, güverte koyu gri |
| `2_govde_kic.stl` | gövdenin kıç yarısı | su hattı tablada | 124,5 × 32 × 23,1 | gri, güverte koyu gri |
| `3_ada.stl` | ada üst yapısı | güverte yüzü tablada | 84 × 13 × 23,8 | gri, baca borularının uçları bronz |
| `4_radar_kulesi.stl` | ön radar kulesi | tabanı tablada | 7,5 × 9 × 11 | gri, anten açık gri |
| `5_ana_direk.stl` | ana direk | tabanı tablada | 11 × 9,6 × 21,5 | gri |
| `6_ek_kamalari.stl` | iki gövde yarısını birleştiren iki kama | yatık | 14 × 21 × 5 | herhangi |
| `7_stand.stl` | stand | tabanı tablada | 172 × 46,4 × 11 | siyah, yazı beyaz |

Gövde yarıları A1 mini ve Ender-3 V3 SE tablasına düz olarak sığar.

## Baskı ayarı

0,4 mm uç, 0,12 mm katman, 3 çevre, %15 dolgu, destek yalnız `4_radar_kulesi` için açık, diğer parçalarda kapalı ([BASKI.md](BASKI.md)).
Radar kulesi ve direk küçük parçalardır; kenar (brim) kullanın ve yavaş basın.
Vinç bomu dayanaklar arasında en çok 5,5 mm köprü yapar. Soket tavanları, borda açıklıklarının ve kıç girintisinin tavanları da kısa köprü olarak basılır.
Güverte çizgileri 0,25 mm derinliğinde yivdir; yivin içini boyayın. Bordadaki L400 yazıları 0,3 mm kabartmadır.
Borda panjurları bej boyanır. Adanın iskele yüzündeki "ROTOR DÖNERKEN DİKKAT" yazısı 1:1000 ölçekte basılamayacak kadar küçük olduğu için STL'de yoktur, yalnız renkli OBJ/GLB ve .blend dosyalarındadır.
Maket henüz basılarak denenmedi. Geçmeler sıkı gelirse pim kenarlarını hafifçe zımparalayın.

## Geçmeler

Boşluk her yanda 0,13 mm, yuva ağızları pahlıdır.

| Bağlantı | Pim | Yanlış takmayı önleyen |
|---|---|---|
| ada, baş pim | 6 × 3,6 mm, bir köşesi pahlı | kıç pimden farklı biçim |
| ada, kıç pim | D kesitli, çap 4,4 mm | |
| radar kulesi | 3,2 × 3,2 mm, bir köşesi pahlı | tek yönde oturur |
| ana direk | 4,8 × 2,8 mm, bir köşesi pahlı | tek yönde oturur |
| gövde yarıları | 9 × 5 ve 6 × 5 mm kama, üst köşeleri pahlı | genişlikleri farklı |
| stand | 8 × 5 ve 6 × 5 mm | iki pim farklı |

## Montaj

1. İki kamayı `2_govde_kic` ek yüzündeki yuvalara sokun. Geniş kama iskele tarafına, pahlı köşeler yukarı gelir.
2. `1_govde_bas`'ı kamaların üzerine sürün ve yapıştırın.
3. `3_ada`'yı güvertedeki iki pime yapıştırın. Ada ek yerinin üstünü kapatır ve iki yarıyı birlikte tutar.
4. `4_radar_kulesi`'ni adanın ön ucundaki pime, `5_ana_direk`'i arka ucundaki pime yapıştırın.
5. Gemiyi standdaki iki pime oturtun (yapıştırmayın).

Ek yeri 3 numaralı iniş çizgisine denk gelir.

## Emin olunmayanlar

- İHA için güverte tadilatı (baştaki makaralı sistem, kıçta yakalama tertibatı): bir haber "takıldı" diyor, bir başkası henüz görünmediğini yazıyor. Nisan 2025 tarihli Baykar fotoğraflarında rampada böyle bir donanım seçilmiyor. Bu makette yoktur.
- Güverte düzeni ve işaretler 21 Ağustos 2023 tarihli hava fotoğraflarından alındı. Sonradan değişmiş olabilir. Tam tepeden fotoğraf bulunamadı.
- Ada önündeki turuncu çerçeve ile kıçtaki koyu dikdörtgen asansör olarak yorumlandı; hiçbir kaynaktan doğrulanmadı.
- Adanın iskelesinde kalan güvertedeki çizgiler ve 4, 5, 6 numaralarının yerleri yaklaşıktır.
- Adanın genişliği, iskele yüzündeki kapı ve pencereler, çatı üstü dolap ve antenlerin yerleri yaklaşıktır.
- Kıç bağlama güvertesindeki ayrıntılar sadeleştirildi.
- Borda açıklıklarının derinliği ve içlerindeki bot ile donanım fotoğraftan göz kararıdır; botlar düz kütledir.
- Su altı gövdesi ve yumrubaş su hattı modelinde yoktur.
- Yalnız fotoğrafta görülen baş sancak yakın savunma topu yapıldı. Diğer küçük silah ve sensörlerin çoğu yapılmadı.
- Güvertede uçak ve helikopter yoktur.
- Egzoz borularının sayısı, çapı ve yeri ile radar ve direk tepesinin biçimi fotoğraftan göz kararıdır.
- İnce ayrıntılar (antenler, korkuluk, ağlar) gerçek orandan kalındır veya yapılmamıştır.

## Klasörler

- `renksiz_STL/` baskı dosyaları
- `renkli_OBJ/`, `renkli_GLB/` renkli modeller (`0_anadolu_tamami` ve parça parça, montaj konumunda)
- `anadolu.py`, `ortak.py`, `anadolu_blender.py` modeli ve görselleri üreten kodlar
- `anadolu.blend`, `render_*.png`

## Yeniden üretme

```
python anadolu.py .
blender --background --factory-startup --python anadolu_blender.py -- .
```
Gereken: Python 3, `manifold3d`, `numpy`, Blender 4.2 veya üstü. Yazılar Arial Bold ile üretilir; kod yazı tipini `C:\Windows\Fonts\arialbd.ttf` yolunda arar.

## Fotoğraf kaynakları

Yalnız görünüş için bakıldı; buradaki dosyalarda bu kaynaklara ait görsel veya model yoktur.

- https://commons.wikimedia.org/wiki/Category:TCG_Anadolu_(L-400)
  - Turkish Navy amphibious assault ship TCG Anadolu (L400) (starboard).jpg
  - Turkish Navy amphibious assault ship TCG Anadolu (L400) steams in the Mediterranean Sea.jpg
  - TCG Anadolu (L-400) (3).jpg
  - TCG Anadolu starboard side.jpg
  - TCG Anadolu in İzmir 01.jpg, 02.jpg
  - USS Gerald R. Ford (CVN-78) and TCG Anadolu (L-400) in the Mediterranean Sea 21 August 2023.jpg
- https://commons.wikimedia.org/wiki/Category:Aboard_TCG_Anadolu_(L-400)
  - Ski-jump ramp of TCG Anadolu.jpg
  - Flight deck of the TCG Anadolu.jpg
  - A Phalanx CIWS and ASELSAN STOP on the fore-starboard side of TCG Anadolu.jpg
  - TCG Anadolu Kaptan Köşkü.jpg
- https://www.navalnews.com/naval-news/2025/04/bayraktar-tb3-ucav-completes-four-successful-autonomous-sorties-aboard-tcg-anadolu/
- İHA tadilatı için: https://aerospaceglobalnews.com/news/the-baykar-bayraktar-tb3-uav-has-successfully-operated-from-the-turkish-carrier-tcg-anadolu/ ve https://www.twz.com/air/tb3-drone-lands-takes-off-from-turkeys-drone-carrier-amphibious-assault-ship

## Lisans

Kod MIT (`LICENSE`), modeller, görseller ve belgeler CC BY 4.0 (`LICENSE-MODELS`).
