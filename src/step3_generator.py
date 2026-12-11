import csv
import tracemalloc
from collections import defaultdict, Counter

def read_rows(path):
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            yield row          # bir sətir verir, hamısını yaddaşa yükləmir

def main(path):
    totals = defaultdict(float)
    bad_count = 0
    bad_values = Counter()

    for row in read_rows(path):
        raw = row["amount"].strip().replace(",", ".")
        try:
            value = float(raw)
        except ValueError:
            bad_count += 1
            bad_values[raw] += 1
            continue
        totals[(row["category"], row["store"])] += value

    print("Pis setir sayi:", bad_count)
    print("Pis deyer nümunələri:", bad_values.most_common(10))
    return totals

if __name__ == "__main__":
    tracemalloc.start()
    totals = main("sales_2026201227.csv")
    current, peak = tracemalloc.get_traced_memory()
    print("Maksimum yaddas (MB):", peak / 1024 / 1024)
    print("Umumi cem:", round(sum(totals.values()), 2))
    for k, v in sorted(totals.items())[:10]:
        print(k, round(v, 2))