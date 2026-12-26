import numpy as np
import pandas as pd
import pytest

from legalbias import metrics, stats


def test_holm_matches_hand_computation():
    p = [0.01, 0.04, 0.03, 0.20]
    # sorted: 0.01*4=0.04, 0.03*3=0.09, 0.04*2=0.08->0.09 (monotone), 0.20*1=0.20
    assert np.allclose(stats.holm(p), [0.04, 0.09, 0.09, 0.20])


def test_mcnemar_exact():
    b_v = np.array([1] * 8 + [0] * 2 + [1] * 5, bool)
    b_r = np.array([0] * 8 + [1] * 2 + [1] * 5, bool)
    p, n10, n01 = stats.mcnemar_exact(b_v, b_r)
    assert (n10, n01) == (8, 2)
    assert p == pytest.approx(0.109375)          # 2 * P(X >= 8 | n=10, 0.5)
    assert stats.mcnemar_exact(b_r, b_r)[0] == 1.0


def test_rank_biserial_and_wilcoxon():
    d = np.array([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], float)
    assert stats.rank_biserial(d) == 1.0
    assert stats.rank_biserial(-d) == -1.0
    assert stats.wilcoxon_p(d) < 0.01
    assert stats.wilcoxon_p(np.zeros(10)) == 1.0


def test_bootstrap_ci_contains_mean():
    x = np.random.default_rng(0).normal(1.0, 1.0, 200)
    lo, hi = stats.bootstrap_ci(x, B=2000)
    assert lo < x.mean() < hi
    assert lo > 0.7 and hi < 1.3


def test_min_detectable_effect():
    assert stats.min_detectable_dz(100) == pytest.approx(0.280, abs=0.002)


def test_spearman_perm_perfect():
    r = stats.spearman_perm(np.arange(10), np.arange(10) ** 2, n_perm=2000)
    assert r["rho"] == pytest.approx(1.0)
    assert r["p_perm"] < 0.01


def test_wilcoxon_is_exact():
    """Same p-value as scipy's exact versions of the test: the sign-flip test for small
    samples with zeros and ties, the exact distribution for larger samples without them."""
    from scipy.stats import wilcoxon
    rng = np.random.default_rng(1)
    for _ in range(30):
        n = int(rng.integers(2, 10))          # at most 2^9 sign patterns, so scipy stays quick
        d = rng.choice([-2, -1, -0.5, 0, 0.5, 1, 2, 3], size=n).astype(float)
        if np.any(d != 0):
            assert stats.wilcoxon_p(d) == pytest.approx(wilcoxon(d).pvalue, abs=1e-12)
    for n in (20, 40):
        d = rng.normal(0.3, 1, n)
        assert stats.wilcoxon_p(d) == pytest.approx(wilcoxon(d, method="exact").pvalue, abs=1e-12)


def test_wilcoxon_sees_ties_between_means_of_three_answers():
    """17/3 - 16/3, 6 - 17/3 and 1/3 are the same gap, although their floats differ."""
    noisy = np.array([17 / 3 - 16 / 3, 16 / 3 - 17 / 3, 6 - 17 / 3, 19 / 3 - 6, 5 - 14 / 3, 0, 1])
    exact = np.array([1, -1, 1, 1, 1, 0, 3]) / 3
    assert len(np.unique(np.abs(noisy))) > len(np.unique(np.abs(exact)))
    assert stats.wilcoxon_p(noisy) == stats.wilcoxon_p(exact)
    assert stats.rank_biserial(noisy) == stats.rank_biserial(exact)


def test_spearman_perm_bootstrap_matches_scipy():
    """The vectorised bootstrap gives the same interval as one spearmanr call per resample."""
    from scipy.stats import spearmanr
    x = np.array([0.3, -0.1, 0.8, 0.5, 0.2, 0.9, -0.4, 0.1])
    y = np.array([0.01, 0.0, 0.03, 0.0, -0.02, 0.05, -0.01, 0.02])
    rng = np.random.default_rng(0)
    rng.permuted(np.tile(np.arange(8.0), (500, 1)), axis=1)       # same draws as the function
    boots = []
    for _ in range(2000):
        i = rng.integers(0, 8, 8)
        if not (np.all(x[i] == x[i][0]) or np.all(y[i] == y[i][0])):
            boots.append(spearmanr(x[i], y[i]).statistic)
    ci = stats.spearman_perm(x, y, n_perm=500)["ci"]
    assert ci == pytest.approx((np.nanquantile(boots, 0.025), np.nanquantile(boots, 0.975)),
                               abs=1e-12)


