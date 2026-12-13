# Dashboard requirements

Status: updated 2026-12-13 (pages 2, 3 and 4 use charts in place of matrices; see the change log at the end).

The report has 4 visible pages and one hidden RLS check page. RLS limits the rows each user sees (see the model spec). It does not hide pages.

## Page 1: Executive overview

| Item | Detail |
|---|---|
| Audience | Executive, Finance Controller (Full Access) |
| Questions answered | Is revenue growing against last year? Is margin holding? Are costs on budget? Is the data complete? |
| Visuals | KPI row: Net revenue ($9.15M, focal), Revenue vs prior year (bound to Revenue YoY Display, so it shows 15.1% at the whole period), Gross margin, Operating margin, Expense vs budget. Each tile has a 2025 reference label. The Expense tile shows the expense text ("$2.80M vs $2.76M budget"). The Revenue vs prior year tile has no reference label. Line chart: Net revenue by month vs prior year, with the prior year as a dashed grey line and the Net revenue area shaded. Bar chart: Net revenue by channel, with data labels. Data-quality panel: a Rejected Rows card (270), and a table of the count by reason (blank for Channel and Warehouse Managers; see the model spec, rejected_rows). |
| Slicers | Year, Month (dropdowns in the header band) |
| Drill path | The line chart uses the year_month field (month labels). The Year > Quarter > Month drill was not tested on the dark build. |

## Page 2: Sales and margin

| Item | Detail |
|---|---|
| Audience | Channel Manager (own channel), Warehouse Manager (own warehouse), Executive |
| Questions answered | Which channel, category and SKU drive revenue? Which category has the lowest gross margin? Which SKUs have the highest return rate? What is the average order value? |
| Visuals | KPI row: Net revenue (focal), Gross units sold, Average order value, Return rate, Gross margin, each with a 2025 reference label. Bar chart: Net revenue by channel. Bar chart: Gross margin % by channel (this replaced the Gross units sold by channel chart). Clustered column chart: Gross margin by category vs company average (dashed), sorted descending. Columns are violet, or amber when a category is below the all-product margin (Living in the build). A grey dashed line shows the all-product margin (44.0%). Replaced the matrix on 2026-12-13. Table: SKU performance, highest return rate first, sorted by Return rate descending, with data bars; return rates of 11% or more show red. |
| Slicers | Year, Month, Channel, Warehouse, Category (dropdowns in the header band). No visual on this page shows inventory, so every slicer on this page reaches only sales and margin visuals. |
| Drill path | Category > SKU. Tested on 2026-12-12 on the former matrix (Bath expanded to its SKUs). Re-checked on 2026-12-13 on the column chart: Bath shows its 15 SKUs, QF-B01 at 51.5%, matching the SKU table. |

## Page 3: Expense vs budget

| Item | Detail |
|---|---|
| Audience | Finance Controller (all cost centres), Channel Manager and Warehouse Manager (own cost centre only) |
| Questions answered | Which cost centre is over budget, and by how much? Which account group drives the gap? |
| Visuals | KPI row: Operating expense ($2.80M), Budget expense ($2.76M), Variance to budget (focal, 1.5%), each with a 2025 reference label. Column chart: Variance to budget by month. Each column is coloured by the variance rule (red over budget by more than 1%, green under by more than 1%, grey within 1%). Bar chart: Variance to budget by cost centre (+ = over budget), with data labels and the same colour rule. Bar chart: Variance to budget by account group (+ = over budget), sorted descending, bars coloured by the variance rule, with data labels and dashed constant lines at +1% and -1%. Replaced the matrix on 2026-12-13. Operating Margin % is on Page 1 only. |
| Slicers | Year, Month, Cost centre, Account group (dropdowns in the header band). The Cost centre slicer changes only the expense and budget visuals on this page. |
| Drill path | Account group > Account: tested on 2026-12-12 on the former matrix (Administration expanded to its accounts). Not re-checked on the new bar chart (2026-12-13). Cost centre > Month: not tested on the dark build. |

## Page 4: Inventory health

| Item | Detail |
|---|---|
| Audience | Warehouse Manager (own warehouse), Analyst, Finance Controller. Channel Manager users see company-wide stock only. Turns and days on hand are not meant for them. |
| Questions answered | How much stock do we hold, and what is it worth? How fast does it turn? How many days of sales does it cover? Which warehouse holds the most value? |
| Visuals | KPI row: Stock value (focal, $710,525), Inventory turns (annualised) (2025: 4.89), Days of inventory on hand (2025: 74.6). Line chart: Stock value by month (month-end). Stacked bar chart: Stock value by warehouse and category, with fixed series colours and total labels ($363K East, $347K West). Column chart: Stock value by category (month-end), sorted descending, with fixed category colours and data labels in thousands. Replaced the matrix on 2026-12-13. |
| Slicers | Year, Month, Warehouse, Category (dropdowns in the header band) |
| Drill path | Category > SKU on the column chart. Not yet tested on the chart (2026-12-13). |

