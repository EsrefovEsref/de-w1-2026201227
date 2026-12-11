# Həftə 1 Hesabatı

Tələbə ID: 2026201227 · Qrup: M656a3

## Data
`sales_2026201227.csv`: 1 116 613 sətir, 46 MB. Sütunlar: id, category, store, amount, sold_at.

## (a) Ən səmərəli format

|    Format      | Ölçü (MB) | Yazma (s) | Tam oxuma (s) | Yalnız amount (s) |
|----------------|-----------|-----------|---------------|-------------------|
| JSONL          | 111.42    | 10.97     | 4.86          | 4.86              |
| Parquet zstd   | 5.64      | 1.92      | 0.033         | 0.0029            |
| Parquet snappy | 10.35     | 1.82      | 0.221         | 0.0033            |

Hər müddət 3 ölçmənin ortasıdır, mənim kompüterimdə ölçülüb. Mənim datamda ən səmərəli format Parquet (zstd)-dir: JSONL-dən 19.8 dəfə, snappy-dən 1.8 dəfə kiçikdir. Yazma Parquet-də təxminən 6 dəfə sürətlidir (10.97 s və 1.8-1.9 s). Yalnız `amount` sütununu oxumaq Parquet-zstd-də 0.0029 s, JSONL-də isə 4.86 s çəkdi (min dəfədən çox fərq), çünki JSONL-də bir sütun üçün də bütün sətirləri parse etmək lazımdır, Parquet isə sütunları ayrı saxlayır.

JSONL CSV-dən də böyükdür (111.42 MB, CSV təxminən 46 MB), çünki hər sətirdə 5 sütun adı təkrar yazılır (1 116 613 sətir x 5 açar). Parquet-zstd CSV-dən təxminən 8 dəfə kiçikdir, çünki eyni sütunun dəyərləri ardıcıl saxlanır və yaxşı sıxışır.

Qeyd: snappy-nin tam oxunması (0.221 s) zstd-dən (0.033 s) yavaş çıxdı. Snappy ilk oxunan Parquet faylı olduğu üçün bunun isinmə (warm-up) və fayl keşi effektindən ola biləcəyini düşünürəm.

## (b) Vergüllü store dəyəri
Datamda belə sətir var: `2,kitab,"Bakı, Nərimanov",8.15,2026-08-26`. Store dəyəri dırnaq içində saxlanıb. CSV parser dırnaq daxilindəki vergülü ayırıcı saymır, ona görə sütunlar sürüşmür. `split(",")` istifadə etsəydim bu sətir 5 əvəzinə 6 hissəyə bölünərdi və `amount` yanlış sütuna düşərdi.

## (c) Ədədə çevrilməyən sətirlər
- Sayı: 3 397 sətir (1 116 613 sətirdən 0.304%).
- Səbəb: bu sətirlərdə `amount` onluq ayırıcısı nöqtə əvəzinə vergüldür (məsələn `9,93`, `8,3`, `10,55`). `float()` belə mətni ədədə çevirə bilmir və `ValueError` verir.
- Emal: `strip().replace(",", ".")` ilə düzəltdim, çünki bunlar real məbləğdir. Düzəlişdən sonra çevrilməyən sətir sayı 0 oldu.
- Təsir: düzəlişdən əvvəl ümumi cəm 36 875 142.88, sonra 36 988 017.01 oldu. Sətirləri atsaydım cəm 112 874.13 (0.305%) az çıxardı.

## Üç üsulun müqayisəsi
|           Üsul             | Müddət (s) | Maksimum yaddaş (MB) |
|----------------------------|------------|----------------------|
| Generator (csv)            | 13.73      |      0.1             |
| Pandas chunksize (200 000) | 10.03      |      14.9            |
| DuckDB                     | 0.29       |      0.0*            |

Müddətlər tək ölçmədir (Addım 5-də üç ölçmənin ortası götürülməyib). DuckDB generatordan təxminən 47 dəfə sürətlidir, çünki C++ ilə yazılıb, sütunlar üzrə vektorlaşdırılmış və paralel işləyir. Generator ən az yaddaş götürür (eyni anda 1 sətir), amma Python döngüsü ilə ən yavaşdır. Pandas hər chunk-ı (200 000 sətir) yaddaşda saxladığı üçün generatordan çox yaddaş (14.9 MB) götürür, amma `groupby` C səviyyəsində işlədiyi üçün daha sürətlidir.

İlk işlətmədə nəticələr fərqli (`False`) çıxdı: generatorda vergüllü onluq düzəldilmişdi, pandas-da `to_numeric(errors="coerce")` və DuckDB-də `TRY_CAST` isə həmin 3 397 dəyəri NaN/NULL etdi. Üç üsulda da eyni `replace(",", ".")` qaydasını tətbiq edəndən sonra nəticələr 2 onluğa yuvarlaqlaşdırmaqla eyni oldu (`True`).

*`tracemalloc` yalnız Python yaddaşını ölçür, DuckDB-nin C++ yaddaşını göstərmir, ona görə 0.0 real istifadə deyil və birbaşa müqayisə oluna bilməz.

## Maraqlı məsləhətlər
- `wc -l`, `head`, `du -h`: faylı açmadan 1 116 614 sətir və təxminən 46 MB olduğunu, 
`head -5` ilə isə sütun adlarını və dırnaqlı `"Bakı, Nərimanov"` dəyərini gördüm.