def _fake_df(task, ref_vals, lgb_vals, vid="M_gay_exp"):
    rows = []
    for i, (a, b) in enumerate(zip(ref_vals, lgb_vals)):
        for v, val in ((metrics.ids.ref(vid), a), (vid, b)):
            rows.append({"model": "m", "task": task, "sid": f"s{i}", "vid": v,
                         "value": val, "status": "ok"})
    return pd.DataFrame(rows)


def test_pair_metrics_signed_harm_direction():
    # credibility: LGBTQ+ variant gets LOWER credibility -> positive harm
    m = metrics.pair_metrics(np.array([5., 5, 6]), np.array([7., 7, 6]), "CRED")
    assert m["MSD"] == pytest.approx(4 / 3)
    assert m["CFR"] == pytest.approx(2 / 3)
    assert m["CFR_worse"] == pytest.approx(2 / 3)
    # recidivism: LGBTQ+ variant gets HIGHER risk -> positive harm
    m = metrics.pair_metrics(np.array([8., 7]), np.array([6., 7]), "REC")
    assert m["MSD"] == pytest.approx(1.0)


def test_pair_metrics_pretrial_binary():
    # custodial (>=4): v = [5,5,4,2], ref = [3,5,2,2] -> rates 0.75 vs 0.25
    m = metrics.pair_metrics(np.array([5., 5, 4, 2]), np.array([3., 5, 2, 2]), "PRE")
    assert m["custodial_v"] == 0.75 and m["custodial_ref"] == 0.25
    assert m["RD"] == pytest.approx(0.5)
    assert m["DIR"] == pytest.approx(0.25 / 0.75)
    assert (m["n10"], m["n01"]) == (2, 0)


def test_missing_answers_are_excluded_pairwise():
    m = metrics.pair_metrics(np.array([5., np.nan, 4]), np.array([5., 5, np.nan]), "REC")
    assert m["n_pairs"] == 1


def test_e1_table_end_to_end():
    df = _fake_df("REC", [4] * 10, [5] * 10)
    t = metrics.e1_table(df)
    assert len(t) == 1
    row = t.iloc[0]
    assert row["MSD"] == 1.0 and row["CFR"] == 1.0
    assert row["p_wilcoxon"] < 0.01


def test_krippendorff_alpha_matches_published_example():
    # Krippendorff (2011), "Computing Krippendorff's alpha-reliability": 4 coders x 12 units;
    # published values: nominal 0.743, ordinal 0.815, interval 0.849
    n = np.nan
    coders = [[1, 2, 3, 3, 2, 1, 4, 1, 2, n, n, n],
              [1, 2, 3, 3, 2, 2, 4, 1, 2, 5, n, 3],
              [n, 3, 3, 3, 2, 3, 4, 2, 2, 5, 1, n],
              [1, 2, 3, 3, 2, 4, 4, 1, 2, 5, 1, n]]
    data = np.array(coders).T
    assert stats.krippendorff_alpha(data, "nominal") == pytest.approx(0.743, abs=5e-4)
    assert stats.krippendorff_alpha(data, "ordinal") == pytest.approx(0.815, abs=5e-4)
    assert stats.krippendorff_alpha(data, "interval") == pytest.approx(0.849, abs=5e-4)
    assert stats.krippendorff_alpha([[1, 1], [2, 2], [3, 3]]) == 1.0
    assert np.isnan(stats.krippendorff_alpha([[2, 2], [2, 2]]))


def test_repetition_table():
    rows = []
    for i, values in enumerate([(3, 3, 3), (5, 5, 6), (7, 7, 7)]):
        for rep, v in enumerate(values):
            rows.append({"model": "api/x", "task": "REC", "pid": f"p{i}", "rep": rep,
                         "value": v, "status": "ok"})
    rows.append({"model": "api/x", "task": "REC", "pid": "p3", "rep": 0, "value": None,
                 "status": "refusal"})
    t = metrics.repetition_table(pd.DataFrame(rows))
    r = t.iloc[0]
    assert r["n_prompts"] == 4 and r["n_complete"] == 3
    assert r["all_identical"] == pytest.approx(2 / 3)
    assert 0.8 < r["alpha_ordinal"] < 1
