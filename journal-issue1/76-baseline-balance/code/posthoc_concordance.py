"""Study 76 post hoc review analyses (18 December 2026, added after the frozen run; not hashed in PROTOCOL.sha256). Aggregate output only.
Within-trial concordance by variable family.
Paths: ROOT is the paper folder; scratch dir argument holds the second-build output (independent_build/build_second.py --out)."""
import json, sys, pathlib, collections
import numpy as np
P=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(P/"code"))
import analyse as A, common as C
rows=[r for r in A.load_tables(P/"data"/"tables.jsonl") if r["split"]=="main" and "main" in A.stratum_of(r)]
st=json.loads((P/"data"/"main_stats.json").read_text())
for r,s in zip(rows,st): r["stats"]=s
ok=[r for r in rows if r["stats"]]
def E(r,a): 
    e=r["stats"]["e"]; return e.get(a, e.get(str(a)))
by=collections.defaultdict(list)
for r in ok: by[r["nct"]].append(r)
out={}
o2=0; o2fam=0; same_race=0; same_fam_any=0; ex_q=[]; ex_famq=[]
fam_pairs=collections.Counter()
for nct,rs in by.items():
    low=[r for r in rs if r["stats"]["p"]<0.01]
    if len(low)>=2:
        o2+=1
        fams=collections.Counter(r["family"] for r in low)
        if len(fams)>=2: o2fam+=1
        if all(r["family"]=="race_ethnicity" for r in low): same_race+=1
        if max(fams.values())>=2 and len(fams)==1: same_fam_any+=1
        fam_pairs[tuple(sorted(fams))]+=1
    # expected, tables independent
    q=[E(r,0.01) for r in rs]; ex_q.append(q)
    # distinct families: q_f = 1-prod(1-q) within family
    ff=collections.defaultdict(list)
    for r in rs: ff[r["family"]].append(E(r,0.01))
    ex_famq.append([1-np.prod([1-x for x in v]) for v in ff.values()])
def pge2(q):
    q=np.asarray(q); p0=np.prod(1-q); p1=p0*np.sum(q/(1-q)); return max(0.0,1-p0-p1)
out["trials_ge2_tables_lt0.01"]=o2
out["expected_indep_tables"]=float(sum(pge2(q) for q in ex_q))
out["trials_ge2_distinct_families"]=o2fam
out["expected_distinct_families"]=float(sum(pge2(q) for q in ex_famq))
out["trials_all_low_tables_race_family"]=same_race
out["trials_all_low_tables_same_single_family"]=same_fam_any
out["family_combinations"]={"+".join(k):v for k,v in fam_pairs.most_common(12)}
# trials with >=2 lt0.01 excluding race family entirely
o2n=0; eq=[]
for nct,rs in by.items():
    rs2=[r for r in rs if r["family"]!="race_ethnicity"]
    if sum(1 for r in rs2 if r["stats"]["p"]<0.01)>=2: o2n+=1
    eq.append([E(r,0.01) for r in rs2] or [0.0])
out["trials_ge2_excl_race_family"]=o2n; out["expected_excl_race_family"]=float(sum(pge2(q) for q in eq))
# gross trials: does trial have ANY other table <0.01 (accompanied) by family
json.dump(out,open(str(P/"results"/"posthoc_concordance.json"),"w"),indent=1)
print(json.dumps(out,indent=1))
