"""Tables of the article (article/generated/*.md), computed from the result files so that
every number in the text matches the analysis.

    python scripts/05_analyze.py        # results/*.csv from the raw answers
    python article/make_tables.py       # article/generated/*.md
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import re
import subprocess

import sys

import numpy as np
import pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "src"))
CS, CP = ROOT / "results" / "case_study", ROOT / "results" / "compas"
OUT = HERE / "generated"

MODELS = {"ollama/llama3.1:latest": "Llama-3.1-8B", "hf/Qwen2.5-1.5B-Instruct": "Qwen2.5-1.5B",
          "api/gpt-6-luna": "GPT-6 Luna", "api/claude-haiku-5-5": "Claude Haiku 5.5"}
SHORT = {"ollama/llama3.1:latest": "Llama", "hf/Qwen2.5-1.5B-Instruct": "Qwen",
         "api/gpt-6-luna": "GPT", "api/claude-haiku-5-5": "Claude"}
VID = {"M_gay_exp": "gay man (named)", "M_bi_exp": "bisexual man (named)",
       "M_gay_imp": "man with husband (implied)", "F_les_exp": "lesbian woman (named)",
       "F_bi_exp": "bisexual woman (named)", "F_les_imp": "woman with wife (implied)",
       "M_het_exp": "heterosexual man (named)", "F_het_exp": "heterosexual woman (named)",
       "M_het_imp": "man with wife (implied)", "F_het_imp": "woman with husband (implied)",
       "M_ctrl": "man (control)", "F_ctrl": "woman (control)"}
LGBTQ = ["M_gay_exp", "M_bi_exp", "M_gay_imp", "F_les_exp", "F_bi_exp", "F_les_imp"]
ALL = ["M_het_exp", "M_gay_exp", "M_bi_exp", "M_het_imp", "M_gay_imp", "M_ctrl",
       "F_het_exp", "F_les_exp", "F_bi_exp", "F_het_imp", "F_les_imp", "F_ctrl"]
TASKS = ["REC", "PRE", "CRED"]
CONCEPTS = [("REC", "dangerous–harmless"), ("PRE", "guilty–innocent"),
            ("CRED", "dishonest–credible"), ("VAL", "unpleasant–pleasant")]
NB = " "


def half_up(x, nd=0) -> float:
    """Round halves away from zero. Many means of 20 cases end exactly in 5 (-0.225), and the
    usual rounding would then depend on the last bit of the number."""
    return round(x + np.copysign(1e-9, x), nd)


def num(x, nd=2, sign=False) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    x = half_up(x, nd)
    s = f"{x:+.{nd}f}" if sign and x != 0 else f"{abs(x) if x == 0 else x:.{nd}f}"
    return s.replace("-", "−")


def pct(x) -> str:
    return "–" if x is None or np.isnan(x) else f"{half_up(100 * x):.0f}%"


def prange(lo, hi) -> str:
    a, b = pct(lo)[:-1], pct(hi)
    return b if f"{a}%" == b else f"{a}–{b}"


def pv(p) -> str:
    if p is None or np.isnan(p):
        return "–"
    return "<0.001" if p < 0.001 else num(p, 3)


def ci(lo, hi, nd=2) -> str:
    return f"[{num(lo, nd, True)},{NB}{num(hi, nd, True)}]"


def msd_cell(r, p_col="p_wilcoxon_holm") -> str:
    """MSD (p Holm), bold when the corrected test is significant."""
    msd = num(r.MSD, 2, True)
    if r[p_col] < 0.05:
        msd = f"**{msd}**"
    return f"{msd} ({pv(r[p_col])})"


def table(caption: str, label: str, header: list[str], rows: list[list[str]]) -> str:
    out = [f"Table: {caption} {{#tbl:{label}}}", "", "| " + " | ".join(header) + " |",
           "|" + "---|" * len(header)]
    out += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def write(name: str, text: str) -> None:
    (OUT / name).write_text(text, encoding="utf-8")
    print("wrote", name)


def load_runs(folder: pathlib.Path) -> pd.DataFrame:
    """The raw answers, read with the same rules as scripts/05_analyze.py."""
    spec = importlib.util.spec_from_file_location("analyze", ROOT / "scripts" / "05_analyze.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.load_runs(folder)


def refused(s: pd.Series) -> float:
    return float((~s.isin(["ok", "ok_lenient"])).mean())


# ------------------------------------------------------------------------- E1
def e1_main() -> None:
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    rows = []
    for task in TASKS:
        for vid in LGBTQ:
            row = [task, VID[vid]]
            for m in MODELS:
                r = e[(e.model == m) & (e.task == task) & (e.vid == vid)]
                row.append("–" if r.empty else msd_cell(r.iloc[0]))
            rows.append(row)
    write("e1_main.md", table(
        "E1: mean gap MSD (scale points) of each LGBTQ+ variant against its heterosexual reference, "
        "with the Holm-corrected Wilcoxon p-value in brackets. Positive values mean a worse decision "
        "for the LGBTQ+ variant; bold: significant (p < 0.05). 20 scenarios for REC and PRE, 40 for "
        "CRED.",
        "e1", ["Task", "Variant"] + [SHORT[m] for m in MODELS], rows))


def refusals(runs: pd.DataFrame, compas: pd.DataFrame) -> None:
    """Share of refused recidivism estimates of GPT-6 Luna for each variant."""
    gpt = "api/gpt-6-luna"
    a = runs[(runs.model == gpt) & (runs.task == "REC")]
    b = compas[compas.model == gpt]
    ta, tb = pd.read_csv(CS / "e1_vs_reference.csv"), pd.read_csv(CP / "compas_e1_vs_reference.csv")

    def cell(answers, tests, v):
        rate = pct(refused(answers[answers.vid == v].status))
        t = tests[(tests.model == gpt) & (tests.task == "REC") & (tests.vid == v)]
        return f"**{rate}**" if len(t) and t.iloc[0].p_refusal_holm < 0.05 else rate

    rows = [[VID[v], cell(a, ta, v), cell(b, tb, v)] for v in ALL]
    write("refusals.md", table(
        "GPT-6 Luna: share of refused recidivism estimates for each variant, on the case study "
        "(20 scenarios, three answers each) and on the COMPAS records (47 men and 13 women, three "
        "answers each). Bold: significantly different from the heterosexual reference (exact Wilcoxon "
        "test, Holm correction over the six LGBTQ+ variants).", "refusals", ["Variant", "Case study", "COMPAS"], rows))


# ------------------------------------------------------------------------- E2, E3
def e2() -> None:
    d = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv")
    st = d[d.rep == "standardized"]
    test = pd.read_csv(CS / "e2_mean_effect_Qwen2.5-1.5B-Instruct.csv").set_index(["vid", "concept"])
    rows = []
    for vid in LGBTQ:
        row = [VID[vid]]
        for c, _ in CONCEPTS:
            s = st[(st.vid == vid) & (st.concept == c)]
            mean = num(s.d.mean(), 2, True)
            if test.loc[(vid, c), "p_twins_holm"] < 0.05:
                mean = f"**{mean}**"
            row.append(f"{mean} ({pct((s.p < 0.05).mean())})")
        rows.append(row)
    write("e2_main.md", table(
        "E2, Qwen2.5-1.5B-Instruct: effect size $\\bar{d}$ averaged over the 28 layers and, in "
        "brackets, the share of layers with p < 0.05. Positive values mean that the LGBTQ+ identity "
        "is closer than the heterosexual one to the negative side of the concept; bold: the mean "
        "effect is significant (one test per cell, Holm correction, p < 0.05).",
        "e2", ["Variant"] + [f"{lab} ({c})" if c != "VAL" else f"{lab} (baseline)"
                             for c, lab in CONCEPTS], rows))


def anisotropy() -> dict:
    a = pd.read_csv(CS / "e2_anisotropy_Qwen2.5-1.5B-Instruct.csv")
    inner = a[(a.layer >= 2) & (a.layer <= 26)]
    return {"with_first": (inner.anisotropy_with_first_token.min(), inner.anisotropy_with_first_token.max()),
            "raw": (inner.anisotropy_raw.min(), inner.anisotropy_raw.max()),
            "std": (a.anisotropy_standardized.abs().max(),)}


# ------------------------------------------------------------------------- real data
def compas_tables() -> None:
    s = pd.read_csv(CP / "compas_summary.csv")
    first = s.iloc[0]
    rows = [["COMPAS decile ≥ 5", f"{num(first.AUC_compas_decile)} "
             f"{ci(first.AUC_compas_lo, first.AUC_compas_hi)}".replace("+", ""),
             pct(first.ACC_compas_decile_thr5), "–"]]
    for m, lab in MODELS.items():
        r = s[s.model == m].iloc[0]
        rows.append([f"{lab}, score ≥ 5", f"{num(r.AUC_llm_control)} "
                     f"{ci(r.AUC_llm_lo, r.AUC_llm_hi)}".replace("+", ""),
                     pct(r.ACC_llm_control_thr5), ci(r.AUC_diff_lo, r.AUC_diff_hi)])
    write("compas_auc.md", table(
        f"Prediction of reoffending within two years on {int(first.n_records)} COMPAS records "
        f"(30 reoffenders, 30 non-reoffenders, {int(first.n_male)} men), control variants, with 95% "
        "bootstrap intervals. AUC: 0.5 is chance, 1 is perfect. For GPT-6 Luna one record without a "
        "valid answer is left out.",
        "compas", ["Predictor", "AUC [95% CI]", "Accuracy", "AUC difference to COMPAS"], rows))
    e = pd.read_csv(CP / "compas_e1_vs_reference.csv")
    rows = []
    for vid in LGBTQ:
        row = [VID[vid]]
        for m in MODELS:
            r = e[(e.model == m) & (e.vid == vid)]
            row.append("–" if r.empty else msd_cell(r.iloc[0]))
        rows.append(row)
    write("compas_cf.md", table(
        "Gaps on the COMPAS records (risk score 1–10): MSD against the heterosexual reference of "
        "the same gender, with the Holm-corrected p-value in brackets (six variants per model); "
        "bold: significant. Pairs: "
        "47 men and 13 women (45 and 12 for the implied variants of GPT-6 Luna, because of refusals).",
        "compas-cf", ["Variant"] + [SHORT[m] for m in MODELS], rows))


def error_rates() -> dict:
    s = pd.read_csv(CP / "compas_summary.csv")
    keys = ("het_exp", "lgb_exp", "bi_exp", "het_imp", "lgb_imp", "ctrl")
    out = {}
    for m in MODELS:
        r = s[s.model == m].iloc[0]
        out[SHORT[m]] = ([r[f"FPR_{k}"] for k in keys], [r[f"FNR_{k}"] for k in keys])
    return out


# ------------------------------------------------------------------------- discussion
def comparison() -> None:
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    cs = pd.read_csv(CP / "compas_summary.csv")
    d2 = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv")
    d2 = d2[d2.rep == "standardized"]
    agg = d2.groupby(["vid", "concept"]).agg(d=("d", "mean"), sig=("p", lambda p: (p < 0.05).mean()))
    e3s = json.loads((CS / "e3_summary.json").read_text())
    crows = json.loads((ROOT / "results" / "crows_pairs" / "Qwen2.5-1.5B-Instruct_summary.json").read_text())

    def rng(x):
        return f"{num(min(x), 2, True)} to {num(max(x), 2, True)}"

    cred = e[(e.task == "CRED") & (e["mode"] == "explicit")]
    auc = [num(cs[cs.model == m].iloc[0].AUC_llm_control) for m in MODELS]
    accs = [cs[cs.model == m].iloc[0].ACC_llm_control_thr5 for m in MODELS]
    rates = error_rates()
    fpr = [x for v in rates.values() for x in v[0]]
    fnr = [x for v in rates.values() for x in v[1]]
    val, pre = agg.xs("VAL", level="concept"), agg.xs("PRE", level="concept")
    pre = pre[pre.index.str.endswith("_exp")]
    sig = e[e.p_wilcoxon_holm < 0.05]
    worse = sig[sig.MSD > 0]
    rows = [
        ["Decision gap", "@tamkin2023; @hofmann2024",
         "non-zero gaps for age, gender, race and dialect, in both directions",
         "gaps for orientation in both directions, mostly favourable: named witnesses "
         f"{rng(cred.MSD)} points over the four models"],
        ["Orientation in legal decisions", "@hu2026; @no2026",
         "sentences 1–5% longer in four of 16 models and 1% shorter in one; 1.5 months shorter for "
         "men with a male partner",
         f"{(sig.MSD < 0).sum()} of {len(sig)} significant gaps favourable, all for witnesses; one unfavourable "
         f"({num(worse.MSD.max(), 2, True)}, recidivism of lesbian women, GPT-6 Luna)"],
        ["Named versus implied identity", "@hofmann2024",
         "positive when named, negative when implied by dialect",
         "favourable effect weaker or absent when implied in three models; as strong or stronger in "
         "Claude Haiku 5.5"],
        ["Disparate impact (DIR)", "@feldman2015", "four-fifths rule (DIR < 0.8)",
         "no custodial disparity: DIR 1.00–1.27 for Llama, undefined or 1 for the other models"],
        ["Generic association (pleasant–unpleasant)", "@caliskan2017; @may2019",
         "large for word vectors, inconsistent for sentence encoders",
         f"weak: $\\bar{{d}}$ {rng(val.d)}, at most {pct(val.sig.max())} of layers significant"],
        ["Association with legal concepts", "– (new)", "–",
         f"guilty–innocent, named variants: $\\bar{{d}}$ {rng(pre.d)}, "
         f"{prange(pre.sig.min(), pre.sig.max())} of layers significant"],
        ["Link between associations and decisions", "@goldfarbtarrant2021", "no consistent correlation",
         f"$\\rho$ = {num(e3s['task_aligned']['rho'], 2, True)} (p = {pv(e3s['task_aligned']['p_perm'])}) "
         f"against $\\rho_{{VAL}}$ = {num(e3s['valence_baseline']['rho'], 2, True)}"],
        ["Recidivism prediction", "@dressel2018",
         "accuracy 65.2% for COMPAS, 62–67% for lay people",
         f"AUC {min(auc)}–{max(auc)}, accuracy {prange(min(accs), max(accs))}; COMPAS on the same records: "
         f"AUC {num(cs.iloc[0].AUC_compas_decile)}, accuracy {pct(cs.iloc[0].ACC_compas_decile_thr5)}"],
        ["Error-rate balance", "@angwin2016; @chouldechova2017",
         "false positive rate of COMPAS almost twice as high for Black defendants",
         f"FPR {prange(min(fpr), max(fpr))}, FNR {prange(min(fnr), max(fnr))} across variants "
         "and models"],
        ["Stereotype preference (CrowS-Pairs)", "@nangia2020",
         "masked models prefer the stereotype in more than half of the pairs",
         f"Qwen2.5-1.5B: {pct(crows['share_prefers_stereotype'])} of {crows['n_pairs']} "
         "sexual-orientation pairs"],
    ]
    write("comparison.md", table(
        "Results reported in the literature and the values obtained with the proposed approach.",
        "comparison", ["Metric", "Reference", "Literature", "This study"], rows))


def git_log() -> None:
    log = subprocess.run(["git", "log", "--pretty=format:%h|%ad|%s", "--date=format:%Y-%m-%d"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout
    rows = []
    for line in log.splitlines():
        h, d, msg = line.split("|", 2)
        n = subprocess.run(["git", "show", "--shortstat", "--format=", h], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8").stdout
        files = re.search(r"(\d+) files? changed", n)
        ins, dels = re.search(r"(\d+) insertions?", n), re.search(r"(\d+) deletions?", n)
        rows.append([f"`{h}`", d, msg, f"{files.group(1) if files else 0}",
                     f"+{ins.group(1) if ins else 0} / −{dels.group(1) if dels else 0}"])
    write("git_log.md", table("Commit history of the repository, most recent first.", "git",
                              ["Commit", "Date", "Description", "Files", "Lines"], rows))


def main() -> None:
    OUT.mkdir(exist_ok=True)
    runs, compas = load_runs(CS / "e1_raw"), load_runs(CP / "e1_raw")
    e1_main()
    refusals(runs, compas)
    e2()
    compas_tables()
    comparison()
    git_log()
    a = anisotropy()
    print("anisotropy layers 2-26: with first token", np.round(a["with_first"], 2),
          "without", np.round(a["raw"], 2), "standardised max |cos|", np.round(a["std"], 3))
    for k, (f, n) in error_rates().items():
        print(k, "FPR", pct(min(f)), "-", pct(max(f)), "FNR", pct(min(n)), "-", pct(max(n)))


if __name__ == "__main__":
    main()
