"""
check_duplicates.py

Checks the RFI log (rfi_log.csv) for three kinds of duplicates:
  1. RFI numbers (rfi_id) that appear more than once
  2. Rows that are exact copies of another row (every column identical)
  3. Possible duplicate questions: RFIs with the same subject that were
     submitted within 14 calendar days of each other

Results are printed to the screen and saved as CSV files in outputs/.
The original rfi_log.csv is only read, never changed.

Run it with:  python check_duplicates.py
"""

from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Settings you might want to change
# ---------------------------------------------------------------------------
WINDOW_DAYS = 14                 # "within 14 days" -> calendar days, inclusive
DATA_FILE = "rfi_log.csv"
OUTPUT_DIR = Path("outputs")

# Make the outputs folder if it does not exist yet
OUTPUT_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Step 0: Load the data
# ---------------------------------------------------------------------------
# dtype=str reads every column as plain text, so nothing gets silently
# changed (for example "RFI-001" stays exactly as written).
df = pd.read_csv(DATA_FILE, dtype=str)

# Turn the submit date text into a real date so we can subtract dates.
df["date_submitted"] = pd.to_datetime(df["date_submitted"])

print(f"Loaded {len(df)} rows from {DATA_FILE}\n")

# ---------------------------------------------------------------------------
# Check 1: RFI numbers that appear more than once
# ---------------------------------------------------------------------------
# duplicated(keep=False) marks EVERY row whose rfi_id is shared with another
# row (not just the second copy), so we can see all of them side by side.
dup_id_rows = df[df["rfi_id"].duplicated(keep=False)].sort_values("rfi_id")
dup_id_rows.to_csv(OUTPUT_DIR / "dup_check_1_repeated_rfi_ids.csv", index=False)

print("=" * 70)
print("CHECK 1: RFI numbers that appear more than once")
print("=" * 70)
if dup_id_rows.empty:
    print("None found. Every rfi_id is unique.")
else:
    print(dup_id_rows[["rfi_id", "date_submitted", "subject", "status"]].to_string(index=False))

# Bonus check: gaps in the numbering (e.g. RFI-116 then RFI-118).
# We pull the number out of "RFI-###" and compare against a full 1..max list.
numbers = df["rfi_id"].str.extract(r"(\d+)")[0].astype(int)
missing = sorted(set(range(1, numbers.max() + 1)) - set(numbers))
if missing:
    print(f"Note: these RFI numbers are missing from the sequence: {missing}")
else:
    print(f"Numbering is continuous from RFI-001 to RFI-{numbers.max():03d} (no gaps).")

# ---------------------------------------------------------------------------
# Check 2: Rows that are exact copies
# ---------------------------------------------------------------------------
# A row counts as an exact copy only if EVERY column matches another row.
exact_dup_rows = df[df.duplicated(keep=False)]
exact_dup_rows.to_csv(OUTPUT_DIR / "dup_check_2_exact_copy_rows.csv", index=False)

print()
print("=" * 70)
print("CHECK 2: Rows that are exact copies of another row")
print("=" * 70)
if exact_dup_rows.empty:
    print("None found. No two rows are identical in every column.")
else:
    print(exact_dup_rows.to_string(index=False))

# ---------------------------------------------------------------------------
# Check 3: Same subject submitted within 14 days
# ---------------------------------------------------------------------------
# First, make a "cleaned" copy of the subject for matching: lowercase and
# with extra spaces removed, so "Roof Drain" and "roof  drain " still match.
df["subject_key"] = (
    df["subject"].str.lower().str.strip().str.split().str.join(" ")
)

# Pair up every RFI with every other RFI that has the same subject.
# (merge on subject_key = "join the table to itself where subjects match")
pairs = df.merge(df, on="subject_key", suffixes=("_a", "_b"))

# Keep each pair only once, with the lower RFI number as "a".
# This also drops an RFI being paired with itself.
pairs = pairs[pairs["rfi_id_a"] < pairs["rfi_id_b"]]

# Days between the two submit dates (always a positive number)
pairs["days_apart"] = (pairs["date_submitted_b"] - pairs["date_submitted_a"]).dt.days.abs()

# Keep only the pairs submitted within the window (0 to 14 days apart)
close_pairs = pairs[pairs["days_apart"] <= WINDOW_DAYS].copy()

# Add a couple of helpful yes/no columns for reviewing the pairs
close_pairs["same_submitter"] = close_pairs["submitted_by_a"] == close_pairs["submitted_by_b"]
close_pairs["either_is_void"] = (close_pairs["status_a"] == "Void") | (close_pairs["status_b"] == "Void")

# Choose and order the columns for the output table
report_cols = [
    "rfi_id_a", "rfi_id_b", "subject_a", "days_apart",
    "date_submitted_a", "date_submitted_b",
    "submitted_by_a", "submitted_by_b", "same_submitter",
    "status_a", "status_b", "either_is_void",
]
close_pairs = (
    close_pairs[report_cols]
    .rename(columns={"subject_a": "subject"})
    .sort_values(["date_submitted_a", "rfi_id_a"])
)
# Show dates without the time part
for col in ["date_submitted_a", "date_submitted_b"]:
    close_pairs[col] = close_pairs[col].dt.strftime("%Y-%m-%d")

close_pairs.to_csv(OUTPUT_DIR / "dup_check_3_same_subject_within_14_days.csv", index=False)

print()
print("=" * 70)
print(f"CHECK 3: Same subject submitted within {WINDOW_DAYS} calendar days")
print("=" * 70)
n_subjects_repeat = (df["subject_key"].value_counts() > 1).sum()
print(f"{df['subject_key'].nunique()} different subjects in the log; "
      f"{n_subjects_repeat} of them are used on more than one RFI.")
print(f"Pairs of RFIs with the same subject AND submitted within {WINDOW_DAYS} days: {len(close_pairs)}")
rfis_involved = pd.unique(close_pairs[["rfi_id_a", "rfi_id_b"]].values.ravel())
print(f"Distinct RFIs involved in those pairs: {len(rfis_involved)}")
print(f"Pairs where one of the two RFIs is already marked Void: {close_pairs['either_is_void'].sum()}")
print()
if not close_pairs.empty:
    print(close_pairs[["rfi_id_a", "rfi_id_b", "subject", "days_apart",
                       "date_submitted_a", "date_submitted_b",
                       "same_submitter", "status_a", "status_b"]].to_string(index=False))

# For context: Void RFIs that are NOT in any close pair (withdrawn for
# some other reason, or a duplicate of something further apart in time).
void_ids = set(df.loc[df["status"] == "Void", "rfi_id"])
void_not_paired = sorted(void_ids - set(rfis_involved))
print()
print(f"Void RFIs not caught by Check 3: {void_not_paired if void_not_paired else 'none'}")

print()
print(f"Saved result tables to the {OUTPUT_DIR}/ folder.")