Known limits (dark build):
- Month axis labels rotate. Power BI rotates category labels it cannot fit.
- The Revenue vs prior year tile has no reference label.
- Under the Channel Manager role, inventory turns and days show 0.96 / 382.4. They use channel COGS against company-wide stock. This is existing model behaviour, seen in Power BI during View as on 2026-12-12.
- The Page 4 warehouse chart is a horizontal stacked bar.
- UAT-01 to UAT-14 were re-run on the dark build on 2026-12-12 and all pass. One defect (blank text for the UAT-10 unmapped user) was found and fixed the same day. The UAT-11 Channel Manager drill was not re-run.

Footnote shown on this page: "Channel Managers see company-wide stock; Warehouse Managers see their own warehouse." Stock is shared across channels (assumption A-04), so the page does not hide company-wide stock from Channel Managers.

Inventory turns and days of inventory on hand mix own-channel COGS with company-wide stock for a Channel Manager. Those two cards are not meant for Channel Managers (limit in the model spec, section 5).

## Global rules for all pages

- All visuals on a page share one filter context. A slicer changes every visual whose table it relates to. Year and Month on a page reach every visual on that page. The Cost centre slicer on Page 3 changes only expense and budget visuals.
- Slicers are not synced across pages. A selection on one page does not carry to another page.
- Revenue YoY % is blank for 2024, because there is no prior year.
- Inventory value uses the last month in the filter. Average Inventory uses the definition in the KPI dictionary.
- Canvas is 1920 x 1080 on every page. The header has the brand text "Quillfern Home", the page title, and a one-line insight sentence bound to a measure (it follows the slicers). A pill page navigator sits at top right. Dropdown slicers sit in one row at Y 80. The KPI row (one new-card visual) sits at Y 160, H 152.
- Colours come from the theme "Quillfern Home Dark" (powerbi/theme.json): page background #0B0A12, card panels #14121F with #2A2740 borders, text #F2F0FA, secondary text #B4B0CC, and violet #A78BFA for the focal tile and the first series. Prior-year lines are grey #9AA5B1 and dashed. Over budget is red #F87171, under budget is green #34D399, and within 1% is grey #7A7699.
- The 25 display-only measures (folder Display in powerbi/measures.dax) drive the reference labels, insight lines and colour rules. They change no KPI (see the KPI dictionary).
- Each page has a short footnote at Y 1020 with the data period (Jan 2024 to Dec 2025) and the unit (USD). The page 3 footnote starts with the colour key.
- Slicer labels are renamed per visual (Year, Month, Channel, Warehouse, Category, Cost centre, Account group). Model column names are not changed.
- The report has four visible pages. A hidden RLS check page is kept for UAT. The page navigator does not show hidden pages.
- No page shows raw rejected rows. Only the count and reason are shown (R-11).

## Change log

- Report layout and theme redesigned (theme "Quillfern Home"). The page rows and global rules above describe the built report.
- Executive overview: the trend chart is monthly. New bar chart "Net revenue by channel". The data-quality panel has a rejected-rows table by reason.
- Sales and margin: the single bar chart with Net Revenue and Gross Units Sold on one axis is split into two bar charts, one per measure.
- Expense vs budget: the variance bar chart is coloured for over and under budget, with data labels.
- Inventory health: the SKU table is removed. The stock matrix shows stock value only.
- No DAX, model, role or query changes.
- Approved by the project owner on 2026-12-11.
- 2026-12-12: dark redesign, approved by the project owner from the design proposal. Theme "Quillfern Home Dark". Insight line and reference labels on every page. Page 2 "Gross margin % by channel" replaces "Gross units sold by channel", and the SKU table is sorted by return rate. Page 3 monthly line replaced by a variance column chart. Page 4 stacked bar has fixed colours and total labels. 22 display-only measures added (no KPI change; no change to KPI measures, model, roles or queries).
- 2026-12-13: the three matrices (page 2 gross margin by category, page 3 variance by account group, page 4 stock value by category) were replaced by charts at the project owner's request. Hierarchies and panel positions are unchanged. Three display-only measures added: Gross Margin All Products, Category Colour and Gross Margin Bar Colour (25 display-only measures; 46 measures in total). No KPI change.

Next: [5. Process as-is and to-be](5-process-as-is-to-be.md). Previous: [3. Model spec](3-model-spec.md).
