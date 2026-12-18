"""Study 76 orchestration.

  python code/run.py build  --aact DIR          (stage 1, local data only)
  python code/run.py design                      (pilot split: expected counts only; chooses the margin; no observed p printed)
  python code/run.py pilot                       (pilot split: controls, synthetic null, pipeline checks)
  python code/run.py main                        (ONCE, after PROTOCOL.sha256 verifies; main split)
Aggregates go to pilot/ and results/. Per-table rows stay in data/ (git-ignored) and are never published.
"""
import argparse
import hashlib
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A  # noqa: E402
import common as C  # noqa: E402

PHI_DESIGN = 2.0          # pessimistic dispersion assumed for the margin rule (not estimated from any outcome)
SIM_REPS = 400
REPLICATE_TO_MAIN = 4     # main split is ~4x the pilot split (8 of 10 buckets vs 2 of 10)
TRUE_RATIOS = (1.0, 1.1, 1.2, 1.3, 1.5, 2.0)


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def verify_frozen():
    lst = ROOT / "PROTOCOL.sha256"
    if not lst.exists():
        raise SystemExit("PROTOCOL.sha256 missing: protocol is not frozen; refusing to run the main sample")
    bad = []
    for line in lst.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        h, name = line.split(None, 1)
        name = name.strip().lstrip("*")
        if sha(ROOT / name) != h:
            bad.append(name)
    if bad:
        raise SystemExit("frozen file(s) changed, refusing to run the main sample: " + ", ".join(bad))


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8")


def rows_for(split, tables_path):
    return [r for r in A.load_tables(tables_path) if r["split"] == split and A.stratum_of(r)]


def by_stratum(rows):
    return {s: [r for r in rows if s in A.stratum_of(r)] for s in ("main", "pos", "neg")}


def synthetic_null_rows(rows, seed=76):
    """Replace each table by one drawn from its own null (margins fixed). Pipeline control: O/E must be ~1."""
    out = []
    for i, r in enumerate(rows):
        a = C.clean_counts(r["counts"])
        if a is None:
            continue
        rng = np.random.default_rng([seed, i])
        col = a.sum(axis=0)
        x = rng.multivariate_hypergeometric(col, int(a[0].sum()))
        q = dict(r)
        q["counts"] = [x.tolist(), (col - x).tolist()]
        out.append(q)
    return out


def cmd_design(a):
    rows = A.compute(rows_for("pilot", a.tables))
    out = {"split": "pilot", "note": "expected counts only; observed p values are not read in this function"}
    strata = by_stratum(rows)
    tv = tb = None
    for s, rs in strata.items():
        d = A.design_only(rs)
        out[s] = {"tables": d["tables"], "trials": d["trials"], "E_p<0.01": d["E"], "E_body": d["E_body"],
                  "E_tail_p<1e-4": d["E_tail"]}
        if s == "main":
            tv, tb = d["trial_E"], d["trial_E_body"]
    e_main = np.tile(tb, REPLICATE_TO_MAIN)
    out["expected_main_E_body_approx"] = float(e_main.sum())
    out["expected_main_tables_approx"] = out["main"]["tables"] * REPLICATE_TO_MAIN

    def p_consistent(m):
        return C.simulate_verdicts(e_main, 1.0, m, PHI_DESIGN, SIM_REPS, 76)["consistent with chance"]

    margin = C.choose_margin(p_consistent)
    out["body_margin_rule"] = (f"smallest candidate in (1.10,1.15,1.20,1.25,1.30,1.40,1.50) with P(consistent|true ratio 1, "
                               f"dispersion {PHI_DESIGN}) >= 0.90, simulated with {SIM_REPS} reps on expected body counts")
    out["body_margin"] = margin
    out["tail_margin_per_table"] = C.TAIL_MARGIN
    pw = {}
    for phi in (1.0, 2.0, 3.0):
        for tr in TRUE_RATIOS:
            pw[f"body phi={phi} true={tr}"] = C.simulate_verdicts(e_main, tr, margin, phi, SIM_REPS, 77)
    out["power_body"] = pw
    # tail: precision from the null expectation (no outcome): Poisson noise floor
    n_main = out["expected_main_tables_approx"]
    et = out["main"]["E_tail_p<1e-4"] * REPLICATE_TO_MAIN
    from scipy.stats import poisson
    pt = {}
    for rate in (0.0, 0.0005, 0.001, 0.002, 0.003, 0.005):
        lam = et + rate * n_main
        v = {"excess": 0.0, "consistent with chance": 0.0, "inconclusive": 0.0}
        for o in range(0, int(lam + 12 * np.sqrt(lam + 1)) + 20):
            pr = poisson.pmf(o, lam)
            m_ = max(o, 1)
            ci = C.rate_ci(np.ones(o) if o else [0.0], np.full(m_, et / m_), n_main)
            v[C.verdict_rate(ci)] += pr
        pt[f"tail true excess rate={rate}"] = v
    out["power_tail_poisson"] = pt
    write_json(ROOT / "pilot" / "design.json", out)
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("power")}, indent=1))


