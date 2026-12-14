"""Task 6 - REPORT.md and DECISIONS.md with this ID's own numbers."""
from pathlib import Path

import pandas as pd

from common import RUNS


def md(df: pd.DataFrame, index: bool = False, digits: int = 2) -> str:
    if index:
        df = df.reset_index()
    cols = [str(c) for c in df.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in df.itertuples(index=False):
        out.append("| " + " | ".join(f"{v:,.{digits}f}" if isinstance(v, float) else str(v) for v in r) + " |")
    return "\n".join(out)


def n(x) -> str:
    return f"{x:,}".replace(",", " ")


def money(x) -> str:
    return f"{x:,.2f}".replace(",", " ")


def write_all(root: Path, d: dict):
    (root / "REPORT.md").write_text(build_report(d), encoding="utf-8")
    (root / "DECISIONS.md").write_text(build_decisions(d), encoding="utf-8")


def build_report(d: dict) -> str:
    sid, f, s, fm, tw = d["sid"], d["file"], d["stream"], d["formats"], d["three"]
    st = s["stats"]
    total = sum(s["totals"].values())
    pivot = pd.Series(s["totals"]).unstack().round(2)
    pivot.index.name = "category"
    ft = fm["table"].set_index("format")
    csv_mb, zstd_mb, snappy_mb = ft.loc["CSV", "size_mb"], ft.loc["Parquet (zstd)", "size_mb"], ft.loc["Parquet (snappy)", "size_mb"]
    json_mb = ft.loc["JSON Lines", "size_mb"]
    best_read = ft["read_amount_s"].idxmin()
    t3 = tw["table"].set_index("method")
    return f"""# Həftə 1 — Mühit, formatlar və böyük fayllar (ID {sid})

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: {sid})

Data: `python gen_w1.py {sid}` → `sales_{sid}.csv`. Bütün rəqəmlər `python run_all.py {sid}` ilə yenidən alınır; data repoya yüklənmir.

## Data

**{n(f['rows'])} sətir** (başlıqsız), **{f['mb']:.2f} MB**. Kateqoriyalar: {", ".join(f'`{c}`' for c in f['categories'])}. Mağazalar: {", ".join(f'`{x}`' for x in f['stores'])}.

## Generatorla emal (pandas-sız)

`src/stream_agg.py`: `csv.reader` üzərində generator funksiyası faylı sətir-sətir oxuyur.
- **{n(st['comma'])} sətrin** məbləği ədədə çevrilmədi (`float()` xəta verdi). Səbəb: onluq ayırıcı nöqtə yox, vergüldür (`{"`, `".join(st['comma_examples'])}`); CSV-də belə dəyər dırnaq içində saxlanılıb. Vergül nöqtəyə çevrilərək düzəldildi; başqa səbəbdən çevrilməyən sətir: {n(st['bad'])}.
- Maksimum yaddaş (`tracemalloc`): **{s['peak_mb']:.2f} MB** — fayl {f['mb']:.0f} MB olsa da, eyni anda yalnız bir sətir yaddaşdadır. Müddət: {s['seconds']:.2f} s.

Kateqoriya × mağaza üzrə ümumi məbləğ:

{md(pivot, index=True)}

Ümumi: **{money(total)}**.

## Formatlar ({RUNS} ölçmənin ortası, saniyə)

{md(fm['table'], digits=3)}

CSV sətri orijinal faylın ölçüsünü, yazma müddəti isə təmizlənmiş datanın yenidən CSV-yə yazılmasını göstərir.

## Üç üsul

{md(tw['table'], digits=3)}

Üç nəticə {"**eynidir**" if tw['equal_rounded'] else "**fərqlidir**"}: bütün {len(tw['comparison'])} kateqoriya × mağaza cütü üçün ən böyük fərq {tw['max_diff']:.2e}-dir. Bu, float toplamanın ardıcıllığından gələn yuvarlaqlaşdırma xətasıdır (Python bir-bir, pandas parça-parça, DuckDB paralel toplayır); 2 onluq rəqəmə yuvarlaqlaşdırdıqda fərq yoxdur.
`tracemalloc` yalnız Python yaddaşını görür; DuckDB C++-da işlədiyi üçün onun üçün prosesin RSS artımı da ölçülüb.

## Nəticələr

**(a) Ən səmərəli format:** Parquet (zstd). Ölçü {zstd_mb} MB — CSV-dən ({csv_mb} MB) {csv_mb / zstd_mb:.1f} dəfə, snappy-dən ({snappy_mb} MB) {snappy_mb / zstd_mb:.1f} dəfə kiçik. Yalnız `amount` oxumaq {ft.loc['Parquet (zstd)', 'read_amount_s']} s çəkir, CSV-də {ft.loc['CSV', 'read_amount_s']} s, JSON Lines-da {ft.loc['JSON Lines', 'read_amount_s']} s. Ən sürətli sütun oxunuşu: {best_read}. Snappy bir az daha sürətli sıxışdırır, amma bu datada zstd həm kiçik, həm də oxunuşda geri qalmır.

**(b) Vergüllü `store` dəyəri:** `Bakı, Nərimanov` CSV-də `"Bakı, Nərimanov"` kimi dırnaq içində yazılıb. `csv.writer` ayırıcı simvolu olan sahəni avtomatik dırnağa alır, `csv.reader` və pandas dırnaq içindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür. `line.split(",")` istifadə etsəydim, bu mağazanın hər sətri 6 sütuna bölünərdi.

**(c) Ədədə çevrilməyən sətirlər:** {n(st['comma'])} sətir ({st['comma'] / f['rows'] * 100:.2f}%) vergülü nöqtəyə çevirməklə saxlanıldı. Onların cəmi {money(st['comma_sum'])}, yəni ümumi məbləğin {st['comma_sum'] / total * 100:.2f}%-i. Atsaydım, hər kateqoriya × mağaza cəmi təxminən bu qədər az çıxardı; pandas-ın `float` çevirməsi isə bu sətirlərdə xəta verərdi.

## Maraqlı sual: niyə JSON böyük, Parquet kiçikdir?

JSON Lines hər sətirdə sütun adlarını təkrar yazır (`"category":`, `"store":` ...), ona görə {json_mb} MB-dır — CSV-dən {json_mb / csv_mb:.1f} dəfə böyük. Parquet sütun-sütun saxlayır: bir sütunda cəmi {len(f['categories'])} kateqoriya və {len(f['stores'])} mağaza təkrarlanır, onlar lüğət (dictionary) kodlaşdırması ilə bir neçə bitə sıxılır, üstəlik bütün sütun zstd ilə sıxışdırılır.

## Sınadığım məsləhətlər

- **`wc -l`, `head -5`, `du -h`:** faylı açmadan {n(f['lines'])} sətir (başlıq daxil) və {f['mb']:.1f} MB olduğunu, vergüllü mağazanın dırnaqda olduğunu gördüm.
- **Parquet metadata:** `pyarrow.parquet.ParquetFile(...).metadata` — {fm['parquet_row_groups']} row group; `amount` sütununun min/max statistikası {fm['parquet_amount_min']} / {fm['parquet_amount_max']}. Bu statistika filtr olanda lazımsız row group-ları oxumamağa imkan verir.
- **DuckDB `DESCRIBE`:** DuckDB `amount`-u `{d['duckdb_amount_type']}` təxmin etdi, pandas isə `{d['pandas_amount_type']}`: vergüllü dəyərlərə görə hər ikisi sütunu ədəd kimi tanımadı.
"""


def build_decisions(d: dict) -> str:
    sid, f, s, fm, tw = d["sid"], d["file"], d["stream"], d["formats"], d["three"]
    st = s["stats"]
    total = sum(s["totals"].values())
    ft = fm["table"].set_index("format")
    return f"""# Qərar jurnalı (ID {sid})

**Ad, soyad:** Nihat Garibli · **Qrup:** M656a4 · **Tələbə ID:** AT00372103 (generatora verilən ədəd: {sid})

## 1. Vergüllü məbləğlər: düzəltmək, atmaq yox
- **Qərar:** `12,34` → `12.34`; {n(st['comma'])} sətir saxlanıldı.
- **Rədd edilən alternativ:** bu sətirləri atmaq.
- **Səbəb:** dəyər düzgündür, sadəcə yazılış formatı fərqlidir. Atsaydım, {money(st['comma_sum'])} ({st['comma_sum'] / total * 100:.2f}%) itərdi.

## 2. `csv.reader`, `split(",")` yox
- **Qərar:** generator `csv.reader` üzərində qurulub.
- **Rədd edilən alternativ:** `line.split(",")`.
- **Səbəb:** `"Bakı, Nərimanov"` və `"4,61"` kimi dırnaqlı sahələr vergül saxlayır; `split` onları iki sütuna bölər və sətir 6 sütunlu olardı.

## 3. Saxlama formatı: Parquet (zstd)
- **Qərar:** emal üçün Parquet zstd.
- **Rədd edilən alternativlər:** JSON Lines ({ft.loc['JSON Lines', 'size_mb']} MB, ən yavaş oxunuş) və Parquet snappy ({ft.loc['Parquet (snappy)', 'size_mb']} MB).
- **Səbəb:** zstd {ft.loc['Parquet (zstd)', 'size_mb']} MB ilə ən kiçikdir, yalnız `amount` oxunuşu {ft.loc['Parquet (zstd)', 'read_amount_s']} s-dir; snappy-nin yazma üstünlüyü bu ölçüdə hiss olunmur.

## 4. pandas üçün `chunksize = 100 000`
- **Qərar:** fayl {f['rows'] // 100_000 + 1} parçada oxunur.
- **Rədd edilən alternativ:** bütün faylı bir dəfəyə oxumaq.
- **Səbəb:** yaddaş parça ölçüsü ilə məhdudlaşır (tracemalloc piki {tw['table'].set_index('method').loc['pandas chunksize', 'tracemalloc_peak_mb']} MB), parça sayı isə az olduğu üçün əlavə vaxt kiçikdir.

## 5. Nəticələrin müqayisəsi: 2 onluq rəqəmlə
- **Qərar:** üç üsulun nəticəsi 2 onluq rəqəmə yuvarlaqlaşdırılıb müqayisə olunur.
- **Rədd edilən alternativ:** float-ları birbaşa `==` ilə müqayisə etmək.
- **Səbəb:** toplama ardıcıllığı fərqli olduğu üçün cəmlər {tw['max_diff']:.2e} qədər fərqlənir; pul məbləği üçün 2 onluq rəqəm kifayətdir.
"""
