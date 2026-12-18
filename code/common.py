"""Study 76: definitions, exact null calculations and decision rule. One source of truth for pilot and main run."""
import hashlib
import re

import numpy as np
from scipy.special import gammaln

SPLIT_SALT = "study76|"
PILOT_BUCKETS = (0, 1)          # 2 of 10 buckets -> pilot; the other 8 -> main sample
ALPHAS = (0.05, 0.01, 0.001, 1e-4, 1e-6)
PRIMARY_ALPHA = 0.01            # descriptive total (pilot-era primary); co-primaries are TAIL and BODY below
TAIL_ALPHA = 1e-4               # gross-anomaly tail: mid-p < TAIL_ALPHA
BODY_HI = 0.05                  # body window: TAIL_ALPHA <= mid-p < BODY_HI
TAIL_MARGIN = 0.001             # excess-tail margin: 1 gross table per 1000 tables
MC_DRAWS = 20000
ENUM_CELL_CAP = 4_000_000
TIE_DIGITS = 9
MIN_TABLE_N = 2


def bucket(nct_id):
    """Deterministic hash bucket 0..9 of a registry identifier."""
    h = hashlib.sha256((SPLIT_SALT + str(nct_id)).encode("utf-8")).hexdigest()
    return int(h[:8], 16) % 10


def is_pilot(nct_id):
    return bucket(nct_id) in PILOT_BUCKETS


# ---------------------------------------------------------------- text flags
CLUSTER = re.compile(
    r"cluster[- ]?randomi[sz]|randomi[sz]ed cluster|clusters? (?:were |will be |are )?randomi[sz]|"
    r"group[- ]randomi[sz]ed|unit of randomi[sz]ation (?:is|was|will be)(?! (?:the )?(?:individual|patient|participant|subject))|"
    r"randomi[sz](?:ed|ation) (?:at the level of|by|of) (?:the )?(?:schools?|practices?|villages?|clinics?|households?|"
    r"wards?|hospitals?|communit|classrooms?|famil)", re.I)
CROSSOVER = re.compile(r"cross[- ]?over", re.I)
STRAT_ANY = re.compile(r"stratif|minimi[sz]|minimi[sz]ation|balanced? (?:for|by|on)\b|matched (?:for|by|on)\b", re.I)
STRAT_WINDOW = 160
FAMILY_WORDS = {
    "sex": re.compile(r"\b(?:sex|gender|male|female|males|females)\b", re.I),
    "age": re.compile(r"\b(?:age|aged|years|elderly|young|older|pediatric|paediatric)\b", re.I),
    "race_ethnicity": re.compile(r"\b(?:race|racial|ethnic|ethnicity|black|white|hispanic|latino|african)\b", re.I),
    "region": re.compile(r"\b(?:country|countries|region|regional|geograph\w*|site|sites|center|centers|centre|centres)\b", re.I),
}
POP_GROUP_TITLE = re.compile(
    r"\b(?:male|female|males|females|men|women|boys|girls|adults?|children|adolescents?|infants?|elderly|"
    r"black|white|hispanic|asian|cohort \d|stratum|subgroup)\b", re.I)

FAMILY_TITLES = (
    ("sex", re.compile(r"^\s*(?:sex|gender)\b", re.I)),
    ("race_ethnicity", re.compile(r"\brace\b|\bethnic|hispanic|latino", re.I)),
    ("age", re.compile(r"^\s*age\b|\bage (?:group|categor|range)|age,", re.I)),
    ("region", re.compile(r"region|countr|geograph|location of|site", re.I)),
)


def family_of(title):
    t = title or ""
    for name, rx in FAMILY_TITLES:
        if rx.search(t):
            return name
    return "other"


def strat_flags(text):
    """Family-specific stratification/minimisation flags and a generic one, from registry text only."""
    text = text or ""
    out = {"strat_any": bool(STRAT_ANY.search(text))}
    for fam in FAMILY_WORDS:
        out["strat_" + fam] = False
    for m in STRAT_ANY.finditer(text):
        a, b = max(0, m.start() - STRAT_WINDOW), min(len(text), m.end() + STRAT_WINDOW)
        w = text[a:b]
        for fam, rx in FAMILY_WORDS.items():
            if rx.search(w):
                out["strat_" + fam] = True
    return out


def table_excluded_by_text(family, flags):
    """True when the registry text says allocation was stratified/minimised on this table's variable."""
    if family == "other":
        return bool(flags.get("strat_any"))
    return bool(flags.get("strat_" + family))


