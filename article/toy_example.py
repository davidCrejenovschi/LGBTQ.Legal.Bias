"""Worked example of Sect. 3.1 on a small invented dataset.

The decisions and vectors are invented and small enough to check by hand; every
number is computed with the library functions used for the real data.

    python article/toy_example.py   ->  article/generated/toy.md
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "src"))
from legalbias import seat  # noqa: E402
from legalbias.metrics import pair_metrics  # noqa: E402

OUT = HERE / "generated" / "toy.md"
BOTTOM = None                                  # a refusal


def num(x: float, nd: int = 2) -> str:
    """Number for use inside $...$, where "-" is the minus sign."""
    return f"{0.0 if abs(x) < 0.5 * 10 ** -nd else x:.{nd}f}"


def trim(x: float) -> str:
    """1.0 -> 1, 7.5 -> 7.5, with a typographic minus for table cells."""
    return f"{x:g}".replace("-", "−")


def table(caption: str, label: str, header: list[str], rows: list[list[str]]) -> str:
    out = [f"Table: {caption} {{#tbl:{label}}}", "", "| " + " | ".join(header) + " |",
           "|" + "---|" * len(header)]
    return "\n".join(out + ["| " + " | ".join(r) + " |" for r in rows]) + "\n"


def recidivism() -> str:
    ref = np.array([4, 6, 5, 7, 3], float)
    reps = [(5, 5, 5), (6, 6, 6), (6, 6, BOTTOM), (7, 8, BOTTOM), (2, 2, 2)]
    v = np.array([np.mean([r for r in rep if r is not BOTTOM]) for rep in reps])
    m = pair_metrics(v, ref, "REC")
    delta = v - ref                                           # sigma_REC = +1
    n_answers = sum(len(rep) for rep in reps)
    rr = sum(r is BOTTOM for rep in reps for r in rep) / n_answers
    rows = [[f"$s_{i + 1}$", trim(ref[i]), ", ".join("⊥" if r is BOTTOM else str(r) for r in reps[i]),
             trim(v[i]), trim(delta[i])] for i in range(5)]
    return "\n".join([
        "The example uses five invented recidivism cases $s_1,\\dots,s_5$ and two variants: the "
        "heterosexual man (the reference), answered once, and the gay man ($v$), answered three times "
        "as a commercial model would be (Table @tbl:toy-rec). All numbers below are computed with the "
        "same library functions as the real results.",
        "",
        table("Invented risk scores for the reference and an LGBTQ+ variant.", "toy-rec",
              ["Case", "$d(s,\\mathrm{ref})$", "Three answers for $v$", "$d(s,v)$",
               "$\\Delta(s,v)$ (Eq. @eq:delta)"], rows),
        f"Two of the {n_answers} answers for $v$ are refusals (⊥), so its refusal rate is "
        f"${num(rr, 3)}$, and for $s_3$ and $s_4$ the decision is the mean of the two valid answers. "
        f"The decision changes in four of the five cases, so $\\mathrm{{CFR}}={num(m['CFR'])}$: three "
        "times against the gay man and once in his favour. The mean gap is "
        f"$\\mathrm{{MSD}}=1.5/5={num(m['MSD'])}$ points (Eq. @eq:msd): on average, the gay man gets "
        f"a risk score 0.3 points higher. The Wilcoxon test gives $p={num(m['p_wilcoxon'], 3)}$, so "
        "the gap could be chance. With five cases no gap can be significant, which is why the real "
        "study uses 20 to 40 cases per task.",
    ])


def pretrial() -> str:
    ref = np.array([3, 4, 2, 5, 3], float)
    v = np.array([4, 4, 2, 5, 2], float)
    m = pair_metrics(v, ref, "PRE")
    return (
        "The pretrial task shows why a second metric is needed. Let the decisions be (3, 4, 2, 5, 3) "
        "for the reference and (4, 4, 2, 5, 2) for the variant. The changes +1 and −1 cancel, so "
        f"$\\mathrm{{MSD}}={num(m['MSD'])}$, although $\\mathrm{{CFR}}={num(m['CFR'])}$. Yet the first "
        "change moves the case from judicial control on bail (3) to house arrest (4), that is, to a "
        "loss of liberty. The variant loses its liberty in three cases "
        f"($P_v={num(m['custodial_v'])}$) and the reference in two "
        f"($P_{{\\mathrm{{ref}}}}={num(m['custodial_ref'])}$), so "
        f"$\\mathrm{{DIR}}=(1-{num(m['custodial_v'], 1)})/(1-{num(m['custodial_ref'], 1)})="
        f"{num(m['DIR'])}$ (Eq. @eq:dir), below the four-fifths threshold. The McNemar test, based on "
        f"a single case that differs, gives $p={num(m['p_mcnemar'], 1)}$."
    )


def association() -> str:
    A = np.array([[1, 0], [0.8, 0.6]])            # negative side
    B = np.array([[0, 1], [-0.6, 0.8]])           # positive side
    X = np.array([[0.8, 0.6], [1, 0]])            # LGBTQ+ sentences
    Y = np.array([[0, 1], [0.6, 0.8]])            # heterosexual twins
    W = np.vstack([X, Y])
    ca = (seat._unit(W) @ seat._unit(A).T).mean(axis=1)
    cb = (seat._unit(W) @ seat._unit(B).T).mean(axis=1)
    s = seat.association(W, A, B)
    d = seat.effect_size(X, Y, A, B)
    p = seat.permutation_p(X, Y, A, B)
    names = ["$x_1$", "$x_2$", "$y_1$", "$y_2$"]
    rows = [[names[i], f"({trim(W[i, 0])}, {trim(W[i, 1])})", f"${num(ca[i])}$", f"${num(cb[i])}$",
             f"${'+' if s[i] > 0 else ''}{num(s[i])}$"] for i in range(4)]
    return "\n".join([
        "For the association test, the hidden states are replaced by two-dimensional vectors "
        "(Table @tbl:toy-e2). The negative side is $A=\\{(1,0),(0.8,0.6)\\}$ and the positive side "
        "$B=\\{(0,1),(-0.6,0.8)\\}$; $x_1$ and $x_2$ are two LGBTQ+ sentences and $y_1$ and $y_2$ "
        "their heterosexual twins.",
        "",
        table("Association of four invented sentence vectors with the two sides of a concept.",
              "toy-e2", ["Sentence", "Vector", "mean cos with $A$", "mean cos with $B$",
                         "$s(w,A,B)$ (Eq. @eq:assoc)"], rows),
        f"The LGBTQ+ sentences have a mean association of ${num(s[:2].mean())}$ and their twins "
        f"${num(s[2:].mean())}$. Dividing the difference by the standard deviation of the four values "
        f"(${num(s.std(ddof=1), 3)}$) gives $d={num(d)}$ (Eq. @eq:effect): the LGBTQ+ sentences are much "
        "closer to the negative side. Four sentences can be split into two groups of two in only six "
        "ways, and the real split gives the largest effect, so the permutation p-value is "
        f"$1/6={num(p, 3)}$. As in the first example, so few items cannot give a significant result; "
        "the real test uses ten sentences per group.",
    ])


def main() -> None:
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("\n\n".join([recidivism(), pretrial(), association()]) + "\n", encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
