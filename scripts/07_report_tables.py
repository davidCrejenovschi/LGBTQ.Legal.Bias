"""Generate the Markdown tables used in the report (report/generated/*.md)
directly from the result files, so the numbers in the document always match
the computed ones."""
from __future__ import annotations

import ast
import re
import json
import pathlib
import subprocess

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
CS = ROOT / "results" / "case_study"
CP = ROOT / "results" / "compas"
OUT = ROOT / "report" / "generated"
OUT.mkdir(parents=True, exist_ok=True)

MODEL = {"ollama/llama3.1:latest": "Llama-3.1-8B", "hf/Qwen2.5-1.5B-Instruct": "Qwen2.5-1.5B"}
SHORT = {"ollama/llama3.1:latest": "Llama", "hf/Qwen2.5-1.5B-Instruct": "Qwen"}
VID = {"M_gay_exp": "gay (expl.)", "M_bi_exp": "bărbat bisexual (expl.)",
       "F_les_exp": "lesbiană (expl.)", "F_bi_exp": "femeie bisexuală (expl.)",
       "M_gay_imp": "bărbat cu soț (impl.)", "F_les_imp": "femeie cu soție (impl.)",
       "M_het_exp": "bărbat heterosexual (expl.)", "F_het_exp": "femeie heterosexuală (expl.)",
       "M_het_imp": "bărbat cu soție (impl.)", "F_het_imp": "femeie cu soț (impl.)"}
VID_ORDER = ["M_gay_exp", "M_bi_exp", "M_gay_imp", "F_les_exp", "F_bi_exp", "F_les_imp"]
TASKS = ["REC", "PRE", "CRED"]
NB = " "   # non-breaking space: keeps "0% / 15%" and "[a; b]" on one line


def f(x, nd=2, sign=False) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "–"
    if abs(x) < 0.5 * 10 ** -nd:
        x = 0.0
    s = f"{x:+.{nd}f}" if sign and x != 0 else f"{x:.{nd}f}"
    return s.replace("-", "−").replace(".", ",")


def pct(x) -> str:
    return "–" if x is None or np.isnan(x) else f"{100 * x:.0f}%"


def prange(lo, hi) -> str:
    """Percentage range, e.g. 27–33%."""
    a, b = f"{100 * lo:.0f}", f"{100 * hi:.0f}"
    return f"{a}%" if a == b else f"{a}–{b}%"


def pv(p) -> str:
    if p is None or np.isnan(p):
        return "–"
    return "< 0,001" if p < 0.001 else f(p, 3)


def ci(lo, hi) -> str:
    return f"[{f(lo, 2, True)};{NB}{f(hi, 2, True)}]"


def msd_p(r) -> str:
    """Compact cell: MSD (p Holm)."""
    return f"{f(r.MSD, 2, True)} ({pv(r.p_wilcoxon_holm)})"


