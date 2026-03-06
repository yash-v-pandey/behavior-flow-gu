# Stats Output Guide

The stats file contains two sections: **TransitionStats** and **Statistics**.

---

## TransitionStats (B.SOiD.labels)

This section asks: **"Do the two groups have different behavioral transition patterns overall?"**

It compares the average transition matrices of each group using a bootstrapping approach.

### Fields

- **distance**: The observed difference between the two groups' average transition matrices (sum of absolute differences). A larger number means the groups transition between behaviors more differently.

- **bootstraps**: A list of 1000 distances computed after randomly shuffling the group labels. This creates a null distribution — what the distance would look like if group membership didn't matter.

- **percentile**: Where the observed distance falls in the null distribution (as a percentile). A low percentile (e.g., < 5%) means the observed distance is smaller than most random shuffles — the groups are *not* very different. A high percentile (e.g., > 95%) means the groups are more different than you'd expect by chance.

- **sigma**: The observed distance expressed as a z-score relative to the null distribution. Negative means the observed distance is *below* the null mean (groups are similar); positive means it's *above* (groups are different).

- **p.value**: One-tailed p-value derived from sigma. A small p-value (< 0.05) suggests the groups have genuinely different transition patterns.

### transitions table

This is a per-transition breakdown. Each row is one specific transition (e.g., behavior 30 -> behavior 40).

| Column | Meaning |
|--------|---------|
| **from** | Source behavior |
| **to** | Target behavior |
| **p.value** | t-test p-value comparing that specific transition probability between the two groups |
| **0** | Mean transition probability in group 0 |
| **1** | Mean transition probability in group 1 |
| **FC** | Fold change (group 0 / group 1). `Inf` means the transition only occurs in group 0 |
| **FDR** | False discovery rate (p-value corrected for multiple comparisons using Benjamini-Yekutieli). Use this instead of raw p-value to determine significance |

---

## Statistics

This section asks: **"Do the two groups differ in how much they use each behavior?"**

It runs t-tests on the report data (behavior counts and frame durations) for every behavior label.

### Fields

| Column | Meaning |
|--------|---------|
| **name** | The behavior feature being tested (e.g., `X40.count` = count of behavior 40, `X40.nframes` = number of frames spent in behavior 40) |
| **p** | t-test p-value |
| **0** | Mean value in group 0 |
| **1** | Mean value in group 1 |
| **FC** | Fold change (group 0 / group 1) |
| **FDR** | Corrected p-value (Benjamini-Yekutieli). Use this for significance |

Results are sorted by p-value (most significant first). There are separate tables for each label type (`frame` and `B.SOiD.labels`).

---

## Quick interpretation checklist

1. **Overall group difference?** Check TransitionStats `p.value`. If < 0.05, the groups have meaningfully different transition patterns.
2. **Which transitions drive the difference?** Look at the `transitions` table, filter by `FDR < 0.05`.
3. **Which behaviors are used differently?** Look at the `Statistics` section (B.SOiD.labels table), filter by `FDR < 0.05`.
