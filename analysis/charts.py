"""Draw the charts for the README."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

BLUE, INK, MUTED, GRID = "#2a78d6", "#1f2328", "#59636e", "#e4e7eb"


def new_chart(title, height=4.2):
    figure, axes = plt.subplots(figsize=(8, height), dpi=150)
    figure.suptitle(title, x=0.02, ha="left", color=INK, fontsize=13, fontweight="bold")
    axes.spines[["top", "right", "left", "bottom"]].set_visible(False)
    axes.tick_params(length=0, colors=MUTED)
    axes.set_axisbelow(True)
    return figure, axes


def save(figure, path):
    figure.text(0.99, 0.01, "Data: cricsheet.org", ha="right", color=MUTED, fontsize=8)
    figure.tight_layout(rect=(0, 0.03, 1, 1))
    figure.savefig(path)
    plt.close(figure)


def scoring_chart(table, path):
    figure, axes = new_chart("Average first-innings score in the IPL, by season")
    axes.plot(table["season"], table["avg_first_innings"], color=BLUE, linewidth=2,
              marker="o", markersize=6)
    axes.set_ylim(0, table["avg_first_innings"].max() * 1.15)
    axes.set_xticks(table["season"][::2])
    axes.grid(axis="y", color=GRID)
    for row in (table.iloc[0], table.iloc[-1]):
        axes.annotate(f"{row['avg_first_innings']:.0f}", (row["season"], row["avg_first_innings"]),
                      xytext=(0, 9), textcoords="offset points", ha="center", color=INK)
    save(figure, path)


def chasing_chart(table, path):
    figure, axes = new_chart("How often the team batting second won, by ground", height=5.6)
    names = table["venue"].str.split(",").str[0]
    bars = axes.barh(names, table["chasing_won_pct"], color=BLUE, height=0.6)
    axes.bar_label(bars, fmt="%.0f%%", padding=4, color=INK)
    axes.axvline(50, color=MUTED, linewidth=1, linestyle="--", zorder=0)
    axes.text(50, -0.7, " 50%", color=MUTED, fontsize=9, va="bottom")
    axes.invert_yaxis()
    axes.set_xticks([])
    save(figure, path)


def team_chart(table, path):
    figure, axes = new_chart("All-time win percentage (teams with 50+ matches)", height=4.8)
    bars = axes.barh(table["team"], table["win_pct"], color=BLUE, height=0.6)
    axes.bar_label(bars, fmt="%.1f%%", padding=4, color=INK)
    axes.invert_yaxis()
    axes.set_xticks([])
    save(figure, path)
