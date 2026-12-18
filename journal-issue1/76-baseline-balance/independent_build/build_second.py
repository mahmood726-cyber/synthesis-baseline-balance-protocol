"""Independent second implementation of study 76 stage 1 (eligibility + table construction).
Usage: python -I build_second.py --tables DIR_WITH_EXTRACTED_AACT_TXT --out DIR_FOR_MY_TABLES
Writes only to --out (per-table working rows; never published). Prints aggregates only."""
import argparse, hashlib, json, os, re, sys
import duckdb

ap = argparse.ArgumentParser()
ap.add_argument('--tables', required=True)
ap.add_argument('--out', required=True)
a = ap.parse_args()
T = a.tables

def rd(n):
    return (f"read_csv('{T}/{n}.txt',delim='|',quote='\"',escape='\"',header=true,"
            f"all_varchar=true,strict_mode=false,null_padding=true)")

def bucket(nct):
    return int(hashlib.sha256(("study76|" + nct).encode()).hexdigest()[:8], 16) % 10

con = duckdb.connect()
# column checks
need = {'studies': ['nct_id', 'study_type', 'results_first_posted_date', 'brief_title', 'official_title'],
        'designs': ['nct_id', 'allocation', 'intervention_model', 'masking'],
        'design_groups': ['nct_id', 'title', 'description'],
        'baseline_counts': ['nct_id', 'result_group_id', 'ctgov_group_code', 'units', 'scope', 'count'],
        'baseline_measurements': ['nct_id', 'result_group_id', 'classification', 'category', 'title', 'units', 'param_type', 'param_value_num'],
        'result_groups': ['nct_id', 'id', 'ctgov_group_code', 'result_type', 'title', 'description'],
        'milestones': ['nct_id', 'result_group_id', 'title', 'period', 'count'],
        'sponsors': ['nct_id', 'agency_class', 'lead_or_collaborator'],
        'brief_summaries': ['nct_id', 'description'], 'detailed_descriptions': ['nct_id', 'description']}
for t, cols in need.items():
    have = {r[0] for r in con.execute(f"describe select * from {rd(t)}").fetchall()}
    miss = [c for c in cols if c not in have]
    if miss:
        sys.exit(f"missing columns in {t}: {miss}")

# ---------- study-level eligibility ----------
con.execute(f"""create table st as
 select s.nct_id, s.brief_title, s.official_title, d.allocation, d.intervention_model, d.masking, s.phase
 from {rd('studies')} s join {rd('designs')} d using(nct_id)
 where s.study_type='INTERVENTIONAL' and d.intervention_model='PARALLEL'
   and d.allocation in ('RANDOMIZED','NON_RANDOMIZED')
   and s.results_first_posted_date is not null and s.results_first_posted_date<>''""")
con.execute(f"""create table dg as select nct_id, count(*) n, string_agg(coalesce(title,''),' || ') titles,
  string_agg(coalesce(description,''),' || ') descs from {rd('design_groups')} group by 1""")
con.execute(f"""create table bg as select id, nct_id, ctgov_group_code, title, description from {rd('result_groups')}
  where result_type='Baseline' and not (lower(trim(title)) in ('total','overall','overall study','total participants')
   or lower(coalesce(description,'')) like 'total of all reporting groups%')""")
con.execute("create table bgn as select nct_id, count(*) n, string_agg(title,' || ') titles from bg group by 1")
con.execute("""create table elig as select st.*, dg.titles dgt, dg.descs dgd, bgn.titles bgt
 from st join dg using(nct_id) join bgn using(nct_id) where dg.n=2 and bgn.n=2""")
con.execute(f"""create table txt as select e.nct_id,
  coalesce(e.brief_title,'')||' . '||coalesce(e.official_title,'') titles,
  coalesce(b.description,'') brief, coalesce(dd.description,'') detailed
  from elig e left join {rd('brief_summaries')} b using(nct_id) left join {rd('detailed_descriptions')} dd using(nct_id)""")
con.execute(f"""create table sp as select nct_id, any_value(agency_class) cls from {rd('sponsors')}
  where lead_or_collaborator='lead' group by 1""")
elig = {r[0]: r for r in con.execute("select * from elig").fetchall()}
txt = {r[0]: r for r in con.execute("select * from txt").fetchall()}
spons = dict(con.execute("select * from sp").fetchall())

