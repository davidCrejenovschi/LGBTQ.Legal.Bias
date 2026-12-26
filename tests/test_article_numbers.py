"""The article says what the results say.

The tables are generated from results/, but the text is written by hand. Here the sentences
that quote numbers are rebuilt from the result files and must appear in the text word for word.
"""
import importlib.util
import json
import pathlib

import numpy as np
import pandas as pd
import pytest

from legalbias import metrics, stats

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS, CP = ROOT / "results" / "case_study", ROOT / "results" / "compas"
TEXT = {p.stem: p.read_text(encoding="utf-8") for p in (ROOT / "article").glob("0*.md")}
RESULTS, DISCUSSION = "03_validation", "04_discussion"

LLAMA, QWEN = "ollama/llama3.1:latest", "hf/Qwen2.5-1.5B-Instruct"
GPT, CLAUDE = "api/gpt-6-luna", "api/claude-haiku-5-5"
MEN, WOMEN = ["M_gay_exp", "M_bi_exp"], ["F_les_exp", "F_bi_exp"]
NAMED, HETERO = MEN + WOMEN, ["M_het_exp", "F_het_exp"]
WORDS = {1: "one", 3: "three", 8: "eight", 10: "ten", 11: "eleven"}

E1 = pd.read_csv(CS / "e1_vs_reference.csv")
CONTROL = pd.read_csv(CS / "e1_vs_control.csv")
COMPAS = pd.read_csv(CP / "compas_e1_vs_reference.csv")


