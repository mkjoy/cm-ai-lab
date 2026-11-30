"""
rfi_analysis.py

Answers three questions about the RFI log (rfi_log.csv):
  1. How many days do RFIs take to get answered, by discipline, by
     who they are assigned to, and by priority?
  2. Which open RFIs are past due as of the data export date?
  3. How many RFIs were submitted each month?

Decisions used (agreed before writing this script):
  - All durations are CALENDAR days (weekends and holidays count).
  - Void RFIs (withdrawn or duplicate) are left out of EVERY measure.
  - Turnaround (question 1) uses Closed RFIs only, because only they have
    an answer date.
  - "As of" date is the data export date from README.md: 2026-10-30.
    An Open RFI is past due if its date_required is BEFORE that date.
    One due ON that date is "due today", not past due.
  - The possible duplicate RFIs found earlier are kept (each was answered).

Outputs (all saved to outputs/):
  - turnaround_by_discipline.csv
  - turnaround_by_assigned_to.csv
  - turnaround_by_priority.csv
  - open_rfis_past_due.csv
  - rfis_submitted_by_month.csv
  - avg_days_by_discipline.png
  - avg_days_by_priority.png

Run it with:  python rfi_analysis.py
The original rfi_log.csv is only read, never changed.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # draw charts straight to a file (no pop-up window)
import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
DATA_FILE = "rfi_log.csv"
OUTPUT_DIR = Path("outputs")
AS_OF = pd.Timestamp("2026-10-30")  # data export date from README.md

OUTPUT_DIR.mkdir(exist_ok=True)  # make outputs/ if it is not there yet

# ---------------------------------------------------------------------------
# Step 0: Load the data and drop Void RFIs
# ---------------------------------------------------------------------------
# parse_dates turns the date text columns into real dates we can subtract.
df_all = pd.read_csv(
    DATA_FILE, parse_dates=["date_submitted", "date_required", "date_answered"]
)

# Keep everything EXCEPT Void RFIs. Every measure below uses this table.
df = df_all[df_all["status"] != "Void"].copy()

print(f"Loaded {len(df_all)} RFIs; left out {len(df_all) - len(df)} Void RFIs; "
      f"analyzing {len(df)} ({(df['status'] == 'Closed').sum()} Closed, "
      f"{(df['status'] == 'Open').sum()} Open).")
print(f"As-of date: {AS_OF.date()} (data export date). All durations are calendar days.\n")

# ---------------------------------------------------------------------------
# Question 1: Days to answer, by discipline and by assigned_to
# ---------------------------------------------------------------------------
# Only Closed RFIs have an answer date, so turnaround uses those.
closed = df[df["status"] == "Closed"].copy()

# Days to answer = date answered minus date submitted (calendar days).
closed["days_to_answer"] = (closed["date_answered"] - closed["date_submitted"]).dt.days

# "On time" = answered on or before the date it was required.
closed["answered_on_time"] = closed["date_answered"] <= closed["date_required"]


def turnaround_table(group_column):
    """Summarize days_to_answer for each value in group_column."""
    table = closed.groupby(group_column).agg(
        rfis_answered=("days_to_answer", "count"),
        avg_days=("days_to_answer", "mean"),
        median_days=("days_to_answer", "median"),
        fastest_days=("days_to_answer", "min"),
        slowest_days=("days_to_answer", "max"),
        pct_on_time=("answered_on_time", "mean"),  # mean of True/False = share True
    )
    table["pct_on_time"] = table["pct_on_time"] * 100  # turn share into percent
    table = table.round(1).sort_values("avg_days", ascending=False)
    return table


by_discipline = turnaround_table("discipline")
by_assigned = turnaround_table("assigned_to")
by_discipline.to_csv(OUTPUT_DIR / "turnaround_by_discipline.csv")
by_assigned.to_csv(OUTPUT_DIR / "turnaround_by_assigned_to.csv")

print("=" * 72)
print("QUESTION 1: Days to answer (Closed RFIs, calendar days)")
print("=" * 72)
print(f"All Closed RFIs: {len(closed)} answered, "
      f"average {closed['days_to_answer'].mean():.1f} days, "
      f"median {closed['days_to_answer'].median():.0f} days, "
      f"{closed['answered_on_time'].mean() * 100:.1f}% on time.\n")
print("By discipline:")
print(by_discipline.to_string())
print("\nBy assigned to:")
print(by_assigned.to_string())

# --- Chart: average days to answer by discipline -------------------------
# Horizontal bars, slowest at the top, one color (there is only one measure).
chart_data = by_discipline.sort_values("avg_days")  # barh draws bottom-up
BAR_COLOR = "#257de0"   # blue
TEXT_MAIN = "#191919"   # near-black for text
TEXT_SOFT = "#666666"   # gray for axis labels and notes

fig, ax = plt.subplots(figsize=(8, 4.5), dpi=200)
bars = ax.barh(chart_data.index, chart_data["avg_days"], color=BAR_COLOR, height=0.6)

# Write the average (and how many RFIs it is based on) at the end of each bar
for bar, (avg, n) in zip(bars, zip(chart_data["avg_days"], chart_data["rfis_answered"])):
    ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2,
            f"{avg:.1f} days  (n={n})", va="center", fontsize=9, color=TEXT_MAIN)

ax.set_title("Average days to answer an RFI, by discipline",
             loc="left", fontsize=13, color=TEXT_MAIN, pad=12)
ax.set_xlabel("Calendar days from submitted to answered (Closed RFIs only)",
              fontsize=9, color=TEXT_SOFT)
ax.set_xlim(0, chart_data["avg_days"].max() * 1.35)  # room for the labels

# Keep the chart quiet: light vertical grid, no box around the plot
ax.grid(axis="x", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#cccccc")
ax.tick_params(colors=TEXT_SOFT, labelsize=9, length=0)
ax.tick_params(axis="y", labelcolor=TEXT_MAIN)

fig.text(0.01, 0.01, f"Canyon View MOB RFI log, data as of {AS_OF:%b %d, %Y}. Void RFIs excluded.",
         fontsize=8, color=TEXT_SOFT)
fig.tight_layout(rect=(0, 0.03, 1, 1))
fig.savefig(OUTPUT_DIR / "avg_days_by_discipline.png", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------------------
# Question 1b: Are High priority RFIs really answered faster?
# ---------------------------------------------------------------------------
# Project rule (README.md): High = answer due in 3 days, Medium = 7, Low = 10.
# Same rules as above: calendar days, Closed RFIs only, Void left out.
PRIORITY_ORDER = ["High", "Medium", "Low"]
TARGET_DAYS = {"High": 3, "Medium": 7, "Low": 10}

# "Answered late" = answer came back AFTER the date it was required.
closed["answered_late"] = closed["date_answered"] > closed["date_required"]

by_priority = closed.groupby("priority").agg(
    closed_rfis=("days_to_answer", "count"),
    avg_days=("days_to_answer", "mean"),
    median_days=("days_to_answer", "median"),
    answered_late=("answered_late", "sum"),  # sum of True/False = how many True
)
by_priority = by_priority.reindex(PRIORITY_ORDER)  # put rows in High, Medium, Low order
by_priority.insert(0, "target_days", [TARGET_DAYS[p] for p in by_priority.index])
by_priority["pct_late"] = by_priority["answered_late"] / by_priority["closed_rfis"] * 100
by_priority = by_priority.round(1)
by_priority.to_csv(OUTPUT_DIR / "turnaround_by_priority.csv")

print("\nBy priority (target = days allowed by project rules):")
print(by_priority.to_string())

# --- Chart: average days to answer by priority, with the target marked ----
fig, ax = plt.subplots(figsize=(7, 4.2), dpi=200)
x = range(len(by_priority))
bars = ax.bar(x, by_priority["avg_days"], color=BAR_COLOR, width=0.55)

# A short dark-gray line across each bar shows that priority's target
for i, p in enumerate(by_priority.index):
    ax.hlines(TARGET_DAYS[p], i - 0.36, i + 0.36, colors="#444444", linewidth=2, linestyles="--")
    ax.text(i + 0.38, TARGET_DAYS[p], f"target {TARGET_DAYS[p]}",
            va="center", fontsize=8, color=TEXT_SOFT)

# Label each bar with its average and how many RFIs it is based on
for bar, avg, n in zip(bars, by_priority["avg_days"], by_priority["closed_rfis"]):
    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
            f"{avg:.1f} days\n(n={n})", ha="center", va="bottom", fontsize=9, color=TEXT_MAIN)

ax.set_xticks(list(x))
ax.set_xticklabels(by_priority.index)
ax.set_title("Average days to answer an RFI, by priority",
             loc="left", fontsize=13, color=TEXT_MAIN, pad=12)
ax.set_ylabel("Calendar days (Closed RFIs only)", fontsize=9, color=TEXT_SOFT)
ax.set_ylim(0, by_priority["avg_days"].max() * 1.3)  # room for the labels

# Keep the chart quiet: light horizontal grid, no box around the plot
ax.grid(axis="y", color="#e5e5e5", linewidth=0.8)
ax.set_axisbelow(True)
for side in ["top", "right", "left"]:
    ax.spines[side].set_visible(False)
ax.spines["bottom"].set_color("#cccccc")
ax.tick_params(colors=TEXT_SOFT, labelsize=9, length=0)
ax.tick_params(axis="x", labelcolor=TEXT_MAIN, labelsize=10)

fig.text(0.01, 0.01, f"Dashed line = days allowed for that priority. "
         f"Data as of {AS_OF:%b %d, %Y}. Void RFIs excluded.", fontsize=8, color=TEXT_SOFT)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUTPUT_DIR / "avg_days_by_priority.png", facecolor="white")
plt.close(fig)

# ---------------------------------------------------------------------------
# Question 2: Open RFIs past due as of the export date
# ---------------------------------------------------------------------------
open_rfis = df[df["status"] == "Open"].copy()

# Days overdue = as-of date minus the date the answer was required.
# Positive = late, 0 = due today, negative = not due yet.
open_rfis["days_overdue"] = (AS_OF - open_rfis["date_required"]).dt.days
open_rfis["days_open"] = (AS_OF - open_rfis["date_submitted"]).dt.days

past_due = open_rfis[open_rfis["days_overdue"] > 0].sort_values("days_overdue", ascending=False)
due_today = open_rfis[open_rfis["days_overdue"] == 0]
not_yet_due = open_rfis[open_rfis["days_overdue"] < 0]

past_due_cols = ["rfi_id", "subject", "discipline", "assigned_to", "priority",
                 "date_submitted", "date_required", "days_overdue", "days_open",
                 "cost_impact", "schedule_impact_days"]
past_due_out = past_due[past_due_cols].copy()
for col in ["date_submitted", "date_required"]:
    past_due_out[col] = past_due_out[col].dt.strftime("%Y-%m-%d")
past_due_out.to_csv(OUTPUT_DIR / "open_rfis_past_due.csv", index=False)

print()
print("=" * 72)
print(f"QUESTION 2: Open RFIs past due as of {AS_OF.date()}")
print("=" * 72)
print(f"Open RFIs: {len(open_rfis)} | past due: {len(past_due)} | "
      f"due today: {len(due_today)} | not yet due: {len(not_yet_due)}\n")
print(past_due_out.drop(columns=["date_submitted"]).to_string(index=False))
if not due_today.empty:
    print(f"\nDue today (not counted as past due): {', '.join(due_today['rfi_id'])}")
print("\nPast-due count by assigned to:")
print(past_due["assigned_to"].value_counts().to_string())

# ---------------------------------------------------------------------------
# Question 3: RFIs submitted each month
# ---------------------------------------------------------------------------
# to_period("M") turns each date into its month, e.g. 2026-05-14 -> 2026-05.
df["month"] = df["date_submitted"].dt.to_period("M")

# Count by month, split into Closed and Open (Void already removed)
by_month = pd.crosstab(df["month"], df["status"])
by_month["total"] = by_month.sum(axis=1)
by_month.index = by_month.index.astype(str)
by_month.index.name = "month_submitted"
by_month.to_csv(OUTPUT_DIR / "rfis_submitted_by_month.csv")

print()
print("=" * 72)
print("QUESTION 3: RFIs submitted per month (Void excluded)")
print("=" * 72)
print(by_month.to_string())
print(f"\nTotal: {by_month['total'].sum()} | average per month: {by_month['total'].mean():.1f} | "
      f"busiest: {by_month['total'].idxmax()} ({by_month['total'].max()})")
print("Note: 2025-11 starts Nov 14 (first RFI) and 2026-10 ends Oct 30 (export), "
      "so both are partial months.")

print(f"\nSaved tables and chart to {OUTPUT_DIR}/")
