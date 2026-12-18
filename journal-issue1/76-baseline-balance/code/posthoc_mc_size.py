"""Study 76 post hoc review analyses (18 December 2026, added after the frozen run; not hashed in PROTOCOL.sha256). Aggregate output only.
MC re-check, race/ethnicity dependence, size by sponsor.
Paths: ROOT is the paper folder; scratch dir argument holds the second-build output (independent_build/build_second.py --out)."""
import json, sys, pathlib, collections
import numpy as np
P=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(P/"code"))
import analyse as A, common as C
from scipy.special import gammaln
rows=[r for r in A.load_tables(P/"data"/"tables.jsonl") if r["split"]=="main" and "main" in A.stratum_of(r)]
st=json.loads((P/"data"/"main_stats.json").read_text())
assert len(st)==len(rows)
for r,s in zip(rows,st): r["stats"]=s
ok=[r for r in rows if r["stats"]]
out={"n_ok":len(ok)}
# race/ethnicity dependence
race=[r for r in ok if r["family"]=="race_ethnicity"]
tr=collections.Counter(r["nct"] for r in race)
out["race_tables"]=len(race); out["race_trials"]=len(tr)
out["race_tables_per_trial_mean"]=len(race)/len(tr)
out["race_trials_with_ge3"]=sum(1 for v in tr.values() if v>=3)
rg=[r for r in race if r["stats"]["p"]<1e-4]
out["race_gross"]=len(rg); out["race_gross_trials"]=len({r["nct"] for r in rg})
out["race_gross_E"]=sum(r["stats"]["e"]["0.0001"] if "0.0001" in r["stats"]["e"] else r["stats"]["e"][1e-4] for r in race) if False else None
def E(r): 
    e=r["stats"]["e"]; return e.get(1e-4, e.get("0.0001"))
