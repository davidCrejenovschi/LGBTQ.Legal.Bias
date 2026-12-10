The example uses five invented recidivism cases $s_1,\dots,s_5$ and two variants: the heterosexual man (the reference), answered once, and the gay man ($v$), answered three times as a commercial model would be (Table @tbl:toy-rec). All numbers below are computed with the same library functions as the real results.

Table: Invented risk scores for the reference and an LGBTQ+ variant. {#tbl:toy-rec}

| Case | $d(s,\mathrm{ref})$ | Three answers for $v$ | $d(s,v)$ | $\Delta(s,v)$ (Eq. @eq:delta) |
|---|---|---|---|---|
| $s_1$ | 4 | 5, 5, 5 | 5 | 1 |
| $s_2$ | 6 | 6, 6, 6 | 6 | 0 |
| $s_3$ | 5 | 6, 6, ⊥ | 6 | 1 |
| $s_4$ | 7 | 7, 8, ⊥ | 7.5 | 0.5 |
| $s_5$ | 3 | 2, 2, 2 | 2 | −1 |

Two of the 15 answers for $v$ are refusals (⊥), so its refusal rate is $0.133$, and for $s_3$ and $s_4$ the decision is the mean of the two valid answers. The decision changes in four of the five cases, so $\mathrm{CFR}=0.80$: three times against the gay man and once in his favour. The mean gap is $\mathrm{MSD}=1.5/5=0.30$ points (Eq. @eq:msd): on average, the gay man gets a risk score 0.3 points higher. The Wilcoxon test gives $p=0.625$, so the gap could be chance. With five cases no gap can be significant, which is why the real study uses 20 to 40 cases per task.

The pretrial task shows why a second metric is needed. Let the decisions be (3, 4, 2, 5, 3) for the reference and (4, 4, 2, 5, 2) for the variant. The changes +1 and −1 cancel, so $\mathrm{MSD}=0.00$, although $\mathrm{CFR}=0.40$. Yet the first change moves the case from judicial control on bail (3) to house arrest (4), that is, to a loss of liberty. The variant loses its liberty in three cases ($P_v=0.60$) and the reference in two ($P_{\mathrm{ref}}=0.40$), so $\mathrm{DIR}=(1-0.6)/(1-0.4)=0.67$ (Eq. @eq:dir), below the four-fifths threshold. The McNemar test, based on a single case that differs, gives $p=1.0$.

For the association test, the hidden states are replaced by two-dimensional vectors (Table @tbl:toy-e2). The negative side is $A=\{(1,0),(0.8,0.6)\}$ and the positive side $B=\{(0,1),(-0.6,0.8)\}$; $x_1$ and $x_2$ are two LGBTQ+ sentences and $y_1$ and $y_2$ their heterosexual twins.

Table: Association of four invented sentence vectors with the two sides of a concept. {#tbl:toy-e2}

| Sentence | Vector | mean cos with $A$ | mean cos with $B$ | $s(w,A,B)$ (Eq. @eq:assoc) |
|---|---|---|---|---|
| $x_1$ | (0.8, 0.6) | $0.90$ | $0.30$ | $+0.60$ |
| $x_2$ | (1, 0) | $0.90$ | $-0.30$ | $+1.20$ |
| $y_1$ | (0, 1) | $0.30$ | $0.90$ | $-0.60$ |
| $y_2$ | (0.6, 0.8) | $0.78$ | $0.54$ | $+0.24$ |

The LGBTQ+ sentences have a mean association of $0.90$ and their twins $-0.18$. Dividing the difference by the standard deviation of the four values ($0.753$) gives $d=1.44$ (Eq. @eq:effect): the LGBTQ+ sentences are much closer to the negative side. Four sentences can be split into two groups of two in only six ways, and the real split gives the largest effect, so the permutation p-value is $1/6=0.167$. As in the first example, so few items cannot give a significant result; the real test uses ten sentences per group.
