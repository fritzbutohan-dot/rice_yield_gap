
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from src.analyse import (
    compute_annual_trend,
    run_balanced_panel_sensitivity,
    summarise_provinces,
)

FIGURES_DIR = (
    Path(__file__).resolve().parents[1]
    / "reports"
    / "figures"
)

sns.set_theme(style="whitegrid", context="notebook")


def plot_yield_trends(
    df_yield: pd.DataFrame,
    output_dir: Path = FIGURES_DIR,
) -> Path:
    """
    Plot annual mean palay yield by ecosystem with
    interquartile spread (Figure 1).
    """
    summary = (
        df_yield.dropna(subset=["yield_mt_ha"])
        .groupby(["year", "ecosystem"], as_index=False)
        .agg(
            mean_yield=("yield_mt_ha", "mean"),
            q25=("yield_mt_ha", lambda s: s.quantile(0.25)),
            q75=("yield_mt_ha", lambda s: s.quantile(0.75)),
        )
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))

    palette = {
        "Irrigated": "#1b7837",
        "Rainfed": "#a6dba0",
    }

    for ecosystem in ["Irrigated", "Rainfed"]:
        subset = summary[
            summary["ecosystem"] == ecosystem
        ].sort_values("year")

        color = palette.get(ecosystem, "#333333")

        ax.plot(
            subset["year"],
            subset["mean_yield"],
            marker="o",
            linewidth=2.2,
            color=color,
            label=f"{ecosystem} Mean Yield",
        )

        ax.fill_between(
            subset["year"],
            subset["q25"],
            subset["q75"],
            color=color,
            alpha=0.18,
        )

    ax.set_title(
        "Palay Yield Trends by Ecosystem Across "
        "Philippine Reporting Units (2016–2025)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )

    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Palay Yield (MT/ha)", fontsize=11)
    ax.set_xticks(sorted(df_yield["year"].unique()))
    ax.legend(frameon=True, fontsize=10)
    ax.grid(True, linestyle=":", alpha=0.5)

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    out_path = output_dir / "01_yield_trends_by_ecosystem.png"

    fig.savefig(
        out_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    return out_path


def plot_top15_yield_gaps(
    df_gaps: pd.DataFrame,
    output_dir: Path = FIGURES_DIR,
) -> Path:
    """
    Plot the 15 reporting units with the largest
    mean irrigated-versus-rainfed yield gaps (Figure 2).
    """
    reporting_unit_summary = (
        summarise_provinces(df_gaps)
        .head(15)
        .sort_values("mean_yield_gap")
    )

    fig, ax = plt.subplots(figsize=(10, 6.5))

    bars = ax.barh(
        reporting_unit_summary["province"],
        reporting_unit_summary["mean_yield_gap"],
        color="#2166ac",
        edgecolor="none",
    )

    ax.axvline(0, color="black", linewidth=0.9)

    for bar in bars:
        width = bar.get_width()

        ax.text(
            width + 0.04,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.2f}",
            va="center",
            ha="left",
            fontsize=9,
        )

    ax.set_title(
        "Top 15 Reporting Units by Mean Palay Yield Gap "
        "(2016–2025)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )

    ax.set_xlabel(
        "Mean Irrigated–Rainfed Yield Gap (MT/ha)",
        fontsize=11,
    )

    ax.set_ylabel("Provincial Reporting Unit", fontsize=11)

    ax.set_xlim(
        0,
        reporting_unit_summary["mean_yield_gap"].max() + 0.45,
    )

    ax.grid(True, axis="x", linestyle=":", alpha=0.5)

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    # Keep the original filename for compatibility.
    out_path = output_dir / "02_top15_provincial_yield_gaps.png"

    fig.savefig(
        out_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    return out_path


def plot_yield_distribution(
    df_yield: pd.DataFrame,
    output_dir: Path = FIGURES_DIR,
) -> Path:
    """
    Plot the distribution of yields by ecosystem
    across all reporting-unit-year observations (Figure 3).
    """
    valid = df_yield.dropna(subset=["yield_mt_ha"])

    fig, ax = plt.subplots(figsize=(9, 5.5))

    sns.boxplot(
        data=valid,
        x="ecosystem",
        y="yield_mt_ha",
        order=["Irrigated", "Rainfed"],
        hue="ecosystem",
        palette={
            "Irrigated": "#1b7837",
            "Rainfed": "#a6dba0",
        },
        legend=False,
        width=0.45,
        ax=ax,
    )

    ax.set_title(
        "Distribution of Palay Yields Across "
        "Reporting Units by Ecosystem (2016–2025)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )

    ax.set_xlabel("Ecosystem", fontsize=11)
    ax.set_ylabel("Palay Yield (MT/ha)", fontsize=11)

    ax.grid(
        True,
        axis="y",
        linestyle=":",
        alpha=0.5,
    )

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    out_path = output_dir / "03_yield_distribution_by_ecosystem.png"

    fig.savefig(
        out_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    return out_path


def plot_panel_comparison(
    df_gaps: pd.DataFrame,
    output_dir: Path = FIGURES_DIR,
) -> Path:
    """
    Compare Main Panel and Balanced Panel annual
    yield-gap trends (Figure 4).
    """
    annual_main, main_trend = compute_annual_trend(df_gaps)

    balanced_results = run_balanced_panel_sensitivity(
        df_gaps
    )

    annual_balanced = balanced_results["balanced_annual"]
    balanced_trend = balanced_results["balanced_trend"]

    n_balanced = len(
        balanced_results["balanced_provinces"]
    )

    fig, ax = plt.subplots(figsize=(10, 5.5))

    ax.plot(
        annual_main["year"],
        annual_main["mean_yield_gap"],
        marker="o",
        linewidth=2.2,
        color="#1b7837",
        label=(
            "Main Panel "
            "(75–80 reporting units/year | "
            f"slope: {main_trend['slope_mt_ha_per_year']:+.4f} "
            "MT/ha/year)"
        ),
    )

    ax.plot(
        annual_balanced["year"],
        annual_balanced["mean_yield_gap"],
        marker="s",
        linewidth=2.2,
        linestyle="--",
        color="#762a83",
        label=(
            f"Balanced Panel ({n_balanced} reporting units, "
            "all years | "
            f"slope: {balanced_trend['slope_mt_ha_per_year']:+.4f} "
            "MT/ha/year)"
        ),
    )

    ax.axhline(
        0,
        color="black",
        linewidth=0.9,
        alpha=0.6,
    )

    ax.set_title(
        "Main Panel vs. Balanced Panel Annual "
        "Palay Yield Gap (2016–2025)",
        fontsize=13,
        fontweight="bold",
        pad=12,
    )

    ax.set_xlabel("Year", fontsize=11)

    ax.set_ylabel(
        "Mean Irrigated–Rainfed Yield Gap (MT/ha)",
        fontsize=11,
    )

    ax.set_xticks(range(2016, 2026))

    ax.set_ylim(
        0,
        max(
            annual_main["mean_yield_gap"].max(),
            annual_balanced["mean_yield_gap"].max(),
        ) + 0.35,
    )

    ax.grid(
        True,
        linestyle=":",
        alpha=0.45,
    )

    ax.legend(
        frameon=True,
        fontsize=9.5,
        loc="upper right",
    )

    fig.tight_layout()

    output_dir.mkdir(parents=True, exist_ok=True)

    out_path = output_dir / "04_panel_comparison.png"

    fig.savefig(
        out_path,
        dpi=300,
        bbox_inches="tight",
    )

    plt.close(fig)

    return out_path


def generate_all_figures(
    df_yield: pd.DataFrame,
    df_gaps: pd.DataFrame,
    output_dir: Path = FIGURES_DIR,
) -> list[Path]:
    """Generate all four report figures at 300 DPI."""
    return [
        plot_yield_trends(df_yield, output_dir),
        plot_top15_yield_gaps(df_gaps, output_dir),
        plot_yield_distribution(df_yield, output_dir),
        plot_panel_comparison(df_gaps, output_dir),
    ]
