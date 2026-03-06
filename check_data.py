"""
Check processed_labels_pose CSVs by simulating the full R pipeline:
  1. LoadFromCSVs (read.table with header=T, as.character)
  2. SmoothLabels_US (integration_period=5)
  3. AddTransitionMatrixData (the step that errors)

Reproduces the R logic exactly and reports which file + column
will cause the table() error.
"""

import os
import csv
import re
import sys
from pathlib import Path
from collections import Counter

DATA_DIR = Path("MyData/processed_labels_pose")
INTEGRATION_PERIOD = 5


def r_column_name(name):
    """Simulate R's make.names / check.names=TRUE: replaces
    non-alphanumeric chars with dots."""
    return re.sub(r'[^A-Za-z0-9.]', '.', name)


def periodsum(x_bool, window):
    """Port of the R periodsum function. x_bool is a list of 0/1 ints.
    R uses 1-based indexing: max(0, i-window) to min(length, i+window).
    In 0-based Python that's max(0, i-window+1-1)=max(0,i-window) to min(n-1, i+window-1+1-1)...

    Actually let's just replicate R's 1-based logic exactly."""
    n = len(x_bool)
    res = [0] * n
    for i_r in range(1, n + 1):  # 1-based like R
        lo = max(0, i_r - window)  # R: max(0, i-window), but 0 in R indexing means nothing, effectively 1
        hi = min(n, i_r + window)  # R: min(length(x), i+window)
        # R range lo:hi is inclusive on both sides, 1-based
        # but lo can be 0, which in R just means start from 1
        # convert to 0-based python: indices lo-1 to hi-1 inclusive
        # but if lo==0, R's 0-index is ignored so effectively starts at 1 → index 0 in python
        lo_py = max(0, lo - 1)
        hi_py = hi  # hi is 1-based inclusive, so hi_py = hi (exclusive in python slice)
        res[i_r - 1] = sum(x_bool[lo_py:hi_py])
    return res


def smooth_label(values, integration_period):
    """Port of R's SmoothLabel function."""
    n = len(values)
    if n == 0:
        return values

    # unique preserving order (like R)
    seen = set()
    types = []
    for v in values:
        if v not in seen:
            seen.add(v)
            types.append(v)

    # Build matrix: one column per unique type
    mat = []  # list of columns, each column is a list of length n
    for t in types:
        x_bool = [1 if v == t else 0 for v in values]
        mat.append(periodsum(x_bool, integration_period))

    # For each row, find which.max (1-based index of first max)
    result = []
    for row_idx in range(n):
        best_col = 0
        best_val = mat[0][row_idx]
        for col_idx in range(1, len(types)):
            if mat[col_idx][row_idx] > best_val:
                best_val = mat[col_idx][row_idx]
                best_col = col_idx
        result.append(types[best_col])

    return result


def simulate_r_transvector(lab):
    """
    Replicate the R transition vector logic exactly:
      transvector <- na.omit(lab[lab[2:length(lab)] != lab[1:(length(lab)-1)]])

    lab is a list of strings (or None for NA).
    Returns (transvector_len, diagnostics_dict).
    """
    n = len(lab)
    if n < 2:
        return 0, {"reason": f"only {n} data points"}

    # Step 1: comparison = lab[2:n] != lab[1:(n-1)], length n-1
    # In R, NA != anything = NA
    comparison = []
    for i in range(n - 1):
        a = lab[i]
        b = lab[i + 1]
        if a is None or b is None:
            comparison.append(None)
        else:
            comparison.append(a != b)

    # Step 2: R recycles comparison (length n-1) to index lab (length n)
    # The n-th element uses comparison[0] (recycled)
    recycled = comparison + [comparison[0]]

    # Step 3: lab[recycled] — True keeps element, False drops, NA gives NA
    filtered = []
    for i in range(n):
        b = recycled[i]
        if b is None:
            filtered.append(None)  # lab[NA] → NA
        elif b:
            filtered.append(lab[i])
        # False: element not selected

    # Step 4: na.omit
    transvector = [x for x in filtered if x is not None]

    na_count = sum(1 for v in lab if v is None)
    na_in_comp = sum(1 for c in comparison if c is None)
    n_unique = len(set(v for v in lab if v is not None))

    diag = {
        "n_values": n,
        "n_na": na_count,
        "n_unique": n_unique,
        "na_in_comparison": na_in_comp,
        "transvector_len": len(transvector),
    }
    return len(transvector), diag


