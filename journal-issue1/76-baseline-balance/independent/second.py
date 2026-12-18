# Independent second implementation of stage 2 (study 76), written from PROTOCOL.md only.
# Writes aggregates only. No identifiers / per-table rows are printed or saved.
import io, json, os, sys, time
import numpy as np
from scipy.special import gammaln
from scipy.stats import chi2

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'data', 'tables.jsonl')
ALPHAS = (0.05, 0.01, 1e-4)
TOL = 1e-9            # relative tolerance on probabilities == absolute on log scale
CAP = 3_000_000       # max tables to enumerate; above -> Monte Carlo
NMC = 20000
SEED = 7612018
Z = 1.959963984540054

def count_tables(cols, n1):
    s = np.zeros(n1 + 1); s[0] = 1.0
    for c in cols:
        cs = np.concatenate(([0.0], np.cumsum(s)))
        idx = np.arange(n1 + 1)
        s = cs[idx + 1] - cs[np.maximum(idx - c, 0)] * (idx - c >= 0)
    return s[n1]

def enum_acc(cols, n1, lg):
    k = len(cols)
    rem = np.concatenate((np.cumsum(cols[::-1])[::-1][1:], [0]))  # sum of later columns
    s = np.zeros(1, dtype=np.int64); acc = np.zeros(1)
    for j in range(k - 1):
        c = cols[j]
        lo = np.maximum(0, n1 - s - rem[j]); hi = np.minimum(c, n1 - s)
        cnt = hi - lo + 1
        ok = cnt > 0
        s, acc, lo, cnt = s[ok], acc[ok], lo[ok], cnt[ok]
        tot = int(cnt.sum())
        rep = np.repeat(np.arange(len(s)), cnt)
        start = np.cumsum(cnt) - cnt
        x = lo[rep] + (np.arange(tot) - start[rep])
        acc = acc[rep] + lg[x] + lg[c - x]
        s = s[rep] + x
    x = n1 - s
    acc = acc + lg[x] + lg[cols[-1] - x]
    return acc

def midp_lookup(sorted_lp, cum, lp):
    a = np.searchsorted(sorted_lp, lp - TOL, 'left')
    b = np.searchsorted(sorted_lp, lp + TOL, 'right')
    less = np.where(a > 0, cum[np.maximum(a - 1, 0)], 0.0)
    upto = np.where(b > 0, cum[np.maximum(b - 1, 0)], 0.0)
    return less + 0.5 * (upto - less)

def process(args):
    idx, counts = args
    a = np.asarray(counts, dtype=np.int64)
    cols = a.sum(0)
    keep = cols > 0
    a = a[:, keep]; cols = cols[keep]
    if a.shape[1] < 2:
        return idx, None
    k = a.shape[1]
    n1 = int(a[0].sum()); n2 = int(a[1].sum()); N = n1 + n2
    lg = gammaln(np.arange(N + 3))
    const = lg[n1 + 1] + lg[n2 + 1] + lg[cols + 1].sum() - lg[N + 1]
    obs_acc = (lg[a[0] + 1] + lg[a[1] + 1]).sum()
    lp_obs = const - obs_acc
    ntab = count_tables(cols, n1)
    rng = np.random.default_rng([SEED, idx])
    enumerable = ntab <= CAP
    E_alt = None
    if enumerable:
        # lg index is x (lg[x] == gammaln(x+1) needs shift): build shifted table
        lgx = lg[1:]  # lgx[x] = gammaln(x+1)
        acc = enum_acc(cols, n1, lgx)
        lp = const - acc
        order = np.argsort(lp); slp = lp[order]
        pr = np.exp(slp); cum = np.cumsum(pr)
        mp_tab = midp_lookup(slp, cum, slp)       # midp of each table (sorted order)
        mp_obs = float(midp_lookup(slp, cum, np.array([lp_obs]))[0])
        E_ex = np.array([pr[mp_tab < al].sum() for al in ALPHAS])
        if k <= 3:
            E = E_ex; method = 0
        else:
            d = rng.multivariate_hypergeometric(cols, n1, size=NMC)
            dlp = const - (lg[d + 1] + lg[cols[None, :] - d + 1]).sum(1)
            mpd = midp_lookup(slp, cum, dlp)
            E = np.array([(mpd < al).mean() for al in ALPHAS]); method = 1
            E_alt = E_ex
    else:
        d = rng.multivariate_hypergeometric(cols, n1, size=NMC)
        dlp = const - (lg[d + 1] + lg[cols[None, :] - d + 1]).sum(1)
        o = np.argsort(dlp); sd = dlp[o]
        cm = np.arange(1, NMC + 1) / NMC
        mpd = midp_lookup(sd, cm, dlp)
        mp_obs = float(midp_lookup(sd, cm, np.array([lp_obs]))[0])
        E = np.array([(mpd < al).mean() for al in ALPHAS]); method = 2
    return idx, (mp_obs, E, method, E_alt)