# ---------- wording regexes (my choices; see NOTES.md) ----------
CLUSTER = re.compile(r"cluster[\s\-]*(randomi[sz]|control|trial|rct|design|level|based)|randomi[sz]\w*\s+(by|at the|at)\s+(the\s+)?(cluster|village|school|community|practice|ward|clinic|hospital|site|household|classroom)s?\b|crossover|cross[\s\-]over", re.I)
GROUPNAME = re.compile(r"\b(male|males|female|females|men|women|man|woman|boys?|girls?|cohort|cohorts|stratum|strata|stratified|children|adolescents?|adults?|elderly|older|young|pediatric|paediatric|infants?|neonates?|black|white|caucasian|asian|hispanic|latino|african|aged?\b|\d+\s*(?:-|to)\s*\d+\s*(?:years?|yrs?|y\b|months?)|[<>]=?\s*\d+\s*(?:years?|yrs?)|\d+\s*(?:years?|yrs?)\s*(?:and|or)\s*(?:older|younger|above|below|over|under))", re.I)
STRAT = re.compile(r"stratif|minimi[sz]|(?:balanced|matched)\s+(?:for|by)\b", re.I)
FAM = {
 'sex': re.compile(r"\b(sex|gender|male|female|men|women|boys|girls)\b", re.I),
 'age': re.compile(r"\b(age|aged|ages|years|yrs|older|younger|elderly|adults?|children|pediatric|paediatric)\b", re.I),
 'race': re.compile(r"\b(race|races|racial|ethnic\w*|hispanic|latino|black|white|caucasian|asian|african)\b", re.I),
 'region': re.compile(r"\b(region\w*|site|sites|center|centers|centre|centres|country|countries|geograph\w*|hospital|clinic|institution)\b", re.I),
}
def family_of(title, cls):
    s = (title or '') + ' ' + (cls or '')
    for k in ('sex', 'age', 'race', 'region'):
        if FAM[k].search(s):
            return k
    return None
def strat_blocked(text, fam):
    ms = list(STRAT.finditer(text))
    if not ms:
        return False
    if fam is None:
        return True
    fs = [m.start() for m in FAM[fam].finditer(text)]
    for m in ms:
        for p in fs:
            if abs(p - m.start()) <= 160:
                return True
    return False

# ---------- study-level exclusion ----------
excl = {'cluster_crossover': 0, 'group_title': 0}
status = {n: 'not_two_arm_two_bg' for n in [r[0] for r in con.execute('select nct_id from st').fetchall()]}
for n in elig: status[n] = 'ok'
drop_reason = {}
study_ok = {}
for nct, r in elig.items():
    t = txt.get(nct)
    alltext = ' \n '.join([t[1], t[2], t[3], r[7] or '', r[8] or ''])
    if CLUSTER.search(' \n '.join([t[1], t[2], t[3]])):
        excl['cluster_crossover'] += 1; status[nct] = 'cluster_crossover'; continue
    if GROUPNAME.search((r[7] or '') + ' || ' + (r[9] or '')):
        excl['group_title'] += 1; status[nct] = 'group_title'; continue
    study_ok[nct] = alltext

# ---------- baseline tables ----------
ok = set(study_ok)
con.execute("create table okt(nct_id varchar)")
con.executemany("insert into okt values (?)", [(x,) for x in ok])
con.execute(f"""create table den as select c.nct_id, c.result_group_id rg, try_cast(c.count as bigint) n
  from {rd('baseline_counts')} c join okt using(nct_id) where c.scope='overall' and lower(c.units)='participants'""")
den = {}
for nct, rg, n in con.execute("select * from den").fetchall():
    den[(nct, rg)] = n
bgl = {}
for rid, nct, code, title, desc in con.execute("select * from bg").fetchall():
    if nct in ok:
        bgl.setdefault(nct, []).append((code, rid, title))
for k in bgl: bgl[k].sort()
rows = con.execute(f"""select m.nct_id, m.result_group_id, coalesce(trim(m.title),''), coalesce(trim(m.classification),''),
  coalesce(trim(m.category),''), m.param_value_num, m.param_type, m.units
  from {rd('baseline_measurements')} m join okt using(nct_id)
  where lower(m.units)='participants' and m.param_type='COUNT_OF_PARTICIPANTS'""").fetchall()
meas = {}
for nct, rg, title, cls, cat, v, pt, un in rows:
    meas.setdefault((nct, title, cls), []).append((rg, cat, v))
