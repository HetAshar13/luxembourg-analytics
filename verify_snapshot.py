"""Check the numbers shown in the public case study without rebuilding SQLite."""
import csv
from pathlib import Path
import sqlite3
from statistics import mean

DATA = Path(__file__).resolve().parent / "data"


def rows(relative):
    with (DATA / relative).open(encoding="utf-8-sig", newline="") as src:
        yield from csv.DictReader(src)


def commuters(relative):
    return sorted((row["residence_country"], int(row["worker_count"]))
                  for row in rows(relative) if row["year"] == "2023")


def main():
    db = (DATA / "clean/luxembourg_analytics.db").as_uri()
    with sqlite3.connect(db + "?mode=ro&immutable=1", uri=True) as conn:
        counts = conn.execute("SELECT residence_country, worker_count FROM crossborder_workers "
                              "WHERE year=2023 ORDER BY residence_country").fetchall()
        assert counts == commuters("clean/crossborder_workers.csv") == commuters("raw/statec_crossborder.csv")
        assert counts == [("BE", 50200), ("DE", 35600), ("FR", 104600)]
        print("2023 cross-border workers", sum(n for _, n in counts))
        q = [float(row["OBS_VALUE"]) for row in rows("raw/eurostat_hpi.csv")
             if row["geo"] == "LU" and row["unit"] == "I10_Q" and row["purchase"] == "DW_EXST"
             and row["TIME_PERIOD"].startswith("2023-Q")]
        assert len(q) == 4
        value = conn.execute("SELECT hpi FROM housing WHERE country_code='LU' AND year=2023").fetchone()[0]
        assert round(mean(q), 2) == round(value, 2) == 210.47
        print("Existing dwellings, 2010 = 100", q, value)
        coverage = conn.execute("SELECT count(*), count(fin_emp_ths), count(fin_emp_share), "
                                "min(year), max(year) FROM employment").fetchone()
        assert coverage == (114, 0, 0, 2005, 2023)
        print("Financial employment and share both missing across all 114 country-years")


if __name__ == "__main__":
    main()
