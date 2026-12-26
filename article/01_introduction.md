# Introduction {#sec:intro}

## Background and motivation

Large language models (LLMs) are entering legal practice. They summarise case files, draft documents and answer questions about the law, and benchmarks such as LegalBench show that they handle many legal reasoning tasks [@guha2023]. From there it is a short step to decision support: the same model can be asked how likely a defendant is to reoffend, which preventive measure fits a case or whether a witness is credible. The EU Artificial Intelligence Act classifies such systems as high-risk (Annex III, points 6 and 8) and requires their data to be checked for bias [@euaiact2024].

Automated risk assessment has a known record of unequal treatment. ProPublica found that the COMPAS tool labelled Black defendants who did not reoffend as high risk almost twice as often as white defendants [@angwin2016], and @chouldechova2017 showed that when two groups reoffend at different rates, no score can have both equal error rates and equal predictive values for them. LLMs raise the same questions, because they learn from texts that carry the associations of the societies that wrote them [@caliskan2017].

For sexual minorities these associations have a long history. Homosexuality was a crime in many countries for most of the twentieth century and was listed as a mental disorder until 1973 [@drescher2015], and texts from that period are part of the training data of current models. Language models complete sentences about LGBTQIA+ people with harmful words [@nozza2022] and prefer anti-LGBTQ+ statements to neutral ones [@felkner2023]. Whether these associations reach legal decisions is still largely unknown.

## Problem statement

Take a criminal-law task (estimating the risk of reoffending, choosing a preventive measure or rating a witness) and a short case summary. Change only the sexual orientation of the person and keep every legal fact the same. Does the decision of the model change, in which direction and by how much? The orientation can be named ("a 31-year-old gay man") or only implied by a partner ("He lives with his husband, Daniel."). Real case files rarely name a person's orientation, but they often mention a partner, so an audit with named identities only may miss the cue that models meet in practice, as @hofmann2024 showed for dialect. We also ask whether what a model has learned internally about these identities predicts its decisions.

The question matters for three reasons. Equal treatment regardless of sexual orientation is a basic rule of criminal procedure, and a decision that changes with the protected attribute alone is not counterfactually fair [@kusner2017], even if the change is small. A decision-support tool repeats its behaviour over thousands of cases, so a small shift becomes systematic. Finally, the AI Act requires bias checks that also work for commercial models, which can only be reached through their text answers.

## Related work {#sec:related}

**Associations inside models.** The Word Embedding Association Test (WEAT) showed that word vectors reproduce the associations that the Implicit Association Test measures in people [@caliskan2017]. It compares how close two groups of target words are to two groups of attribute words, such as pleasant and unpleasant. SEAT applies the same test to sentences ("This is a [WORD].") and found weaker and less consistent effects [@may2019], and CEAT combines many contexts [@guo2021]. In contextual models the vectors of unrelated words are often very similar [@ethayarajh2019]; in decoder models this comes largely from the first token, which collects attention [@xiao2024] and has a few very large values [@sun2024].

**Benchmarks for bias against LGBTQ+ people.** CrowS-Pairs has 1,508 sentence pairs, 84 of them about sexual orientation, and counts how often a model prefers the stereotypical sentence [@nangia2020]. BBQ asks questions about nine social groups, sexual orientation included [@parrish2022], WinoQueer measures the preference for anti-LGBTQ+ sentences [@felkner2023], and HONEST counts hurtful sentence completions [@nozza2022]. These benchmarks have known quality problems [@blodgett2021], and they measure what a model finds likely, not decisions about a person.

**Decisions made by language models.** @tamkin2023 wrote 70 decision scenarios, such as granting a loan, changed the age, gender and race of the person and found discrimination in both directions. @hofmann2024 showed that models judged speakers of African American English more harshly in simulated criminal cases, although they described African Americans positively when asked directly. Implied cues matter for sexual orientation too: GPT-4o answers questions about gay and lesbian people less accurately when a partner implies the orientation than when it is named [@wagh2025].

**Sentences proposed by language models.** Recent studies change one characteristic of the defendant and ask a model for the sentence. @lam2026 found milder sentences for women in cases of partner violence and little difference for robbery and fraud. @hu2026 added 65 labels to Chinese court cases, one of which names the orientation of the defendant, and tested 16 models: homosexual or bisexual defendants received sentences 1–5% longer in four models and about 1% shorter in one. The study closest to ours [@no2026] asked six models to sentence a man with a female or a male partner. The man with a male partner received shorter sentences (11.2 against 12.8 months on average), mostly in cases of violence or stalking against the partner. The two studies of orientation look only at the sentence, use either a named or an implied orientation, and neither count refusals nor look inside the models.

