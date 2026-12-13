"""Generate publication-grade EDA figures from cleaned hotel booking data."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

from src.data_cleaning import DEFAULT_CLEAN_PATH, MONTH_ORDER, REPO_ROOT, run_cleaning_pipeline

DEFAULT_FIGURES_DIR = REPO_ROOT / "reports" / "figures"

# Colorblind-safe executive palette
CITY_COLOR = "#1B4965"
RESORT_COLOR = "#E07A5F"
ACCENT_GOOD = "#2A9D8F"
ACCENT_RISK = "#C1121F"
NEUTRAL_GRAY = "#5C677D"


def _apply_clean_style() -> None:
    plt.rcParams.update({
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "axes.edgecolor": "#D0D7DE",
        "axes.grid": True,
        "grid.color": "#EAECEF",
        "grid.linestyle": "--",
        "grid.linewidth": 0.7,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "figure.titlesize": 14,
        "figure.titleweight": "bold",
    })


def plot_seasonality_demand_and_adr(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot year-normalized monthly demand and ADR by hotel in Jan-Dec order."""
    ym = (
        df.groupby(["hotel", "arrival_date_year", "arrival_month_num", "arrival_date_month"])
        .agg(bookings=("is_canceled", "count"), adr=("adr", "mean"))
        .reset_index()
    )
    monthly = (
        ym.groupby(["hotel", "arrival_month_num", "arrival_date_month"])
        .agg(avg_bookings=("bookings", "mean"), avg_adr=("adr", "mean"))
        .reset_index()
        .sort_values(["hotel", "arrival_month_num"])
    )
    months_short = [m[:3] for m in MONTH_ORDER]
    x = np.arange(1, 13)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), dpi=180)

    for hotel, color in [("City Hotel", CITY_COLOR), ("Resort Hotel", RESORT_COLOR)]:
        sub = monthly[monthly["hotel"] == hotel]
        axes[0].plot(x, sub["avg_bookings"], marker="o", linewidth=2.4, color=color, label=hotel)
        axes[1].plot(x, sub["avg_adr"], marker="s", linewidth=2.4, color=color, label=hotel)

    axes[0].set_title("Normalized Monthly Booking Demand (Avg per Observed Year)")
    axes[0].set_xticks(x)
    axes[0].set_xticklabels(months_short)
    axes[0].set_ylabel("Avg Monthly Bookings")
    axes[0].yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    axes[0].set_ylim(950, 4650)
    axes[0].legend(frameon=False, loc="upper right")
    axes[0].annotate(
        "City peak: May (4,111/mo)",
        xy=(5, 4110.5),
        xytext=(5.5, 4380),
        arrowprops={"arrowstyle": "->", "color": CITY_COLOR, "lw": 1.2},
        fontsize=9,
        color=CITY_COLOR,
        fontweight="bold",
    )

    axes[1].set_title("Average Daily Rate (ADR) Seasonality (EUR)")
    axes[1].set_xticks(x)
    axes[1].set_xticklabels(months_short)
    axes[1].set_ylabel("Average Daily Rate (EUR)")
    axes[1].set_ylim(40, 202)
    axes[1].yaxis.set_major_formatter(mticker.StrMethodFormatter("€{x:,.0f}"))
    axes[1].legend(frameon=False, loc="upper right")
    axes[1].annotate(
        "Resort Aug peak: €184.6",
        xy=(8, 184.62),
        xytext=(3.2, 184),
        arrowprops={"arrowstyle": "->", "color": RESORT_COLOR, "lw": 1.2},
        fontsize=9,
        color=RESORT_COLOR,
        fontweight="bold",
    )

    fig.suptitle("Seasonality Audit: Spring/Autumn Drives City Volume While Summer Drives Resort Pricing", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "01_seasonality_demand_and_adr.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_market_segment_revenue_vs_risk(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot realized vs lost revenue and true cancellation rates by market segment."""
    seg = (
        df[df["market_segment"] != "Undefined"]
        .groupby("market_segment")
        .agg(
            bookings=("is_canceled", "count"),
            cancel_rate=("is_canceled", "mean"),
            realized_rev=("realized_revenue", "sum"),
            lost_rev=("revenue_lost_to_cancellation", "sum"),
        )
        .sort_values("realized_rev", ascending=True)
    )
    seg["cancel_pct"] = seg["cancel_rate"] * 100
    overall_cancel = df["is_canceled"].mean() * 100

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.4), dpi=180)
    y = np.arange(len(seg))
    height = 0.36

    axes[0].barh(y + height / 2, seg["realized_rev"] / 1e6, height=height, color=ACCENT_GOOD, label="Realized Revenue")
    axes[0].barh(y - height / 2, seg["lost_rev"] / 1e6, height=height, color=ACCENT_RISK, alpha=0.85, label="Lost to Cancellations")
    axes[0].set_yticks(y)
    axes[0].set_yticklabels(seg.index)
    axes[0].set_xlabel("Revenue (Million EUR)")
    axes[0].set_title("Realized vs. Lost Revenue by Market Segment")
    axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("€{x:.1f}M"))
    axes[0].legend(frameon=False, loc="lower right")
    for idx, (real_v, lost_v) in enumerate(zip(seg["realized_rev"] / 1e6, seg["lost_rev"] / 1e6)):
        if real_v >= 0.4:
            axes[0].text(real_v + 0.2, idx + height / 2, f"€{real_v:.1f}M", va="center", fontsize=8.5)
        if lost_v >= 0.4:
            axes[0].text(lost_v + 0.2, idx - height / 2, f"€{lost_v:.1f}M", va="center", fontsize=8.5, color=ACCENT_RISK)

    seg_rate = seg.sort_values("cancel_pct", ascending=True)
    colors = [ACCENT_RISK if v > overall_cancel else ACCENT_GOOD for v in seg_rate["cancel_pct"]]
    axes[1].barh(seg_rate.index, seg_rate["cancel_pct"], color=colors, height=0.6)
    axes[1].axvline(overall_cancel, color=NEUTRAL_GRAY, linestyle="--", linewidth=1.3, label=f"Portfolio Avg ({overall_cancel:.1f}%)")
    axes[1].set_xlim(0, 72)
    axes[1].set_xlabel("Cancellation Rate (%)")
    axes[1].set_title("True Cancellation Rate by Market Segment")
    axes[1].legend(frameon=False, loc="lower right")
    for idx, (val, cnt) in enumerate(zip(seg_rate["cancel_pct"], seg_rate["bookings"])):
        axes[1].text(val + 1.0, idx, f"{val:.1f}% (n={cnt:,})", va="center", fontsize=8.5)

    fig.suptitle("Channel Economics: Direct Delivers 15.4% Cancellation vs. 61.1% in Groups & €10.2M Lost in Online TA", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "02_market_segment_revenue_vs_risk.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_cancellation_drivers(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot cancellation rate across lead time buckets and special requests."""
    bucket_order = ["0-7d", "8-30d", "31-90d", "91-180d", "181+d"]
    lead_agg = (
        df.groupby("lead_time_bucket")
        .agg(bookings=("is_canceled", "count"), cancel_rate=("is_canceled", "mean"))
        .reindex(bucket_order)
    )
    req_agg = (
        df.groupby("total_of_special_requests")
        .agg(bookings=("is_canceled", "count"), cancel_rate=("is_canceled", "mean"))
    )

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.0), dpi=180)

    lead_colors = ["#2A9D8F", "#6AB04C", "#E9C46A", "#F4A261", "#C1121F"]
    bars1 = axes[0].bar(lead_agg.index, lead_agg["cancel_rate"] * 100, color=lead_colors, width=0.6)
    axes[0].set_ylim(0, 68)
    axes[0].set_xlabel("Booking Lead Time Window")
    axes[0].set_ylabel("Cancellation Rate (%)")
    axes[0].set_title("Cancellation Risk Surges 5.9x Beyond 180-Day Lead Time")
    for bar, (_, row) in zip(bars1, lead_agg.iterrows()):
        h = bar.get_height()
        axes[0].text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%\n(n={int(row['bookings']):,})", ha="center", va="bottom", fontsize=8.5)

    bars2 = axes[1].bar(req_agg.index.astype(str), req_agg["cancel_rate"] * 100, color=CITY_COLOR, width=0.6)
    axes[1].set_ylim(0, 58)
    axes[1].set_xlabel("Number of Special Requests")
    axes[1].set_ylabel("Cancellation Rate (%)")
    axes[1].set_title("Guest Engagement Signal: Special Requests Halve Cancellation Risk")
    for bar, (_, row) in zip(bars2, req_agg.iterrows()):
        h = bar.get_height()
        axes[1].text(bar.get_x() + bar.get_width() / 2, h + 1.2, f"{h:.1f}%\n(n={int(row['bookings']):,})", ha="center", va="bottom", fontsize=8.5)

    fig.suptitle("Primary Operational Drivers of Booking Cancellations", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "03_cancellation_drivers_lead_time_and_requests.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_top_countries_performance(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot top 10 source countries by realized revenue, repeat guests, and cancel rate."""
    top = (
        df.groupby("country")
        .agg(
            bookings=("is_canceled", "count"),
            repeated=("is_repeated_guest", "sum"),
            cancel_rate=("is_canceled", "mean"),
            realized_rev=("realized_revenue", "sum"),
        )
        .sort_values("bookings", ascending=False)
        .head(10)
        .iloc[::-1]
    )

    fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), dpi=180)

    axes[0].barh(top.index, top["realized_rev"] / 1e6, color=CITY_COLOR, height=0.62)
    axes[0].set_xlabel("Realized Revenue (Million EUR)")
    axes[0].set_title("Top 10 Markets: Realized Revenue & Repeated Guests")
    axes[0].xaxis.set_major_formatter(mticker.StrMethodFormatter("€{x:.1f}M"))
    axes[0].set_xlim(0, 7.6)
    for idx, (_, row) in enumerate(top.iterrows()):
        rev_m = row["realized_rev"] / 1e6
        axes[0].text(rev_m + 0.08, idx, f"€{rev_m:.2f}M | {int(row['repeated']):,} repeat", va="center", fontsize=8.5)

    cancel_pct = top["cancel_rate"] * 100
    bar_colors = [ACCENT_RISK if c == "PRT" else ACCENT_GOOD for c in top.index]
    axes[1].barh(top.index, cancel_pct, color=bar_colors, height=0.62)
    axes[1].set_xlabel("Cancellation Rate (%)")
    axes[1].set_title("Cancellation Rate & Booking Volume (Top 10 Countries)")
    axes[1].set_xlim(0, 70)
    for idx, (_, row) in enumerate(top.iterrows()):
        axes[1].text(row["cancel_rate"] * 100 + 1.0, idx, f"{row['cancel_rate']*100:.1f}% (n={int(row['bookings']):,})", va="center", fontsize=8.5)

    fig.suptitle("Geographic Performance: Domestic Portugal Drives 40.7% of Volume at 56.7% Cancellation Rate", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "04_top_countries_performance.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def plot_stay_patterns(df: pd.DataFrame, out_dir: Path) -> Path:
    """Plot average weeknights vs weekend nights by hotel and guest segment."""
    seg_order = ["Couple", "Solo", "Family", "Group/Other"]
    stay = (
        df.groupby(["hotel", "guest_segment"])
        .agg(
            avg_week=("stays_in_week_nights", "mean"),
            avg_weekend=("stays_in_weekend_nights", "mean"),
        )
        .reset_index()
    )

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8), dpi=180, sharey=True)
    for ax, hotel in zip(axes, ["City Hotel", "Resort Hotel"]):
        sub = stay[stay["hotel"] == hotel].set_index("guest_segment").reindex(seg_order)
        x = np.arange(len(seg_order))
        ax.bar(x, sub["avg_week"], label="Avg Weeknights", color=CITY_COLOR, width=0.55)
        ax.bar(x, sub["avg_weekend"], bottom=sub["avg_week"], label="Avg Weekend Nights", color=RESORT_COLOR, width=0.55)
        ax.set_xticks(x)
        ax.set_xticklabels(seg_order)
        ax.set_title(f"{hotel}: Avg Length of Stay Breakdown")
        ax.set_ylabel("Average Nights per Booking")
        ax.set_ylim(0, 5.8)
        ax.legend(frameon=False, loc="upper left")
        for idx, (_, row) in enumerate(sub.iterrows()):
            total = row["avg_week"] + row["avg_weekend"]
            ax.text(idx, total + 0.12, f"{total:.2f}n", ha="center", fontsize=9, fontweight="bold")

    fig.suptitle("Length of Stay Patterns: Resort Guests Stay 45% Longer Across All Segments", y=1.02)
    plt.tight_layout()
    out_path = out_dir / "05_stay_patterns_weekday_vs_weekend.png"
    fig.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    return out_path


def generate_all_figures(
    clean_csv_path: Path = DEFAULT_CLEAN_PATH,
    out_dir: Path = DEFAULT_FIGURES_DIR,
) -> list[Path]:
    """Load cleaned data and export all analytical PNG figures."""
    if not clean_csv_path.exists():
        run_cleaning_pipeline(output_path=clean_csv_path)

    df = pd.read_csv(clean_csv_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    _apply_clean_style()

    return [
        plot_seasonality_demand_and_adr(df, out_dir),
        plot_market_segment_revenue_vs_risk(df, out_dir),
        plot_cancellation_drivers(df, out_dir),
        plot_top_countries_performance(df, out_dir),
        plot_stay_patterns(df, out_dir),
    ]


if __name__ == "__main__":
    paths = generate_all_figures()
    for p in paths:
        print(f"Generated: {p}")
