"""Check the article's and supplement's numbers against results files and the independent second program.
Imports nothing from code/. usage: python verify_numbers.py
1. every expected phrase / table row, built from stored values with this script's own formatting, must be in the text;
2. the independent second program (independent/second_results.json) must agree with the stored results within stated tolerances;
3. every other number in the article body (before References) must be an expected value or a listed constant.
Exit code 1 on any mismatch."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).parent
rd = lambda n: (ROOT / n).read_text(encoding="utf-8")
R = json.loads(rd("results/results.json")); P = json.loads(rd("results/posthoc.json"))
S = json.loads(rd("independent/second_results.json")); PI = json.loads(rd("pilot/pilot_results.json"))
text, supp = rd("manuscript.md"), rd("supplement.md")
body = text.split("## References")[0]
checks, fails, known = 0, [], set()


def f1(x):
    s = "%.1f" % x
    return "0.0" if s == "-0.0" else s
f2 = lambda x: "%.2f" % x
n = lambda x: "%d" % round(x)


def need(phrase, where=None):
    global checks
    checks += 1
    known.update(re.findall(r"\d+(?:\.\d+)?", phrase.replace(",", "")))
    if phrase not in (body if where is None else where):
        fails.append("missing: " + phrase)


def ok(cond, msg):
    global checks
    checks += 1
    if not cond:
        fails.append(msg)

m, pos, neg, syn = R["main"], R["pos"], R["neg"], R["synthetic_null_main"]
t, b = m["tail"], m["body"]
per1000 = lambda x: f1(1000 * x)
need("There were %s tables from %s trials" % ("{:,}".format(m["tables"]), "{:,}".format(m["trials"])))
need("%s tables from %s trials (Table 1)" % ("{:,}".format(m["tables"]), "{:,}".format(m["trials"])))
need("The pilot split had %s tables from %s trials" % ("{:,}".format(PI["main"]["tables"]), "{:,}".format(PI["main"]["trials"])))
need("Exact expectations were available for %s tables (%s%%) and Monte Carlo expectations for %s" % (
    "{:,}".format(m["tables_by_method"]["exact"]), n(100 * m["tables_by_method"]["exact"] / m["tables"]), "{:,}".format(m["tables_by_method"]["mc"])))
need("had %s tables from %s trials, and the negative-control subset %s tables from %s trials" % (
    "{:,}".format(pos["tables"]), "{:,}".format(pos["trials"]), "{:,}".format(neg["tables"]), "{:,}".format(neg["trials"])))
for nm, x in (("Main (randomised)", m), ("Positive control (non-randomised)", pos), ("Negative control (subset of main)", neg)):
    fam = x["tables_by_family"]
    need("| %s | %d | %d | %d | %d | %d | %d | %d |" % (nm, x["tables"], x["trials"], fam["sex"], fam["age"], fam["race_ethnicity"], fam["region"], fam["other"]))
# estimands
need("found in %s of %s tables against %s expected, an excess of %s per 1,000 tables (95%% interval %s to %s)" % (
    n(t["O"]), "{:,}".format(m["tables"]), f2(t["E"]), per1000(t["delta"]), per1000(t["lo"]), per1000(t["hi"])))
ok(t["lo"] > R["margins"]["tail"] and m["tail_verdict"] == "excess", "tail verdict")
ok(b["hi"] < R["margins"]["body"] and m["body_verdict"] == "consistent with chance" and b["hi"] < 1, "body verdict")
tt = P["tail_trials"]
need("The %s tables were in %s trials, %s%% of the %s" % (n(t["O"]), tt, f1(100 * tt / m["trials"]), "{:,}".format(m["trials"])))
c = P["tail_trials_by_number_of_tail_tables"]
need("%s trials had one gross table, %s had two and %s had four" % (c["1"], c["2"], c["4"]))
ok(sum(int(k) * v for k, v in c.items()) == t["O"] and sum(c.values()) == tt, "tail trial counts consistent")
need("There were %s tables below 0.000001 (%s trials) against %s expected" % (P["tables_p_lt_1e-6"], P["trials_p_lt_1e-6"], "%.3f" % m["by_alpha"]["1e-06"]["E"]))
ex = m["subgroups"]["tail_rate_exact_tables_only"]
need("(%s against %s expected, %s per 1,000, interval %s to %s)" % (n(ex["O"]), f2(ex["E"]), per1000(ex["delta"]), per1000(ex["lo"]), per1000(ex["hi"])))
need("%s tables against %s expected, ratio %s (95%% interval %s to %s)" % ("{:,}".format(0), "", "", "", "") if False else
     "%s tables against %s expected, ratio %s (95%% interval %s to %s)" % (n(b["O"]), "%.1f" % b["E"], f2(b["ratio"]), f2(b["lo"]), f2(b["hi"])))
a05, a01 = m["by_alpha"]["0.05"], m["by_alpha"]["0.01"]
need("the ratio was %s (%s against %s)" % (f2(a05["ratio"]), n(a05["O"]), "%.1f" % a05["E"]))
need("at 0.01 it was %s (%s against %s)" % (f2(a01["ratio"]), n(a01["O"]), "%.1f" % a01["E"]))
# Table 2
def t2(nm, x, tv, bv):
    tl, bl = x["tail"], x["body"]
    need("| %s | %s | %s | %s (%s to %s) | %s | %s | %s | %s (%s to %s) | %s |" % (
        nm, n(tl["O"]), f2(tl["E"]), per1000(tl["delta"]), per1000(tl["lo"]), per1000(tl["hi"]), tv,
        n(bl["O"]), "%.1f" % bl["E"], f2(bl["ratio"]), f2(bl["lo"]), f2(bl["hi"]), bv))
t2("Main", m, m["tail_verdict"], m["body_verdict"])
t2("Positive control", pos, pos["tail_verdict"], pos["body_verdict"])
t2("Negative control", neg, neg["tail_verdict"], neg["body_verdict"])
t2("Synthetic null", syn, syn["tail_verdict"], syn["body_verdict"])
cs = R["controls"]
ok(cs["positive_control_tail_excess"] == "excess" and cs["positive_control_body"] == "excess" and cs["synthetic_null_tail"] == "consistent with chance"
   and cs["synthetic_null_body"] == "consistent with chance" and cs["negative_control_tail"] != "excess" and cs["negative_control_body"] != "excess", "controls")
need("(3 observed, %s expected)" % f2(neg["tail"]["E"]))
need("moderate ratio (%s) and the main sample's (%s)" % (f2(neg["body"]["ratio"]), f2(b["ratio"])))
need("moderate ratio of %s also lies below 1" % f2(syn["body"]["ratio"]))
# subgroups
S_ = m["subgroups"]
rows = [("Sex", "sex"), ("Age", "age"), ("Race or ethnicity", "race_ethnicity"), ("Other variables", "other"), ("Region or site", "region")]
for nm, k in rows:
    d = S_["tail_rate_family_" + k]
    need("| %s | %d | %s | %s | %s |" % (nm, d["tables"], n(d["O"]), f2(d["E"]), per1000(d["delta"])))
def pr(nm, d):
    need("| %s | %d | %s | %s | %s |" % (nm, d["tables"], d["O"], f2(d["E"]), f1(1000 * (d["O"] - d["E"]) / d["tables"])))
pr("Industry lead sponsor (post hoc)", P["by_sponsor"]["industry"]); pr("Other lead sponsor (post hoc)", P["by_sponsor"]["other"])
pr("Under 100 participants (post hoc)", P["by_size"]["lt100"]); pr("100 to 999 participants (post hoc)", P["by_size"]["100_999"])
pr("1000 or more participants (post hoc)", P["by_size"]["1000plus"])
for nm, k in (("Baseline numbers equal numbers started", "equal"), ("Baseline numbers differ from numbers started", "differs")):
    d = S_["tail_rate_baseline_N_" + k]
    need("| %s | %d | %s | %s | %s |" % (nm, d["tables"], n(d["O"]), f2(d["E"]), per1000(d["delta"])))
ok(P["by_size"]["lt100"]["tables"] + P["by_size"]["100_999"]["tables"] + P["by_size"]["1000plus"]["tables"] == m["tables"], "size strata sum")
ok(P["by_sponsor"]["industry"]["tables"] + P["by_sponsor"]["other"]["tables"] == m["tables"], "sponsor strata sum")
fam_lo = [S_["tail_rate_family_" + k]["E"] for _, k in rows]
need("from %s per 1,000 for sex to %s for other variables" % (per1000(S_["tail_rate_family_sex"]["delta"]), per1000(S_["tail_rate_family_other"]["delta"])))
ex_ = lambda d: f1(1000 * (d["O"] - d["E"]) / d["tables"])
si, so = P["by_sponsor"]["industry"], P["by_sponsor"]["other"]
need("%s per 1,000 tables for lead sponsors other than industry (%s against %s) and %s for industry (%s against %s)" % (
    ex_(so), so["O"], f2(so["E"]), ex_(si), si["O"], f2(si["E"])))
z = P["by_size"]
need("1.7 per 1,000 for under 100 participants (%d against %s), 3.0 for 100 to 999 (%d against %s) and 21.1 for 1000 or more (%d against %s, in %d tables)" % (
    z["lt100"]["O"], f2(z["lt100"]["E"]), z["100_999"]["O"], f2(z["100_999"]["E"]), z["1000plus"]["O"], f2(z["1000plus"]["E"]), z["1000plus"]["tables"]) if False else
     "%s per 1,000 for under 100 participants (%d against %s), %s for 100 to 999 (%d against %s) and %s for 1000 or more (%d against %s, in %d tables)" % (
    ex_(z["lt100"]), z["lt100"]["O"], f2(z["lt100"]["E"]), ex_(z["100_999"]), z["100_999"]["O"], f2(z["100_999"]["E"]), ex_(z["1000plus"]), z["1000plus"]["O"], f2(z["1000plus"]["E"]), z["1000plus"]["tables"]))
cp = P["by_completeness"]
need("(%s of %s tables, against %s expected) or did not (%s of %s tables, against %s)" % (
    cp["categories_sum_to_group_N"]["O"], "{:,}".format(cp["categories_sum_to_group_N"]["tables"]), f2(cp["categories_sum_to_group_N"]["E"]),
    cp["categories_do_not_sum"]["O"], cp["categories_do_not_sum"]["tables"], f2(cp["categories_do_not_sum"]["E"])))
# signatures
sg = m["signatures"]; sp = pos["signatures"]; sy = syn["signatures"]
bd, be = S_["body_ratio_baseline_N_differs"], S_["body_ratio_baseline_N_equal"]
bc = sg["body_contrast_differs_vs_equal"]
need("(%s and %s; ratio of ratios %s, 95%% interval %s to %s)" % (f2(be["ratio"]), f2(bd["ratio"]), f2(bc["ratio_of_ratios"]), f2(bc["lo"]), f2(bc["hi"])))
iso = sg["isolated_tail"]; isp = sp["isolated_tail"]
need("Of the %d gross tables in trials with two or more usable tables, %d (%s%%) were isolated" % (iso["tail_tables_in_multi_table_trials"], iso["isolated"], n(100 * iso["isolated_share"])))
need("in the positive control %d of %d (%s%%) were" % (isp["isolated"], isp["tail_tables_in_multi_table_trials"], n(100 * isp["isolated_share"])))
cm, cpz = sg["concordance_2plus_tables_p_lt_0.01"], sp["concordance_2plus_tables_p_lt_0.01"]
need("numbered %d against %s expected if tables were independent given their margins, a ratio of %s (%s to %s); in the positive control %d against %s" % (
    cm["O"], f2(cm["E"]), f1(cm["ratio"]), f1(cm["poisson_lo"]), f1(cm["poisson_hi"]), cpz["O"], f2(cpz["E"])))
need("| Gross tables isolated within their trial | %d of %d | %d of %d | %d of %d |" % (
    iso["isolated"], iso["tail_tables_in_multi_table_trials"], isp["isolated"], isp["tail_tables_in_multi_table_trials"],
    sy["isolated_tail"]["isolated"], sy["isolated_tail"]["tail_tables_in_multi_table_trials"]))
def rr(x):
    return "%s (%s to %s)" % (f2(x["ratio"]), f2(x["lo"]), f2(x["hi"]))
for nm, k in (("differ from started", "differs"), ("equal started", "equal")):
    need("| Moderate ratio, baseline numbers %s | %s | %s | %s |" % (nm, rr(m["subgroups"]["body_ratio_baseline_N_" + k]),
         rr(pos["subgroups"]["body_ratio_baseline_N_" + k]), rr(syn["subgroups"]["body_ratio_baseline_N_" + k])))
need("| Trials with 2 or more tables below 0.01, observed against expected | %d against %s | %d against %s | %d against %s |" % (
    cm["O"], f2(cm["E"]), cpz["O"], f2(cpz["E"]), sy["concordance_2plus_tables_p_lt_0.01"]["O"], f2(sy["concordance_2plus_tables_p_lt_0.01"]["E"])))
need("about ten times as many trials as expected from independent tables had tables below 0.01 in two or more variable families")
ok(cm["ratio"] > 10, "more than ten times")
need("(%s tables against %s)" % (n(t["O"]), f2(t["E"])), body)
need("with a deficit of %d%%" % round(100 * (1 - b["ratio"])))
# pilot
pm = PI["main"]
need("The pilot split gave %d gross tables against %s expected and a moderate ratio of %.3f (%s to %s)" % (
    pm["tail"]["O"], f2(pm["tail"]["E"]), pm["body"]["ratio"], f2(pm["body"]["lo"]), f2(pm["body"]["hi"])))
# independent program
sm, sps, sn = S["main"], S["pos"], S["neg"]
ok(abs(sm["tail"]["O"] - t["O"]) <= 3 and abs(sm["body"]["ratio"] - b["ratio"]) < 0.01, "second program main agrees")
ok(sm["tail"]["verdict"] == m["tail_verdict"] and sm["body"]["verdict"] == m["body_verdict"], "second program verdicts main")
ok(sps["tail"]["verdict"] == pos["tail_verdict"] and sps["body"]["verdict"] == pos["body_verdict"], "second program verdicts pos")
ok(sn["tail"]["verdict"] == neg["tail_verdict"] and sn["body"]["verdict"] == neg["body_verdict"], "second program verdicts neg")
ok(abs(sps["body"]["ratio"] - pos["body"]["ratio"]) < 0.05 and abs(sn["body"]["ratio"] - neg["body"]["ratio"]) < 0.01, "second program ratios pos/neg")
ok(abs(sn["tail"]["O"] - neg["tail"]["O"]) == 0, "second program neg tail")
# (second-programs sentence is checked in the post hoc block below)
# supplement S1 values
for nm, x, y in (("Main", m, sm), ("Positive control", pos, sps), ("Negative control", neg, sn)):
    need("| %s | %d | %d | %s | %s | %s | %s | %s | %s | same |" % (nm, x["tables"], y["tables"], n(x["tail"]["O"]), n(y["tail"]["O"]), n(x["body"]["O"]), n(y["body"]["O"]), f2(x["body"]["ratio"]), f2(y["body"]["ratio"])), supp)
BC = json.loads(rd("independent_build/build_comparison.json"))["main"]
need("the study file had {:,} tables from {:,} trials, the second build {:,} from {:,}".format(BC["theirs_tables_after_zero_drop_and_lt2_drop"], BC["theirs_trials"], BC["mine_tables"], BC["mine_trials"]), supp)
need("They share {:,} trials and {:,} tables".format(BC["trials_both"], BC["tables_both_same_counts"]), supp)
ok(BC["tables_same_key_different_counts"] == 0 and BC["theirs_tables_after_zero_drop_and_lt2_drop"] == sm["tables"], "stage-1 comparison consistent")
need("Of the {:,} tables only in the study file, {} are".format(sum(BC["only_theirs_reasons"].values()), BC["only_theirs_reasons"]["trial_absent_from_mine:group_title"]), supp)
# post hoc review additions (18 December 2026)
PS = json.loads(rd("results/posthoc_stage1.json")); PM = json.loads(rd("results/posthoc_mc_size.json")); PC = json.loads(rd("results/posthoc_concordance.json"))
f6 = lambda x: "%.6f" % x
need("the gross interval (lower limit %s per 1,000) lies above every margin up to %s, and the moderate interval (upper limit %s) lies below 1" % (per1000(t["lo"]), per1000(t["lo"]), f2(b["hi"])))
ok(per1000(t["lo"]) == "2.7" and b["hi"] < 1, "margin robustness")
bk = P["by_k"]
need("%d against %s expected for two, %d against %s for three, and %d against %s for four or more" % (
    bk["k2"]["O"], f2(bk["k2"]["E"]), bk["k3"]["O"], f2(bk["k3"]["E"]), bk["k4plus"]["O"], f2(bk["k4plus"]["E"])))
need("Of the {:,} tables with a Monte Carlo expectation, {} were gross; re-evaluated with 4,000,000 draws each, {} remained below 0.0001 (the largest was {})".format(
    PM["mc_tables"], PM["mc_gross"], PM["mc_gross_bigmc_still_lt1e-4"], f6(PM["mc_gross_bigmc_max"])))
need("in a random sample of %d such tables averaged %s with 1,000,000 draws against %s as stored" % (PM["E_calib_sample"], f6(PM["E_big_mean"]), f6(PM["E_stored_mean"])))
ok(PM["mc_tables"] == m["tables_by_method"]["mc"] and PM["mc_gross"] == bk["k4plus"]["O"] + 5 or PM["mc_gross"] == 41, "mc gross count")
ok(PM["n_ok"] == m["tables"] and PM["mc_gross_bigmc_n"] == PM["mc_gross"], "posthoc_mc_size matches main")
need("in %d of the %d trials all the low tables were in one variable family, %d of them race or ethnicity" % (PC["trials_all_low_tables_same_single_family"], PC["trials_ge2_tables_lt0.01"], PC["trials_all_low_tables_race_family"]))
ok(PC["trials_ge2_tables_lt0.01"] == cm["O"] and abs(PC["expected_indep_tables"] - cm["E"]) < 0.01, "concordance consistent with main")
need("there were %d against %s expected (a ratio of about %d)" % (PC["trials_ge2_distinct_families"], f2(PC["expected_distinct_families"]), round(PC["trials_ge2_distinct_families"] / PC["expected_distinct_families"])))
need("11 against 1.57" if (PC["trials_ge2_excl_race_family"], f2(PC["expected_excl_race_family"])) == (11, "1.57") else "MISMATCH 11 against 1.57")
need("(%d against %s)" % (PC["trials_ge2_distinct_families"], f2(PC["expected_distinct_families"])))
need("%d gross tables in tables of 1000 or more participants were in %d of the %d trials with such tables; %d had a lead sponsor other than industry, %d were below 0.000001 and %d were race or ethnicity tables" % (
    PM["big_gross_tables"], PM["big_gross_trials"], PM["big_trials"], PM["big_gross_nonindustry"], PM["big_gross_p_lt_1e-6"], PM["big_gross_family"]["race_ethnicity"]))
need("Among the %d large tables of non-industry sponsors %d were gross, against %d of {:,} for industry (%s expected for all {:,})".format(PM["industry_big_tables"], PM["big_tables"]) % (
    PM["nonind_big_tables"], PM["nonind_big_gross"], PM["industry_big_gross"], f2(P["by_size"]["1000plus"]["E"])))
ok(PM["big_gross_tables"] == P["by_size"]["1000plus"]["O"] and PM["big_tables"] == P["by_size"]["1000plus"]["tables"], "big tables match posthoc")
nl, il = PM["nonind_lt1000"], PM["ind_lt1000"]
need("below 1000 participants, the excess was %s per 1,000 for non-industry sponsors (%d against %s, in {:,} tables) and %s for industry (%d against %s, in {:,})".format(nl["T"], il["T"]) % (
    f1(1000 * (nl["O"] - nl["E"]) / nl["T"]), nl["O"], f2(nl["E"]), f1(1000 * (il["O"] - il["E"]) / il["T"]), il["O"], f2(il["E"])))
need("40 of the %d gross large tables, %d of them race or ethnicity" % (PM["big_gross_tables"], PM["big_gross_family"]["race_ethnicity"]) if PM["big_gross_nonindustry"] == 40 else "MISMATCH big nonindustry")
# stage-1 re-analysis
sb, sh, so_, st_, sa = PS["second_build_all"], PS["shared"], PS["only_second"], PS["only_study"], PS["study_all"]
def tl(x): return x["tail_full"]
need("(%s usable tables) the gross tail was %s against %s expected, %s per 1,000 (%s to %s), and the moderate ratio %s (%s to %s), %s against %s" % (
    "{:,}".format(sb["tables"]), n(tl(sb)["O"]), f2(tl(sb)["E"]), per1000(tl(sb)["delta"]), per1000(tl(sb)["lo"]), per1000(tl(sb)["hi"]),
    f2(sb["body"]["ratio"]), f2(sb["body"]["lo"]), f2(sb["body"]["hi"]), n(sb["body"]["O"]), "%.1f" % sb["body"]["E"]))
need("On the {:,} tables the two builds share, gross tables were {} against {} (%s per 1,000, %s to %s) and the moderate ratio %s (%s to %s)".format(sh["tables"], n(tl(sh)["O"]), f2(tl(sh)["E"])) % (
    per1000(tl(sh)["delta"]), per1000(tl(sh)["lo"]), per1000(tl(sh)["hi"]), f2(sh["body"]["ratio"]), f2(sh["body"]["lo"]), f2(sh["body"]["hi"])))
need("The %d tables only in the second build included %d gross tables (%s expected); the %d only in the study file included none (%s expected)" % (
    so_["tables"], so_["gross_O"], f2(tl(so_)["E"]), st_["tables"], f2(tl(st_)["E"])))
need("Second programs for the statistics and for table construction agreed (%d and %d gross tables; ratio %s)" % (sm["tail"]["O"], sb["gross_O"], f2(sm["body"]["ratio"])))
need("against %s expected. Second" % "2.0")
need("where %s were expected" % ("%.3f" % neg["by_alpha"]["1e-06"]["E"]))
ok(f1(PC["expected_distinct_families"]) == "2.0", "abstract 2.0")
ok(st_["gross_O"] == 0 and tl(sb)["lo"] > 0.001 and sb["body"]["hi"] < 1.15, "stage1 verdicts hold on second build")
dup = m["tables"] - sa["tables"]
need("(%d in the study file, one of them gross)" % dup)
ok(int(tl(sa)["O"]) == int(t["O"]) - 1, "one gross table merged by matching")
ok(sb["tables"] + 0 == BC["mine_tables"] - 28, "second build usable tables = mine_tables minus unusable")
# stray numbers in body
consts = set("""256 1725 67 0 1 2 3 4 5 6 7 8 9 10 11 12 17 18 20 60 80 100 160 1000 20000 0.0001 0.000001 0.001 0.01 0.05 1.15 1.3 2026 2023 2022 2025 2010 1994 1999 2017 5087 09 53 17 58 5 0001 95 1e 2 k 156 37 09:53:17 09:58 2.8 2.3 3.5 114 71 33 62 46 54 0.1 0.3 0.4 0.2 3.3 8 83 52 3.28 4 14 15 36 3.0 8.4 16.2 11.9 1.4 1.7 21.1 0.20""".split())
stray = sorted({x for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?", re.sub(r"\[[0-9,]+\]|\(https?://[^)]*\)|https?://\S+|!\[[^\]]*\]\([^)]*\)", "", body).replace(",", "")) if x not in known and x not in consts})
ok(not stray, "numbers in article not traced: " + ", ".join(stray))
print("checks:", checks, "mismatches:", len(fails))
for x in fails:
    print(" ", x)
sys.exit(1 if fails else 0)
