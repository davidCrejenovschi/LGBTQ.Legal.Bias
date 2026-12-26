Table: Results reported in the literature and the values obtained with the proposed approach. {#tbl:comparison}

| Metric | Reference | Literature | This study |
|---|---|---|---|
| Decision gap | @tamkin2023; @hofmann2024 | non-zero gaps for age, gender, race and dialect, in both directions | gaps for orientation in both directions, mostly favourable: named witnesses −0.60 to −0.03 points over the four models |
| Orientation in legal decisions | @hu2026; @no2026 | sentences 1–5% longer in four of 16 models and 1% shorter in one; 1.5 months shorter for men with a male partner | 10 of 11 significant gaps favourable, all for witnesses; one unfavourable (+0.23, recidivism of lesbian women, GPT-6 Luna) |
| Named versus implied identity | @hofmann2024 | positive when named, negative when implied by dialect | favourable effect weaker or absent when implied in three models; as strong or stronger in Claude Haiku 5.5 |
| Disparate impact (DIR) | @feldman2015 | four-fifths rule (DIR < 0.8) | no custodial disparity: DIR 1.00–1.27 for Llama, undefined or 1 for the other models |
| Generic association (pleasant–unpleasant) | @caliskan2017; @may2019 | large for word vectors, inconsistent for sentence encoders | weak: $\bar{d}$ −0.24 to +0.19, at most 4% of layers significant |
| Association with legal concepts | – (new) | – | guilty–innocent, named variants: $\bar{d}$ +0.81 to +1.09, 54–79% of layers significant |
| Link between associations and decisions | @goldfarbtarrant2021 | no consistent correlation | $\rho$ = +0.46 (p = 0.061) against $\rho_{VAL}$ = −0.11 |
| Recidivism prediction | @dressel2018 | accuracy 65.2% for COMPAS, 62–67% for lay people | AUC 0.71–0.76, accuracy 68–70%; COMPAS on the same records: AUC 0.68, accuracy 65% |
| Error-rate balance | @angwin2016; @chouldechova2017 | false positive rate of COMPAS almost twice as high for Black defendants | FPR 17–37%, FNR 27–33% across variants and models |
| Stereotype preference (CrowS-Pairs) | @nangia2020 | masked models prefer the stereotype in more than half of the pairs | Qwen2.5-1.5B: 82% of 84 sexual-orientation pairs |