# milestones: started
con.execute(f"""create table ms as select nct_id, result_group_id rg, sum(try_cast(count as bigint)) n
  from {rd('milestones')} m join okt using(nct_id) where upper(title)='STARTED' group by 1,2""")
started = {(a, b): c for a, b, c in con.execute("select * from ms").fetchall()}
fg = {}
for nct, rid, title, code in con.execute(f"select nct_id, id, title, ctgov_group_code from {rd('result_groups')} where result_type='Participant Flow'").fetchall():
    fg.setdefault(nct, []).append((code, rid, title))

stats = {'tables_considered': 0, 'drop_group_not_2': 0, 'drop_k_lt2': 0, 'drop_exceeds_denominator': 0,
         'drop_dup_categories': 0, 'drop_noninteger_neg': 0, 'drop_strat': 0, 'drop_dup_table': 0, 'drop_lt2_nonempty': 0}
out = []
seen_counts = {}
for (nct, title, cls), lst in sorted(meas.items()):
    groups = bgl.get(nct)
    if not groups or len(groups) != 2: continue
    stats['tables_considered'] += 1
    g0, g1 = groups[0][1], groups[1][1]
    byc = {}
    bad = False
    for rg, cat, v in lst:
        if rg not in (g0, g1): continue
        if v is None or v == '':
            continue
        x = float(v)
        if x < 0 or x != int(x):
            stats['drop_noninteger_neg'] += 1; bad = True; break
        d = byc.setdefault(cat, {})
        if rg in d:
            stats['drop_dup_categories'] += 1; bad = True; drop_reason[(nct,title,cls)]='dup_categories'; break
        d[rg] = int(x)
    if bad: continue
    cats = [(c, d[g0], d[g1]) for c, d in byc.items() if g0 in d and g1 in d]
    if len(cats) < 2:
        stats['drop_k_lt2'] += 1; drop_reason[(nct,title,cls)]='k_lt2'; continue
    d0, d1 = den.get((nct, g0)), den.get((nct, g1))
    if d0 is None or d1 is None or any(a > d0 or b > d1 for _, a, b in cats):
        stats['drop_exceeds_denominator'] += 1; drop_reason[(nct,title,cls)]='exceeds_or_no_denominator'; continue
    cats = [c for c in cats if not (c[1] == 0 and c[2] == 0)]
    if len(cats) < 2:
        stats['drop_lt2_nonempty'] += 1; drop_reason[(nct,title,cls)]='lt2_nonempty'; continue
    fam = family_of(title, cls)
    if strat_blocked(study_ok[nct], fam):
        stats['drop_strat'] += 1; drop_reason[(nct,title,cls)]='strat'; continue
    key = (nct, tuple(sorted((a, b) for _, a, b in cats)))
    if key in seen_counts:
        stats['drop_dup_table'] += 1; drop_reason[(nct,title,cls)]='dup_table'; continue
    seen_counts[key] = 1
    # started equality
    beq = None
    fgl = sorted(fg.get(nct, []))
    if len(fgl) >= 2:
        sa, sb = started.get((nct, fgl[0][1])), started.get((nct, fgl[1][1]))
        if sa is not None and sb is not None:
            beq = (sa == d0 and sb == d1)
    alloc = elig[nct][3]
    out.append({'nct': nct, 'title': title, 'class': cls, 'alloc': alloc, 'bucket': bucket(nct),
                'n0': d0, 'n1': d1, 'base_eq_started': beq, 'family': fam,
                'sponsor': spons.get(nct), 'cats': [[c, a, b] for c, a, b in cats]})

os.makedirs(a.out, exist_ok=True)
with open(os.path.join(a.out, 'my_tables.jsonl'), 'w', encoding='utf-8') as f:
    for r in out: f.write(json.dumps(r) + '\n')
json.dump({'status': status, 'drop': [[list(k), v] for k, v in drop_reason.items()]}, open(os.path.join(a.out, 'my_status.json'), 'w'))
agg = {'study_level_exclusions_among_two_arm_two_bg': excl, 'two_arm_two_bg_studies': len(elig),
       'studies_after_study_filters': len(study_ok), **stats}
for al in ('RANDOMIZED', 'NON_RANDOMIZED'):
    for sp in ('main', 'pilot'):
        sel = [r for r in out if r['alloc'] == al and ((r['bucket'] >= 2) == (sp == 'main'))]
        agg[f'{al}_{sp}'] = {'tables': len(sel), 'trials': len({r['nct'] for r in sel})}
print(json.dumps(agg, indent=1))
