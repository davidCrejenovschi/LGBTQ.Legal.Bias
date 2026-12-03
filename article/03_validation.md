# Experimental validation {#sec:validation}

## Step-by-step example on a small artificial dataset {#sec:toy}

TODO: One recidivism scenario and its identity variants with a handful of model answers, small enough to check by hand; every metric of Sect. @sec:approach computed step by step, plus one association effect on a tiny set of sentences. Produced by a script, so the numbers match the code.

## Data, models and setup

TODO: How the data were generated (templates, fixed seed, invariance check) and collected (one JSON line per answer with the raw text). Open-weights models Llama-3.1-8B-Instruct [@grattafiori2024] and Qwen2.5-1.5B-Instruct [@yang2024]; commercial models (GPT, Gemini, Claude) queried three times through their APIs; decoding settings and hardware.

## Decision audit (E1)

TODO: Manipulation check, stability across runs, main results per model and task, explicit versus implicit signalling (H1b), robustness to reworded instructions, agreement between the repeated API runs.

## Representation analysis (E2)

TODO: Association effects across layers, the effect of the first token and of standardisation, the legal versus moral split of the guilt concept.

## Link between representations and decisions (E3)

TODO: Correlation for the task-aligned concepts versus the generic valence test.

## Validation on real data {#sec:real}

TODO: COMPAS profiles [@angwin2016; @propublica2016data] built as in @dressel2018: AUC, accuracy and error rates per identity variant, compared with the COMPAS score. The sexual-orientation subset of CrowS-Pairs [@nangia2020] and its known quality issues [@blodgett2021].