def cmd_pilot(a):
    d = json.loads((ROOT / "pilot" / "design.json").read_text(encoding="utf-8"))
    margin = {"body": d["body_margin"], "tail": d["tail_margin_per_table"]}
    rows = A.compute(rows_for("pilot", a.tables))
    strata = by_stratum(rows)
    out = {"split": "pilot", "margins": margin}
    for s, rs in strata.items():
        out[s] = A.summarise(rs, margin)
    out["synthetic_null_main"] = A.summarise(A.compute(synthetic_null_rows(strata["main"])), margin, full=True)
    write_json(ROOT / "pilot" / "pilot_results.json", out)
    for s in ("pos", "neg", "main", "synthetic_null_main"):
        t, b_ = out[s]["tail"], out[s]["body"]
        print(s, out[s]["tables"], "tables", "TAIL O", t["O"], "E", round(t["E"], 2), "delta", round(t["delta"], 5),
              out[s].get("tail_verdict"), "| BODY O", b_["O"], "E", round(b_["E"], 1), "ratio", round(b_["ratio"], 3),
              round(b_["lo"], 3), round(b_["hi"], 3), out[s].get("body_verdict"))


def cmd_main(a):
    verify_frozen()
    d = json.loads((ROOT / "pilot" / "design.json").read_text(encoding="utf-8"))
    margin = {"body": d["body_margin"], "tail": d["tail_margin_per_table"]}
    rows = A.compute(rows_for("main", a.tables))
    # positive control also in the main split (non-randomised stratum has its own split rows)
    strata = by_stratum(rows)
    out = {"split": "main", "margins": margin}
    for s, rs in strata.items():
        out[s] = A.summarise(rs, margin)
    out["synthetic_null_main"] = A.summarise(A.compute(synthetic_null_rows(strata["main"])), margin, full=True)
    out["controls"] = {
        "positive_control_tail_excess": out["pos"]["tail_verdict"],
        "positive_control_body": out["pos"]["body_verdict"],
        "negative_control_tail": out["neg"]["tail_verdict"],
        "negative_control_body": out["neg"]["body_verdict"],
        "synthetic_null_tail": out["synthetic_null_main"]["tail_verdict"],
        "synthetic_null_body": out["synthetic_null_main"]["body_verdict"],
    }
    write_json(ROOT / "results" / "results.json", out)
    print(json.dumps({"tail": out["main"]["tail"], "tail_verdict": out["main"]["tail_verdict"],
                      "body": out["main"]["body"], "body_verdict": out["main"]["body_verdict"],
                      "controls": out["controls"]}, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["build", "design", "pilot", "main"])
    ap.add_argument("--aact", default=None)
    ap.add_argument("--aact-tables", default=None)
    ap.add_argument("--tables", default=str(ROOT / "data" / "tables.jsonl"))
    a = ap.parse_args()
    if a.stage == "build":
        import build
        print(json.dumps(build.build(a.aact, a.tables, a.aact_tables), indent=1))
    elif a.stage == "design":
        cmd_design(a)
    elif a.stage == "pilot":
        cmd_pilot(a)
    else:
        cmd_main(a)
