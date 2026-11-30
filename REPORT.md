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

### 4. Are High priority RFIs really answered faster?

The project allows 3 days to answer a High priority RFI, 7 for Medium and 10 for Low. These figures use the same rules as above: calendar days, Closed RFIs only, Void left out.

| Priority | Days allowed | Closed RFIs | Avg days to answer | Answered after date_required |
|---|---|---|---|---|
| High | 3 | 61 | 5.4 | 46 (75%) |
| Medium | 7 | 120 | 9.0 | 56 (47%) |
| Low | 10 | 40 | 11.1 | 16 (40%) |

![Average days to answer by priority](outputs/avg_days_by_priority.png)

- **Yes, High priority RFIs are answered faster:** about 5 days, against 9 for Medium and 11 for Low. The design team is responding to the priority label.
- **But High priority RFIs miss their deadline most often.** 3 of every 4 came back late, and even the median High answer took 5 days, so a typical High RFI ran 2 days over. Medium and Low RFIs were late less often, and less late on average (2.0 and 1.1 days past target, against 2.4 for High).
- **The 3-day target is not being met in practice.** Either the design team needs to commit more effort to High RFIs, or the project should confirm that 3 days is realistic and that "High" is kept for truly urgent questions.

The table is saved as `outputs/turnaround_by_priority.csv`.

## Suggested next steps

1. Escalate the 12 past-due MEP RFIs with the MEP Engineer, oldest first.
2. Check whether RFI-124 can be closed by referring to the answers already given on RFI-104, 110 and 118.
3. Ask the subcontractors to confirm cost and schedule impact on the past-due RFIs marked TBD.
4. Raise the High priority result (75% late) with the design team, and agree on either a realistic turnaround or stricter use of the High label.
