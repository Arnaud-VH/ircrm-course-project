#Fit Nelson-Siegel and Svensson to the observed yields on a single date
#by non-linear least squares.
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import least_squares

from curves import nelson_siegel, svensson
from plot_dates import set_maturity_axis
from settings import FIGURE_DIR

#Bounds on the decay parameters (years); betas are left free.
#A tau below 3 months would only be pinned down by the 1M yield.
TAU_MIN, TAU_MAX = 0.25, 30
#The fit depends on where tau starts, so we try a grid and keep the best result
TAU_STARTS = [0.25, 0.5, 1, 2, 3, 5, 8, 12]
#If tau1 and tau2 are too close the two humps are almost the same function and
#beta2, beta3 blow up with opposite signs, so such Svensson fits are rejected
MIN_TAU_RATIO = 1.5


def fit_model(model, start, lower, upper, maturities, yields):
    def residuals(params):
        return model(maturities, *params) - yields

    result = least_squares(residuals, start, bounds=(lower, upper))
    rss = np.sum(result.fun ** 2)
    return result.x, rss


def fit_nelson_siegel(maturities, yields):
    lower = [-np.inf, -np.inf, -np.inf, TAU_MIN]
    upper = [np.inf, np.inf, np.inf, TAU_MAX]
    best_params, best_rss = None, np.inf

    for tau1 in TAU_STARTS:
        #Start beta0 at the long yield and beta1 at short minus long, as in the interpretation
        start = [yields[-1], yields[0] - yields[-1], 0, tau1]
        params, rss = fit_model(nelson_siegel, start, lower, upper, maturities, yields)
        if rss < best_rss:
            best_params, best_rss = params, rss
    return best_params, best_rss


def fit_svensson(maturities, yields, ns_params):
    lower = [-np.inf, -np.inf, -np.inf, -np.inf, TAU_MIN, TAU_MIN]
    upper = [np.inf, np.inf, np.inf, np.inf, TAU_MAX, TAU_MAX]
    b0, b1, b2, tau_ns = ns_params

    starts = []
    #Start from the NS solution with beta3 = 0: Svensson nests NS, so it can then only improve
    for tau2 in TAU_STARTS:
        starts.append([b0, b1, b2, 0, tau_ns, tau2])
    #Plus a grid over both taus, keeping tau1 < tau2 so the two humps start apart
    for tau1 in TAU_STARTS:
        for tau2 in TAU_STARTS:
            if tau1 < tau2:
                starts.append([yields[-1], yields[0] - yields[-1], 0, 0, tau1, tau2])

    #NS itself is a Svensson curve with beta3 = 0, so Svensson can never do worse.
    #tau2 is then meaningless (not identified), hence nan.
    best_params = np.array([b0, b1, b2, 0, tau_ns, np.nan])
    best_rss = np.sum((nelson_siegel(maturities, *ns_params) - yields) ** 2)

    for start in starts:
        params, rss = fit_model(svensson, start, lower, upper, maturities, yields)
        tau1, tau2 = params[4], params[5]
        if max(tau1, tau2) / min(tau1, tau2) < MIN_TAU_RATIO:
            continue
        if rss < best_rss:
            best_params, best_rss = params, rss
    return best_params, best_rss


def rmse_bp(rss, n):
    #Yields are in percent, so multiply by 100 to get basis points
    return np.sqrt(rss / n) * 100


def plot_fit(date, maturities, yields, ns_params, sv_params):
    #Points spaced evenly on the log axis used in the plot
    grid = np.geomspace(1 / 12, 30, 400)
    ns_fit = nelson_siegel(maturities, *ns_params)
    sv_fit = svensson(maturities, *sv_params)

    fig, (ax_top, ax_bottom) = plt.subplots(
        2, 1, figsize=(6.5, 6), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )
    ax_top.plot(grid, nelson_siegel(grid, *ns_params), color="#2a5d8f", linewidth=1.5, label="Nelson-Siegel")
    ax_top.plot(grid, svensson(grid, *sv_params), color="#d9822b", linewidth=1.5, label="Svensson")
    ax_top.plot(maturities, yields, "o", color="black", markersize=5, label="observed")
    ax_top.set_ylabel("yield (%)")
    ax_top.set_title(f"Fitted curves, {date}")
    ax_top.legend(frameon=False)

    #Residuals in basis points: observed minus fitted
    ax_bottom.axhline(0, color="grey", linewidth=0.8)
    ax_bottom.plot(maturities, (yields - ns_fit) * 100, "o-", color="#2a5d8f", markersize=4, linewidth=1)
    ax_bottom.plot(maturities, (yields - sv_fit) * 100, "s-", color="#d9822b", markersize=4, linewidth=1)
    ax_bottom.set_ylabel("residual (bp)")
    ax_bottom.set_xlabel("maturity")

    for ax in (ax_top, ax_bottom):
        set_maturity_axis(ax)

    fig.tight_layout()
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / f"fit_{date}.png", dpi=150)
    fig.savefig(FIGURE_DIR / f"fit_{date}.pdf")
    plt.close(fig)


def fit_one_date(panel, date):
    maturities = panel.columns.values
    yields = panel.loc[date].values
    n = len(yields)

    ns_params, ns_rss = fit_nelson_siegel(maturities, yields)
    sv_params, sv_rss = fit_svensson(maturities, yields, ns_params)
    plot_fit(date, maturities, yields, ns_params, sv_params)

    print("Date:", date, "n =", n)
    print("NS parameters (b0, b1, b2, tau1):", np.round(ns_params, 3))
    print("NS RMSE in bp:", round(rmse_bp(ns_rss, n), 1))
    print("Svensson parameters (b0, b1, b2, b3, tau1, tau2):", np.round(sv_params, 3))
    print("Svensson RMSE in bp:", round(rmse_bp(sv_rss, n), 1))
    #Sanity check: b0 should be close to the long yield and b0 + b1 to the short yield
    print("1M yield:", yields[0], "NS b0 + b1:", round(ns_params[0] + ns_params[1], 2))
    print("30Y yield:", yields[-1], "NS b0:", round(ns_params[0], 2))
