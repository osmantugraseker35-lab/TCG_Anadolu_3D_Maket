# FDM baskı ayarları

Her satırdan bir dosya biçimi seçin. PrusaSlicer için 3MF dosyasını açın ve nesne ayarlarını tablodan kontrol edin. STL kullanıyorsanız ayarları elle girin. Adetler ve montaj sırası için [README](README.md) dosyasına bakın.

Deneme profili PrusaSlicer 2.9.8, 0,4 mm uç, ilk katman dahil 0,12 mm katman, %100 ölçek, 3 duvar, 5 alt ve üst katman, %15 dolgu. Her dosya 180 × 180 × 180 mm hacimde ayrı dilimlendi. Destek açık olanlarda eşik 35°, üst temas mesafesi 0,2 mm. Kenarlık değerleri mm cinsindendir.

| STL | 3MF | Kenarlık | Destek | Duvar | Düzenleme |
|---|---|---:|---|---|---|
| [1_govde_bas](renksiz_STL/1_govde_bas.stl) | [3MF](PrusaSlicer/1_govde_bas.3mf) | 0 | Kapalı | Arachne | Bağlantı, İnce detay |
| [2_govde_kic](renksiz_STL/2_govde_kic.stl) | [3MF](PrusaSlicer/2_govde_kic.3mf) | 0 | Kapalı | Arachne | Bağlantı, İnce detay |
| [3_ada](renksiz_STL/3_ada.stl) | [3MF](PrusaSlicer/3_ada.3mf) | 5 | Kapalı | Arachne | İnce detay |
| [4_radar_kulesi](renksiz_STL/4_radar_kulesi.stl) | [3MF](PrusaSlicer/4_radar_kulesi.3mf) | 5 | Açık | Arachne | — |
| [5_ana_direk](renksiz_STL/5_ana_direk.stl) | [3MF](PrusaSlicer/5_ana_direk.3mf) | 5 | Kapalı | Arachne | İnce detay |
| [6_ek_kamalari](renksiz_STL/6_ek_kamalari.stl) | [3MF](PrusaSlicer/6_ek_kamalari.3mf) | 5 | Kapalı | Arachne | — |
| [7_stand](renksiz_STL/7_stand.stl) | [3MF](PrusaSlicer/7_stand.3mf) | 0 | Kapalı | Arachne | — |

Kendi yazıcı ve filament profilinizi seçin. Tablaya ortalayıp önizlemede ilk katmanı, destekleri ve geçmeleri kontrol edin. Fiziksel baskı ve montaj denenmedi. Önce küçük bir geçme çifti basın.

Bu ayarlar depodaki hazır baskı dosyaları için geçerlidir. Kaynak betikleri yeniden çalıştırmak STL düzeltmelerini geri alabilir.