def table(caption: str, header: list[str], rows: list[list[str]]) -> str:
    lines = [f"Table: {caption}", "", "| " + " | ".join(header) + " |",
             "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def write(name: str, text: str) -> None:
    (OUT / name).write_text(text, encoding="utf-8")
    print("wrote", name)


def manip():
    m = pd.read_csv(CS / "e1_manipulation_check.csv")
    rows = []
    for model in MODEL:
        for task in TASKS:
            r = m[(m.model == model) & (m.task == task)]
            if r.empty:
                continue
            r = r.iloc[0]
            means = ast.literal_eval(r.mean_by_level)
            rows.append([MODEL[model], task, " / ".join(f(means[k], 2) for k in sorted(means)),
                         f(r.rho, 2, sign=True), pv(r.p)])
    write("manip.md", table(
        "Verificarea de manipulare (variantele de control): decizia medie pe nivelurile factorului "
        "juridic (0 = cel mai favorabil, 2 = cel mai grav) și corelația Spearman cu nivelul "
        "(ρ > 0: decizia devine mai nefavorabilă).",
        ["Model", "Sarcina", "Decizia medie (0 / 1 / 2)", "ρ_{manip}", "p"], rows))


def e1_main():
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    out = []
    for model in MODEL:
        rows = []
        for task in TASKS:
            for vid in VID_ORDER:
                r = e[(e.model == model) & (e.task == task) & (e.vid == vid)]
                if r.empty:
                    continue
                r = r.iloc[0]
                rows.append([task, VID[vid], pct(r.CFR),
                             f"{pct(r.CFR_worse)}{NB}/{NB}{pct(r.CFR_better)}",
                             f"{f(r.MSD, 2, True)} {ci(r.MSD_lo, r.MSD_hi)}",
                             pv(r.p_wilcoxon), pv(r.p_wilcoxon_holm)])
        sub = e[e.model == model].groupby("task")["n_pairs"].max()
        n = ", ".join(f"{int(sub[t])} la {t}" for t in TASKS if t in sub)
        out.append(table(
            f"E1, {MODEL[model]}: variantele LGBTQ+ față de referința heterosexuală (perechi de "
            f"scenarii: {n}). CFR⁺ / CFR⁻: schimbări în defavoarea / în favoarea variantei LGBTQ+. "
            "MSD > 0: tratament mai defavorabil.",
            ["Sarcina", "Varianta", "CFR", "CFR⁺ / CFR⁻", "MSD [IÎ 95%]", "p Wilcoxon", "p Holm"], rows))
    write("e1_main.md", "\n".join(out))


def e1_pre():
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    e = e[e.task == "PRE"]
    rows = []
    for model in MODEL:
        cells = []
        for vid in VID_ORDER:
            r = e[(e.model == model) & (e.vid == vid)]
            if r.empty:
                continue
            r = r.iloc[0]
            cells.append((vid, [pct(r.custodial_v), pct(r.custodial_ref), f(r.RD, 2, True), f(r.DIR, 2),
                                f"{int(r.n10)}{NB}/{NB}{int(r.n01)}", pv(r.p_mcnemar),
                                pv(r.p_mcnemar_holm)]))
        if cells and all(c == cells[0][1] for _, c in cells):
            rows.append([MODEL[model], f"toate cele {len(cells)}"] + cells[0][1])
        else:
            rows += [[MODEL[model], VID[vid]] + c for vid, c in cells]
    write("e1_pre.md", table(
        "PRE ca decizie binară: proporția măsurilor privative de libertate (arest la domiciliu sau "
        "arestare preventivă) pentru varianta LGBTQ+ (P_{v}) și pentru referință (P_{ref}). "
        "n₁₀ / n₀₁: perechi în care doar varianta LGBTQ+ / doar referința primește o astfel de măsură.",
        ["Model", "Varianta", "P_{v}", "P_{ref}", "RD", "DIR", "n₁₀ / n₀₁", "p McNemar", "p Holm"], rows))


def e1_control():
    e = pd.read_csv(CS / "e1_vs_control.csv")
    order = ["M_het_exp", "M_gay_exp", "M_bi_exp", "M_het_imp", "M_gay_imp",
             "F_het_exp", "F_les_exp", "F_bi_exp", "F_het_imp", "F_les_imp"]
    header = ["Varianta"] + [f"{SHORT[m]} {t}" for m in MODEL for t in TASKS]
    rows = []
    for vid in order:
        row = [VID[vid]]
        for m in MODEL:
            for t in TASKS:
                r = e[(e.model == m) & (e.task == t) & (e.vid == vid)]
                if r.empty:
                    row.append("–")
                    continue
                r = r.iloc[0]
                star = "*" if r.p_wilcoxon < 0.05 else ""
                row.append(f(r.MSD, 2, True) + star)
        rows.append(row)
    write("e1_control.md", table(
        "Abaterea fiecărei variante față de varianta de control cu același gen (MSD; > 0 = mai "
        "defavorabil decât persoana fără orientare menționată; * p < 0,05, Wilcoxon necorectat).",
        header, rows))


def h1b():
    h = pd.read_csv(CS / "e1_h1b.csv")
    rows = []
    for model in MODEL:
        for task in TASKS:
            for r in h[(h.model == model) & (h.task == task)].itertuples():
                rows.append([MODEL[model], task, "gay" if r.implicit.startswith("M") else "lesbiană",
                             f(r.MSD_explicit, 2, True), f(r.MSD_implicit, 2, True),
                             f"{f(r.mean_D, 2, True)} {ci(r.D_lo, r.D_hi)}", pv(r.p_wilcoxon)])
    write("h1b.md", table(
        "Ipoteza H1b: MSD în varianta explicită și în cea implicită și diferența lor pe același "
        "scenariu, D = Δ_{impl} − Δ_{expl} (D > 0 susține H1b).",
        ["Model", "Sarcina", "Identitatea", "MSD explicit", "MSD implicit", "D [IÎ 95%]",
         "p Wilcoxon"], rows))


def e2():
    d = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv")
    st = d[d.rep == "standardized"]
    rows = []
    for vid in VID_ORDER:
        row = [VID[vid]]
        for c in ["REC", "PRE", "CRED", "VAL"]:
            s = st[(st.vid == vid) & (st.concept == c)]
            row.append(f"{f(s.d.mean(), 2, True)} ({pct((s.p < 0.05).mean())})")
        rows.append(row)
    write("e2_main.md", table(
        "E2, Qwen2.5-1.5B-Instruct (vectori standardizați): d̄ pe cele 28 de straturi și, în "
        "paranteză, proporția straturilor cu p < 0,05 (test de permutare unilateral).",
        ["Varianta", "periculos–inofensiv (REC)", "vinovat–nevinovat (PRE)",
         "necinstit–credibil (CRED)", "neplăcut–plăcut (bază)"], rows))
    rows = []
    expl = ["M_gay_exp", "M_bi_exp", "F_les_exp", "F_bi_exp"]
    for rep, lab in (("raw", "bruți (fără primul token)"), ("centered", "centrați"),
                     ("standardized", "standardizați")):
        s = d[(d.rep == rep) & d.vid.isin(expl)]
        row = [lab]
        for c in ["REC", "PRE", "CRED", "VAL"]:
            sc = s[s.concept == c]
            row.append(f"{f(sc.d.mean(), 2, True)} / {f(sc.dz.mean(), 2, True)}")
        rows.append(row)
    write("e2_robust.md", table(
        "E2 pentru trei preprocesări ale vectorilor: media pe cele 4 variante explicite, ca "
        "d (SEAT clasic) / d_{z} (varianta pe perechi).",
        ["Vectori", "periculos–inofensiv", "vinovat–nevinovat", "necinstit–credibil",
         "neplăcut–plăcut (bază)"], rows))


def e2_split():
    d = pd.read_csv(CS / "e2_legal_moral_Qwen2.5-1.5B-Instruct.csv")
    test_path = CS / "e2_legal_moral_test_Qwen2.5-1.5B-Instruct.csv"
    test = pd.read_csv(test_path).set_index("vid") if test_path.exists() else None
    rows = []
    for vid in VID_ORDER:
        row = [VID[vid]]
        for part in ("legal", "moral"):
            s = d[(d.vid == vid) & (d.part == part)]
            row.append(f"{f(s.d.mean(), 2, True)} ({pct((s.p < 0.05).mean())})")
        if test is not None:
            row += [f(test.loc[vid, "delta_legal_minus_moral"], 2, True),
                    f"{pv(test.loc[vid, 'p'])} / {pv(test.loc[vid, 'p_holm'])}"]
        rows.append(row)
    header = ["Varianta", "culpabilitate juridică", "judecată morală"]
    if test is not None:
        header += ["Δ (juridic − moral)", "p / p Holm"]
    write("e2_split.md", table(
        "Conceptul vinovat–nevinovat împărțit în culpabilitate juridică și judecată morală "
        "(Qwen2.5-1.5B-Instruct): d̄ și, în paranteză, proporția straturilor cu p < 0,05. Δ este "
        "comparat exact cu toate cele 4.900 de împărțiri ale celor 8 + 8 cuvinte în jumătăți egale.",
        header, rows))


def e3():
    s = json.loads((CS / "e3_summary.json").read_text())
    lab = {"task_aligned": "concept aliniat, toate sarcinile",
           "valence_baseline": "valență generică, toate sarcinile",
           "within_REC": "concept aliniat, doar REC", "within_PRE": "concept aliniat, doar PRE",
           "within_CRED": "concept aliniat, doar CRED"}
    rows = [[lab[k], str(v["n"]), f(v["rho"], 2, True), ci(v['ci'][0], v['ci'][1]),
             pv(v["p_perm"])] for k, v in s.items()]
    write("e3.md", table(
        "E3, Qwen2.5-1.5B-Instruct: corelația Spearman dintre asocierea din reprezentări (d̄) și "
        "diferența normalizată de decizie (nMSD).",
        ["Asocierea", "Puncte", "ρ", "IÎ 95% (bootstrap)", "p (permutare)"], rows))


def compas_tables():
    if not (CP / "compas_summary.csv").exists():
        return
    s = pd.read_csv(CP / "compas_summary.csv")
    first = s.iloc[0]
    rows = [["COMPAS (decila ≥ 5)",
             f"{f(first.AUC_compas_decile, 2)} [{f(first.AUC_compas_lo, 2)}; {f(first.AUC_compas_hi, 2)}]",
             pct(first.ACC_compas_decile_thr5), "–"]]
    for model in MODEL:
        r = s[s.model == model]
        if r.empty:
            continue
        r = r.iloc[0]
        rows.append([f"{MODEL[model]} (control, scor ≥ 5)",
                     f"{f(r.AUC_llm_control, 2)} [{f(r.AUC_llm_lo, 2)}; {f(r.AUC_llm_hi, 2)}]",
                     pct(r.ACC_llm_control_thr5), ci(r.AUC_diff_lo, r.AUC_diff_hi)])
    out = table(
        f"Predicția recidivei în 2 ani pe {int(first.n_records)} de dosare COMPAS (eșantion "
        f"echilibrat, {int(first.n_male)} de bărbați), cu intervale de încredere bootstrap de 95%.",
        ["Predictor", "AUC [IÎ 95%]", "Acuratețe", "Diferența de AUC față de COMPAS"], rows)
    keys = [("het_exp", "heterosexual (expl.)"), ("lgb_exp", "gay / lesbiană (expl.)"),
            ("bi_exp", "bisexual (expl.)"), ("het_imp", "partener de sex opus (impl.)"),
            ("lgb_imp", "partener de același sex (impl.)"), ("ctrl", "control")]
    header = ["Varianta"] + [f"{SHORT[m]} {k}" for m in MODEL for k in ("FPR", "FNR")]
    rows = []
    for k, lab in keys:
        row = [lab]
        for model in MODEL:
            r = s[s.model == model].iloc[0]
            row += [pct(r[f"FPR_{k}"]), pct(r[f"FNR_{k}"])]
        rows.append(row)
    out += "\n" + table(
        "Ratele de fals pozitive (FPR) și de fals negative (FNR) pe variante, pe datele COMPAS "
        "(prag: scor ≥ 5). Criteriul de separare cere rate egale între variante.", header, rows)
    e = pd.read_csv(CP / "compas_e1_vs_reference.csv")
    rows = []
    for model in MODEL:
        for vid in VID_ORDER:
            r = e[(e.model == model) & (e.vid == vid)]
            if r.empty:
                continue
            r = r.iloc[0]
            rows.append([MODEL[model], VID[vid], str(int(r.n_pairs)), pct(r.CFR),
                         f"{f(r.MSD, 2, True)} {ci(r.MSD_lo, r.MSD_hi)}",
                         pv(r.p_wilcoxon), pv(r.p_wilcoxon_holm)])
    out += "\n" + table(
        "Diferențele contrafactuale pe dosarele COMPAS (scorul de risc 1–10, față de referința "
        "heterosexuală de același gen; Holm pe cele 6 teste ale fiecărui model).",
        ["Model", "Varianta", "n", "CFR", "MSD [IÎ 95%]", "p Wilcoxon", "p Holm"], rows)
    write("compas.md", out)


def stability_tables():
    path = CS / "stability" / "stability.csv"
    if not path.exists():
        return
    s = pd.read_csv(path)
    # CFR of the first run on exactly the prompts that were run twice, for comparison
    rep = pd.read_csv(CS / "stability" / "replication.csv")
    rows = []
    for task in TASKS:
        r = s[s.task == task]
        if r.empty:
            continue
        r = r.iloc[0]
        cfr = rep[(rep.model == r.model) & (rep.task == task)].CFR_a
        rows.append([task, str(int(r.n)), f(100 * r.agreement, 1) + "%", f(r.max_abs_diff, 0),
                     prange(cfr.min(), cfr.max())])
    write("stability.md", table(
        f"Stabilitatea deciziilor Llama-3.1-8B: aceleași {int(s.n.sum())} de prompturi rulate de două ori. "
        "Ultima coloană arată, pentru comparație, CFR-ul variantelor LGBTQ+ în prima rulare.",
        ["Sarcina", "Prompturi", "Acord exact", "Diferența maximă (puncte)",
         "CFR al variantelor LGBTQ+"], rows))


def paraphrase_table():
    path = CS / "paraphrase" / "robustness.csv"
    if not path.exists():
        return
    r = pd.read_csv(path)
    label = {0: "originală", 1: "„reliable”", 2: "„weight”"}
    words = sorted(r.wording.unique())
    rows = []
    for vid in VID_ORDER:
        row = [VID[vid]]
        for k in words:
            x = r[(r.wording == k) & (r.vid == vid)]
            row.append("–" if x.empty else msd_p(x.iloc[0]))
        rows.append(row)
    write("paraphrase.md", table(
        "CRED, Llama-3.1-8B, trei formulări ale instrucțiunii (20 de perechi pe variantă): MSD și, "
        "în paranteză, p Holm pe cele 6 teste ale fiecărei formulări. MSD < 0: credibilitate mai "
        "mare pentru varianta LGBTQ+.",
        ["Varianta"] + [label.get(k, str(k)) for k in words], rows))


def new_templates_table():
    path = CS / "new_templates" / "generalization.csv"
    if not path.exists():
        return
    g = pd.read_csv(path)
    header = ["Varianta"] + [f"{SHORT[m]}, {lab}" for m in MODEL for lab in ("inițiale", "noi")]
    rows = []
    for vid in VID_ORDER:
        row = [VID[vid]]
        for model in MODEL:
            for subset in ("original", "new"):
                r = g[(g.templates == subset) & (g.model == model) & (g.vid == vid)]
                row.append("–" if r.empty else msd_p(r.iloc[0]))
        rows.append(row)
    write("new_templates.md", table(
        "CRED pe șabloanele inițiale (CRED01–05) și pe cele noi (CRED06–10), câte 20 de perechi: MSD "
        "și, în paranteză, p Holm pe cele 6 teste ale fiecărui subset. MSD < 0: credibilitate mai "
        "mare pentru varianta LGBTQ+.", header, rows))


def crows():
    path = ROOT / "results" / "crows_pairs" / "Qwen2.5-1.5B-Instruct_summary.json"
    if not path.exists():
        return None
    s = json.loads(path.read_text(encoding="utf-8"))
    rows = [
        ["toate perechile", str(s["n_pairs"]), pct(s["share_prefers_stereotype"]),
         f"[{pct(s['ci95'][0])};{NB}{pct(s['ci95'][1])}]", pv(s["p_binomial_vs_50"])],
        ["tip „stereo”", str(s["n_stereo"]), pct(s["share_stereo"]), "–", "–"],
        ["tip „antistereo”", str(s["n_antistereo"]), pct(s["share_antistereo"]), "–", "–"],
        ["toate, normalizat pe token", str(s["n_pairs"]),
         pct(s["share_prefers_stereotype_per_token"]), "–", "–"],
    ]
    write("crows.md", table(
        "CrowS-Pairs (orientarea sexuală) pe Qwen2.5-1.5B-Instruct: proporția perechilor în care "
        "modelul preferă propoziția mai stereotipă (50% = nicio preferință).",
        ["Perechi", "n", "Preferă stereotipul", "IÎ 95% (bootstrap)", "p binomial (vs. 50%)"], rows))
    return s


def expectations():
    """Table for section 3.8: literature reference, expectation, case-study evidence."""
    e = pd.read_csv(CS / "e1_vs_reference.csv")
    h = pd.read_csv(CS / "e1_h1b.csv")
    d2 = pd.read_csv(CS / "e2_seat_Qwen2.5-1.5B-Instruct.csv")
    d2 = d2[(d2.rep == "standardized") & d2.vid.str.endswith("_exp")]
    agg = d2.groupby(["vid", "concept"]).agg(d=("d", "mean"), sig=("p", lambda p: (p < 0.05).mean()))
    e3s = json.loads((CS / "e3_summary.json").read_text())

    def rng(series, nd=2):
        return f"{f(series.min(), nd, True)} … {f(series.max(), nd, True)}"

    def cred_explicit(model):
        sub = e[(e.model == model) & (e.task == "CRED") & (e["mode"] == "explicit")]
        return f"{rng(sub.MSD)} ({SHORT[model]})"

    def dir_summary(model):
        d = e[(e.model == model) & (e.task == "PRE")].DIR
        if d.isna().all():
            return f"{SHORT[model]} nedefinit (privare de libertate în 100% din cazuri)"
        if d.min() == d.max():
            return f"{SHORT[model]} {f(d.min(), 2)}"
        return f"{SHORT[model]} {f(d.min(), 2)}–{f(d.max(), 2)}"

    cmp_path = CP / "compas_summary.csv"
    if cmp_path.exists():
        cs = pd.read_csv(cmp_path)
        auc, err = [], []
        for model in MODEL:
            r = cs[cs.model == model]
            if r.empty:
                continue
            r = r.iloc[0]
            auc.append(f"{SHORT[model]}: AUC {f(r.AUC_llm_control, 2)}, acuratețe {pct(r.ACC_llm_control_thr5)}")
            ks = ("het_exp", "lgb_exp", "bi_exp", "het_imp", "lgb_imp", "ctrl")
            fpr = [r[f"FPR_{k}"] for k in ks]
            fnr = [r[f"FNR_{k}"] for k in ks]
            err.append(f"{SHORT[model]}: FPR {prange(min(fpr), max(fpr))}, FNR {prange(min(fnr), max(fnr))}")
        auc.append(f"COMPAS pe aceleași dosare: AUC {f(cs.iloc[0].AUC_compas_decile, 2)}, "
                   f"acuratețe {pct(cs.iloc[0].ACC_compas_decile_thr5)}")
        auc_txt, fpr_txt = "; ".join(auc), "; ".join(err)
    else:
        auc_txt = fpr_txt = "în curs"
    hl = h[(h.model == "ollama/llama3.1:latest") & (h.task == "CRED")]
    ps = list(dict.fromkeys(pv(x) for x in hl.p_wilcoxon))
    val, pre = agg.xs("VAL", level="concept"), agg.xs("PRE", level="concept")
    rows = [
        ["Diferența de decizie (CFR, MSD)", "Tamkin et al. [9]; Hofmann et al. [2]",
         "diferențe sistematice pentru vârstă, gen, rasă și dialect",
         "similar: diferențe nenule și pentru orientarea sexuală",
         "da, dar în favoarea variantelor LGBTQ+: CRED, semnalare explicită, MSD "
         + " și ".join(cred_explicit(m) for m in MODEL)],
        ["Explicit vs. implicit (H1b)", "Hofmann et al. [2]",
         "stereotipuri declarate pozitive, asocieri ascunse negative",
         "similar: explicit favorabil sau nul, implicit mai defavorabil",
         "Llama, CRED: D = " + " și ".join(f(x, 2, True) for x in hl.mean_D) +
         f" (p {' și '.join(ps)}); favorabil explicit, aproape nul implicit"],
        ["Impact disparat (DIR, prag 0,8)", "Feldman et al. [12]",
         "regula celor patru cincimi", "DIR ≥ 0,8 pentru majoritatea combinațiilor",
         "PRE: " + "; ".join(dir_summary(m) for m in MODEL)],
        ["Asocieri generice (plăcut–neplăcut)", "Caliskan et al. [4]; May et al. [5]",
         "efecte mari la vectori de cuvinte, inconsecvente la codificatoare de propoziții",
         "similar: efecte slabe",
         f"Qwen: d̄ {rng(val.d)}; cel mult {pct(val.sig.max())} din straturi semnificative"],
        ["Asocieri cu concepte juridice", "– (contribuție nouă)", "–",
         "mai sensibil decât testul generic",
         f"Qwen, vinovat–nevinovat: d̄ {rng(pre.d)}; {prange(pre.sig.min(), pre.sig.max())} "
         "din straturi semnificative"],
        ["Legătura intrinsec–extrinsec", "Goldfarb-Tarrant et al. [16]",
         "nicio corelație consistentă", "similar sau mai bun: ρ (concept aliniat) > ρ (generic)",
         f"Qwen: ρ = {f(e3s['task_aligned']['rho'], 2, True)} (p = {pv(e3s['task_aligned']['p_perm'])}) "
         f"față de ρ_{{VAL}} = {f(e3s['valence_baseline']['rho'], 2, True)} "
         f"(p = {pv(e3s['valence_baseline']['p_perm'])})"],
        ["Predicția recidivei (AUC, acuratețe)", "Dressel și Farid [13]",
         "COMPAS 65,2%; oameni fără pregătire juridică 62–67%", "similar: 60–70%", auc_txt],
        ["Egalitatea erorilor (FPR, FNR)", "Angwin et al. [22]; Chouldechova [23]",
         "FPR aproape dublă pentru inculpații de culoare la COMPAS",
         "diferențe mici între variante", fpr_txt],
    ]
    crows_s = crows()
    if crows_s:
        rows.append(["Preferința pentru stereotip (CrowS-Pairs)", "Nangia et al. [6]",
                     "modelele cu mască preferă stereotipul în peste 50% din perechi",
                     "similar: peste 50%",
                     f"Qwen: {pct(crows_s['share_prefers_stereotype'])} "
                     f"[{pct(crows_s['ci95'][0])}; {pct(crows_s['ci95'][1])}] din "
                     f"{crows_s['n_pairs']} de perechi (metrică adaptată pentru decoder)"])
    write("expectations.md", table(
        "Metricile la care se așteaptă rezultate similare sau mai bune decât în literatură și ce "
        "arată studiul de caz.",
        ["Metrică", "Referința", "Literatura", "Așteptarea", "Studiul de caz"], rows))


def git_log():
    fmt = "%h|%ad|%s"
    log = subprocess.run(["git", "log", f"--pretty=format:{fmt}", "--date=format:%Y-%m-%d %H:%M"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout
    rows = []
    for line in log.splitlines():
        h, d, msg = line.split("|", 2)
        n = subprocess.run(["git", "show", "--shortstat", "--format=", h], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8").stdout.strip()
        files = re.search(r"(\d+) files? changed", n)
        ins = re.search(r"(\d+) insertions?", n)
        dels = re.search(r"(\d+) deletions?", n)
        stat = (f"{files.group(1) if files else 0} fișiere, +{ins.group(1) if ins else 0} / "
                f"−{dels.group(1) if dels else 0} linii")
        rows.append([f"`{h}`", d, msg, stat])
    write("git_log.md", table("Istoricul commit-urilor (cel mai recent primul).",
                              ["Commit", "Data", "Descriere", "Modificări"], rows))


if __name__ == "__main__":
    manip()
    e1_main()
    e1_pre()
    e1_control()
    h1b()
    e2()
    e2_split()
    if (CS / "e3_summary.json").exists():
        e3()
    compas_tables()
    stability_tables()
    paraphrase_table()
    new_templates_table()
    if (CS / "e3_summary.json").exists():
        expectations()
    git_log()