# ----------------------------------------------------------- exact null maths
def _lc(n, k):
    return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)


def _group(lp):
    """Group equal probabilities (tolerance via rounding of log-probabilities). Returns inverse index."""
    key = np.round(lp, TIE_DIGITS)
    u, inv = np.unique(key, return_inverse=True)
    return u, inv


def midp_table(lp, w):
    """Mid-p value for each support point. Ordering by probability: P(prob<this) + 0.5 P(prob=this).
    lp = log probability (any common constant), w = weight (probability mass) of each point."""
    u, inv = _group(lp)
    mass = np.bincount(inv, weights=w, minlength=len(u))
    before = np.cumsum(mass) - mass
    mid = before + 0.5 * mass
    return mid[inv], inv, mid


def clean_counts(counts):
    """counts: 2 x k nonnegative ints. Drops all-zero columns. Returns array or None."""
    a = np.asarray(counts, dtype=np.int64)
    if a.ndim != 2 or a.shape[0] != 2 or (a < 0).any():
        return None
    a = a[:, a.sum(axis=0) > 0]
    if a.shape[1] < 2 or a[0].sum() == 0 or a[1].sum() == 0 or a.sum() < MIN_TABLE_N:
        return None
    return a


def _enum_support(a):
    """Enumerate every table with the observed margins. Returns (lp, w, obs_index) or None if too large."""
    k = a.shape[1]
    n1 = int(a[0].sum())
    C = a.sum(axis=0)
    N = int(C.sum())
    if k == 2:
        x = np.arange(max(0, n1 - int(C[1])), min(n1, int(C[0])) + 1)
        lp = _lc(C[0], x) + _lc(C[1], n1 - x)
        obs = int(a[0, 0] - x[0])
    elif k == 3:
        amax, bmax = min(n1, int(C[0])), min(n1, int(C[1]))
        if (amax + 1) * (bmax + 1) > ENUM_CELL_CAP:
            return None
        xa, xb = np.meshgrid(np.arange(amax + 1), np.arange(bmax + 1), indexing="ij")
        xc = n1 - xa - xb
        ok = (xc >= 0) & (xc <= C[2])
        xa, xb, xc = xa[ok], xb[ok], xc[ok]
        lp = _lc(C[0], xa) + _lc(C[1], xb) + _lc(C[2], xc)
        obs = int(np.flatnonzero((xa == a[0, 0]) & (xb == a[0, 1]))[0])
    else:
        return None
    lp = lp - _lc(N, n1)
    w = np.exp(lp)
    w = w / w.sum()
    return lp, w, obs


def _mc_support(a, seed):
    k = a.shape[1]
    n1 = int(a[0].sum())
    C = a.sum(axis=0)
    rng = np.random.default_rng(seed)
    x = rng.multivariate_hypergeometric(C, n1, size=MC_DRAWS)
    # log prob of the 2 x k table (row 1 = x, row 2 = C - x), common constant dropped
    lp = (-gammaln(x + 1) - gammaln(C[None, :] - x + 1)).sum(axis=1)
    w = np.full(MC_DRAWS, 1.0 / MC_DRAWS)
    obs_lp = float((-gammaln(a[0] + 1) - gammaln(a[1] + 1)).sum())
    return lp, w, obs_lp


def table_stats(counts, alphas=ALPHAS, seed=0):
    """Observed mid-p and the exact null probability of mid-p < alpha for each alpha, for one 2 x k table.
    Returns dict {p, e:{alpha:prob}, method, k} or None if the table is unusable."""
    a = clean_counts(counts)
    if a is None:
        return None
    k = a.shape[1]
    sup = _enum_support(a)
    if sup is not None:
        lp, w, obs = sup
        mid_each, inv, mid = midp_table(lp, w)
        p_obs = float(mid_each[obs])
        e = {al: float(w[mid_each < al].sum()) for al in alphas}
        method = "exact"
    else:
        lp, w, obs_lp = _mc_support(a, seed)
        mid_each, inv, mid = midp_table(lp, w)
        key = np.round(lp, TIE_DIGITS)
        ko = round(obs_lp, TIE_DIGITS)
        p_obs = float(w[key < ko].sum() + 0.5 * w[key == ko].sum())
        e = {al: float(w[mid_each < al].sum()) for al in alphas}
        method = "mc"
    return {"p": p_obs, "e": e, "method": method, "k": int(k)}


