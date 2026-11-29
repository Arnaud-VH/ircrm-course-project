#Plots of the observed data, made before fitting anything: the yield curve on
#each selected date and how far the 20Y yield sticks out over time.
import pandas as pd
import matplotlib.pyplot as plt

from settings import FIGURE_DIR, SELECTED_DATES, MATURITY_LABELS, NEW_20Y_AUCTION


def set_maturity_axis(ax):
    #Log scale so the short end, where most bends happen, is visible
    ax.set_xscale("log")
    ax.set_xticks([1 / 12, 0.5, 2, 10, 30])
    ax.set_xticklabels(["1M", "6M", "2Y", "10Y", "30Y"])
    ax.minorticks_off()
    ax.grid(alpha=0.3, linewidth=0.5)


def plot_selected_dates(panel):
    fig, axes = plt.subplots(2, 5, figsize=(14, 5.5), sharex=True)
    maturities = panel.columns.values

    for ax, (date, shape) in zip(axes.flat, SELECTED_DATES.items()):
        yields = panel.loc[date].values
        ax.plot(maturities, yields, color="#2a5d8f", linewidth=1.5, marker="o", markersize=4)
        ax.set_title(f"{date}\n{shape}", fontsize=9)
        set_maturity_axis(ax)

    for ax in axes[:, 0]:
        ax.set_ylabel("yield (%)")
    for ax in axes[1, :]:
        ax.set_xlabel("maturity")

    fig.tight_layout()
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / "selected_dates.png", dpi=150)
    fig.savefig(FIGURE_DIR / "selected_dates.pdf")
    plt.close(fig)

    #Print the yields too, so the plot can be checked against the numbers
    table = panel.loc[list(SELECTED_DATES)]
    table.columns = MATURITY_LABELS
    print(table.to_string())


def plot_20y_kink(panel):
    #How far the 20Y yield is above the average of its neighbours, in basis points
    kink = (panel[20.0] - (panel[10.0] + panel[30.0]) / 2) * 100
    auction = pd.Timestamp(NEW_20Y_AUCTION)

    fig, ax = plt.subplots(figsize=(6.5, 3))
    ax.plot(kink.index, kink.values, color="#2a5d8f", linewidth=1)
    ax.axhline(0, color="grey", linewidth=0.8)
    ax.axvline(auction, color="black", linewidth=0.8, linestyle="--")
    ax.annotate("first new 20Y auction", (auction, kink.max()), xytext=(-5, 0),
                textcoords="offset points", ha="right", va="top", fontsize=9)
    ax.set_ylabel("20Y minus 10Y/30Y average (bp)")
    ax.yaxis.label.set_size(9)
    ax.grid(alpha=0.3, linewidth=0.5)

    fig.tight_layout()
    FIGURE_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURE_DIR / "kink_20y.png", dpi=150)
    fig.savefig(FIGURE_DIR / "kink_20y.pdf")
    plt.close(fig)

    print("Average 20Y kink in bp before the auction:", round(kink[kink.index < auction].mean(), 1))
    print("Average 20Y kink in bp from the auction on:", round(kink[kink.index >= auction].mean(), 1))
