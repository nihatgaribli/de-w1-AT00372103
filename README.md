# de-w1 — Həftə 1: mühit, formatlar və böyük fayllar

Python ilə Data Mühəndisliyi · AzTU · M656a4

## Mühit

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## İşə salmaq

```powershell
python run_all.py <ID>
```

`run_all.py` datanı `gen_w1.py <ID>` ilə `data/`-da yaradır (yoxdursa) və bütün tapşırıqları icra edir. Data faylları repoya yüklənmir.

| Tapşırıq | Kod | Nəticə |
|---|---|---|
| 3. Generatorla emal (pandas-sız) | `src/stream_agg.py` | `REPORT.md` |
| 4. Formatlar | `src/formats.py` | `results/formats_<ID>.csv` |
| 5. Üç üsul | `src/three_ways.py` | `results/three_ways_<ID>.csv`, `results/category_store_totals_<ID>.csv` |
| 6. Hesabat | `src/report.py` | `REPORT.md`, `DECISIONS.md` |

Ekran görüntüləri üçün: `./show.ps1 <ID> <addım>` (`whoami`, `date` və ID-ni çıxışın başında göstərir), şəkillər `screenshots/` qovluğundadır.
