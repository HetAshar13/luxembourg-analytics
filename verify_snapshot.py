"""Check the numbers shown in the public case study without rebuilding SQLite."""
import csv
import json
import zipfile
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

        assets = [(int(r["year"]), float(r["mfi_total_assets_eur_bn"]))
                  for r in rows("raw/ecb_mfi_assets.csv")]
        assert assets == [(int(r["year"]), float(r["mfi_total_assets_bn"]))
                          for r in rows("clean/banking_sector.csv")]
        assert assets == conn.execute("select year, mfi_total_assets_bn from banking_sector order by year").fetchall()
        assert assets[-2:] == [(2022, 3200), (2023, 3350)]
        burden = [(int(r["TIME_PERIOD"]), float(r["OBS_VALUE"]), r["OBS_FLAG"])
                  for r in rows("raw/eurostat_housing_burden.csv")
                  if r["geo"] == "LU" and r["tenure"] == "TOTAL" and r["TIME_PERIOD"] in ("2022", "2023")]
        assert burden == [(2022, 9.0, "b"), (2023, 11.5, "b")]
        assert conn.execute("select year, hpi, overburden_rate from housing where country_code='LU' "
                            "and year in (2022, 2023) order by year").fetchall() == [
                                (2022, 236.72, 9.0), (2023, 210.47, 11.5)]
        wages = sorted((r["country_code"], float(r["avg_gross_wage_eur"]))
                       for r in rows("clean/wages.csv") if r["year"] == "2023")
        assert len(wages) == 6 and dict(wages)["LU"] == 73200
        assert wages == conn.execute("select country_code, avg_gross_wage_eur from wages "
                                     "where year=2023 order by country_code").fetchall()
    with zipfile.ZipFile(DATA.parent / "powerbi/dashboard.pbix") as report:
        assert report.testzip() is None
        layout = report.read("Report/Layout").decode("utf-16-le")
        assert "fin_emp" not in layout.lower()
        panels = json.loads(layout)["sections"][2]["visualContainers"]
        kinds = [json.loads(v["config"])["singleVisual"]["visualType"] for v in panels]
        assert sorted(kinds) == ["areaChart", "clusteredBarChart", "textbox", "textbox"]
    print("Page three verified against banking, housing and wage data. No financial employment visual.")


if __name__ == "__main__":
    main()
