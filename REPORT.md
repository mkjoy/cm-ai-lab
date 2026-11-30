# RFI Log Analysis: Canyon View Medical Office Building

**Data as of:** October 30, 2026 (data export date)
**Script:** `rfi_analysis.py` (tables and chart are in `outputs/`)

## How the numbers were calculated

- **Calendar days** for every duration (weekends count). The log's own due dates are set this way.
- **Void RFIs are left out of every measure.** That removes 12 of the 250, leaving **238 RFIs** (221 Closed, 17 Open).
- **Days to answer** = date answered minus date submitted. Only Closed RFIs have an answer date, so only they are used.
- **Past due** = an Open RFI whose required date is before October 30, 2026. An RFI due *on* Oct 30 counts as "due today", not past due.

## Key findings

### 1. How long RFIs take to answer

Across all 221 Closed RFIs, the average answer took **8.4 days** and the median (middle value) took **6 days**. Only **47% were answered by their required date**.

![Average days to answer by discipline](outputs/avg_days_by_discipline.png)

- **MEP is the bottleneck.** Fire Protection (11.3 days), Mechanical (10.7), Electrical (9.6) and Plumbing (9.4) are the four slowest disciplines. All four go to the MEP Engineer, whose on-time rate is only **29%**, against 59–71% for the Architect, Civil Engineer and Structural Engineer.
- **Structural is the fastest** at 5.2 days on average, and no structural answer took longer than 11 days.
- **Owner questions are slowest of all**, averaging 17.2 days with only 1 of 8 answered on time. That's a small group, and one 42-day answer pulls the average up. The median of 11 days is a fairer typical value.

| Assigned to | RFIs answered | Avg days | Median days | % on time |
|---|---|---|---|---|
| Owner | 8 | 17.2 | 11 | 12.5% |
| MEP Engineer | 93 | 10.2 | 9 | 29.0% |
| Architect | 66 | 7.0 | 5 | 59.1% |
| Civil Engineer | 21 | 6.6 | 5 | 71.4% |
| Structural Engineer | 33 | 5.0 | 4 | 63.6% |

### 2. Open RFIs past due as of October 30, 2026

**13 of the 17 Open RFIs are past due.** One more (RFI-245) is due today, and 3 are not yet due.

- **12 of the 13 are waiting on the MEP Engineer.** The other is RFI-248, a High-priority Architectural RFI.
- **9 of them are 100 or more days late.** The oldest, RFI-079 (light fixture type in Room 213), was due April 2, 2026 and is **211 days overdue**.
- **RFI-124** (Fire riser room clearance, 163 days overdue) is the open RFI from the four-RFI group flagged in the duplicate check. The earlier answers to RFI-104, 110 and 118 may already resolve it.
- 2 past-due RFIs say **Yes** to cost impact (RFI-139 and RFI-243) and 6 say **TBD**. None claims schedule impact days yet. Given how late some are, that's worth confirming with the subcontractors.

The full list is in `outputs/open_rfis_past_due.csv`.

### 3. RFIs submitted each month

| Month | RFIs | | Month | RFIs |
|---|---|---|---|---|
| Nov 2025* | 5 | | May 2026 | **32** |
| Dec 2025 | 17 | | Jun 2026 | 24 |
| Jan 2026 | 18 | | Jul 2026 | 19 |
| Feb 2026 | 13 | | Aug 2026 | 25 |
| Mar 2026 | 24 | | Sep 2026 | 18 |
| Apr 2026 | 24 | | Oct 2026* | 19 |

\*Partial months. The first RFI was Nov 14, and the data ends Oct 30.

The project averaged about **20 RFIs a month**. Volume rose from spring into a **peak of 32 in May 2026**, then settled at 18–25 a month.

## Suggested next steps

1. Escalate the 12 past-due MEP RFIs with the MEP Engineer, oldest first.
2. Check whether RFI-124 can be closed by referring to the answers already given on RFI-104, 110 and 118.
3. Ask the subcontractors to confirm cost and schedule impact on the past-due RFIs marked TBD.
