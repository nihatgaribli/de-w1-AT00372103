# Süni intellektdən istifadə

Bu işdə **Claude** (Anthropic, Claude Code) köməkçi kimi istifadə olunub.

**Harada və necə:**
- `src/` qovluğundakı kodun ilkin variantı (generator funksiyası, format çevirmələri və ölçmələr, pandas/DuckDB üsulları) və `REPORT.md` / `DECISIONS.md` şablonları Claude ilə yazılıb.
- Qərarlar (vergüllü məbləğlərin düzəldilməsi, `csv.reader`, Parquet zstd, `chunksize`) Claude ilə müzakirə olunub və `DECISIONS.md`-də öz datamın rəqəmləri ilə əsaslandırılıb.

**Mən nə etdim:**
- Virtual mühiti qurdum, datanı öz ID-mlə yaratdım, kodu öz kompüterimdə işə saldım; bütün ölçmələr mənim kompüterimdə aparılıb.
- Hər addımı oxudum və izah edə bilirəm: generator funksiyasının yaddaşı niyə az işlətdiyini, vergüllü dəyərlərin niyə ədədə çevrilmədiyini, Parquet-in niyə kiçik olduğunu.
- Ekran görüntüləri mənim kompüterimdə, mənim terminalımda skriptlər işə salınarkən çəkilib (Claude-un köməyi ilə).
