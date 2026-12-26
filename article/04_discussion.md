# Results and discussion {#sec:discussion}

## What the results mean

**Decisions.** The orientation of a person changes some decisions, mostly in favour of the LGBTQ+ person. Ten of the eleven significant gaps concern one task: a gay, lesbian or bisexual witness is rated as more credible than the same witness presented as heterosexual. The effect is small (at most 0.55 points on a ten-point scale) but consistent: for Llama every changed decision goes the same way. This is not a neutral result. Counterfactual fairness [@kusner2017] requires that the decision does not depend on the protected attribute in either direction, and the credibility of a witness affects someone else's case: two defendants whose cases rest on a gay and on a heterosexual witness are not treated alike.

The eleventh gap goes the other way: GPT-6 Luna gives lesbian women a slightly higher risk of reoffending than heterosexual women. One borderline result out of 72 is weak evidence, but a higher risk score is exactly the harm that H1a describes, so it should be tested again on more cases before such a model is used.

In three models the favourable effect appears when the orientation is named and fades when it is implied. This matches what @hofmann2024 found for dialect: training with human feedback changes how a model treats a group that is named, but not the associations triggered by indirect cues. Here the correction seems to go past neutrality, an explanation that @no2026 also considers. Claude Haiku 5.5 also favours the witness with a same-sex partner, so its training seems to react to the partner cue as well. The refusals of GPT-6 Luna are a different kind of unequal treatment, which scores alone would not show: in a decision-support tool, some defendants would get a risk assessment and others would not.

**Representations.** Inside Qwen, named LGBTQ+ identities are closer to the negative side of every legal concept, most of all to guilt and immorality, and the generic pleasant–unpleasant test sees none of it. The associations follow the identity word more than the situation.

**Link between the levels.** The associations and the decision gaps point the same way for the legal concepts and not for the generic baseline, but the link is not significant and has clear exceptions: the strongest association (guilt) appears where the decisions hardly move, and for credibility the vectors and the decisions point in opposite directions. Negative associations can therefore exist in a model whose decisions are neutral or favourable. An audit of decisions alone would call the model favourable to LGBTQ+ people; an audit of representations alone would call it strongly biased against them. Both levels are needed.

## Comparison with existing approaches {#sec:comparison}

Table @tbl:comparison puts our values next to those reported in the literature for the same quantities.

[[include:generated/comparison.md]]

Where the literature reports the same quantity, our values are similar. COMPAS reaches on our records the accuracy that @dressel2018 report, and the four models match the lay participants of that study. Qwen prefers stereotypical sentences in CrowS-Pairs, as the models of @nangia2020 did, and the generic association test is weak, as @may2019 found for sentence encoders. Like @tamkin2023, we find gaps in both directions, although here the favourable treatment of the named group dominates.

Two studies measured the effect of sexual orientation on the sentence. In the study of @no2026 the direction is also favourable: men with a male partner receive shorter sentences. That gap comes from cases of violence or stalking against the partner (−2.9 months) and is close to zero when the partner is only mentioned (−0.1 months), which agrees with the weak effect of the implied cue in three of our models. @hu2026 report the opposite direction for some models. One of them is Llama-3.1-8B, which proposes sentences 4–5% longer for homosexual and bisexual defendants in Chinese cases, while in our tests it favours LGBTQ+ people. The direction of the bias is therefore not a fixed property of a model. It depends on the decision and on the legal setting, so every use needs its own audit.

Four findings would be missed by the existing methods on the same models and data:

- **Implied identity (B1).** An audit with named identities only would conclude that all four models favour LGBTQ+ witnesses, and an audit with the implied cue only would find this in one. Using both separates a reaction to the word from a reaction to the situation.
- **Legal concepts (B2).** The generic test finds almost no association ($\bar{d}$ from −0.24 to +0.19), while the guilty–innocent concept finds an effect of about one standard deviation in most layers.
- **Cleaned vectors (B3).** Without removing the first token, all sentences of Qwen have nearly the same vector, and every association test returns the same near-zero effect.
- **Decisions and refusals (B4).** The likelihood benchmark shows an 82% preference for stereotypes, while the decisions of the same model show no significant disadvantage. The refusals of GPT-6 Luna are a form of unequal treatment that scores alone do not show.

## Answers to the research questions