def check_file(filepath):
    """Check a single CSV file through the full pipeline. Returns list of problems."""
    problems = []

    try:
        with open(filepath, "r", newline="") as f:
            reader = csv.DictReader(f, delimiter=",")
            raw_columns = reader.fieldnames
            if not raw_columns:
                problems.append({"file": filepath.name, "issue": "NO COLUMNS / EMPTY FILE"})
                return problems

            # Simulate R's check.names=TRUE
            r_columns = [r_column_name(c) for c in raw_columns]
            col_map = dict(zip(raw_columns, r_columns))

            # Read all data as character (like R's as.character)
            data = {rc: [] for rc in r_columns}
            row_count = 0
            for row in reader:
                row_count += 1
                for raw_col, r_col in col_map.items():
                    val = row.get(raw_col, "")
                    if val == "" or val.upper() == "NA" or val.upper() == "NAN":
                        data[r_col].append(None)
                    else:
                        data[r_col].append(str(val))

            if row_count == 0:
                problems.append({"file": filepath.name, "issue": "FILE HAS 0 DATA ROWS"})
                return problems

            # Check each column (R treats ALL columns as labels, including 'frame')
            for r_col in r_columns:
                raw_values = data[r_col]

                # --- Step 1: Smooth (like SmoothLabels_US with integration_period=5) ---
                non_none = [v for v in raw_values if v is not None]
                if len(non_none) == 0:
                    problems.append({
                        "file": filepath.name,
                        "column": r_col,
                        "issue": "ALL values are NA/empty",
                        "stage": "raw data",
                    })
                    continue

                smoothed = smooth_label(raw_values, INTEGRATION_PERIOD)

                # --- Step 2: Check transition matrix logic ---
                tv_len, diag = simulate_r_transvector(smoothed)

                will_error = tv_len < 2

                if will_error:
                    reason = f"transvector length = {tv_len} after smoothing (need >= 2)"
                    if diag["n_na"] > 0:
                        reason += f" | {diag['n_na']}/{diag['n_values']} smoothed values are NA"
                    if diag["n_unique"] <= 1:
                        reason += f" | only {diag['n_unique']} unique value(s) after smoothing (no transitions possible)"
                    if diag["na_in_comparison"] > 0:
                        reason += f" | {diag['na_in_comparison']} consecutive comparisons are NA"

                    # Also show raw data stats for context
                    raw_na = sum(1 for v in raw_values if v is None)
                    raw_unique = len(set(v for v in raw_values if v is not None))

                    problems.append({
                        "file": filepath.name,
                        "column": r_col,
                        "issue": reason,
                        "stage": "after smoothing",
                        "raw_rows": len(raw_values),
                        "raw_na": raw_na,
                        "raw_unique": raw_unique,
                        "smoothed_unique": diag["n_unique"],
                        "transvector_len": tv_len,
                    })

    except Exception as e:
        problems.append({"file": filepath.name, "issue": f"COULD NOT READ FILE: {e}"})

    return problems


def main():
    if not DATA_DIR.exists():
        print(f"ERROR: Directory {DATA_DIR} not found")
        sys.exit(1)

    csv_files = sorted(DATA_DIR.glob("*.csv"))
    print(f"Scanning {len(csv_files)} files in {DATA_DIR}/")
    print(f"Simulating: LoadFromCSVs -> SmoothLabels_US(integration_period={INTEGRATION_PERIOD}) -> AddTransitionMatrixData")
    print()

    all_problems = []
    files_with_problems = set()

    for idx, f in enumerate(csv_files):
        if (idx + 1) % 50 == 0:
            print(f"  ... checked {idx + 1}/{len(csv_files)} files")
        problems = check_file(f)
        if problems:
            all_problems.extend(problems)
            files_with_problems.add(f.name)

    print()
    if not all_problems:
        print("No problems found. All files should work with AddTransitionMatrixData.")
    else:
        print(f"{'='*80}")
        print(f"FOUND {len(all_problems)} PROBLEM(S) across {len(files_with_problems)} file(s)")
        print(f"These WILL cause the table() error in AddTransitionMatrixData:")
        print(f"{'='*80}\n")

        for p in all_problems:
            print(f"  FILE:   {p['file']}")
            if "column" in p:
                print(f"  COLUMN: {p['column']}")
            print(f"  ISSUE:  {p['issue']}")
            if "raw_rows" in p:
                print(f"    raw data:     {p['raw_rows']} rows, {p['raw_na']} NAs, {p['raw_unique']} unique values")
                print(f"    after smooth: {p['smoothed_unique']} unique values, transvector length = {p['transvector_len']}")
            print()

    print(f"Summary: {len(csv_files)} files checked, "
          f"{len(files_with_problems)} with problems, "
          f"{len(all_problems)} total issues")


if __name__ == "__main__":
    main()
