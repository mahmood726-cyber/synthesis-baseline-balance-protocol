import pathlib
import sys

import numpy as np
import pytest
from scipy.stats import fisher_exact, poisson

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "code"))
import analyse as A  # noqa: E402
import common as C  # noqa: E402


def test_bucket_deterministic_and_split_fraction():
    ids = [f"NCT{i:08d}" for i in range(20000)]
    assert [C.bucket(i) for i in ids[:5]] == [C.bucket(i) for i in ids[:5]]
    frac = np.mean([C.is_pilot(i) for i in ids])
    assert abs(frac - 0.2) < 0.02


@pytest.mark.parametrize("t", [[[3, 7], [7, 3]], [[40, 60], [66, 34]], [[0, 20], [9, 11]]])
def test_midp_not_above_fisher_and_both_tails_ordered(t):
    s = C.table_stats(t)
    assert s["p"] <= fisher_exact(t)[1] + 1e-12
    assert s["p"] > 0


def test_2x2_expected_matches_brute_force():
    t = [[9, 14], [11, 20]]
    s = C.table_stats(t)
    n1, n2, c = 23, 31, 20
    xs = np.arange(max(0, c - n2), min(n1, c) + 1)
    from scipy.stats import hypergeom
    pm = hypergeom.pmf(xs, n1 + n2, c, n1)
    # mid-p of each outcome by probability ordering
    mid = [pm[pm < q * (1 - 1e-9)].sum() + 0.5 * pm[abs(pm - q) <= q * 1e-9].sum() for q in pm]
    brute = sum(q for q, m in zip(pm, mid) if m < 0.01)
    assert s["e"][0.01] == pytest.approx(brute, rel=1e-9)


def test_2x3_exact_sums_to_one_and_matches_mc():
    t = [[10, 12, 8], [14, 6, 10]]
    a = C.clean_counts(t)
    lp, w, obs = C._enum_support(a)
    assert w.sum() == pytest.approx(1.0)
    ex = C.table_stats(t)
    old = C.ENUM_CELL_CAP
    C.ENUM_CELL_CAP = 0
    try:
        mc = C.table_stats(t, seed=3)
    finally:
        C.ENUM_CELL_CAP = old
    assert ex["method"] == "exact" and mc["method"] == "mc"
    assert mc["p"] == pytest.approx(ex["p"], abs=0.02)
    assert mc["e"][0.05] == pytest.approx(ex["e"][0.05], abs=0.015)


def test_zero_columns_dropped_and_degenerate_rejected():
    assert C.clean_counts([[0, 5, 3], [0, 4, 6]]).shape == (2, 2)
    assert C.clean_counts([[5, 0], [4, 0]]) is None
    assert C.clean_counts([[0, 0], [3, 4]]) is None


def test_synthetic_null_is_calibrated_all_thresholds():
    rng = np.random.default_rng(11)
    O = {0.05: 0, 0.01: 0}
    E = {0.05: 0.0, 0.01: 0.0}
    n = 3000
    for i in range(n):
        n1, n2 = (int(x) for x in rng.integers(10, 120, 2))
        k = int(rng.integers(2, 4))
        col = rng.multinomial(n1 + n2, rng.dirichlet(np.ones(k) * 3))
        x = rng.multivariate_hypergeometric(col, n1)
        s = C.table_stats([x.tolist(), (col - x).tolist()], seed=i)
        if s is None:
            continue
        for a in O:
            O[a] += s["p"] < a
            E[a] += s["e"][a]
    for a in O:
        assert abs(O[a] - E[a]) < 4 * np.sqrt(E[a]) + 2


def test_text_flags():
    assert C.CLUSTER.search("This is a cluster randomized trial")
    assert not C.CLUSTER.search("Participants were randomised individually")
    f = C.strat_flags("Randomization was stratified by sex and site.")
    assert f["strat_sex"] and f["strat_any"] and not f["strat_age"]
    assert not C.strat_flags("Simple randomisation.")["strat_any"]
    assert C.table_excluded_by_text("sex", f) and not C.table_excluded_by_text("age", f)
    assert C.table_excluded_by_text("other", f)
    assert C.family_of("Sex: Female, Male") == "sex" and C.family_of("Race (NIH/OMB)") == "race_ethnicity"
    assert C.family_of("Age, Categorical") == "age" and C.family_of("ECOG") == "other"


def test_ratio_ci_and_verdicts():
    o = np.array([1.0] * 120 + [0.0] * 880)
    e = np.full(1000, 0.1)
    ci = C.ratio_ci(o, e)
    assert ci["ratio"] == pytest.approx(1.2) and ci["lo"] < 1.2 < ci["hi"]
    assert C.verdict({"lo": 1.4, "hi": 2.0}, 1.3) == "excess"
    assert C.verdict({"lo": 0.9, "hi": 1.2}, 1.3) == "consistent with chance"
    assert C.verdict({"lo": 0.9, "hi": 1.5}, 1.3) == "inconclusive"
    assert C.verdict(None, 1.3) == "no data"


def test_rate_ci_noise_floor_and_excess():
    null = C.rate_ci([0] * 1000, [0.002] * 1000, 40000)
    assert C.verdict_rate(null) == "consistent with chance"
    exc = C.rate_ci([1.0] * 100 + [0.0] * 900, [0.0002] * 1000, 40000)
    assert C.verdict_rate(exc) == "excess"
    assert C.rate_ci([], [], 0) is None


def test_poisson_binomial_ge2():
    q = [0.1, 0.2, 0.3]
    brute = 0.1 * 0.2 * 0.7 + 0.1 * 0.8 * 0.3 + 0.9 * 0.2 * 0.3 + 0.1 * 0.2 * 0.3
    assert C.poisson_binomial_ge2(q) == pytest.approx(brute)
    assert C.poisson_binomial_ge2([0.5]) == 0.0


def test_stratum_assignment():
    base = {"alloc": "RANDOMIZED", "sponsor": "INDUSTRY", "masking": "QUADRUPLE", "phase": "PHASE3",
            "base_eq_started": True}
    assert A.stratum_of(base) == {"main", "neg"}
    assert A.stratum_of(dict(base, base_eq_started=False)) == {"main"}
    assert A.stratum_of(dict(base, alloc="NON_RANDOMIZED")) == {"pos"}
    assert A.stratum_of(dict(base, alloc="NA")) == set()


def test_summarise_contract_on_synthetic_rows():
    rng = np.random.default_rng(2)
    rows = []
    for i in range(300):
        n = 60
        col = rng.multinomial(2 * n, [0.5, 0.5])
        x = rng.multivariate_hypergeometric(col, n)
        rows.append({"nct": f"NCT{i // 2:08d}", "title": "Sex", "class": "", "family": "sex", "k": 2,
                     "counts": [x.tolist(), (col - x).tolist()], "n_base": [n, n], "base_eq_started": bool(i % 3),
                     "sponsor": "INDUSTRY", "strat_any": False, "alloc": "RANDOMIZED", "masking": "NONE",
                     "phase": "PHASE3"})
    out = A.summarise(A.compute(rows, workers=1), {"body": 1.15, "tail": 0.001})
    assert out["tables"] == 300
    for k in ("tail", "body", "tail_verdict", "body_verdict", "signatures", "subgroups", "by_alpha"):
        assert k in out
    assert out["tail_verdict"] != "excess"


def test_verify_frozen_refuses_missing(tmp_path, monkeypatch):
    import run
    monkeypatch.setattr(run, "ROOT", tmp_path)
    with pytest.raises(SystemExit):
        run.verify_frozen()
