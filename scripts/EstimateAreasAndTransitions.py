"""Reference-based estimates of class areas, net changes and transitions
for the Arshaly district, 1998-2025, with bootstrap confidence intervals.

Input : data/ReferenceSampleWide.csv (1500 locations, four reference labels,
        stratum and area weight of each location).
Output: tables printed to the screen and saved to results/EstimatesOutput.txt.

Requirements: Python 3.9 or later, numpy, pandas.
Run from the repository root:  python scripts/EstimateAreasAndTransitions.py
"""
import os
import sys
import numpy as np
import pandas as pd

YEARS = [1998, 2008, 2018, 2025]
CLASSES = ["Cropland", "Grassland", "Woody vegetation", "Water", "Built-up"]
REPLICATES = 5000
SEED = 20261201

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sample = pd.read_csv(os.path.join(root, "data", "ReferenceSampleWide.csv"))
weight = sample["areaWeightHa"].to_numpy() / 100.0          # km2 per location
total = weight.sum()                                        # district area, km2
labels = {y: sample[f"ref{y}"].to_numpy() for y in YEARS}
strata = sample["stratum2025"].to_numpy()
index_by_stratum = [np.flatnonzero(strata == s) for s in pd.unique(strata)]


def estimates(idx):
    """All point estimates for the locations listed in idx (km2)."""
    w = weight[idx]
    out = {}
    for y in YEARS:
        lab = labels[y][idx]
        for c in CLASSES:
            out[("area", y, c)] = w[lab == c].sum()
    for a, b in zip(YEARS[:-1], YEARS[1:]):
        out[("changed", a, b)] = w[labels[a][idx] != labels[b][idx]].sum()
    for a, b in list(zip(YEARS[:-1], YEARS[1:])) + [(1998, 2025)]:
        la, lb = labels[a][idx], labels[b][idx]
        for c in CLASSES:
            out[("net", a, b, c)] = w[lb == c].sum() - w[la == c].sum()
        for c1 in CLASSES:
            for c2 in CLASSES:
                out[("flow", a, b, c1, c2)] = w[(la == c1) & (lb == c2)].sum()
    # accuracy of the 2025 map (the stratum is the 2025 map class)
    out[("accuracy2025",)] = w[strata[idx] == labels[2025][idx]].sum() / w.sum() * 100
    return out


point = estimates(np.arange(len(sample)))
keys = list(point)
rng = np.random.default_rng(SEED)
boot = np.empty((REPLICATES, len(keys)))
for r in range(REPLICATES):
    # resampling with replacement within strata; the four labels of a
    # location stay together, so the dependence between dates is kept
    idx = np.concatenate([rng.choice(i, size=len(i), replace=True) for i in index_by_stratum])
    e = estimates(idx)
    boot[r] = [e[k] for k in keys]
low = dict(zip(keys, np.percentile(boot, 2.5, axis=0)))
high = dict(zip(keys, np.percentile(boot, 97.5, axis=0)))

lines = []
say = lines.append
say(f"District area represented by the sample: {total:.1f} km2; locations: {len(sample)}")
say("")
say("1. Class areas, km2 (share of the district, %; 95% bootstrap interval, km2)")
for y in YEARS:
    for c in CLASSES:
        k = ("area", y, c)
        say(f"   {y}  {c:<17} {point[k]:7.0f}  ({point[k] / total * 100:4.1f}%;  {low[k]:5.0f} to {high[k]:5.0f})")
say("")
say("2. Net change of class area, km2 (percentage points of the district; 95% interval, percentage points)")
for a, b in list(zip(YEARS[:-1], YEARS[1:])) + [(1998, 2025)]:
    for c in CLASSES:
        k = ("net", a, b, c)
        say(f"   {a}-{b}  {c:<17} {point[k]:+7.0f}  ({point[k] / total * 100:+5.1f};  "
            f"{low[k] / total * 100:+5.1f} to {high[k] / total * 100:+5.1f})")
say("")
say("3. Share of the district that changed class, % per year")
for a, b in zip(YEARS[:-1], YEARS[1:]):
    k = ("changed", a, b)
    say(f"   {a}-{b}  {point[k] / total * 100 / (b - a):.2f}")
say("")
say("4. Transition matrices, km2 (rows: earlier date; columns: later date)")
for a, b in list(zip(YEARS[:-1], YEARS[1:])) + [(1998, 2025)]:
    say(f"   {a}-{b}")
    say("   " + " " * 18 + "".join(f"{c[:9]:>10}" for c in CLASSES))
    for c1 in CLASSES:
        say(f"   {c1:<18}" + "".join(f"{point[('flow', a, b, c1, c2)]:10.0f}" for c2 in CLASSES))
say("")
say("5. Exchange between cropland and grassland, km2 (95% bootstrap interval)")
for a, b in list(zip(YEARS[:-1], YEARS[1:])) + [(1998, 2025)]:
    for c1, c2 in (("Cropland", "Grassland"), ("Grassland", "Cropland")):
        k = ("flow", a, b, c1, c2)
        say(f"   {a}-{b}  {c1} to {c2:<10} {point[k]:6.0f}  ({low[k]:4.0f} to {high[k]:4.0f})")
say("")
k = ("accuracy2025",)
say(f"6. Overall accuracy of the 2025 map against the reference labels: {point[k]:.1f}% "
    f"({low[k]:.1f} to {high[k]:.1f})")

text = "\n".join(lines)
print(text)
os.makedirs(os.path.join(root, "results"), exist_ok=True)
with open(os.path.join(root, "results", "EstimatesOutput.txt"), "w", encoding="utf-8") as f:
    f.write(text + "\n")