# ---------------- aggregation ----------------
def garwood(O):
    lo = 0.0 if O == 0 else chi2.ppf(0.025, 2 * O) / 2
    hi = chi2.ppf(0.975, 2 * (O + 1)) / 2
    return lo, hi

def tail_est(I, q, trial):
    T = len(I); O = int(I.sum()); E = float(q.sum())
    if T == 0: return None
    resid = np.bincount(trial, weights=(I - q).astype(float))
    phi = max(1.0, float((resid ** 2).sum()) / max(O, 1))
    lo, hi = garwood(O)
    lo2 = O - np.sqrt(phi) * (O - lo); hi2 = O + np.sqrt(phi) * (hi - O)
    d = (O - E) / T; dl = (lo2 - E) / T; du = (hi2 - E) / T
    v = 'excess' if dl > 0.001 else ('consistent with chance' if du < 0.001 else 'inconclusive')
    return dict(T=T, O=O, E=E, delta=d, lo=dl, hi=du, dispersion=phi, verdict=v)

def ratio_est(I, q, trial, margin=1.15):
    I = I.astype(float); O = I.sum(); E = float(q.sum())
    if E <= 0: return dict(O=int(O), E=E, ratio=None)
    R = O / E
    cl = np.bincount(trial, weights=I - R * q)
    se_cl = np.sqrt((cl ** 2).sum()) / E
    se_p = np.sqrt(O) / E
    se = max(se_cl, se_p)
    if O > 0:
        lo = R * np.exp(-Z * se / R); hi = R * np.exp(Z * se / R)
        selog = se / R
    else:
        lo, hi, selog = 0.0, garwood(0)[1] / E, None
    v = 'excess' if lo > margin else ('consistent with chance' if hi < margin else 'inconclusive')
    return dict(O=int(O), E=E, ratio=R, lo=float(lo), hi=float(hi), se=float(se), se_poisson=float(se_p),
                se_cluster=float(se_cl), selog=None if selog is None else float(selog), verdict=v)

def p_ge2(p):
    p = np.clip(p, 0, 1 - 1e-12)
    P0 = np.prod(1 - p); P1 = P0 * np.sum(p / (1 - p))
    return max(0.0, 1 - P0 - P1)

def stratum(sel, trial_ids, mp, E, method, E_alt, eqs):
    t = trial_ids[sel]; m = mp[sel]; e = E[sel]; me = method[sel]; q = eqs[sel]
    u, tr = np.unique(t, return_inverse=True)
    res = dict(tables=int(sel.sum()), trials=int(len(u)),
               methods=dict(exact_k_le_3=int((me == 0).sum()), enumerated_k_ge_4_mc_expectation=int((me == 1).sum()),
                            monte_carlo_only=int((me == 2).sum())))
    def parts(mask):
        tail = tail_est((m[mask] < 1e-4), e[mask, 2], tr[mask])
        body = ratio_est((m[mask] >= 1e-4) & (m[mask] < 0.05), np.clip(e[mask, 0] - e[mask, 2], 0, None), tr[mask])
        return tail, body
    res['tail'], res['body'] = parts(np.ones(len(m), bool))
    res['ratio_at_0.01'] = ratio_est(m < 0.01, e[:, 1], tr)
    res['ratio_at_0.05'] = ratio_est(m < 0.05, e[:, 0], tr)
    res['by_base_eq_started'] = {}
    for lab, mask in (('equal', q), ('differs', ~q)):
        if mask.sum():
            tl, bd = parts(mask)
            res['by_base_eq_started'][lab] = dict(tables=int(mask.sum()), tail=tl, body=bd)
    be, bd_ = res['by_base_eq_started'].get('equal', {}).get('body'), res['by_base_eq_started'].get('differs', {}).get('body')
    if be and bd_ and be.get('ratio') and bd_.get('ratio') and be.get('selog') and bd_.get('selog'):
        rr = bd_['ratio'] / be['ratio']; s = np.hypot(be['selog'], bd_['selog'])
        res['body_ratio_differs_over_equal'] = dict(value=float(rr), lo=float(rr * np.exp(-Z * s)), hi=float(rr * np.exp(Z * s)))
    # exact-only (k<=3 enumerated)
    ex = me == 0
    if ex.sum():
        tl = tail_est((m[ex] < 1e-4), e[ex, 2], tr[ex])
        bd = ratio_est((m[ex] >= 1e-4) & (m[ex] < 0.05), np.clip(e[ex, 0] - e[ex, 2], 0, None), tr[ex])
        res['exact_tables_only'] = dict(tables=int(ex.sum()), tail=tl, body=bd)
    # exact-expectation sensitivity: use exact E where enumerated (k>=4 too)
    ea = E_alt[sel]; has = ~np.isnan(ea[:, 0])
    e2 = np.where(has[:, None], ea, e)
    res['sens_exact_expectation_where_enumerable'] = dict(
        tail=tail_est(m < 1e-4, e2[:, 2], tr),
        body=ratio_est((m >= 1e-4) & (m < 0.05), np.clip(e2[:, 0] - e2[:, 2], 0, None), tr))
    # other alphas
    res['ratio_by_alpha'] = {str(al): ratio_est(m < al, e[:, i], tr)['ratio'] for i, al in enumerate(ALPHAS)}
    # multi-table trials
    ntr = len(u)
    obs = np.bincount(tr, weights=(m < 0.01).astype(float), minlength=ntr)
    order = np.argsort(tr, kind='stable'); bounds = np.searchsorted(tr[order], np.arange(ntr + 1))
    p01 = e[:, 1][order]
    exp2 = sum(p_ge2(p01[bounds[i]:bounds[i + 1]]) for i in range(ntr))
    res['trials_ge2_tables_midp_lt_0.01'] = dict(observed=int((obs >= 2).sum()), expected_under_independence=float(exp2))
    # isolation of tail tables
    n05 = np.bincount(tr, weights=(m < 0.05).astype(float), minlength=ntr)
    tailmask = m < 1e-4
    res['tail_isolated_share'] = (float((n05[tr[tailmask]] == 1).mean()) if tailmask.sum() else None)
    return res

