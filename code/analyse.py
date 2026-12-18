"""Study 76 stage 2: per-table exact mid-p and exact null probabilities, then aggregation by stratum."""
import hashlib
import json
import multiprocessing as mp
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402

NEG_MASKING = ("DOUBLE", "TRIPLE", "QUADRUPLE")


def load_tables(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def stratum_of(r):
    """Pre-specified strata. 'main' = randomised parallel two-arm (primary); 'pos' = non-randomised parallel
    two-arm (positive control); 'neg' = subset of main: industry lead sponsor, masked, phase 3, baseline N equals
    number started in both arms (negative control). Returns the set of strata a row belongs to."""
    s = set()
    if r["alloc"] == "RANDOMIZED":
        s.add("main")
        if (r["sponsor"] == "INDUSTRY" and r["masking"] in NEG_MASKING and r["phase"] == "PHASE3"
                and r["base_eq_started"] is True):
            s.add("neg")
    elif r["alloc"] == "NON_RANDOMIZED":
        s.add("pos")
    return s


def _seed(r):
    h = hashlib.sha256(f"{r['nct']}|{r['title']}|{r['class']}".encode("utf-8")).hexdigest()
    return int(h[:8], 16)


def _work(r):
    st = C.table_stats(r["counts"], seed=_seed(r))
    return st


def compute(rows, workers=None, chunk=200):
    """Attach stats to each row (list of dicts, same order). Unusable tables get stats=None."""
    workers = workers or max(1, (mp.cpu_count() or 2) - 1)
    if workers == 1 or len(rows) < 500:
        res = [_work(r) for r in rows]
    else:
        with mp.Pool(workers) as pool:
            res = pool.map(_work, rows, chunksize=chunk)
    out = []
    for r, s in zip(rows, res):
        q = dict(r)
        q["stats"] = s
        out.append(q)
    return out


def trial_vectors(rows, alpha, with_obs=True):
    """Per-trial observed and expected counts at alpha."""
    o, e = {}, {}
    for r in rows:
        s = r["stats"]
        if s is None:
            continue
        e[r["nct"]] = e.get(r["nct"], 0.0) + s["e"][alpha]
        if with_obs:
            o[r["nct"]] = o.get(r["nct"], 0.0) + (1.0 if s["p"] < alpha else 0.0)
    ids = sorted(e)
    ev = np.array([e[i] for i in ids])
    ov = np.array([o.get(i, 0.0) for i in ids]) if with_obs else None
    return ids, ov, ev


def ratio_at(rows, alpha):
    _, ov, ev = trial_vectors(rows, alpha)
    if len(ev) == 0:
        return None
    ci = C.ratio_ci(ov, ev)
    ci["trials"] = int(len(ev))
    return ci


def window_vectors(rows, lo, hi, with_obs=True):
    """Per-trial observed/expected counts for tables with lo <= mid-p < hi (lo=0 means from the bottom)."""
    o, e = {}, {}
    for r in rows:
        s = r["stats"]
        if s is None:
            continue
        el = s["e"][lo] if lo > 0 else 0.0
        e[r["nct"]] = e.get(r["nct"], 0.0) + (s["e"][hi] - el)
        if with_obs:
            o[r["nct"]] = o.get(r["nct"], 0.0) + (1.0 if lo <= s["p"] < hi else 0.0)
    ids = sorted(e)
    ev = np.array([e[i] for i in ids])
    ov = np.array([o.get(i, 0.0) for i in ids]) if with_obs else None
    return ids, ov, ev


def tail_rate(rows):
    ok = [r for r in rows if r["stats"] is not None]
    _, ov, ev = window_vectors(ok, 0.0, C.TAIL_ALPHA)
    return C.rate_ci(ov, ev, len(ok)) if len(ok) else None


def body_ratio(rows):
    ok = [r for r in rows if r["stats"] is not None]
    _, ov, ev = window_vectors(ok, C.TAIL_ALPHA, C.BODY_HI)
    if len(ev) == 0 or ev.sum() <= 0:
        return None
    ci = C.ratio_ci(ov, ev)
    ci["trials"] = int(len(ev))
    return ci


def isolated_tail(rows):
    """Among gross-tail tables (mid-p < TAIL_ALPHA) in trials with >=2 usable tables: how many have every other
    table of the trial at mid-p >= 0.05 (isolated), versus another table also below 0.05 (accompanied)."""
    by = {}
    for r in rows:
        if r["stats"] is not None:
            by.setdefault(r["nct"], []).append(r["stats"]["p"])
    tail = iso = 0
    for ps in by.values():
        if len(ps) < 2:
            continue
        for i, p in enumerate(ps):
            if p < C.TAIL_ALPHA:
                tail += 1
                if all(q >= 0.05 for j, q in enumerate(ps) if j != i):
                    iso += 1
    return {"tail_tables_in_multi_table_trials": tail, "isolated": iso,
            "isolated_share": (iso / tail if tail else None)}


def log_contrast(a, b):
    """Ratio of two independent O/E ratios with an approximate 95% interval from the cluster-robust SEs."""
    if a is None or b is None or a["ratio"] <= 0 or b["ratio"] <= 0:
        return None
    d = np.log(a["ratio"]) - np.log(b["ratio"])
    se = np.sqrt((a["se"] / a["ratio"]) ** 2 + (b["se"] / b["ratio"]) ** 2)
    return {"ratio_of_ratios": float(np.exp(d)), "lo": float(np.exp(d - 1.959964 * se)),
            "hi": float(np.exp(d + 1.959964 * se))}


def concordance(rows, alpha=C.PRIMARY_ALPHA):
    """Trials with >=2 tables below alpha, observed vs expected if tables were independent given margins."""
    by = {}
    for r in rows:
        if r["stats"] is not None:
            by.setdefault(r["nct"], []).append(r["stats"])
    obs = exp = n_multi = 0.0
    for lst in by.values():
        if len(lst) < 2:
            continue
        n_multi += 1
        obs += 1.0 if sum(1 for s in lst if s["p"] < alpha) >= 2 else 0.0
        exp += C.poisson_binomial_ge2([s["e"][alpha] for s in lst])
    from scipy.stats import chi2
    O = obs
    return {"trials_with_2plus_tables": int(n_multi), "O": O, "E": exp, "ratio": (O / exp if exp > 0 else None),
            "poisson_lo": (chi2.ppf(0.025, 2 * O) / 2 / exp if O > 0 and exp > 0 else 0.0),
            "poisson_hi": (chi2.ppf(0.975, 2 * (O + 1)) / 2 / exp if exp > 0 else None)}


def summarise(rows, margin=None, full=True):
    """Aggregate summary of one stratum. rows: computed rows (stats attached)."""
    ok = [r for r in rows if r["stats"] is not None]
    res = {"tables": len(ok), "trials": len({r["nct"] for r in ok}),
           "tables_by_family": {}, "tables_by_method": {}}
    for r in ok:
        res["tables_by_family"][r["family"]] = res["tables_by_family"].get(r["family"], 0) + 1
        m = r["stats"]["method"]
        res["tables_by_method"][m] = res["tables_by_method"].get(m, 0) + 1
    if not full:
        return res
    res["tail"] = tail_rate(ok)
    res["body"] = body_ratio(ok)
    if margin is not None:
        res["tail_verdict"] = C.verdict_rate(res["tail"])
        res["body_verdict"] = C.verdict(res["body"], margin["body"])
    res["by_alpha"] = {str(a): ratio_at(ok, a) for a in C.ALPHAS}
    prim = res["by_alpha"][str(C.PRIMARY_ALPHA)]
    res["primary"] = prim
    sub = {}
    sub["exact_tables_only"] = ratio_at([r for r in ok if r["stats"]["method"] == "exact"], C.PRIMARY_ALPHA)
    sub["tail_rate_exact_tables_only"] = tail_rate([r for r in ok if r["stats"]["method"] == "exact"])
    sub["body_ratio_exact_tables_only"] = body_ratio([r for r in ok if r["stats"]["method"] == "exact"])
    sub["tail_rate_no_generic_stratification_text"] = tail_rate([r for r in ok if not r["strat_any"]])
    sub["body_ratio_no_generic_stratification_text"] = body_ratio([r for r in ok if not r["strat_any"]])
    for fam in ("sex", "age", "race_ethnicity", "region", "other"):
        sub["tail_rate_family_" + fam] = tail_rate([r for r in ok if r["family"] == fam])
        sub["body_ratio_family_" + fam] = body_ratio([r for r in ok if r["family"] == fam])
    sub["no_generic_stratification_text"] = ratio_at([r for r in ok if not r["strat_any"]], C.PRIMARY_ALPHA)
    for fam in ("sex", "age", "race_ethnicity", "region", "other"):
        sub["family_" + fam] = ratio_at([r for r in ok if r["family"] == fam], C.PRIMARY_ALPHA)
    eq = [r for r in ok if r["base_eq_started"] is True]
    ne = [r for r in ok if r["base_eq_started"] is False]
    sub["baseline_N_equals_started"] = ratio_at(eq, C.PRIMARY_ALPHA)
    sub["baseline_N_differs_from_started"] = ratio_at(ne, C.PRIMARY_ALPHA)
    sub["baseline_vs_started_unknown"] = ratio_at([r for r in ok if r["base_eq_started"] is None], C.PRIMARY_ALPHA)
    sub["lt100_participants"] = ratio_at([r for r in ok if sum(r["n_base"]) < 100], C.PRIMARY_ALPHA)
    sub["100plus_participants"] = ratio_at([r for r in ok if sum(r["n_base"]) >= 100], C.PRIMARY_ALPHA)
    sub["industry_lead"] = ratio_at([r for r in ok if r["sponsor"] == "INDUSTRY"], C.PRIMARY_ALPHA)
    sub["non_industry_lead"] = ratio_at([r for r in ok if r["sponsor"] != "INDUSTRY"], C.PRIMARY_ALPHA)
    for nm, rs in (("equal", eq), ("differs", ne)):
        sub["tail_rate_baseline_N_" + nm] = tail_rate(rs)
        sub["body_ratio_baseline_N_" + nm] = body_ratio(rs)
    res["subgroups"] = sub
    # mechanism signatures (pre-specified, descriptive)
    t_lo = res["by_alpha"][str(C.TAIL_ALPHA)]
    body_o = (prim["O"] - t_lo["O"]) if prim and t_lo else None
    body_e = (prim["E"] - t_lo["E"]) if prim and t_lo else None
    res["signatures"] = {
        "exclusion_contrast_differs_vs_equal": log_contrast(sub["baseline_N_differs_from_started"],
                                                            sub["baseline_N_equals_started"]),
        "tail_ratio_p_lt_1e-4": t_lo,
        "body_ratio_1e-4_to_0.01": ({"O": body_o, "E": body_e, "ratio": (body_o / body_e if body_e else None)}
                                    if body_o is not None else None),
        "tail_share_of_excess": (((t_lo["O"] - t_lo["E"]) / (prim["O"] - prim["E"]))
                                 if prim and t_lo and (prim["O"] - prim["E"]) > 0 else None),
        "concordance_2plus_tables_p_lt_0.01": concordance(ok),
        "isolated_tail": isolated_tail(ok),
        "body_contrast_differs_vs_equal": log_contrast(sub["body_ratio_baseline_N_differs"],
                                                       sub["body_ratio_baseline_N_equal"]),
    }
    return res


def design_only(rows, alpha=C.PRIMARY_ALPHA):
    """Expected counts only (no observed p is read). Used before the protocol is frozen."""
    ok = [r for r in rows if r["stats"] is not None]
    ids, _, ev = trial_vectors(ok, alpha, with_obs=False)
    _, _, eb = window_vectors(ok, C.TAIL_ALPHA, C.BODY_HI, with_obs=False)
    _, _, et = window_vectors(ok, 0.0, C.TAIL_ALPHA, with_obs=False)
    return {"tables": len(ok), "trials": len(ids), "E": float(ev.sum()), "trial_E": ev,
            "E_body": float(eb.sum()), "trial_E_body": eb, "E_tail": float(et.sum())}
