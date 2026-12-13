# Process: AS-IS and TO-BE monthly reporting

Status: Plan and Build complete; no stakeholder sign-off (fictional case). This is an assumed process for a fictional company. No real process was observed. Every number in the baseline table is an assumption.

## 1. AS-IS: monthly reporting today

Each month, analysts pull exports from the sales, ledger, budget and stock sources. They build spreadsheets for each manager. They email the files. Managers ask for changes, and each change makes a new copy. The copies disagree.

```mermaid
flowchart LR
    A[Analyst exports data from each source] --> B[Paste into a workbook]
    B --> C[Build one sheet per manager]
    C --> D[Email files to managers]
    D --> E[Managers ask for changes]
    E --> B
    D --> F[Several versions in circulation]
    F --> G[Managers question which numbers are right]
    G --> A
```

### Pain points

| Pain point | Effect |
|---|---|
| Every export is pasted by hand | Errors are easy to make and hard to find |
| Each manager gets a different sheet | The same KPI can be calculated in different ways |
| Change requests create new copies | Versions disagree, and nobody knows which one is final |
| No single definition of net revenue or margin | Managers argue about numbers instead of acting on them |
| Every question goes back to an analyst | Analysts spend most of their time on requests, not analysis |

### Assumed baseline

These figures are assumptions. They are not measured. Replace them with measured values if real data is ever available.

| Measure | Assumed baseline | Measured? | Assumed target (TO-BE) |
|---|---|---|---|
| Working days to publish the monthly pack | 5 | No (assumed) | 1 |
| Spreadsheet versions in circulation each month | 4 | No (assumed) | 1 (the model) |
| Ad-hoc requests to analysts each month | 12 | No (assumed) | 3 |
| Analyst hours on monthly reporting | 30 | No (assumed) | 6 |
| KPI definitions that differ between files | 3 | No (assumed) | 0 |

## 2. TO-BE: self-serve model

Analysts load the source extracts into a folder of CSV files. The model refreshes from that folder. Managers open one report. Row-level security shows each manager only their own rows. Managers filter and drill down themselves. Analysts look at data problems only.

```mermaid
flowchart LR
    A[Source extracts saved as CSV] --> B[Model refresh from the folder]
    B --> C[One model: star schema and KPI measures]
    C --> D[Report with row-level security by user]
    D --> E[Managers filter and drill down themselves]
    E --> F[Analyst handles data problems only]
    F --> A
```

### What changes

| Area | AS-IS | TO-BE |
|---|---|---|
| Source of numbers | Many spreadsheets | One model |
| KPI definitions | Set in each file | Set once, in the KPI dictionary |
| Access | Whoever receives the email | Row-level security by user |
| Requests | Emailed to an analyst | Answered in the report (acceptance criterion AC-08) |
| Refresh | Rebuilt by hand | Refreshed from the CSV folder, with only the FolderPath parameter changed (AC-04) |

### Limits of the TO-BE

- The model is only as good as its source extracts. Bad source data still needs a fix at source.
- The source extracts are assumed to be produced each month. How they are produced is outside this project.
- The report is not live. It refreshes from files, not from a source system (see the business spec, scope).

Next: [6. UAT plan](6-uat-plan.md). Previous: [4. Dashboard requirements](4-dashboard-requirements.md).