def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    rows = []
    with open(DATA, encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            if r['split'] != 'main' or r['alloc'] not in ('RANDOMIZED', 'NON_RANDOMIZED'): continue
            rows.append((r['nct'], r['alloc'], r['masking'], r['phase'], r['sponsor'], bool(r['base_eq_started']), r['counts']))
            if limit and len(rows) >= limit: break
    import multiprocessing as mp_
    t0 = time.time()
    jobs = [(i, r[6]) for i, r in enumerate(rows)]
    out = {}
    with mp_.Pool(max(1, (os.cpu_count() or 2) - 1)) as pool:
        for n, (i, v) in enumerate(pool.imap_unordered(process, jobs, chunksize=16)):
            out[i] = v
            if n % 5000 == 0: print('progress', n, round(time.time() - t0), flush=True)
    ok = [i for i in range(len(rows)) if out[i] is not None]
    nct = np.array([rows[i][0] for i in ok]); alloc = np.array([rows[i][1] for i in ok])
    mask_ = np.array([rows[i][2] in ('DOUBLE', 'TRIPLE', 'QUADRUPLE') for i in ok])
    phase3 = np.array([rows[i][3] == 'PHASE3' for i in ok]); ind = np.array([rows[i][4] == 'INDUSTRY' for i in ok])
    eqs = np.array([rows[i][5] for i in ok])
    mp = np.array([out[i][0] for i in ok]); E = np.array([out[i][1] for i in ok])
    method = np.array([out[i][2] for i in ok])
    E_alt = np.array([out[i][3] if out[i][3] is not None else [np.nan] * 3 for i in ok])
    main_ = alloc == 'RANDOMIZED'
    strata = {'main': main_, 'pos': alloc == 'NON_RANDOMIZED', 'neg': main_ & ind & mask_ & phase3 & eqs}
    res = dict(settings=dict(seed=SEED, n_mc=NMC, enumeration_cap=CAP, tol=TOL, ci_level=0.95,
                             rows_read=len(rows), tables_dropped_lt2_nonempty_categories=len(rows) - len(ok)))
    for name, sel in strata.items():
        res[name] = stratum(sel, nct, mp, E, method, E_alt, eqs)
    res['settings']['seconds'] = round(time.time() - t0)
    with open(os.path.join(HERE, 'second_results.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, indent=1)
    for name in strata:
        r = res[name]; print(name, r['tables'], r['trials'], r['methods'])
        print(' tail', {k: (round(v, 5) if isinstance(v, float) else v) for k, v in r['tail'].items()})
        print(' body', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r['body'].items()})

if __name__ == '__main__':
    main()
