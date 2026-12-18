"""Study 76 stage 1: assemble candidate 2 x k baseline tables from local AACT flat files (no network).

Usage: python build.py --aact DIR [--out data/tables.jsonl]
DIR must contain: baseline_measurements.txt baseline_counts.txt result_groups.txt design_groups.txt designs.txt
studies.txt sponsors.txt brief_summaries.txt detailed_descriptions.txt milestones.txt (pipe-delimited, AACT flat files).
Nothing is computed about balance here: only counts, strata and text flags. Output rows contain registry
identifiers and stay local (data/ is git-ignored).
"""
import argparse
import json
import os
import pathlib
import sys

import duckdb

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402


def rc(path):
    return (f"read_csv('{path}',delim='|',header=true,quote='\"',escape='\"',all_varchar=true,"
            "ignore_errors=true,null_padding=true)")


def find(d, name):
    p = pathlib.Path(d) / name
    if not p.exists():
        raise SystemExit(f"missing required AACT file: {p}")
    return p.as_posix()


def build(aact_dir, out_path, extra_dir=None):
    d = aact_dir
    e = extra_dir or aact_dir
    con = duckdb.connect()
    con.execute(f"create view bm as select * from {rc(find(d, 'baseline_measurements.txt'))}")
    con.execute(f"create view bc as select * from {rc(find(d, 'baseline_counts.txt'))}")
    con.execute(f"create view rg as select * from {rc(find(d, 'result_groups.txt'))}")
    con.execute(f"create view dg as select * from {rc(find(d, 'design_groups.txt'))}")
    con.execute(f"create view dz as select * from {rc(find(e, 'designs.txt'))}")
    con.execute(f"create view st as select * from {rc(find(e, 'studies.txt'))}")
    con.execute(f"create view sp as select * from {rc(find(e, 'sponsors.txt'))}")
    con.execute(f"create view bs as select * from {rc(find(d, 'brief_summaries.txt'))}")
    con.execute(f"create view dd as select * from {rc(find(d, 'detailed_descriptions.txt'))}")
    con.execute(f"create view ms as select * from {rc(find(d, 'milestones.txt'))}")

    con.execute("""create table trial as
      select dz.nct_id, dz.allocation, dz.masking, st.phase,
             coalesce(sp.agency_class,'') sponsor_class
      from dz join st using(nct_id)
      left join (select nct_id, min(agency_class) agency_class from sp where lead_or_collaborator='lead' group by 1) sp using(nct_id)
      join (select nct_id from rg where result_type='Baseline' group by 1) b using(nct_id)
      join (select nct_id from dg group by 1 having count(*)=2) a using(nct_id)
      join (select nct_id from rg where result_type='Baseline' and lower(trim(title))<>'total' group by 1 having count(*)=2) g using(nct_id)
      where dz.intervention_model='PARALLEL' and st.study_type='INTERVENTIONAL'
        and dz.allocation in ('RANDOMIZED','NON_RANDOMIZED')""")
    ntr = con.execute("select count(*) from trial").fetchone()[0]

    groups = {}
    for nct, code, title in con.execute(
            "select nct_id, ctgov_group_code, title from rg where result_type='Baseline' and "
            "lower(trim(title))<>'total' and nct_id in (select nct_id from trial) order by nct_id, ctgov_group_code").fetchall():
        groups.setdefault(nct, []).append((code, title or ""))

    bn = {}
    for nct, code, cnt in con.execute(
            "select nct_id, ctgov_group_code, count from bc where scope='overall' and lower(units)='participants' "
            "and nct_id in (select nct_id from trial)").fetchall():
        try:
            bn.setdefault(nct, {})[code] = int(float(cnt))
        except (TypeError, ValueError):
            pass

    started = {}
    for nct, grp in con.execute(
            "with f as (select nct_id, arg_min(period, cast(id as bigint)) period from ms where title='STARTED' group by 1) "
            "select m.nct_id, list(m.count) from ms m join f on m.nct_id=f.nct_id and m.period=f.period "
            "where m.title='STARTED' and m.nct_id in (select nct_id from trial) group by 1").fetchall():
        try:
            started[nct] = [int(float(c)) for c in grp]
        except (TypeError, ValueError):
            pass

    text = {}
    for nct, t in con.execute(
            "select t.nct_id, coalesce(st.brief_title,'')||' '||coalesce(st.official_title,'')||' '||"
            "coalesce(bs.description,'')||' '||coalesce(dd.description,'')||' '||coalesce(dz.intervention_model_description,'') "
            "from trial t join st using(nct_id) join dz using(nct_id) left join bs using(nct_id) left join dd using(nct_id)").fetchall():
        text[nct] = t

    meta = {}
    for nct, alloc, mask, phase, spc in con.execute("select nct_id, allocation, masking, phase, sponsor_class from trial").fetchall():
        meta[nct] = (alloc, mask, phase, spc)

    rows = con.execute(
        "select nct_id, title, coalesce(classification,''), "
        "list((category, ctgov_group_code, param_value_num)) from bm "
        "where param_type='COUNT_OF_PARTICIPANTS' and category is not null and param_value_num is not null "
        "and lower(coalesce(units,''))='participants' and nct_id in (select nct_id from trial) "
        "group by nct_id, title, classification").fetchall()

    stats = {"trials_candidate": ntr, "measure_rows": len(rows)}
    drop = {}

    def skip(reason):
        drop[reason] = drop.get(reason, 0) + 1

    flags_cache = {}
    seen = set()
    n_out = 0
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for nct, title, cl, cells in rows:
            g = groups.get(nct)
            if not g:
                skip("no_groups")
                continue
            codes = [c for c, _ in g]
            if any(POP_ for POP_ in [C.POP_GROUP_TITLE.search(t) for _, t in g]):
                skip("population_defined_group")
                continue
            cats = {}
            bad = False
            for cat, code, val in cells:
                if code not in codes:
                    continue
                v = float(val)
                if v < 0 or v != int(v):
                    bad = True
                    break
                cats.setdefault(cat, {})[code] = int(v)
            if bad:
                skip("non_integer_count")
                continue
            names = sorted(cats)
            if len(names) < 2:
                skip("lt2_categories")
                continue
            if any(len(cats[c]) != 2 for c in names):
                skip("category_missing_in_a_group")
                continue
            mat = [[cats[c][codes[0]] for c in names], [cats[c][codes[1]] for c in names]]
            nb = bn.get(nct, {})
            if codes[0] not in nb or codes[1] not in nb:
                skip("no_baseline_denominator")
                continue
            if sum(mat[0]) > nb[codes[0]] or sum(mat[1]) > nb[codes[1]]:
                skip("categories_exceed_denominator_or_multiselect")
                continue
            key = (nct, tuple(map(tuple, mat)))
            if key in seen:
                skip("duplicate_table_in_trial")
                continue
            seen.add(key)
            if nct not in flags_cache:
                t = text.get(nct, "")
                f = C.strat_flags(t)
                f["cluster"] = bool(C.CLUSTER.search(t))
                f["crossover"] = bool(C.CROSSOVER.search(t))
                flags_cache[nct] = f
            f = flags_cache[nct]
            if f["cluster"]:
                skip("cluster_text")
                continue
            if f["crossover"]:
                skip("crossover_text")
                continue
            fam = C.family_of(title)
            if C.table_excluded_by_text(fam, f):
                skip("stratified_on_this_variable")
                continue
            sv = started.get(nct)
            if sv is not None and len(sv) == 2:
                eq = sorted(sv) == sorted([nb[codes[0]], nb[codes[1]]])
            else:
                eq = None
            alloc, mask, phase, spc = meta[nct]
            rec = {"nct": nct, "split": "pilot" if C.is_pilot(nct) else "main", "alloc": alloc, "masking": mask,
                   "phase": phase, "sponsor": spc, "family": fam, "title": title, "class": cl, "k": len(names),
                   "counts": mat, "n_base": [nb[codes[0]], nb[codes[1]]], "base_eq_started": eq,
                   "strat_any": f["strat_any"]}
            fh.write(json.dumps(rec, ensure_ascii=True) + "\n")
            n_out += 1
    stats["tables_written"] = n_out
    stats["dropped"] = drop
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--aact", default=os.environ.get("AACT_EXTRACT_DIR"), help="dir with extracted AACT baseline/result tables")
    ap.add_argument("--aact-tables", default=os.environ.get("AACT_TABLES_DIR"), help="dir with designs/studies/sponsors tables (default: --aact)")
    ap.add_argument("--out", default="data/tables.jsonl")
    a = ap.parse_args()
    if not a.aact:
        raise SystemExit("give --aact or set AACT_EXTRACT_DIR")
    s = build(a.aact, a.out, a.aact_tables)
    print(json.dumps(s, indent=1))
