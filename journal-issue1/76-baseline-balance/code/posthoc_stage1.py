"""Study 76 post hoc review analyses (18 December 2026, added after the frozen run; not hashed in PROTOCOL.sha256). Aggregate output only.
Re-analysis on the independent second table build (usage: python posthoc_stage1.py SCRATCH_DIR with SCRATCH_DIR/my_tables.jsonl).
Paths: ROOT is the paper folder; scratch dir argument holds the second-build output (independent_build/build_second.py --out)."""
import json, sys, pathlib
P=pathlib.Path(__file__).resolve().parent.parent
SC=pathlib.Path(sys.argv[1])
sys.path.insert(0,str(P/"code"))
import analyse as A, common as C
def key(nct,counts):
    a=[(x,y) for x,y in zip(*counts) if x+y>0]
    return (nct,tuple(sorted(a)))
def summ(rows):
    ok=[r for r in rows if r["stats"] is not None]
    t=A.tail_rate(ok); b=A.body_ratio(ok)
    return {"tables":len(ok),"gross_O":sum(1 for r in ok if r["stats"]["p"]<C.TAIL_ALPHA),
            "tail":{k:t[k] for k in t if k in("O","E","rate","lo","hi","excess_per_1000","excess","low","high")} if t else None,
            "tail_full":t,"body":b}
if __name__=="__main__":
    study=[r for r in A.load_tables(P/"data"/"tables.jsonl") if r["split"]=="main" and r["alloc"]=="RANDOMIZED"]
    mine=[]
    for l in open(SC/"my_tables.jsonl",encoding="utf-8"):
        r=json.loads(l)
        if r["alloc"]=="RANDOMIZED" and r["bucket"]>=2:
            c=[[a for _,a,b in r["cats"]],[b for _,a,b in r["cats"]]]
            mine.append({"nct":r["nct"],"title":r["title"],"class":r["class"],"counts":c,"strat_any":False})
    # study keys of usable tables
    study=A.compute(study)
    sk={}
    for r in study:
        if r["stats"] is not None: sk[key(r["nct"],r["counts"])]=r
    mine=A.compute(mine)
    mk={}
    for r in mine:
        if r["stats"] is not None: mk[key(r["nct"],r["counts"])]=r
    both=[mk[k] for k in mk if k in sk]
    only_m=[mk[k] for k in mk if k not in sk]
    only_s=[sk[k] for k in sk if k not in mk]
    out={"study_usable":len(sk),"second_usable":len(mk),"shared":len(both),"only_second":len(only_m),"only_study":len(only_s)}
    for nm,rs in (("second_build_all",list(mk.values())),("shared",both),("only_second",only_m),("only_study",only_s),("study_all",list(sk.values()))):
        out[nm]=summ(rs)
    json.dump(out,open(P/"results"/"posthoc_stage1.json","w"),indent=1,default=float)
    for nm in ("study_all","second_build_all","shared","only_second","only_study"):
        o=out[nm]; print(nm,o["tables"],o["gross_O"],o["tail_full"],o["body"] and {k:o["body"][k] for k in("O","E","ratio","lo","hi") if k in o["body"]})
