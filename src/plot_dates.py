#Plot the observed yield curve on each selected date, to check the shapes
#before fitting anything.
import matplotlib.pyplot as plt

from settings import FIGURE_DIR, SELECTED_DATES, MATURITY_LABELS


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
