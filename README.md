# Luxembourg Analytics | Housing, employment and banking

This project brings together 19 years of housing, employment and banking data for Luxembourg and its peers. A Python pipeline prepares the source files for SQLite and a three-page Power BI dashboard.

**Did lower prices make housing more affordable?** The existing-home price index fell 11.09% in 2023. Check income and borrowing costs before drawing a conclusion about affordability.

![Power BI overview showing cross-border worker counts and housing trends](reports/dashboard_page-0001.jpg)

## Where did the 190,400 commuters come from?

![Three countries of residence account for 190,400 workers. The housing panel traces four quarterly index readings to the 2023 average.](reports/commuters.png)

The overview rounds the 2023 cross-border worker count to 190K. The exact total comes from three rows in the cleaned data.

| Country of residence | Workers in the 2023 snapshot |
| --- | ---: |
| France | 104,600 |
| Belgium | 50,200 |
| Germany | 35,600 |
| **Total** | **190,400** |

```sql
SELECT residence_country, worker_count,
       SUM(worker_count) OVER () AS workers_total
FROM crossborder_workers
WHERE year = 2023
ORDER BY worker_count DESC;
```

The same dashboard shows a 2023 Luxembourg house price index of 210.47 with 2010 set to 100. The cleaner filters the housing input to the existing-dwellings index before averaging quarterly observations into annual values. The raw file also contains percentage-change series.

## From source files to dashboard

```mermaid
flowchart TD
    A["Eurostat, ECB and STATEC sources"] --> B["Raw CSV snapshot"]
    B --> C["Python aligns countries, units and years"]
    C --> D["Clean CSVs"]
    D --> E["Power BI dashboard"]
    C --> F["SQLite tables and analytical views"]
```

SQLite includes views for affordability, cross-border employment, banking growth, peer comparisons and regression inputs. The analysis notebook uses observational data for exploratory analysis. [Cleaning script](02_clean.py) · [SQLite views](sql/schema.sql) · [Analysis notebook](notebooks/04_analysis.ipynb)

## Data provenance

- The [tracked-file inventory](data/raw/input_inventory.json) records row counts and hashes for this snapshot. The [earlier collection log](data/raw/_provenance.json) records the collector's reported status at the time. For example, the current commuter CSV has 57 rows and the current house-price CSV has 31,528 rows. The exact retrieval history of later file replacements is unrecorded.
- Eurostat is the source for the house price index and housing cost overburden series. The ECB Data Portal is the reference for banking assets. STATEC publishes cross-border worker counts by country of residence. [Eurostat](https://ec.europa.eu/eurostat) · [ECB Data Portal](https://data.ecb.europa.eu/) · [STATEC](https://lustat.statec.lu/)
- The cleaner uses reference values where some inputs are missing and interpolates parts of the wage and employment series. Across all 114 country-years from 2005 through 2023, both financial employment fields (`fin_emp_ths` and `fin_emp_share`) are missing in SQLite. They cannot support an employment-share trend. Page three omits that comparison. The wage bars use the reference series from the cleaner because the supplied wage file contains percentages.

## Banking and benchmarking

![Luxembourg Analytics. Assets increased from €3,200bn to €3,350bn. Wage bars use reference values.](reports/dashboard_page-0003.jpg)

This companion graphic uses the same snapshot as the third Power BI page. MFI assets rose 4.69% in 2023. Housing cost overburden was 9.0% in 2022 and 11.5% in 2023. Both total-tenure observations carry the source flag “b”, so interpret the comparison cautiously. [Banking inputs](data/raw/ecb_mfi_assets.csv) · [Housing inputs](data/raw/eurostat_housing_burden.csv)

## Verify the published figures

Run `python verify_snapshot.py` from the repository root. This read-only check compares the three country totals in the raw and cleaned files with SQLite, recomputes the 2023 index from the four existing-dwelling quarters and checks employment coverage. The Power BI report reads clean CSVs directly. SQLite provides an independent way to inspect the same figures.

The check also compares banking totals, housing cost observations and the six wage values, then inspects the report layout for references to missing employment fields.

## Open or rebuild

Open the [Power BI workbook](powerbi/dashboard.pbix) in Power BI Desktop. The workbook uses the clean CSVs and may need its source paths updated to your checkout. The [SQLite database](data/clean/luxembourg_analytics.db) and [dashboard exports](reports/) are in the repository.

Install the packages in [requirements.txt](requirements.txt) and run `python 02_clean.py` from a fresh checkout to rebuild the clean CSVs and SQLite database from the checked-in inputs. The optional [collector](01_collect.py) refreshes raw inputs from external sources.
