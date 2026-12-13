"""Render a corrected executive dashboard (PNG) from the cleaned dataset.

The original Power BI screenshot (powerbi/Hotels_Demand_Analysis.png) contains metric
defects documented in powerbi/POWERBI_AUDIT_AND_FIX_GUIDE.md. Power BI Desktop is
needed to edit the .pbix itself, so this module reproduces the same dashboard layout
with the corrected metric definitions, computed from the validated data:

- Cancellation *rate* (not count) by month, in calendar order
- Cancellation *rate* by market segment (not share of cancellations)
- Actual repeated guests by country (not total bookings)
- Average weeknights vs. weekend nights per booking, in calendar order
- Realized vs. lost revenue by hotel (replaces the undefined "Room Demand Stability" pie)
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data_cleaning import DEFAULT_CLEAN_PATH, MONTH_ORDER, REPO_ROOT, run_cleaning_pipeline

DEFAULT_DASHBOARD_PATH = REPO_ROOT / "reports" / "figures" / "00_executive_dashboard.png"

DARK_GREEN = "#0B3D2E"
MID_GREEN = "#2E7D32"
LIGHT_GREEN = "#8BC34A"
RISK_RED = "#C1121F"
GRAY = "#5C677D"


def _kpi_card(ax: plt.Axes, value: str, label: str) -> None:
    """Draw a single KPI card."""
    ax.axis("off")
    ax.add_patch(plt.Rectangle((0, 0), 1, 1, transform=ax.transAxes,
                               facecolor="white", edgecolor="#D0D7DE", linewidth=1.2))
    ax.text(0.5, 0.58, value, ha="center", va="center", fontsize=20,
            fontweight="bold", color=DARK_GREEN, transform=ax.transAxes)
    ax.text(0.5, 0.22, label, ha="center", va="center", fontsize=9,
            color=GRAY, transform=ax.transAxes)


def render_dashboard(
    clean_csv_path: Path = DEFAULT_CLEAN_PATH,
    out_path: Path = DEFAULT_DASHBOARD_PATH,
) -> Path:
    """Compute corrected dashboard metrics and save the dashboard PNG."""
    if not clean_csv_path.exists():
        run_cleaning_pipeline(output_path=clean_csv_path)
    df = pd.read_csv(clean_csv_path)

    total = len(df)
    cancel_rate = df["is_canceled"].mean() * 100
    adr = df["adr"].mean()
    realized_m = df["realized_revenue"].sum() / 1e6
    lost_m = df["revenue_lost_to_cancellation"].sum() / 1e6
    repeat_rate = df["is_repeated_guest"].mean() * 100

    fig = plt.figure(figsize=(16, 9.6), dpi=150, facecolor="#F4F6F4")
    grid = fig.add_gridspec(3, 6, height_ratios=[0.5, 1.6, 1.6], hspace=0.42, wspace=0.85,
                            left=0.045, right=0.98, top=0.87, bottom=0.06)
    fig.suptitle("Hotel Booking Demand Analysis — Executive Dashboard", x=0.04, ha="left",
                 fontsize=18, fontweight="bold", color=DARK_GREEN)
    fig.text(0.04, 0.915,
             f"City Hotel & Resort Hotel  |  Arrivals Jul 2015 – Aug 2017  |  "
             f"{total:,} validated bookings (182 invalid rows removed)",
             fontsize=10, color=GRAY)

    # Row 1: KPI cards
    cards = [
        (f"{total/1000:.1f}K", "Total Bookings"),
        (f"{cancel_rate:.1f}%", "Cancellation Rate"),
        (f"€{adr:.2f}", "Average Daily Rate"),
        (f"€{realized_m:.2f}M", "Realized Revenue"),
        (f"€{lost_m:.2f}M", "Gross Revenue at Risk"),
        (f"{repeat_rate:.2f}%", "Repeat Guest Rate"),
    ]
    for i, (val, label) in enumerate(cards):
        _kpi_card(fig.add_subplot(grid[0, i]), val, label)

    # Row 2, left: cancellation RATE by month (calendar order, by hotel)
    ax1 = fig.add_subplot(grid[1, 0:3])
    monthly = (df.groupby(["arrival_month_num", "hotel"])["is_canceled"].mean() * 100).unstack()
    x = np.arange(1, 13)
    ax1.plot(x, monthly["City Hotel"], marker="o", color=DARK_GREEN, lw=2.2, label="City Hotel")
    ax1.plot(x, monthly["Resort Hotel"], marker="s", color=LIGHT_GREEN, lw=2.2, label="Resort Hotel")
    ax1.set_xticks(x)
    ax1.set_xticklabels([m[:3] for m in MONTH_ORDER])
    ax1.set_ylabel("Cancellation Rate (%)")
    ax1.set_ylim(0, 55)
    ax1.set_title("Cancellation Rate by Arrival Month", fontweight="bold", loc="left")
    ax1.legend(frameon=False, loc="lower left", ncol=2)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)

    # Row 2, right: cancellation RATE by market segment
    ax2 = fig.add_subplot(grid[1, 3:6])
    seg = (df[df["market_segment"] != "Undefined"]
           .groupby("market_segment")["is_canceled"].agg(["mean", "count"])
           .sort_values("mean"))
    colors = [RISK_RED if v * 100 > cancel_rate else MID_GREEN for v in seg["mean"]]
    ax2.barh(seg.index, seg["mean"] * 100, color=colors, height=0.6)
    ax2.axvline(cancel_rate, color=GRAY, ls="--", lw=1.2, label=f"Portfolio avg {cancel_rate:.1f}%")
    for i, (rate, n) in enumerate(zip(seg["mean"] * 100, seg["count"])):
        ax2.text(rate + 0.8, i, f"{rate:.1f}% (n={n:,})", va="center", fontsize=8.5)
    ax2.set_xlim(0, 75)
    ax2.set_xlabel("Cancellation Rate (%)")
    ax2.set_title("Cancellation Rate by Market Segment", fontweight="bold", loc="left")
    ax2.legend(frameon=False, loc="lower right")

    # Row 3, left: weeknights vs weekend nights (calendar order)
    ax3 = fig.add_subplot(grid[2, 0:2])
    stays = df.groupby("arrival_month_num")[["stays_in_week_nights", "stays_in_weekend_nights"]].mean()
    ax3.plot(x, stays["stays_in_week_nights"], marker="o", color=DARK_GREEN, lw=2, label="Weeknights")
    ax3.plot(x, stays["stays_in_weekend_nights"], marker="o", color=LIGHT_GREEN, lw=2, label="Weekend nights")
    ax3.set_xticks(x)
    ax3.set_xticklabels([m[0] for m in MONTH_ORDER])
    ax3.set_ylabel("Avg nights per booking")
    ax3.set_ylim(0, 3.6)
    ax3.set_title("Avg Weeknights vs. Weekend Nights", fontweight="bold", loc="left")
    ax3.legend(frameon=False, fontsize=8.5, loc="upper left")
    ax3.grid(axis="y", linestyle="--", alpha=0.4)

    # Row 3, middle: actual repeated guests by country
    ax4 = fig.add_subplot(grid[2, 2:4])
    rep = df.groupby("country")["is_repeated_guest"].sum().sort_values(ascending=False).head(5)
    bars = ax4.bar(rep.index, rep.values, color=[DARK_GREEN] + [MID_GREEN] * 4, width=0.6)
    for b in bars:
        ax4.text(b.get_x() + b.get_width() / 2, b.get_height() + 40, f"{int(b.get_height()):,}",
                 ha="center", fontsize=9)
    ax4.set_ylim(0, rep.max() * 1.18)
    ax4.set_ylabel("Repeated guests")
    ax4.set_title("Repeated Guests by Country (Top 5)", fontweight="bold", loc="left")

    # Row 3, right: realized vs lost revenue by hotel
    ax5 = fig.add_subplot(grid[2, 4:6])
    rev = df.groupby("hotel")[["realized_revenue", "revenue_lost_to_cancellation"]].sum() / 1e6
    idx = np.arange(len(rev))
    ax5.bar(idx - 0.18, rev["realized_revenue"], width=0.36, color=MID_GREEN, label="Realized")
    ax5.bar(idx + 0.18, rev["revenue_lost_to_cancellation"], width=0.36, color=RISK_RED, label="Lost to cancellations")
    for i, (r, l) in enumerate(zip(rev["realized_revenue"], rev["revenue_lost_to_cancellation"])):
        ax5.text(i - 0.18, r + 0.25, f"€{r:.1f}M", ha="center", fontsize=8.5)
        ax5.text(i + 0.18, l + 0.25, f"€{l:.1f}M", ha="center", fontsize=8.5, color=RISK_RED)
    ax5.set_xticks(idx)
    ax5.set_xticklabels(rev.index)
    ax5.set_ylim(0, rev.values.max() * 1.22)
    ax5.set_ylabel("Million EUR")
    ax5.set_title("Realized vs. Lost Revenue by Hotel", fontweight="bold", loc="left")
    ax5.legend(frameon=False, fontsize=8.5, loc="upper right")

    for ax in (ax1, ax2, ax3, ax4, ax5):
        ax.set_facecolor("white")
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, facecolor=fig.get_facecolor())
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    print(f"Dashboard saved to: {render_dashboard()}")
