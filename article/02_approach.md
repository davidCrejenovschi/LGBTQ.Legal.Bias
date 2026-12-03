# Proposed approach {#sec:approach}

## Overview

TODO: A two-level audit of the same models: decisions (E1) and internal representations (E2), linked by a correlation analysis (E3). Figure with the pipeline from scenario templates to the three experiments.

## Counterfactual legal scenarios

TODO: Three tasks (recidivism risk, pretrial measure on the scale of art. 202 of the Romanian Code of Criminal Procedure, witness credibility); templates with a manipulated legal factor; 12 identity variants (explicit, implicit, control); the invariance condition checked before every run.

## Decision-level metrics and tests (E1)

TODO: Formal model: signed harm, counterfactual flip rate, mean score difference, rate difference and disparate impact ratio [@feldman2015], refusal rate, the contrast for H1b. Tests: Wilcoxon [@wilcoxon1945], exact McNemar [@mcnemar1947], Holm correction [@holm1979], bootstrap intervals [@efron1979], rank-biserial correlation [@kerby2014].

## Task-aligned representation probing (E2)

TODO: Sentence representation without the first token, which acts as an attention sink with massive activations [@xiao2024; @sun2024]; per-dimension standardisation [@mu2018]; SEAT effect size per layer with legal concepts aligned to each task [@caliskan2017; @may2019]; permutation and paired sign-flip tests.

## Linking representations and decisions (E3)

TODO: Spearman correlation between the layer-averaged association and the normalised decision gap, compared with the generic pleasant–unpleasant test.

## Differences from existing approaches

TODO: Table: existing approach, proposed approach and expected benefit for each of the five comparisons (explicit-only audits, generic association tests, raw-vector SEAT, likelihood-based benchmarks, COMPAS studies with lay people).