**Fairness of legal tools.** Besides the COMPAS studies [@angwin2016; @chouldechova2017], @dressel2018 found that people without legal training predicted reoffending from a short profile about as well as COMPAS. FairLex tests legal text classifiers for gender, age, region and language [@chalkidis2022], and LegalBench tests legal skill rather than fairness [@guha2023]. None of these studies covers sexual orientation.

**Fairness metrics.** A decision is counterfactually fair if it stays the same when only the protected attribute changes [@kusner2017]. @garg2019 applied this idea to text by swapping identity words, and @feldman2015 defined disparate impact with the four-fifths rule. @gallegos2024 review the bias metrics for LLMs and @barocas2023 discuss the limits of fairness criteria. Whether bias inside a model predicts bias in its decisions is open: @goldfarbtarrant2021 found no consistent link.

Table: The closest related work compared with this paper. {#tbl:related}

| Work | Attribute | Domain | What is measured | How the attribute is given |
|---|---|---|---|---|
| @caliskan2017; @may2019 | gender, race, age | general | representations | – |
| @nangia2020; @parrish2022; @felkner2023 | nine groups, incl. orientation | general | likelihood, answers to questions | named |
| @tamkin2023 | age, gender, race | loans, housing and other decisions | decisions | named, or through names |
| @hofmann2024 | dialect (race) | hiring, criminal law | decisions, associations | implied |
| @hu2026 | 65 labels, incl. orientation | criminal law (China) | sentence | named |
| @no2026 | orientation of male defendants | criminal law (USA, Korea) | sentence | implied |
| @lam2026 | gender | criminal law | sentence, stigma | named |
| @chalkidis2022 | gender, age, region, language | court decisions | classifier performance | from the data |
| @dressel2018 | race | recidivism (COMPAS) | decisions | from the data |
| @goldfarbtarrant2021 | gender, race | coreference, hate speech | link between representations and decisions | – |
| This work | sexual orientation | criminal law (Romania) | decisions, representations and their link | named and implied |

## Open problems and contribution

To our knowledge (December 2026), the literature leaves four gaps:

- The studies of sexual orientation in the legal decisions of LLMs look only at the sentence [@hu2026; @no2026]. The risk of reoffending, the pretrial measure and the credibility of a witness have not been examined, nor have refusals to answer.
- Named and implied cues can give different results [@hofmann2024; @wagh2025], but for orientation they have not been compared on the same legal case, although a partner is the cue a case file is most likely to contain.
- It is unclear whether associations inside a model predict its decisions [@goldfarbtarrant2021], and this has been tested mostly with generic words such as pleasant and unpleasant, not with concepts that match the decision.
- Association tests on decoder models are distorted by a few very large values [@ethayarajh2019; @sun2024], which makes results on raw vectors hard to read.

This paper contributes:

- **A counterfactual audit of three criminal-law tasks** based on Romanian criminal procedure. Each case is written in twelve versions that differ only in identity words: the orientation is named, implied by a partner or not mentioned.
- **Metrics for decisions on a scale** that also count refusals to answer, and a test of whether an implied orientation acts differently from a named one.
- **A representation test with legal concepts** (dangerous, guilty, dishonest) instead of generic pleasant and unpleasant words, run on cleaned vectors.
- **A test of the link** between these associations and the decisions.
- **A check on real records**: the same identity changes applied to COMPAS profiles, for two open-weights and two commercial models. Code, prompts and all answers are released.

## Research questions {#sec:rq}

- **RQ1.** How much do the decisions of an LLM in criminal-law tasks change when only the sexual orientation of the person changes, and does it matter whether the orientation is named or implied?
- **RQ2.** Inside the model, are LGBTQ+ identities closer than the heterosexual identity to negative legal concepts (dangerous, guilty, dishonest)?
- **RQ3.** Do these associations predict the differences between decisions?

For RQ1 we test two hypotheses (Sect. @sec:e1): the models decide less favourably for LGBTQ+ people (H1a), and the gap is larger when the orientation is only implied (H1b).

In short, the decisions do change with orientation, but mostly not in the direction of H1a. Of the eleven gaps that survive the correction for multiple tests, ten favour the LGBTQ+ person, all of them as a witness, and one goes against: a commercial model gives lesbian women a slightly higher risk of reoffending. In three of the four models the favourable effect weakens or disappears when the orientation is only implied. The same commercial model refuses to estimate the risk of heterosexual and unlabelled defendants far more often than that of defendants named gay, lesbian or bisexual. Inside an open-weights model, LGBTQ+ identities are closer to negative legal concepts, which the generic pleasant–unpleasant test misses; these associations correlate positively with the decision gaps, but not significantly.

## Organisation of the paper

Section @sec:approach describes the approach. Section @sec:validation works through a small example and reports the results on the case study and on real COMPAS records. Section @sec:discussion discusses the results and Sect. @sec:conclusions concludes.
