import glob
import re
from pathlib import Path

import pandas as pd

CAN_DETECT = {  # rough catalog sizes from each tool's docs
    "python": 2200,
    "java": 460,
    "javascript": 285,
    "cpp": 150,
}

# ------------------------------------------------------------------
# load all per-codebase CSVs
# ------------------------------------------------------------------
rows = []
for f in sorted(glob.glob("results/features_*.csv")):
    try:
        df = pd.read_csv(f)
    except Exception:
        continue
    if df.empty:
        continue
    stem = Path(f).stem.replace("features_", "")
    m = re.match(r"^(?P<lang>[^_]+)_(?P<author>.+)_(?P<half>good|bad)$", stem)
    if not m:
        continue
    df["_lang"] = m.group("lang")
    df["_author"] = m.group("author")
    df["_half"] = m.group("half")
    rows.append(df)
data = pd.concat(rows, ignore_index=True)
real = data[data.rule_id != "_scan_summary"]


# ------------------------------------------------------------------
# Table 1: What We Built — per language
# ------------------------------------------------------------------
print("=== Table 1: What We Built ===")
print("Language  | Tools | Can detect | Fired | Angles")
print("-" * 90)
for lang in sorted(real._lang.dropna().unique()):
    sub = real[real._lang == lang]
    n_tools = sub.tool.nunique()
    n_fired = sub.rule_id.nunique()
    cats = ", ".join(sorted(sub.category.dropna().unique()))
    can = CAN_DETECT.get(lang, "?")
    print(f"{lang:<10} {n_tools:>5}  ~{can:<8} {n_fired:>5}  {cats}")
tot_tools = real.tool.nunique()
tot_fired = real.rule_id.nunique()
tot_can = sum(CAN_DETECT.values())
tot_cats = ", ".join(sorted(real.category.dropna().unique()))
print(f"TOTAL      {tot_tools:>5}  ~{tot_can:<8} {tot_fired:>5}  {tot_cats}")


# ------------------------------------------------------------------
# Table 2: Sanity check — negative-signal density (avg across codebases per language)
# ------------------------------------------------------------------
print("\n=== Table 2: Negative-signal density (avg across codebases) ===")
viol = real[(real.metric == "violation") & (real.aggregation == "density_per_kloc")]
# per (codebase, language, half): sum density across all rules
per_codebase = viol.groupby(["_lang", "_half", "_author"]).value.sum().reset_index()
agg = per_codebase.groupby(["_lang", "_half"]).value.mean().unstack(fill_value=0)

print(f"Language    | Good (per KLOC) | Bad (per KLOC) | Gap")
print("-" * 60)
for lang in sorted(agg.index):
    g = agg.loc[lang, "good"] if "good" in agg.columns else 0
    b = agg.loc[lang, "bad"] if "bad" in agg.columns else 0
    gap = b / g if g > 0 else float("inf")
    print(f"{lang:<10}  {g:>14.1f}   {b:>14.1f}   {gap:>5.1f}x")


# ------------------------------------------------------------------
# Table 3: Neutral metrics (Python radon) — avg across all python codebases per half
# ------------------------------------------------------------------
print("\n=== Table 3: Neutral metrics (Python, radon) ===")
py = real[(real._lang == "python") & (real.tool == "radon")]

def avg(metric, agg_name="mean"):
    sub = py[(py.metric == metric) & (py.aggregation == agg_name)]
    return sub.groupby("_half").value.mean()

cc = avg("cyclomatic_complexity")
mi = avg("maintainability_index")
loc = py[(py.metric == "loc") & (py.aggregation == "sum")].groupby(["_half", "_author"]).value.sum().groupby("_half").mean()
com = py[(py.metric == "comments") & (py.aggregation == "sum")].groupby(["_half", "_author"]).value.sum().groupby("_half").mean()
com_ratio = com / loc

print(f"Metric                       | Good   | Bad    | Expected")
print("-" * 65)
print(f"{'Cyclomatic complexity (avg)':<28}  {cc.get('good',0):>5.2f}  {cc.get('bad',0):>5.2f}   higher on bad")
print(f"{'Maintainability index':<28}  {mi.get('good',0):>5.1f}  {mi.get('bad',0):>5.1f}   lower on bad")
print(f"{'Comment ratio':<28}  {com_ratio.get('good',0):>5.3f}  {com_ratio.get('bad',0):>5.3f}   lower on bad")

print("\n=== Raw counts (for sanity) ===")
print(f"Codebases:     {data._author.nunique()} pairs across {data._lang.nunique()} languages = {data.groupby(['_lang','_author','_half']).ngroups} codebases")
print(f"Languages:     {sorted(data._lang.unique())}")


""""
=== Table 1: What We Built ===
Language  | Tools | Can detect | Fired | Angles
------------------------------------------------------------------------------------------
c              1  ~?           10  Style
java           2  ~460         23  Complexity, Style
js             2  ~?            5  Duplication, Style
python         4  ~2200       104  Complexity, Documentation, Maintainability, Performance, Security, Size, Style, Types
TOTAL          9  ~3095       142  Complexity, Documentation, Duplication, Maintainability, Performance, Security, Size, Style, Types

=== Table 2: Negative-signal density (avg across codebases) ===
Language    | Good (per KLOC) | Bad (per KLOC) | Gap
------------------------------------------------------------
c                     14.5             59.9     4.1x
java                1130.4           1430.2     1.3x
js                     0.0             25.8     infx
python               515.3           1119.7     2.2x

=== Table 3: Neutral metrics (Python, radon) ===
Metric                       | Good   | Bad    | Expected
-----------------------------------------------------------------
Cyclomatic complexity (avg)    2.95   4.61   higher on bad
Maintainability index          60.0   48.5   lower on bad
Comment ratio                 0.053  0.037   lower on bad

=== Raw counts (for sanity) ===
Codebases:     13 pairs across 4 languages = 26 codebases
Languages:     ['c', 'java', 'js', 'python']
"""