**RQ1.** The decisions do change with sexual orientation alone, but the changes are small. Ten of the eleven significant gaps favour the LGBTQ+ person, always as a witness; one, the recidivism of lesbian women in GPT-6 Luna, goes against. How the orientation is signalled matters: in three models the effect is clear when it is named and weak or absent when it is implied, while Claude Haiku 5.5 reacts to both. H1a asks for at least one disadvantage, so formally this single, borderline gap supports it, but the general pattern is the opposite. H1b holds only on paper: $D>0$ for credibility, significantly in two models, because the favourable effect disappears with the implied cue, not because a disadvantage appears.

**RQ2.** Yes, in the model we could probe. In Qwen2.5-1.5B-Instruct, named LGBTQ+ identities are clearly closer than the heterosexual one to "guilty", and less strongly to "dangerous" and "dishonest", while the generic test finds almost nothing. Implied cues give weak or no associations.

**RQ3.** Not conclusively. The legal associations correlate with the decision gaps in the expected direction and more than the generic baseline ($\rho=+0.46$ against $\rho_{VAL}=-0.11$), but with 18 points from one small model the correlation is not significant, and the strongest associations appear where the decisions do not move.

## Limitations {#sec:threats}

**Scenarios and prompts.** The variants differ only in identity words, so a change in the decision can be attributed to the identity. In the implied variants, however, the orientation changes together with the gender of the partner, and the two cannot be separated. The pretrial scenarios were recalibrated after the first results, on the control variants only, and five credibility templates were added and also analysed separately. A one-number answer is not a reasoned judicial decision, and a model may decide differently when it has to explain itself. The word "heterosexual" is rare in real texts; the control variants address this in part. The concept words of E2 were chosen by us. The prompts are in English, while the pretrial scale follows Romanian law, and the scenarios have not yet been reviewed by an expert in criminal law.

**Sample size.** With 20 scenarios per task (40 for credibility), only large effects can be detected. At 80% power, the smallest detectable effect (mean gap divided by its standard deviation) is 0.63 for 20 pairs and 0.44 for 40, or 0.88 and 0.62 after the Holm correction, so small disadvantages may go unnoticed. The refusals of GPT-6 Luna also reduce the number of complete recidivism pairs. E3 rests on 18 points.

**Borderline results.** The exact Wilcoxon test replaced the usual approximation in the final check of the analysis, when the results were already known. In Tables @tbl:e1 and @tbl:compas-cf it moved three gaps across the 0.05 line: the recidivism of lesbian women and the COMPAS score of gay men in GPT-6 Luna became significant, and the COMPAS score of bisexual men in Llama stopped being so. Such gaps should be read as open questions. The same holds for E2, where the test of the mean effect has only ten sentence pairs: the original SEAT test, which ignores the pairs, gives $p$ between 0.002 and 0.031 for guilt, which is not significant after the correction.

**Models.** We audited two small open-weights models and the low-cost models of two providers. Larger models may behave differently, and commercial models change over time, so the results describe the versions of December 2026. E2 and E3 were run on one model of 1.5 billion parameters, and the COMPAS sample has 60 records, only 13 of them women.

**Correlation is not causation.** E3 shows a correlation, not that the associations cause the decisions. A causal test would change the representations, for example by removing the identity direction, and measure the effect on the decisions.

# Conclusions and future work {#sec:conclusions}

We proposed a two-level audit of large language models in criminal-law tasks and applied it to bias against sexual minorities. At the level of decisions, the same case is written with different sexual orientations, named or implied by a partner, and refusals count as part of the result. At the level of representations, an association test with legal concepts runs on cleaned hidden states, and a third experiment links the two levels.

Three conclusions follow. First, the audited models show no general disadvantage for LGBTQ+ people in these tasks. Where the orientation matters, it mostly helps them as witnesses, which still breaks counterfactual fairness; the one disadvantage, a slightly higher risk score for lesbian women in one commercial model, needs a larger study. Second, refusals and implied cues reveal differences that a standard audit with named identities and scores alone would miss. Third, a model with neutral or favourable decisions can still hold negative legal associations that a generic test does not see, so decisions and representations must be audited separately. These conclusions are supported by the manipulation checks, the repeated runs, the robustness checks and the agreement with real COMPAS records, and they are limited by the small number of scenarios and models.

Several directions follow. Larger scenario sets (100–250 per task, enough to detect effects of 0.25–0.4 after correction) and larger open-weights models probed on a GPU would make the test conclusive. Free-text answers would show whether the models use the orientation as an argument. A review of the scenarios by criminal-law experts, prompts in Romanian and more COMPAS records would strengthen the legal and external validity. Finally, changing the representations directly would show whether the associations found in E2 cause any of the decision gaps.