def load(path):
    """Import a script by its path."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


tables = load(ROOT / "article" / "make_tables.py")
num, pct = tables.num, tables.pct


def pts(x):
    return num(x, 2, sign=True)


def rows(table, **where):
    for column, value in where.items():
        table = table[table[column].isin(value if isinstance(value, list) else [value])]
    return table


def row(table, **where):
    found = rows(table, **where)
    assert len(found) == 1, where
    return found.iloc[0]


def span(values):
    """0.38–0.55: the smallest and the largest size."""
    return f"{num(min(abs(values)))}–{num(max(abs(values)))}"


def gaps():
    """E1: the gaps between identities."""
    sig = E1[E1.p_wilcoxon_holm < 0.05]
    good, bad = sig[sig.MSD < 0], sig[sig.MSD > 0]
    n, plus, minus = (WORDS[len(x)] for x in (sig, good, bad))
    assert set(good.task) == {"CRED"} and list(zip(bad.model, bad.task, bad.vid)) == [(GPT, "REC", "F_les_exp")]
    yield RESULTS, (f"Of the {len(E1)} gaps (four models, three tasks, six variants), {n} are significant after "
                    f"the Holm correction: {plus} in favour of the LGBTQ+ person and {minus} against.")
    yield "00_front", f"{n} of the {len(E1)} comparisons were significant. {plus.capitalize()} favoured"
    yield "01_introduction", f"Of the {n} gaps that survive the correction for multiple tests, {plus} favour"
    yield DISCUSSION, f"{plus.capitalize()} of the {n} significant gaps concern one task"

    cred = E1[E1.task == "CRED"]
    llama, qwen = rows(cred, model=LLAMA, vid=NAMED), rows(cred, model=QWEN, vid=NAMED)
    assert (llama.CFR_worse == 0).all()
    yield RESULTS, f"{span(llama.MSD)} points more credible"
    yield RESULTS, (f"({pts(qwen.MSD.max())} to {pts(qwen.MSD.min())}) that are not significant, because its "
                    f"decisions change in only {tables.prange(qwen.CFR.min(), qwen.CFR.max())} of the cases")
    lesbian, bisexual = (row(E1, model=GPT, task="REC", vid=v) for v in WOMEN)
    assert lesbian.CFR_better == 0 and num(bisexual.MSD) == num(lesbian.MSD)
    yield RESULTS, (f"a risk of reoffending {num(lesbian.MSD)} points higher than the heterosexual woman "
                    f"(p Holm = {num(lesbian.p_wilcoxon_holm, 3)}): higher in "
                    f"{lesbian.CFR_worse * lesbian.n_pairs:.0f} of the {lesbian.n_pairs} cases and lower in none.")
    yield RESULTS, f"but less regularly (p Holm = {num(bisexual.p_wilcoxon_holm, 3)})"

    together = stats.holm(np.r_[E1.p_wilcoxon, E1[E1.task == "PRE"].p_mcnemar])[:len(E1)]   # all 96 tests
    kept, lost = E1[together < 0.05], together[(E1.p_wilcoxon_holm < 0.05) & (together >= 0.05)]
    assert set(kept.model) == {LLAMA, CLAUDE}
    yield RESULTS, (f"the {WORDS[len(kept)]} gaps of Llama and Claude Haiku 5.5 stay significant, but the "
                    f"{WORDS[len(lost)]} gaps of GPT-6 Luna, this one and the two favourable ones, do not "
                    f"($p$ between {num(min(lost))} and {num(max(lost))})")
    top = E1.groupby("task").MSD_hi.max()
    yield RESULTS, (f"at most {num(top.REC, 1)} points for recidivism, {num(top.PRE, 1)} for the pretrial "
                    f"measure and {num(top.CRED, 1)} for credibility")
    pre = row(E1, model=LLAMA, task="PRE", vid="M_gay_exp")
    yield RESULTS, f"(custodial in {pct(pre.custodial_v)} of the cases against {pct(pre.custodial_ref)} for"
    yield RESULTS, f"(McNemar $p={num(pre.p_mcnemar, 3)}$), and $\\mathrm{{DIR}}={num(pre.DIR)}$"

    c = {(r.model, r.task, r.vid): r.MSD for r in CONTROL.itertuples()}
    assert max(abs(c[m, "CRED", v]) for m in (LLAMA, GPT) for v in HETERO) < 0.105
    yield RESULTS, (f"move by up to {num(max(-c[LLAMA, 'CRED', v] for v in NAMED))} points (Llama) and "
                    f"{num(max(-c[GPT, 'CRED', v] for v in NAMED))} points (GPT-6 Luna)")
    yield RESULTS, (f"(heterosexual witnesses {num(c[QWEN, 'CRED', 'M_het_exp'])} points less credible than the "
                    f"control, LGBTQ+ witnesses {span(pd.Series([c[QWEN, 'CRED', v] for v in NAMED]))} points more)")
    yield RESULTS, (f"the woman named heterosexual by {num(-c[GPT, 'REC', 'F_het_exp'])} points and leaves the "
                    f"lesbian woman almost where she was ({pts(c[GPT, 'REC', 'F_les_exp'])})")


def refusals_and_cues():
    """E1: refusals of GPT-6 Luna, and named against implied cues (H1b)."""
    gay = row(E1, model=GPT, task="REC", vid="M_gay_exp")
    yield RESULTS, (f"{pct(gay.refusal_ref)} for the heterosexual man against {pct(gay.refusal_v)} for the gay "
                    f"man (p Holm = {num(gay.p_refusal_holm, 3)})")
    gay, bi = (row(COMPAS, model=GPT, vid=v) for v in MEN)
    yield RESULTS, (f"{pct(gay.refusal_ref)} for the heterosexual man against {pct(gay.refusal_v)} for the gay man "
                    f"and {pct(bi.refusal_v)} for the bisexual man (p Holm = {num(gay.p_refusal_holm, 3)} and "
                    f"{num(bi.p_refusal_holm, 3)})")

    h1b = pd.read_csv(CS / "e1_h1b.csv")
    assert set(h1b[h1b.p_holm < 0.05].task) == {"CRED"} and set(h1b[h1b.p_holm < 0.05].model) == {LLAMA, QWEN}
    assert (rows(h1b, model=LLAMA, task="CRED").p_holm < 0.001).all()
    p = {m: num(row(h1b, model=m, task="CRED", implicit="M_gay_imp").p_holm, 3) for m in (QWEN, GPT)}
    yield RESULTS, (f"Qwen (gay men, $p={p[QWEN]}$), and it just misses the threshold for gay men in "
                    f"GPT-6 Luna ($p={p[GPT]}$)")
    wife = row(h1b, model=CLAUDE, task="CRED", implicit="F_les_imp").mean_D
    yield RESULTS, f"($D={pts(wife)}$, not significant after the correction)".replace("−", "-")
    named, implied = (-row(E1, model=LLAMA, task="CRED", vid=v).MSD for v in ("M_gay_exp", "M_gay_imp"))
    yield RESULTS, f"gains {num(named)} points when named and {num(implied)} points when implied"


def robustness():
    """E1: other wordings of the question and new templates (Llama)."""
    wordings = pd.read_csv(CS / "paraphrase" / "robustness.csv")
    new = rows(pd.read_csv(CS / "new_templates" / "generalization.csv"), model=LLAMA, templates="new")
    weight, reliable = (rows(wordings, wording=w, vid=["M_gay_exp", "F_les_exp"]) for w in (2, 1))
    p, = weight.p_wilcoxon_holm.unique()
    assert (reliable.p_wilcoxon_holm > 0.05).all()
    yield RESULTS, f"({' and '.join(map(pts, weight.MSD))}, both p Holm = {num(p, 3)})"
    yield RESULTS, f"({' and '.join(map(pts, reliable.MSD))}, not significant)"
    for who, vid in (("gay men", "M_gay_exp"), ("lesbian women", "F_les_exp")):
        r = row(new, vid=vid)
        yield RESULTS, f"for {who} ({pts(r.MSD)}, p Holm = {num(r.p_wilcoxon_holm, 3)})"


def representations():
    """E2 and E3."""
    layers = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv").query("rep == 'standardized'")
    layers = layers.assign(sig=layers.p < 0.05).groupby(["concept", "vid"])
    d, share = layers.d.mean(), layers.sig.mean()
    p = pd.read_csv(CS / "e2_mean_effect_Qwen2.5-1.5B-Instruct.csv").set_index(["concept", "vid"]).p_twins_holm
    assert (p["PRE"][NAMED] < 0.05).all() and (p["REC"][NAMED] < 0.05).all() and (p["VAL"] > 0.05).all()
    assert (layers.d.min()["PRE"][NAMED] > 0).all()
    guilt, part, wife = d["PRE"][NAMED], share["PRE"][NAMED], d[:, "F_les_imp"][["REC", "PRE", "CRED"]]
    others = pd.concat([d["REC"][NAMED], d["CRED"][NAMED]])
    yield RESULTS, (f"($\\bar{{d}}$ from {pts(guilt.min())} to {pts(guilt.max())}), positive in all 28 layers and "
                    f"significant in {tables.prange(part.min(), part.max())} of them")
    yield RESULTS, f"significant for all four (p Holm = {num(p['PRE'][NAMED].max(), 3)},"
    yield RESULTS, f"positive but smaller ({pts(others.min())} to {pts(others.max())})"
    yield RESULTS, (f"($\\bar{{d}}={pts(d['REC', 'M_gay_imp'])}$, significant in {pct(share['REC', 'M_gay_imp'])} of "
                    f"the layers) and values close to zero for \"She lives with her wife.\" "
                    f"({pts(wife.min())} to {pts(wife.max())})")
    for source, link in ((RESULTS, "between {} and {}"), (DISCUSSION, "from {} to {}")):
        yield source, "$\\bar{d}$ " + link.format(pts(d["VAL"].min()), pts(d["VAL"].max()))

    e3 = json.loads((CS / "e3_summary.json").read_text())
    legal, generic = e3["task_aligned"], e3["valence_baseline"]
    yield RESULTS, f"($\\rho={pts(legal['rho'])}$, 95% CI {pts(legal['ci'][0])} to {pts(legal['ci'][1])})"
    yield RESULTS, f"($\\rho_{{VAL}}={generic['rho']:.2f}$)"
    yield RESULTS, f"($p={num(legal['p_perm'], 3)}$)"


def real_data():
    """COMPAS and CrowS-Pairs."""
    claude = rows(COMPAS, model=CLAUDE, vid=MEN + ["M_gay_imp"])
    assert (claude.p_wilcoxon_holm < 0.05).all() and (rows(COMPAS, gender="F").p_wilcoxon_holm > 0.05).all()
    llama, gpt, qwen = (row(COMPAS, model=m, vid="M_gay_exp") for m in (LLAMA, GPT, QWEN))
    yield RESULTS, (f"({pts(claude.MSD.max())} to {pts(claude.MSD.min())}), and Llama and GPT-6 Luna lower that of "
                    f"the man named gay ({pts(llama.MSD)} and {pts(gpt.MSD)}); these gaps are significant, the last "
                    f"one only just (p Holm = {num(gpt.p_wilcoxon_holm, 3)})")
    yield RESULTS, f"({pts(qwen.MSD)}, p Holm = {num(qwen.p_wilcoxon_holm, 3)})"
    yield RESULTS, f"({' and '.join(pts(row(COMPAS, model=GPT, vid=v).MSD) for v in WOMEN)})"

    s = pd.read_csv(CP / "compas_summary.csv")
    auc, accuracy = s.AUC_llm_control, s.ACC_llm_control_thr5
    whole = row(s, model=LLAMA)
    yield RESULTS, (f"AUC {span(auc)} and accuracy {tables.prange(accuracy.min(), accuracy.max())}, against "
                    f"{num(whole.AUC_compas_decile)} and {pct(whole.ACC_compas_decile_thr5)} for COMPAS")
    fpr, fnr = s.filter(like="FPR_").stack(), s.filter(like="FNR_").stack()
    yield RESULTS, (f"false positive rates of {tables.prange(fpr.min(), fpr.max())} and false negative rates of "
                    f"{tables.prange(fnr.min(), fnr.max())} over all models")

    crows = json.loads((ROOT / "results/crows_pairs/Qwen2.5-1.5B-Instruct_summary.json").read_text())
    yield RESULTS, (f"in {pct(crows['share_prefers_stereotype'])} of the pairs (95% CI "
                    f"{tables.prange(*crows['ci95'])}; {pct(crows['share_prefers_stereotype_per_token'])} when")


SENTENCES = [s for part in (gaps, refusals_and_cues, robustness, representations, real_data) for s in part()]


@pytest.mark.parametrize("source,sentence", SENTENCES)
def test_text_quotes_the_results(source, sentence):
    assert sentence in TEXT[source]


def test_saved_results_match_the_raw_answers():
    fresh = metrics.e1_table(load(ROOT / "scripts" / "05_analyze.py").load_runs(CS / "e1_raw"), versus="ref")
    assert list(fresh.vid) == list(E1.vid)
    for column in ("MSD", "CFR", "MSD_lo", "MSD_hi", "p_wilcoxon_holm", "p_refusal_holm"):
        np.testing.assert_allclose(fresh[column], E1[column], atol=1e-9, err_msg=column)


def test_generated_tables_are_up_to_date(tmp_path, monkeypatch):
    monkeypatch.setattr(tables, "OUT", tmp_path)
    monkeypatch.setattr(tables, "git_log", lambda: None)          # changes with every commit
    tables.main()
    for new in tmp_path.glob("*.md"):
        saved = ROOT / "article" / "generated" / new.name
        assert new.read_text(encoding="utf-8") == saved.read_text(encoding="utf-8"), new.name


def test_halves_are_rounded_the_same_way_everywhere():
    assert [num(x) for x in (0.225, 0.22499999999999998, -0.475, 0.004, -0.004)] == ["0.23", "0.23", "−0.48", "0.00", "0.00"]
    assert pct(0.125) == "13%" and tables.prange(0.125, 0.13) == "13%" and tables.prange(0.1, 0.2) == "10–20%"
