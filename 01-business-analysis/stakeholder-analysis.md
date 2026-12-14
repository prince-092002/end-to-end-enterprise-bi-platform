# Stakeholder analysis

The roles below are defined for the simulated scenario. No interviews took place. The needs, questions and decisions describe how each role is expected to use the report, and they have not been confirmed with anyone.

Each role's data access follows the row-level security (RLS) roles in the model. RLS controls rows, not pages. Finance and Executive share the Full Access role.

## Summary

| Role | RLS role | Rows they can see |
|---|---|---|
| Executive | Full Access | All rows, including Corporate cost centre |
| Finance Controller | Full Access | All rows, including Corporate cost centre |
| Channel Manager | Channel Manager | Own channel sales, own channel cost-centre expense and budget, and company-wide inventory |
| Warehouse Manager | Warehouse Manager | Own warehouse sales, own warehouse cost-centre expense and budget, and own warehouse inventory |
| Analyst | Full Access | All rows, including rejected-row detail |

## Role detail

### Executive

| Item | Detail |
|---|---|
| Business need | Decide where growth money goes, and whether to keep or change a channel. |
| Questions asked | Is revenue growing, and by how much against the same months last year? Which channel grew most against the same months last year? |
| KPIs used | Net revenue, Revenue YoY %, Gross margin %, Operating margin % |
| Decisions made | Where to put growth money. Whether to keep or change a channel. |
| Data visible (RLS role) | Full Access: all rows. |

### Finance Controller

| Item | Detail |
|---|---|
| Business need | Decide which cost lines to challenge, and when to re-forecast. |
| Questions asked | Are costs on plan? Where is margin going? Which cost centre is over budget, and by how much? |
| KPIs used | Operating expense, Expense variance %, Operating margin %, Net revenue |
| Decisions made | Which cost lines to challenge. When to re-forecast. |
| Data visible (RLS role) | Full Access: all rows, including the Corporate cost centre. Shares the Full Access role with the Executive (decision D-04). |

### Channel Manager

| Item | Detail |
|---|---|
| Business need | Run promotions, pricing and stock requests for the channel. |
| Questions asked | Is my channel selling? Which category has the lowest gross margin %? Which SKUs have the highest return rate? Is the channel getting goods back? |
| KPIs used | Net revenue, Gross units sold, Average order value, Return rate, Gross margin %, Revenue YoY % |
| Decisions made | Promotions, pricing and stock requests for the channel. |
| Data visible (RLS role) | Channel Manager: own channel sales, own channel cost-centre expense and budget, and company-wide inventory. No Corporate costs. No rejected-row detail. Inventory turns and days on hand are not meant for this role, because they mix own-channel cost of sales with company-wide stock. |

### Warehouse Manager

| Item | Detail |
|---|---|
| Business need | Decide reorders, transfers between warehouses and clearing slow stock. |
| Questions asked | Which warehouse holds the most inventory value, and how fast does it turn? Is my warehouse holding the right stock? |
| KPIs used | Inventory value, Inventory turns, Days of inventory on hand, Gross units sold |
| Decisions made | Reorders. Transfers between warehouses. Clearing slow stock. |
| Data visible (RLS role) | Warehouse Manager: own warehouse sales, own warehouse cost-centre expense and budget, and own warehouse inventory. No Corporate costs. No rejected-row detail. |

### Analyst

| Item | Detail |
|---|---|
| Business need | Confirm the numbers can be trusted, and fix data problems at source. |
| Questions asked | Which rows were rejected, and why? Which data problems should be fixed at the source? |
| KPIs used | All KPIs. Rejected-row count. |
| Decisions made | Which data problems to fix at the source. |
| Data visible (RLS role) | Full Access: all rows, including rejected-row detail. The analyst owns data quality and the model checks. |

## Proposed accountability (scenario-based)

A = approves, R = does the work, C = consulted, I = kept informed.

| Activity | Executive | Finance Controller | Channel Manager | Warehouse Manager | Analyst |
|---|---|---|---|---|---|
| Approve business question and scope | A | C | C | C | R |
| Approve KPI definitions | C | A | C | C | R |
| Approve RLS scope | I | A | C | C | R |
| Accept UAT results | A | C | C | C | R |
| Maintain model and data checks | I | I | I | I | A, R |

Sign-off status: none. No stakeholder has agreed to any row above. Each row is a proposal.

## Related documents

- [business-requirements.md](business-requirements.md) for the requirements and acceptance criteria.
- [kpi-dictionary.md](kpi-dictionary.md) for the KPI definitions and owners.
- [dashboard-requirements.md](dashboard-requirements.md) for the pages each role uses.
