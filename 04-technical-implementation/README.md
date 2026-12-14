# Technical implementation

This folder holds the data pipeline, the SQL, the Power BI model and the automated checks for the Quillfern Home BI case study. The data is fictional and synthetic.

## Contents

- [solution-architecture.md](solution-architecture.md): architecture flow, star schema, transformation rules, KPI layer, row-level security, theme and stack.
- [reproduction-guide.md](reproduction-guide.md): steps to rebuild the data, run the checks and set up the Power BI report.
- `sql/`: the SQL that builds the database.
  - `01_staging.sql`: cleans the raw tables and records rejected rows.
  - `02_star.sql`: builds the star schema.
  - `03_kpis.sql`: defines the KPI views.
- `src/`: code for the synthetic data, the database build and the KPI recalculation.
  - `generate.py`: generates the synthetic raw data.
  - `build_db.py`: loads the raw CSV files and runs the SQL.
  - `kpi.py`: recomputes the KPIs for the automated checks.
- `tests/`: automated unit tests (26 tests in total).
  - `conftest.py`: shared test setup.
  - `test_cleaning.py`: checks the cleaning rules.
  - `test_display_blank.py`: checks that the display text measures are blank for the unmapped user and filled when there is data.
  - `test_rls.py`: checks row-level security for each role.
  - `test_star.py`: checks keys, grain and dates in the star schema.
- `data/`: data files.
  - `raw/`: nine synthetic CSV source files.
  - `bi.db`: the SQLite database built from the SQL, created by `run_all.py`.
- `powerbi/`: the Power BI report files.
  - `quillfern_bi.pbix`: the Power BI report.
  - `power_query.m`: Power Query code for the 13 tables.
  - `measures.dax`: the 21 model measures and the display measures.
  - `display_measures.tmdl`: the 25 display measures, in a script that loads them in one step.
  - `rls_roles.dax`: row-level security filters for the three roles.
  - `theme.json`: the Quillfern Home Dark theme.
  - `expected_values.md`: expected values for each report card, generated from the data.
  - `export_tables.py`: writes the 13 CSV files and `expected_values.md`.
  - `verify_export.py`: checks the exported files and recomputes the measures.
  - `data/`: the 13 CSV files that Power BI loads.
- `run_all.py`: runs the full pipeline and the automated checks.
- `check.py`: the automated checks, which recompute the headline figures from the raw files (87 checks).
- `pytest.ini`: test settings.
- `requirements.txt`: pinned package versions.

## Reading path for technical reviewers

1. [solution-architecture.md](solution-architecture.md): the flow from raw data to report, and the design choices.
2. Data model: section 3 of [solution-architecture.md](solution-architecture.md), with the entity diagram.
3. SQL: `sql/01_staging.sql`, `sql/02_star.sql`, `sql/03_kpis.sql`.
4. DAX: `powerbi/measures.dax`, `powerbi/display_measures.tmdl` and `powerbi/rls_roles.dax`.
5. Validation: [../03-validation/README.md](../03-validation/README.md), with the security checks in [../03-validation/security-validation.md](../03-validation/security-validation.md).
6. Reproduction: [reproduction-guide.md](reproduction-guide.md).
