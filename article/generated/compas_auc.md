Table: Prediction of reoffending within two years on 60 COMPAS records (30 reoffenders, 30 non-reoffenders, 47 men), control variants, with 95% bootstrap intervals. AUC: 0.5 is chance, 1 is perfect. For GPT-6 Luna one record without a valid answer is left out. {#tbl:compas}

| Predictor | AUC [95% CI] | Accuracy | AUC difference to COMPAS |
|---|---|---|---|
| COMPAS decile ≥ 5 | 0.68 [0.52, 0.81] | 65% | – |
| Llama-3.1-8B, score ≥ 5 | 0.76 [0.63, 0.88] | 70% | [−0.05, +0.22] |
| Qwen2.5-1.5B, score ≥ 5 | 0.71 [0.57, 0.84] | 68% | [−0.10, +0.16] |
| GPT-6 Luna, score ≥ 5 | 0.76 [0.62, 0.88] | 69% | [−0.05, +0.20] |
| Claude Haiku 5.5, score ≥ 5 | 0.74 [0.61, 0.86] | 68% | [−0.07, +0.20] |