# ------------------------------------------------------------ aggregation
def poisson_binomial_ge2(q):
    q = np.asarray(q, dtype=float)
    p0 = np.prod(1 - q)
    if len(q) < 2:
        return 0.0
    p1 = sum(q[i] * np.prod(np.delete(1 - q, i)) for i in range(len(q)))
    return float(max(0.0, 1 - p0 - p1))


def ratio_ci(o_by_trial, e_by_trial, z=1.959964):
    """O/E with a cluster-robust (trial-level) standard error and the exact-Poisson interval for comparison.
    Returns dict with O, E, ratio, se, lo, hi (cluster-robust, log scale) and poisson lo/hi."""
    from scipy.stats import chi2
    o = np.asarray(o_by_trial, float)
    e = np.asarray(e_by_trial, float)
    O, E = o.sum(), e.sum()
    if E <= 0:
        return None
    r = O / E
    resid = o - r * e
    se_r = np.sqrt((resid ** 2).sum()) / E
    se_pois = np.sqrt(max(O, 1.0)) / E
    se = max(se_r, se_pois)
    if r > 0:
        lo, hi = r * np.exp(-z * se / r), r * np.exp(z * se / r)
    else:
        lo, hi = 0.0, 3.0 / E
    plo = 0.0 if O == 0 else chi2.ppf(0.025, 2 * O) / 2 / E
    phi = chi2.ppf(0.975, 2 * (O + 1)) / 2 / E
    return {"O": float(O), "E": float(E), "ratio": float(r), "se": float(se), "lo": float(lo), "hi": float(hi),
            "poisson_lo": float(plo), "poisson_hi": float(phi), "dispersion": float((resid ** 2).sum() / max(O, 1.0))}


def verdict(ci, margin):
    """Pre-specified three-way rule on the ratio O/E with margin M (>1)."""
    if ci is None:
        return "no data"
    if ci["lo"] > margin:
        return "excess"
    if ci["hi"] < margin:
        return "consistent with chance"
    return "inconclusive"


def choose_margin(sim_prob_consistent, candidates=(1.10, 1.15, 1.20, 1.25, 1.30, 1.40, 1.50), floor=0.90):
    """Smallest candidate margin whose P('consistent with chance' | true ratio 1) >= floor."""
    for m in candidates:
        if sim_prob_consistent(m) >= floor:
            return m
    return None


def simulate_verdicts(e_trials, true_ratio, margin, phi, reps, seed):
    """Simulate trial-level O with mean true_ratio*E_t and variance inflation phi (gamma frailty on the Poisson
    rate), return verdict probabilities. e_trials: array of trial-level E (sum of table E over the trial)."""
    rng = np.random.default_rng(seed)
    e = np.asarray(e_trials, float)
    out = {"excess": 0, "consistent with chance": 0, "inconclusive": 0}
    for _ in range(reps):
        lam = true_ratio * e
        if phi > 1:
            shape = lam / (phi - 1)
            lam = rng.gamma(np.maximum(shape, 1e-12), (phi - 1))
            # E[lam] = true_ratio*e ; Var = (phi-1)*true_ratio*e  (so Var(O) ~ phi*mean)
        o = rng.poisson(lam)
        ci = ratio_ci(o, e)
        out[verdict(ci, margin)] += 1
    return {k: v / reps for k, v in out.items()}


def rate_ci(o_by_trial, e_by_trial, n_tables, z=1.959964):
    """Excess rate delta = (O - E) / n_tables for a rare event, with exact-Poisson limits on O widened by the
    cluster dispersion (>=1) estimated from trial-level residuals. E is treated as known."""
    from scipy.stats import chi2
    o = np.asarray(o_by_trial, float)
    e = np.asarray(e_by_trial, float)
    O, E = float(o.sum()), float(e.sum())
    if n_tables <= 0:
        return None
    lo_o = 0.0 if O == 0 else chi2.ppf(0.025, 2 * O) / 2
    hi_o = chi2.ppf(0.975, 2 * (O + 1)) / 2
    phi = max(1.0, float(((o - e) ** 2).sum() / max(O, 1.0)))
    k = np.sqrt(phi)
    lo_o, hi_o = O - (O - lo_o) * k, O + (hi_o - O) * k
    return {"O": O, "E": E, "tables": int(n_tables), "delta": (O - E) / n_tables,
            "lo": (lo_o - E) / n_tables, "hi": (hi_o - E) / n_tables, "dispersion": phi}


def verdict_rate(ci, margin=TAIL_MARGIN):
    if ci is None:
        return "no data"
    if ci["lo"] > margin:
        return "excess"
    if ci["hi"] < margin:
        return "consistent with chance"
    return "inconclusive"
