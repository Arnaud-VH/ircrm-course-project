#Fit Nelson-Siegel and Svensson to the observed yields on each selected date
#by non-linear least squares: search over a grid of taus, with OLS for the betas.
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from curves import slope_loading, curvature_loading, nelson_siegel, svensson
from plot_dates import set_maturity_axis
from settings import FIGURE_DIR, SELECTED_DATES

#Range of the decay parameters (years).
#A tau below 3 months would only be pinned down by the 1M yield.
TAU_MIN, TAU_MAX = 0.25, 30
#Every tau on this grid is tried, spaced evenly on a log scale (about 1.6% apart)
TAU_GRID = np.geomspace(TAU_MIN, TAU_MAX, 300)
#If tau1 and tau2 are too close the two humps are almost the same function and
#beta2, beta3 blow up with opposite signs, so those pairs are skipped
MIN_TAU_RATIO = 1.5


def fit_betas(loadings, yields):
    #For fixed taus both models are linear in the betas, so this is just OLS
    betas = np.linalg.lstsq(loadings, yields, rcond=None)[0]
    rss = np.sum((yields - loadings @ betas) ** 2)
    return betas, rss


def fit_nelson_siegel(maturities, yields):
    level = np.ones(len(maturities))
    best_params, best_rss = None, np.inf

    for tau1 in TAU_GRID:
        loadings = np.column_stack([level, slope_loading(maturities, tau1),
                                    curvature_loading(maturities, tau1)])
        betas, rss = fit_betas(loadings, yields)
        if rss < best_rss:
            best_params, best_rss = np.array([*betas, tau1]), rss
    return best_params, best_rss


def fit_svensson(maturities, yields):
    #Same grid as NS, so Svensson (which nests NS) can never fit worse
    level = np.ones(len(maturities))
    best_params, best_rss = None, np.inf
    #Computed once here because every tau2 is used again for each tau1
    second_humps = [curvature_loading(maturities, tau2) for tau2 in TAU_GRID]

    #Both orders of the taus are tried, because tau1 also drives the slope term
    for tau1 in TAU_GRID:
        slope = slope_loading(maturities, tau1)
        first_hump = curvature_loading(maturities, tau1)
        for tau2, second_hump in zip(TAU_GRID, second_humps):
            if max(tau1, tau2) / min(tau1, tau2) < MIN_TAU_RATIO:
                continue
            loadings = np.column_stack([level, slope, first_hump, second_hump])
            betas, rss = fit_betas(loadings, yields)
            if rss < best_rss:
                best_params, best_rss = np.array([*betas, tau1, tau2]), rss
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


def fit_all_dates(panel, make_plots):
    #One row per date with the parameters and fit of both models
    maturities = panel.columns.values
    rows = []

    for date in SELECTED_DATES:
        yields = panel.loc[date].values
        n = len(yields)
        ns_params, ns_rss = fit_nelson_siegel(maturities, yields)
        sv_params, sv_rss = fit_svensson(maturities, yields)
        if make_plots:
            plot_fit(date, maturities, yields, ns_params, sv_params)

        rows.append({
            "date": date,
            "n": n,
            "ns_b0": ns_params[0],
            "ns_b1": ns_params[1],
            "ns_b2": ns_params[2],
            "ns_tau1": ns_params[3],
            "ns_rss": ns_rss,
            "ns_rmse_bp": rmse_bp(ns_rss, n),
            "sv_b0": sv_params[0],
            "sv_b1": sv_params[1],
            "sv_b2": sv_params[2],
            "sv_b3": sv_params[3],
            "sv_tau1": sv_params[4],
            "sv_tau2": sv_params[5],
            "sv_rss": sv_rss,
            "sv_rmse_bp": rmse_bp(sv_rss, n),
        })
    return pd.DataFrame(rows).set_index("date")


def check_fits(panel, results):
    #b0 should be close to the long yield, b0 + b1 to the short yield,
    #and Svensson should never fit worse than NS because it nests it
    for date, row in results.iterrows():
        print("Date:", date)
        print("  1M yield:", panel.loc[date, 1 / 12], "NS b0 + b1:", round(row["ns_b0"] + row["ns_b1"], 2),
              "Svensson b0 + b1:", round(row["sv_b0"] + row["sv_b1"], 2))
        print("  30Y yield:", panel.loc[date, 30.0], "NS b0:", round(row["ns_b0"], 2),
              "Svensson b0:", round(row["sv_b0"], 2))
        print("  NS RMSE:", round(row["ns_rmse_bp"], 1), "Svensson RMSE:", round(row["sv_rmse_bp"], 1),
              "Svensson at least as good:", row["sv_rss"] <= row["ns_rss"])


def plot_all_fits(panel, results):
    #Same as plot_fit but all dates in one figure, for the report
    fig, axes = plt.subplots(2, 5, figsize=(14, 5.5), sharex=True)
    maturities = panel.columns.values
    grid = np.geomspace(1 / 12, 30, 400)

    for ax, (date, row) in zip(axes.flat, results.iterrows()):
        ns_params = row[["ns_b0", "ns_b1", "ns_b2", "ns_tau1"]].values
        sv_params = row[["sv_b0", "sv_b1", "sv_b2", "sv_b3", "sv_tau1", "sv_tau2"]].values
        ax.plot(grid, nelson_siegel(grid, *ns_params), color="#2a5d8f", linewidth=1.5, label="Nelson-Siegel")
        ax.plot(grid, svensson(grid, *sv_params), color="#d9822b", linewidth=1.5, label="Svensson")
        ax.plot(maturities, panel.loc[date].values, "o", color="black", markersize=4, label="observed")
        ax.set_title(f"{date}\n{SELECTED_DATES[date]}", fontsize=9)
        set_maturity_axis(ax)

    for ax in axes[:, 0]:
        ax.set_ylabel("yield (%)")
    for ax in axes[1, :]:
        ax.set_xlabel("maturity")
    axes[0, 0].legend(frameon=False, fontsize=8)

    fig.tight_layout()
    fig.savefig(FIGURE_DIR / "fit_all_dates.png", dpi=150)
    fig.savefig(FIGURE_DIR / "fit_all_dates.pdf")
    plt.close(fig)
