# Qərar jurnalı (ID 372103)

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: 372103)

## 1. Vergüllü məbləğlər: düzəltmək, atmaq yox
- **Qərar:** `12,34` → `12.34`; 3 200 sətir saxlanıldı.
- **Rədd edilən alternativ:** bu sətirləri atmaq.
- **Səbəb:** dəyər düzgündür, sadəcə yazılış formatı fərqlidir. Atsaydım, 107 765.40 (0.30%) itərdi.

## 2. `csv.reader`, `split(",")` yox
- **Qərar:** generator `csv.reader` üzərində qurulub.
- **Rədd edilən alternativ:** `line.split(",")`.
- **Səbəb:** `"Bakı, Nərimanov"` və `"4,61"` kimi dırnaqlı sahələr vergül saxlayır; `split` onları iki sütuna bölər və sətir 6 sütunlu olardı.

## 3. Saxlama formatı: Parquet (zstd)
- **Qərar:** emal üçün Parquet zstd.
- **Rədd edilən alternativlər:** JSON Lines (96.39 MB, ən yavaş oxunuş) və Parquet snappy (8.38 MB).
- **Səbəb:** zstd 5.19 MB ilə ən kiçikdir, yalnız `amount` oxunuşu 0.009 s-dir; snappy-nin yazma üstünlüyü bu ölçüdə hiss olunmur.

## 4. pandas üçün `chunksize = 100 000`
- **Qərar:** fayl 11 parçada oxunur.
- **Rədd edilən alternativ:** bütün faylı bir dəfəyə oxumaq.
- **Səbəb:** yaddaş parça ölçüsü ilə məhdudlaşır (tracemalloc piki 7.89 MB), parça sayı isə az olduğu üçün əlavə vaxt kiçikdir.

## 5. Nəticələrin müqayisəsi: 2 onluq rəqəmlə
- **Qərar:** üç üsulun nəticəsi 2 onluq rəqəmə yuvarlaqlaşdırılıb müqayisə olunur.
- **Rədd edilən alternativ:** float-ları birbaşa `==` ilə müqayisə etmək.
- **Səbəb:** toplama ardıcıllığı fərqli olduğu üçün cəmlər 2.12e-08 qədər fərqlənir; pul məbləği üçün 2 onluq rəqəm kifayətdir.
