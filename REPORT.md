# Həftə 1 — Mühit, formatlar və böyük fayllar (ID 372103)

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: 372103)

Data: `python gen_w1.py 372103` → `sales_372103.csv`. Bütün rəqəmlər `python run_all.py 372103` ilə yenidən alınır; data repoya yüklənmir.

## Data

**1 083 657 sətir** (başlıqsız), **45.23 MB**. Kateqoriyalar: `aptek`, `elektronika`, `geyim`, `idman`, `kosmetika`, `ərzaq`. Mağazalar: `Bakı, Nərimanov`, `Gəncə`, `Sumqayıt`, `Şəki`.

## Generatorla emal (pandas-sız)

`src/stream_agg.py`: `csv.reader` üzərində generator funksiyası faylı sətir-sətir oxuyur.
- **3 200 sətrin** məbləği ədədə çevrilmədi (`float()` xəta verdi). Səbəb: onluq ayırıcı nöqtə yox, vergüldür (`27,85`, `26,82`, `4,64`); CSV-də belə dəyər dırnaq içində saxlanılıb. Vergül nöqtəyə çevrilərək düzəldildi; başqa səbəbdən çevrilməyən sətir: 0.
- Maksimum yaddaş (`tracemalloc`): **0.19 MB** — fayl 45 MB olsa da, eyni anda yalnız bir sətir yaddaşdadır. Müddət: 4.15 s.

Kateqoriya × mağaza üzrə ümumi məbləğ:

| category | Bakı, Nərimanov | Gəncə | Sumqayıt | Şəki |
|---|---|---|---|---|
| aptek | 1,495,491.16 | 1,508,896.08 | 1,497,311.47 | 1,504,930.51 |
| elektronika | 1,507,375.56 | 1,481,431.98 | 1,493,039.36 | 1,469,237.00 |
| geyim | 1,497,430.94 | 1,471,012.72 | 1,474,143.53 | 1,480,314.44 |
| idman | 1,509,827.11 | 1,519,149.34 | 1,487,465.89 | 1,494,969.97 |
| kosmetika | 1,485,035.86 | 1,514,455.68 | 1,506,644.87 | 1,506,643.15 |
| ərzaq | 1,485,074.15 | 1,490,932.75 | 1,490,690.76 | 1,500,094.67 |

Ümumi: **35 871 598.95**.

## Formatlar (3 ölçmənin ortası, saniyə)

| format | size_mb | write_s | read_full_s | read_amount_s |
|---|---|---|---|---|
| CSV | 45.230 | 1.037 | 0.154 | 0.150 |
| JSON Lines | 96.390 | 1.290 | 2.699 | 2.679 |
| Parquet (snappy) | 8.380 | 0.219 | 0.042 | 0.009 |
| Parquet (zstd) | 5.190 | 0.229 | 0.036 | 0.009 |

CSV sətri orijinal faylın ölçüsünü, yazma müddəti isə təmizlənmiş datanın yenidən CSV-yə yazılmasını göstərir.

## Üç üsul

| method | time_s | tracemalloc_peak_mb | rss_growth_mb |
|---|---|---|---|
| Python generator | 4.113 | 0.190 | 0.100 |
| pandas chunksize | 1.603 | 7.890 | 13.300 |
| DuckDB | 0.127 | 0.010 | 76.800 |

Üç nəticə **eynidir**: bütün 24 kateqoriya × mağaza cütü üçün ən böyük fərq 2.12e-08-dir. Bu, float toplamanın ardıcıllığından gələn yuvarlaqlaşdırma xətasıdır (Python bir-bir, pandas parça-parça, DuckDB paralel toplayır); 2 onluq rəqəmə yuvarlaqlaşdırdıqda fərq yoxdur.
`tracemalloc` yalnız Python yaddaşını görür; DuckDB C++-da işlədiyi üçün onun üçün prosesin RSS artımı da ölçülüb.

## Nəticələr

**(a) Ən səmərəli format:** Parquet (zstd). Ölçü 5.19 MB — CSV-dən (45.23 MB) 8.7 dəfə, snappy-dən (8.38 MB) 1.6 dəfə kiçik. Yalnız `amount` oxumaq 0.009 s çəkir, CSV-də 0.15 s, JSON Lines-da 2.679 s. Ən sürətli sütun oxunuşu: Parquet (snappy). Snappy bir az daha sürətli sıxışdırır, amma bu datada zstd həm kiçik, həm də oxunuşda geri qalmır.

**(b) Vergüllü `store` dəyəri:** `Bakı, Nərimanov` CSV-də `"Bakı, Nərimanov"` kimi dırnaq içində yazılıb. `csv.writer` ayırıcı simvolu olan sahəni avtomatik dırnağa alır, `csv.reader` və pandas dırnaq içindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür. `line.split(",")` istifadə etsəydim, bu mağazanın hər sətri 6 sütuna bölünərdi.

**(c) Ədədə çevrilməyən sətirlər:** 3 200 sətir (0.30%) vergülü nöqtəyə çevirməklə saxlanıldı. Onların cəmi 107 765.40, yəni ümumi məbləğin 0.30%-i. Atsaydım, hər kateqoriya × mağaza cəmi təxminən bu qədər az çıxardı; pandas-ın `float` çevirməsi isə bu sətirlərdə xəta verərdi.

## Maraqlı sual: niyə JSON böyük, Parquet kiçikdir?

JSON Lines hər sətirdə sütun adlarını təkrar yazır (`"category":`, `"store":` ...), ona görə 96.39 MB-dır — CSV-dən 2.1 dəfə böyük. Parquet sütun-sütun saxlayır: bir sütunda cəmi 6 kateqoriya və 4 mağaza təkrarlanır, onlar lüğət (dictionary) kodlaşdırması ilə bir neçə bitə sıxılır, üstəlik bütün sütun zstd ilə sıxışdırılır.

## Sınadığım məsləhətlər

- **`wc -l`, `head -5`, `du -h`:** faylı açmadan 1 083 658 sətir (başlıq daxil) və 45.2 MB olduğunu, vergüllü mağazanın dırnaqda olduğunu gördüm.
- **Parquet metadata:** `pyarrow.parquet.ParquetFile(...).metadata` — 2 row group; `amount` sütununun min/max statistikası 0.19 / 3068.15. Bu statistika filtr olanda lazımsız row group-ları oxumamağa imkan verir.
- **DuckDB `DESCRIBE`:** DuckDB `amount`-u `VARCHAR` təxmin etdi, pandas isə `str`: vergüllü dəyərlərə görə hər ikisi sütunu ədəd kimi tanımadı.
