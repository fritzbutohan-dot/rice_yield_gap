from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.analyse import run_analysis

PROCESSED_DIR = Path(__file__).resolve().parents[1] / "data" / "processed"
YIELD_PANEL_FILE = PROCESSED_DIR / "palay_yield_panel.csv"
YIELD_GAP_FILE = PROCESSED_DIR / "palay_yield_gaps.csv"
FIGURES_DIR = Path(__file__).resolve().parents[1] / "reports" / "figures"

PALETTE = {"Irrigated": "#1b7837", "Rainfed": "#d95f02"}


def plot_yield_trends(df_yield: pd.DataFrame, out_dir: Path) -> Path:
    """Plot annual mean yield (MT/ha) with 95% CI bands for Irrigated vs Rainfed Palay."""
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.lineplot(
        data=df_yield,
        x="year",
        y="yield_mt_ha",
        hue="ecosystem",
        palette=PALETTE,
        marker="o",
        linewidth=2.2,
        errorbar=("ci", 95),
        ax=ax,
    )
    ax.set_title("Philippine Provincial Palay Yield Trends by Ecosystem (2016-2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Mean Provincial Yield (MT/ha)", fontsize=11)
    ax.set_xticks(sorted(df_yield["year"].unique()))
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend(title="Ecosystem", frameon=True)

    fig.tight_layout()
    out_path = out_dir / "01_yield_trends_by_ecosystem.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_top_yield_gaps(df_gaps: pd.DataFrame, out_dir: Path, top_n: int = 15) -> Path:
    """Plot horizontal bar chart of the top N provinces by mean irrigated-vs-rainfed yield gap."""
    top_provs = (
        df_gaps.dropna(subset=["yield_gap_mt_ha"])
        .groupby("province", as_index=False)["yield_gap_mt_ha"]
        .mean()
        .sort_values("yield_gap_mt_ha", ascending=False)
        .head(top_n)
    )

    fig, ax = plt.subplots(figsize=(9, 6))
    sns.barplot(
        data=top_provs,
        x="yield_gap_mt_ha",
        y="province",
        color="#2b5c8f",
        ax=ax,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=4, fontsize=9)

    ax.set_title(f"Top {top_n} Provinces by Mean Irrigated-vs-Rainfed Yield Gap (2016-2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Mean Yield Gap: Irrigated minus Rainfed (MT/ha)", fontsize=11)
    ax.set_ylabel("Province", fontsize=11)
    ax.set_xlim(0, top_provs["yield_gap_mt_ha"].max() * 1.15)
    ax.grid(True, axis="x", linestyle="--", alpha=0.4)

    fig.tight_layout()
    out_path = out_dir / "02_top15_provincial_yield_gaps.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def plot_yield_distributions(df_yield: pd.DataFrame, out_dir: Path) -> Path:
    """Plot boxplot and jittered provincial yield distribution across ecosystems."""
    clean = df_yield.dropna(subset=["yield_mt_ha"])

    fig, ax = plt.subplots(figsize=(8, 5))
    sns.boxplot(
        data=clean,
        x="ecosystem",
        y="yield_mt_ha",
        hue="ecosystem",
        palette=PALETTE,
        width=0.45,
        fliersize=0,
        legend=False,
        ax=ax,
    )
    sns.stripplot(
        data=clean,
        x="ecosystem",
        y="yield_mt_ha",
        color="#222222",
        alpha=0.25,
        size=3.5,
        jitter=0.18,
        ax=ax,
    )
    ax.set_title("Distribution of Provincial Palay Yields (2016-2025)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Ecosystem", fontsize=11)
    ax.set_ylabel("Yield (MT/ha)", fontsize=11)
    ax.grid(True, axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    out_path = out_dir / "03_yield_distribution_by_ecosystem.png"
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    return out_path


def generate_all_figures(out_dir: Path = FIGURES_DIR) -> list[Path]:
    """Load analyzed yield data and save all summary figures to reports/figures/."""
    if YIELD_PANEL_FILE.exists() and YIELD_GAP_FILE.exists():
        df_yield = pd.read_csv(YIELD_PANEL_FILE)
        df_gaps = pd.read_csv(YIELD_GAP_FILE)
    else:
        df_yield, df_gaps = run_analysis()

    out_dir.mkdir(parents=True, exist_ok=True)
    return [
        plot_yield_trends(df_yield, out_dir),
        plot_top_yield_gaps(df_gaps, out_dir),
        plot_yield_distributions(df_yield, out_dir),
    ]


if __name__ == "__main__":
    saved_paths = generate_all_figures()
    print("Generated figures:")
    for path in saved_paths:
        print(f"  - {path}")