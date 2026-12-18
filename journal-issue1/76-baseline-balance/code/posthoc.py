"""Study 76 post hoc descriptive additions (added after the frozen run; not hashed in PROTOCOL.sha256).
Reads data/tables.jsonl (private), reuses the frozen analysis functions, writes aggregates only to results/posthoc.json.
Per-table statistics are cached in data/main_stats.json (private, git-ignored)."""
import json, pathlib, sys
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A
import common as C


def main():
    cache = ROOT / "data" / "main_stats.json"
    rows = [r for r in A.load_tables(ROOT / "data" / "tables.jsonl") if r["split"] == "main" and "main" in A.stratum_of(r)]
    if cache.exists():
        stats = json.loads(cache.read_text())
        assert len(stats) == len(rows)
        for r, s in zip(rows, stats):
            r["stats"] = s
    else:
        rows = A.compute(rows)
        cache.write_text(json.dumps([r["stats"] for r in rows]))
    ok = [r for r in rows if r["stats"] is not None]
    tail = [r for r in ok if r["stats"]["p"] < C.TAIL_ALPHA]
    out = {"tables": len(ok), "tail_tables": len(tail)}
    # trials with tail tables
    per = {}
    for r in tail:
        per[r["nct"]] = per.get(r["nct"], 0) + 1
    out["tail_trials"] = len(per)
    cnt = {}
    for v in per.values():
        cnt[str(v)] = cnt.get(str(v), 0) + 1
    out["tail_trials_by_number_of_tail_tables"] = cnt
    # tail among trials with >=1 other table: excluding multiple tail tables from one trial (one per trial)
    # by sponsor class, phase, k, size
    def rate(sub):
        n = len(sub)
        o = sum(1 for r in sub if r["stats"]["p"] < C.TAIL_ALPHA)
        e = sum(r["stats"]["e"][C.TAIL_ALPHA] for r in sub)
        return {"tables": n, "O": o, "E": e}
    out["by_sponsor"] = {"industry": rate([r for r in ok if r["sponsor"] == "INDUSTRY"]),
                         "other": rate([r for r in ok if r["sponsor"] != "INDUSTRY"])}
    out["by_k"] = {"k2": rate([r for r in ok if r["stats"]["k"] == 2]), "k3": rate([r for r in ok if r["stats"]["k"] == 3]),
                   "k4plus": rate([r for r in ok if r["stats"]["k"] >= 4])}
    out["by_size"] = {"lt100": rate([r for r in ok if sum(r["n_base"]) < 100]), "100_999": rate([r for r in ok if 100 <= sum(r["n_base"]) < 1000]),
                      "1000plus": rate([r for r in ok if sum(r["n_base"]) >= 1000])}
    # category totals versus baseline denominators (completeness of the parsed table)
    def complete(r):
        a = np.asarray(r["counts"])
        return bool(a[0].sum() == r["n_base"][0] and a[1].sum() == r["n_base"][1])
    out["by_completeness"] = {"categories_sum_to_group_N": rate([r for r in ok if complete(r)]),
                              "categories_do_not_sum": rate([r for r in ok if not complete(r)])}
    # sample size ratio of arms
    def ratio_big(r):
        a, b = r["n_base"]
        return max(a, b) / max(1, min(a, b)) > 1.5
    out["by_arm_size_ratio"] = {"within_1.5": rate([r for r in ok if not ratio_big(r)]), "over_1.5": rate([r for r in ok if ratio_big(r)])}
    # gross tail with exact only: all k, tail tables in trials that also have >=1 table with p>=0.05 (cannot tell)
    # share of trials with any tail table, among trials with >=1 usable table
    trials = {r["nct"] for r in ok}
    out["trials"] = len(trials)
    out["share_trials_with_tail_table"] = len(per) / len(trials)
    # tail at 1e-6
    out["tables_p_lt_1e-6"] = sum(1 for r in ok if r["stats"]["p"] < 1e-6)
    out["trials_p_lt_1e-6"] = len({r["nct"] for r in ok if r["stats"]["p"] < 1e-6})
    # leave-trials-out: tail rate counting at most one tail table per trial
    one = len(per)
    et = sum(r["stats"]["e"][C.TAIL_ALPHA] for r in ok)
    out["tail_one_per_trial"] = {"O_trials": one, "E_tables": et, "trials": len(trials)}
    (ROOT / "results" / "posthoc.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    main()