out["race_gross_E"]=sum(E(r) for r in race)
oth=[r for r in ok if r["family"]!="race_ethnicity"]
out["nonrace_gross"]=sum(1 for r in oth if r["stats"]["p"]<1e-4); out["nonrace_E"]=sum(E(r) for r in oth); out["nonrace_tables"]=len(oth)
# trials with gross race tables also gross in non-race?
nr_trials={r["nct"] for r in oth if r["stats"]["p"]<1e-4}
out["race_gross_trials_also_nonrace_gross"]=len({r["nct"] for r in rg}&nr_trials)
# one table per trial per family
allg=[r for r in ok if r["stats"]["p"]<1e-4]
fam_trial={(r["nct"],r["family"]) for r in allg}
out["gross_distinct_trial_family"]=len(fam_trial)
# k>=4 MC tables
mc=[r for r in ok if r["stats"]["method"]=="mc"]
out["mc_tables"]=len(mc); out["mc_gross"]=sum(1 for r in mc if r["stats"]["p"]<1e-4); out["mc_E"]=sum(E(r) for r in mc)
out["mc_gross_trials"]=len({r["nct"] for r in mc if r["stats"]["p"]<1e-4})
# big-MC re-evaluation of observed mid-p for MC gross tables
def bigmc(counts,seed,draws=4_000_000,chunk=500_000):
    a=C.clean_counts(counts); n1=int(a[0].sum()); Cc=a.sum(axis=0)
    obs=float((-gammaln(a[0]+1)-gammaln(a[1]+1)).sum()); ko=round(obs,C.TIE_DIGITS)
    rng=np.random.default_rng(seed); less=0; eq=0; tot=0
    for _ in range(draws//chunk):
        x=rng.multivariate_hypergeometric(Cc,n1,size=chunk)
        lp=np.round((-gammaln(x+1)-gammaln(Cc[None,:]-x+1)).sum(axis=1),C.TIE_DIGITS)
        less+=int((lp<ko).sum()); eq+=int((lp==ko).sum()); tot+=chunk
    return (less+0.5*eq)/tot
res=[]
for i,r in enumerate([r for r in mc if r["stats"]["p"]<1e-4]):
    res.append(bigmc(r["counts"],i+7))
res=np.array(res)
out["mc_gross_bigmc_n"]=len(res); out["mc_gross_bigmc_still_lt1e-4"]=int((res<1e-4).sum()); out["mc_gross_bigmc_lt1e-3"]=int((res<1e-3).sum())
out["mc_gross_bigmc_median"]=float(np.median(res)); out["mc_gross_bigmc_max"]=float(res.max())
# E calibration on a random sample of mc tables: E_big vs stored
rng=np.random.default_rng(1)
samp=rng.choice(len(mc),120,replace=False)
def Ebig(counts,seed,draws=1_000_000):
    a=C.clean_counts(counts); n1=int(a[0].sum()); Cc=a.sum(axis=0)
    r_=np.random.default_rng(seed); x=r_.multivariate_hypergeometric(Cc,n1,size=draws)
    lp=(-gammaln(x+1)-gammaln(Cc[None,:]-x+1)).sum(axis=1); w=np.full(draws,1.0/draws)
    me,_,_=C.midp_table(lp,w); return float(w[me<1e-4].sum())
eb=[Ebig(mc[j]["counts"],j+99) for j in samp]; es=[E(mc[j]) for j in samp]
out["E_calib_sample"]=len(samp); out["E_big_mean"]=float(np.mean(eb)); out["E_stored_mean"]=float(np.mean(es))
# exact tables mean E for comparison
ex=[r for r in ok if r["stats"]["method"]=="exact"]
out["E_exact_mean"]=sum(E(r) for r in ex)/len(ex)
# zero-arm tables in raw data (study file, tables where clean_counts None)
z=[r for r in rows if r["stats"] is None]
out["unusable_in_study_rows"]=len(z)
# large trials
big=[r for r in ok if sum(r["n_base"])>=1000]
bt=collections.Counter(r["nct"] for r in big if r["stats"]["p"]<1e-4)
out["big_gross_tables"]=sum(bt.values()); out["big_gross_trials"]=len(bt)
out["big_tables"]=len(big); out["big_trials"]=len({r["nct"] for r in big})
out["big_gross_family"]=dict(collections.Counter(r["family"] for r in big if r["stats"]["p"]<1e-4))
out["big_gross_nonindustry"]=sum(1 for r in big if r["stats"]["p"]<1e-4 and r["sponsor"]!="INDUSTRY")
out["big_gross_p_lt_1e-6"]=sum(1 for r in big if r["stats"]["p"]<1e-6)
# non-industry concentration: share of gross tables in 1000+ among non-industry
ni=[r for r in ok if r["sponsor"]!="INDUSTRY"]
out["nonind_gross"]=sum(1 for r in ni if r["stats"]["p"]<1e-4)
out["nonind_big_gross"]=sum(1 for r in ni if r["stats"]["p"]<1e-4 and sum(r["n_base"])>=1000)
out["nonind_big_tables"]=sum(1 for r in ni if sum(r["n_base"])>=1000)
out["industry_big_tables"]=sum(1 for r in ok if r["sponsor"]=="INDUSTRY" and sum(r["n_base"])>=1000)
out["industry_big_gross"]=sum(1 for r in ok if r["sponsor"]=="INDUSTRY" and sum(r["n_base"])>=1000 and r["stats"]["p"]<1e-4)
# excluding 1000+ : gross rate nonindustry vs industry
for nm,f in (("nonind_lt1000",lambda r:r["sponsor"]!="INDUSTRY" and sum(r["n_base"])<1000),("ind_lt1000",lambda r:r["sponsor"]=="INDUSTRY" and sum(r["n_base"])<1000)):
    s=[r for r in ok if f(r)]; out[nm]={"T":len(s),"O":sum(1 for r in s if r["stats"]["p"]<1e-4),"E":sum(E(r) for r in s)}
# trials with many tables per trial, gross rate by number of tables in trial (clustering of tables)
json.dump(out,open(str(P/"results"/"posthoc_mc_size.json"),"w"),indent=1)
print(json.dumps(out,indent=1))
