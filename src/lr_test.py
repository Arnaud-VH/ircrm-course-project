#Tests of H0: beta3 = 0 (Nelson-Siegel) against Svensson.
#LR test: with normal errors and sigma^2 = RSS/n the statistic is n * ln(RSS_NS / RSS_Sv),
#asymptotically chi2(q). F-test: its small-sample counterpart for nested least squares.
import numpy as np
import pandas as pd
from scipy.stats import chi2, f

SIGNIFICANCE = 0.05
#Number of parameters in the Svensson model (b0, b1, b2, b3, tau1, tau2)
SV_PARAMETERS = 6


def lr_statistic(ns_rss, sv_rss, n):
    return n * np.log(ns_rss / sv_rss)


def f_statistic(ns_rss, sv_rss, n, q):
    return ((ns_rss - sv_rss) / q) / (sv_rss / (n - SV_PARAMETERS))


def test_results(results):
    #q = 1 counts only beta3 as the extra parameter, q = 2 also counts tau2,
    #which is not identified under H0, so we report both
    table = pd.DataFrame(index=results.index)
    n = results["n"]
    table["n"] = n
    table["lambda"] = lr_statistic(results["ns_rss"], results["sv_rss"], n)
    for q in [1, 2]:
        table[f"lr_p_q{q}"] = chi2.sf(table["lambda"], q)
        table[f"lr_reject_q{q}"] = table[f"lr_p_q{q}"] < SIGNIFICANCE

        table[f"F_q{q}"] = f_statistic(results["ns_rss"], results["sv_rss"], n, q)
        table[f"f_p_q{q}"] = f.sf(table[f"F_q{q}"], q, n - SV_PARAMETERS)
        table[f"f_reject_q{q}"] = table[f"f_p_q{q}"] < SIGNIFICANCE
    return table


def compare_without_20y(results_all, results_no20):
    #Without the 20Y point we only compare the RSS and lambda. Some Svensson betas
    #blow up there, but the fitted curve and its RSS are still valid.
    table = pd.DataFrame(index=results_all.index)
    for label, results in [("all", results_all), ("no20", results_no20)]:
        table[f"ns_rss_{label}"] = results["ns_rss"]
        table[f"sv_rss_{label}"] = results["sv_rss"]
        table[f"lambda_{label}"] = lr_statistic(results["ns_rss"], results["sv_rss"], results["n"])
    return table


def print_critical_values(n):
    for q in [1, 2]:
        print("LR 5% critical value, q =", q, ":", round(chi2.ppf(1 - SIGNIFICANCE, q), 2))
        print("F 5% critical value, q =", q, ":", round(f.ppf(1 - SIGNIFICANCE, q, n - SV_PARAMETERS), 2))
