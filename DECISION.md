# Qərar jurnalı

## Qərar 1: Vergüllü onluq sətirlərə yanaşma
**Seçdim:** `strip().replace(",", ".")` ilə düzəltmək.
**Rədd etdim:** 3 397 sətri atmaq (`ValueError` tutub `continue` etmək).
**Niyə:** bunlar real məbləğdir (`9,93`, `8,3`, `10,55`). Atsaydım cəm 112 874.13 (0.305%) az çıxardı: 36 875 142.88 əvəzinə düzgün cəm 36 988 017.01-dir.

## Qərar 2: Chunk ölçüsü
**Seçdim:** 200 000 sətir.
**Rədd etdim:** 10 000 sətir və bütün faylı birdən oxumaq.
**Niyə:** datam 1 116 613 sətirdir. 200 000 ilə cəmi 6 chunk olur və pandas-ın maksimum yaddaşı cəmi 14.9 MB oldu. 10 000 ilə təxminən 112 chunk və 112 dəfə groupby/döngü olardı. Bütün faylı birdən oxumaq isə chunksize-ın məqsədini (yaddaşı məhdudlaşdırmaq) pozardı.

## Qərar 3: Parquet sıxışdırması
**Seçdim:** zstd.
**Rədd etdim:** snappy.
**Niyə:** fayl 10.35 MB-dan 5.64 MB-a düşdü (1.8 dəfə kiçik), yazma müddəti demək olar eyni qaldı (1.82 s və 1.92 s), `amount` oxuma da eyni səviyyədə idi (0.0033 s və 0.0029 s).

## Qərar 4: Generatorda csv modulu
**Seçdim:** `csv.DictReader`.
**Rədd etdim:** `line.split(",")`.
**Niyə:** datamda `"Bakı, Nərimanov"` kimi vergüllü store var, `split(",")` həmin sətirləri 6 hissəyə bölüb sütunları sürüşdürərdi.