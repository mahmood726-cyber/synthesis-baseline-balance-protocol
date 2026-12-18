"""Figures from results/results.json and results/posthoc.json. usage: python code/figures.py"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import chi2

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "results" / "results.json").read_text())
P = json.loads((ROOT / "results" / "posthoc.json").read_text())
(ROOT / "figures").mkdir(exist_ok=True)

# Figure 1: observed / expected by threshold
alphas = ["0.05", "0.01", "0.001", "0.0001", "1e-06"]
labels = ["0.05", "0.01", "0.001", "1e-4", "1e-6"]
fig, ax = plt.subplots(figsize=(7, 4.5))
for key, name, st, col, mk in (("main", "Randomised (main)", "-", "black", "o"), ("pos", "Non-randomised (positive control)", "--", "#D55E00", "s"),
                               ("neg", "Randomised, industry phase 3 masked (negative control)", "-.", "#0072B2", "^"),
                               ("synthetic_null_main", "Synthetic null", ":", "#009E73", "d")):
    xs = range(len(alphas))
    ys = [R[key]["by_alpha"][a]["ratio"] for a in alphas]
    ax.plot(xs, [max(y, 1e-1) for y in ys], st, marker=mk, color=col, label=name)
ax.axhline(1, color="grey", lw=0.8)
ax.set_yscale("log")
ax.set_xticks(range(len(alphas)))
ax.set_xticklabels(labels)
ax.set_xlabel("Mid-p threshold (table counted if mid-p is below it)")
ax.set_ylabel("Observed / expected number of tables")
ax.grid(axis="y", alpha=0.3)
ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig(ROOT / "figures" / "figure1.png", dpi=300)
plt.close()

# Figure 2: tail excess per 1000 tables by subgroup (main), exact Poisson limits on O
def row(label, d):
    o, e, n = d["O"], d["E"], d["tables"]
    lo = 0.0 if o == 0 else chi2.ppf(0.025, 2 * o) / 2
    hi = chi2.ppf(0.975, 2 * (o + 1)) / 2
    return label, 1000 * (o - e) / n, 1000 * (lo - e) / n, 1000 * (hi - e) / n
S = R["main"]["subgroups"]
rows = [row("All tables", R["main"]["tail"])]
for fam, nm in (("sex", "Sex"), ("age", "Age"), ("race_ethnicity", "Race or ethnicity"), ("other", "Other variables")):
    rows.append(row(nm, S["tail_rate_family_" + fam]))
rows.append(row("Industry lead sponsor", P["by_sponsor"]["industry"]))
rows.append(row("Other lead sponsor", P["by_sponsor"]["other"]))
rows.append(row("Under 100 participants", P["by_size"]["lt100"]))
rows.append(row("100 to 999", P["by_size"]["100_999"]))
rows.append(row("1000 or more", P["by_size"]["1000plus"]))
rows.append(row("Baseline N = started", S["tail_rate_baseline_N_equal"]))
rows.append(row("Baseline N differs", S["tail_rate_baseline_N_differs"]))
fig, ax = plt.subplots(figsize=(7, 5.5))
ys = list(range(len(rows)))[::-1]
for y, (nm, d, lo, hi) in zip(ys, rows):
    ax.errorbar([d], [y], xerr=[[d - lo], [hi - d]], fmt="o", color="black", capsize=3)
ax.set_yticks(ys)
ax.set_yticklabels([r[0] for r in rows])
ax.axvline(1, color="#D55E00", ls="--", lw=1)
ax.axvline(0, color="grey", lw=0.8)
ax.set_xlabel("Excess per 1,000 tables with mid-p below 1e-4\n(observed minus expected; dashed line = margin 1 per 1,000)")
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(ROOT / "figures" / "figure2.png", dpi=300)
plt.close()
print("figures ok")
