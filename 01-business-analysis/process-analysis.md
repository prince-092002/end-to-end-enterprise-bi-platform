# Process analysis: AS-IS and TO-BE monthly reporting

This is an assumed process for a fictional company. No real process was observed. Every figure in the baseline table is an assumption, not a measurement.

## 1. AS-IS: monthly reporting today

Each month, analysts pull exports from the sales, ledger, budget and stock sources. They paste them into a workbook and build one sheet for each manager. They email the files. Managers ask for changes, and each change makes a new copy. The copies disagree.

```mermaid
flowchart LR
    A["Source exports (sales, ledger, budget, stock)"] --> B[Manual spreadsheet consolidation]
    B --> C[One sheet per manager]
    C --> D[Email distribution]
    D --> E[Several report versions in circulation]
    E --> F[Discrepancies and repeated requests]
    F --> B
```

### Pain points

| Pain point | Effect |
|---|---|
| Every export is pasted by hand | Errors are easy to make and hard to find |
| Each manager gets a different sheet | The same KPI can be calculated in different ways |
| Change requests create new copies | Versions disagree, and nobody knows which one is final |
| No single definition of net revenue or margin | Managers argue about numbers instead of acting on them |
| Every question goes back to an analyst | In the assumed current process, analyst time goes on repeat requests instead of analysis |

## 2. TO-BE: self-serve model

Analysts load the source extracts into a folder of CSV files. The model refreshes from that folder. Row-level security shows each manager only their own rows. Managers open one report, then filter and drill down themselves. Analysts handle data problems only, and they fix them at the source.

```mermaid
flowchart LR
    A["Source data (CSV extracts)"] --> B[Data validation]
    B --> C[Central data model]
    C --> D[Standard KPIs]
    D --> E[Role-based dashboards]
    E --> F[Self-service analysis]
    B --> G[Rejected rows counted with a reason]
    G --> H[Analyst fixes data problems at source]
    H --> A
```

Data validation applies the cleaning rules in [business-requirements.md](business-requirements.md), section 7. Rejected rows are counted by reason and excluded from every KPI.

### What changes

| Process area | AS-IS | TO-BE |
|---|---|---|
| Source of numbers | Many spreadsheets | One model |
| Data validation | Exports are pasted by hand, so errors are easy to make and hard to find | Cleaning rules applied in the model, with rejected rows counted by reason |
| KPI definitions | Set in each file | Set once, in the [KPI dictionary](kpi-dictionary.md) |
| Access | Whoever receives the email | Row-level security by user |
| Requests | Emailed to an analyst | Answered in the report (acceptance criterion AC-08) |
| Refresh | Rebuilt by hand | Refreshed from the CSV folder, with only the FolderPath parameter changed (AC-04) |

## 3. Assumed baseline and target

These figures are assumptions. They are not measured. Replace them with measured values if real data is ever available. The target column is a proposed target, not an agreed one.

| Measure | Assumed baseline (AS-IS) | Measured? | Target (TO-BE) |
|---|---|---|---|
| Working days to publish the monthly pack | 5 | No (assumed) | 1 |
| Spreadsheet versions in circulation each month | 4 | No (assumed) | 1 (the model) |
| Ad-hoc requests to analysts each month | 12 | No (assumed) | 3 |
| Analyst hours on monthly reporting | 30 | No (assumed) | 6 |
| KPI definitions that differ between files | 3 | No (assumed) | 0 |

## 4. Remaining constraints

- The model is only as good as its source extracts. Bad source data still needs a fix at source.
- The extracts are assumed to be produced each month. How they are produced is outside this project.
- The report is not live. It refreshes from files, not from a source system (see [business-requirements.md](business-requirements.md), scope).
- The Power BI Service has not been tested, so publishing and scheduled refresh are not part of the TO-BE process as demonstrated.
