#!/usr/bin/env python3
"""Render publication-grade editorial charts from derived/results.json.

Reads only ``heat-complaints/derived/results.json`` and writes three 200 DPI
PNGs into ``heat-complaints/charts/``:

- ``ten_winters_trend.png``
- ``persistence_ladder.png``
- ``october_effect_and_temp.png``

Requires ``matplotlib`` (tested on 3.9.4). The core data pipeline remains
Python 3 stdlib-only.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

# Arimove editorial palette
BG_WHITE = "#FFFFFF"
INK_DARK = "#2E241F"
TERRACOTTA = "#B4532A"
TERRACOTTA_SOFT = "#CF7B56"
SLATE_WARM = "#4A5568"
SLATE_BAR = "#768394"
SLATE_COOL = "#64748B"
MUTED_GRAY = "#8C827A"
SUBTITLE_INK = "#5C534C"
GRID_LIGHT = "#EAE5DF"
SPINE_LIGHT = "#CFC8C0"
BAND_TINT = "#F7F1EC"

SOURCE_TEXT = (
    "Source: NYC Open Data (HPD ygpa-z7cr, PLUTO 64uk-42ks) & NOAA NCEI "
    "\u00b7 arimove.com/nyc-heat-complaints"
)

HERE = Path(__file__).resolve().parent
RESULTS_PATH = HERE / "derived" / "results.json"
CHARTS_DIR = HERE / "charts"


def configure_style() -> None:
    """Apply shared editorial typography and clean defaults."""
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
            "axes.facecolor": BG_WHITE,
            "figure.facecolor": BG_WHITE,
            "savefig.facecolor": BG_WHITE,
            "text.color": INK_DARK,
            "axes.labelcolor": INK_DARK,
            "xtick.color": SUBTITLE_INK,
            "ytick.color": SUBTITLE_INK,
            "axes.edgecolor": SPINE_LIGHT,
            "axes.linewidth": 0.8,
            "axes.grid": False,
            "axes.axisbelow": True,
            "figure.dpi": 200,
            "savefig.dpi": 200,
        }
    )


def format_winter_label(start_year: int) -> str:
    return f"{start_year}-{str(start_year + 1)[-2:]}"


def add_header_and_source(
    fig: plt.Figure,
    title: str,
    subtitle: str,
    *,
    left: float = 0.065,
    title_y: float = 0.945,
    subtitle_y: float = 0.892,
    source_y: float = 0.025,
) -> None:
    """Place left-aligned editorial title, subtitle, and muted source line."""
    fig.text(
        left,
        title_y,
        title,
        fontsize=14.8,
        fontweight="bold",
        color=INK_DARK,
        ha="left",
        va="top",
    )
    fig.text(
        left,
        subtitle_y,
        subtitle,
        fontsize=9.8,
        color=SUBTITLE_INK,
        ha="left",
        va="top",
    )
    fig.text(
        left,
        source_y,
        SOURCE_TEXT,
        fontsize=8.0,
        color=MUTED_GRAY,
        ha="left",
        va="bottom",
    )


def render_ten_winters_trend(data: dict, out_path: Path) -> None:
    """Chart 1: 10 winters actual complaints vs. weather-adjusted expected."""
    winters = data["winters"]
    weather_adj = {row["winter"]: row for row in data["weather_adjusted"]}

    xs = list(range(len(winters)))
    labels = [format_winter_label(w["winter"]) for w in winters]
    actuals = [w["complaints"] for w in winters]
    expected = [
        weather_adj[w["winter"]]["expected_at_other_nine_winters_response"]
        for w in winters
    ]

    last_w = winters[-1]
    last_wa = weather_adj[last_w["winter"]]
    last_label = format_winter_label(last_w["winter"])
    first_w = winters[0]
    first_label = format_winter_label(first_w["winter"])

    fig, ax = plt.subplots(figsize=(9.8, 5.4), facecolor=BG_WHITE)
    fig.subplots_adjust(left=0.085, right=0.965, top=0.775, bottom=0.145)

    add_header_and_source(
        fig,
        "NYC Heat & Hot Water Complaints Hit a 10-Winter Record",
        (
            f"Heat-season complaints (Oct-May), {first_label} to {last_label}: "
            f"{last_label} reached {last_w['complaints']:,}, "
            f"{last_wa['ratio']:.2f}x what weather alone predicts"
        ),
        left=0.055,
    )

    # Subtle horizontal grid
    ax.yaxis.grid(True, color=GRID_LIGHT, linewidth=0.85, zorder=0)
    ax.set_axisbelow(True)

    # Bars: prior 9 winters in muted warm slate, 2025-26 in terracotta
    bar_colors = [SLATE_BAR] * (len(winters) - 1) + [TERRACOTTA]
    bars = ax.bar(xs, actuals, width=0.60, color=bar_colors, edgecolor="none", zorder=2)

    # Weather-adjusted expected dashed line with subtle white halo for legibility
    line_halo = [pe.Stroke(linewidth=4.2, foreground=BG_WHITE), pe.Normal()]
    ax.plot(
        xs,
        expected,
        color=INK_DARK,
        linewidth=2.0,
        linestyle=(0, (5, 3)),
        marker="o",
        markersize=5.2,
        markerfacecolor=BG_WHITE,
        markeredgecolor=INK_DARK,
        markeredgewidth=1.6,
        zorder=4,
        path_effects=line_halo,
    )

    # Direct bar value labels: inside bar top when line sits above bar,
    # above bar top when bar exceeds expected line, avoiding any collision.
    for i, (bar, val, exp) in enumerate(zip(bars, actuals, expected)):
        is_last = i == len(winters) - 1
        cx = bar.get_x() + bar.get_width() / 2.0
        if is_last:
            ax.text(
                cx,
                val + 7500,
                f"{val:,}",
                ha="center",
                va="bottom",
                fontsize=9.6,
                fontweight="bold",
                color=TERRACOTTA,
                zorder=5,
            )
        elif exp > val:
            ax.text(
                cx,
                val - 9500,
                f"{round(val / 1000)}k",
                ha="center",
                va="top",
                fontsize=8.6,
                fontweight="medium",
                color=BG_WHITE,
                zorder=5,
            )
        else:
            ax.text(
                cx,
                val + 6500,
                f"{round(val / 1000)}k",
                ha="center",
                va="bottom",
                fontsize=8.6,
                fontweight="medium",
                color=SLATE_WARM,
                zorder=5,
            )

    # Clean callout in open upper space pointing to 2025-26 peak
    callout_text = (
        f"{last_label} record high: {last_w['complaints']:,}\n"
        f"{last_w['per_hdd']:.1f} complaints/HDD "
        f"({last_wa['ratio']:.2f}x the {round(expected[-1] / 1000)}k expected)"
    )
    ax.annotate(
        callout_text,
        xy=(len(winters) - 1 - 0.31, last_w["complaints"] - 6000),
        xytext=(4.95, 348000),
        ha="left",
        va="center",
        fontsize=8.7,
        fontweight="medium",
        color=INK_DARK,
        linespacing=1.35,
        bbox=dict(
            boxstyle="round,pad=0.45",
            facecolor=BAND_TINT,
            edgecolor=TERRACOTTA,
            linewidth=0.9,
        ),
        arrowprops=dict(
            arrowstyle="-|>",
            color=TERRACOTTA,
            lw=1.1,
            connectionstyle="arc3,rad=-0.08",
            shrinkA=4,
            shrinkB=2,
        ),
        zorder=6,
    )

    # Clean direct label on the weather-adjusted line over 2017-18 / 2018-19
    ax.annotate(
        "Expected from weather alone",
        xy=(1.5, (expected[1] + expected[2]) / 2.0 + 3500),
        xytext=(1.5, 306000),
        ha="center",
        va="bottom",
        fontsize=8.5,
        color=INK_DARK,
        arrowprops=dict(
            arrowstyle="-",
            color=MUTED_GRAY,
            lw=0.9,
            shrinkA=2,
            shrinkB=4,
        ),
        zorder=6,
    )

    # Inline top-left legend bar right above plot area
    legend_handles = [
        Patch(facecolor=SLATE_BAR, label="Prior winters (2016-17 to 2024-25)"),
        Patch(facecolor=TERRACOTTA, label=f"Latest winter ({last_label})"),
        Line2D(
            [0],
            [0],
            color=INK_DARK,
            linewidth=1.9,
            linestyle=(0, (5, 3)),
            marker="o",
            markersize=4.8,
            markerfacecolor=BG_WHITE,
            markeredgecolor=INK_DARK,
            markeredgewidth=1.4,
            label="Weather-adjusted expected",
        ),
    ]
    ax.legend(
        handles=legend_handles,
        loc="upper left",
        bbox_to_anchor=(-0.01, 1.105),
        ncol=3,
        frameon=False,
        fontsize=8.5,
        handlelength=1.8,
        columnspacing=1.4,
        handletextpad=0.55,
    )

    # Axes styling
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, fontsize=8.8, color=SUBTITLE_INK)
    # Bold the latest winter tick label
    ax.get_xticklabels()[-1].set_fontweight("bold")
    ax.get_xticklabels()[-1].set_color(TERRACOTTA)

    ax.set_ylim(0, 415000)
    ax.set_yticks([0, 100000, 200000, 300000, 400000])
    ax.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda v, _: "0" if v == 0 else f"{int(v // 1000)}k")
    )
    ax.tick_params(axis="y", labelsize=8.8, length=0, pad=6)
    ax.tick_params(axis="x", length=0, pad=7)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color(SPINE_LIGHT)
    ax.spines["bottom"].set_linewidth(0.9)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, facecolor=BG_WHITE)
    plt.close(fig)


def render_persistence_ladder(data: dict, out_path: Path) -> None:
    """Chart 2: Next-winter complaint odds by prior-winter complaint band."""
    rows = data["persistence_counts_last4"]
    lots_3plus = data["universe"]["lots_3plus"]
    apt_50plus = next(
        r for r in data["apartments"] if r["winter"] == 2025 and r["band"] == "50+"
    )

    bands = [r["band"] for r in rows]
    any_vals = [r["any_next"] for r in rows]
    ge10_vals = [r["ge10_next"] for r in rows]

    fig, ax = plt.subplots(figsize=(9.8, 5.5), facecolor=BG_WHITE)
    fig.subplots_adjust(left=0.145, right=0.955, top=0.77, bottom=0.145)

    add_header_and_source(
        fig,
        "Heat Problems Persist: Next-Winter Odds by Prior-Winter Count",
        (
            f"Share of {lots_3plus:,} non-NYCHA 3+ unit buildings filing again next winter "
            "(pooled across 4 consecutive winter pairs, 2021-22 to 2025-26)"
        ),
        left=0.055,
    )

    # Vertical gridlines
    ax.xaxis.grid(True, color=GRID_LIGHT, linewidth=0.85, zorder=0)
    ax.set_axisbelow(True)

    y_pos = list(range(len(bands)))
    bar_h = 0.34
    offset = 0.19

    # Plot "0" at top down to "50+" at bottom (invert_yaxis)
    y_any = [y - offset for y in y_pos]
    y_ge10 = [y + offset for y in y_pos]

    ax.barh(
        y_any,
        any_vals,
        height=bar_h,
        color=SLATE_BAR,
        edgecolor="none",
        label="Any complaint next winter (1+)",
        zorder=3,
    )
    ax.barh(
        y_ge10,
        ge10_vals,
        height=bar_h,
        color=TERRACOTTA,
        edgecolor="none",
        label="10+ complaints next winter",
        zorder=3,
    )

    # Direct percentage labels at every bar end
    for i, (ya, yg, va, vg) in enumerate(zip(y_any, y_ge10, any_vals, ge10_vals)):
        is_bottom = i == len(bands) - 1
        ax.text(
            va + 1.15,
            ya,
            f"{va:.1f}%",
            ha="left",
            va="center",
            fontsize=8.8 if not is_bottom else 9.2,
            fontweight="bold" if is_bottom else "medium",
            color=SLATE_WARM,
            zorder=4,
        )
        ax.text(
            vg + 1.15,
            yg,
            f"{vg:.1f}%",
            ha="left",
            va="center",
            fontsize=8.8 if not is_bottom else 9.2,
            fontweight="bold" if is_bottom else "medium",
            color=TERRACOTTA,
            zorder=4,
        )

    # Clean editorial callout in the generous open top-right space
    jump_mult = round(ge10_vals[-1] / ge10_vals[0])
    callout = (
        f"From {ge10_vals[0]:.1f}% to {ge10_vals[-1]:.1f}% ({jump_mult}x jump)\n"
        f"Buildings with 50+ complaints almost always\n"
        f"repeat, and are not one-tenant outliers:\n"
        f"median {int(apt_50plus['median_distinct_apartments'])} distinct apartments "
        f"({apt_50plus['pct_lots_5plus_apartments']:.1f}% have 5+)."
    )
    ax.text(
        59.5,
        0.52,
        callout,
        ha="left",
        va="center",
        fontsize=8.4,
        color=INK_DARK,
        linespacing=1.42,
        bbox=dict(
            boxstyle="round,pad=0.55",
            facecolor=BAND_TINT,
            edgecolor=SPINE_LIGHT,
            linewidth=0.85,
        ),
        zorder=5,
    )

    # Inline legend above plot area
    ax.legend(
        loc="upper left",
        bbox_to_anchor=(-0.01, 1.11),
        ncol=2,
        frameon=False,
        fontsize=8.8,
        handlelength=1.4,
        columnspacing=1.8,
        handletextpad=0.55,
    )

    # Y-axis category formatting
    ax.set_yticks(y_pos)
    y_labels = [
        f"{b} complaints" if b == "0" else (f"{b} complaint" if b == "1" else b)
        for b in bands
    ]
    ax.set_yticklabels(y_labels, fontsize=9.2, fontweight="medium", color=INK_DARK)
    ax.get_yticklabels()[-1].set_fontweight("bold")
    ax.get_yticklabels()[-1].set_color(TERRACOTTA)
    ax.invert_yaxis()

    # Subtle column header above y-axis labels
    ax.text(
        -1.8,
        -0.64,
        "Prior winter",
        ha="right",
        va="bottom",
        fontsize=8.2,
        fontweight="bold",
        color=MUTED_GRAY,
    )

    ax.set_xlim(0, 111)
    ax.set_xticks([0, 20, 40, 60, 80, 100])
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v)}%"))
    ax.tick_params(axis="x", labelsize=8.8, length=0, pad=6)
    ax.tick_params(axis="y", length=0, pad=8)

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["bottom"].set_color(SPINE_LIGHT)
    ax.spines["bottom"].set_linewidth(0.9)
    ax.spines["left"].set_color(SPINE_LIGHT)
    ax.spines["left"].set_linewidth(0.9)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, facecolor=BG_WHITE)
    plt.close(fig)


def render_october_effect_and_temp(data: dict, out_path: Path) -> None:
    """Chart 3: Two-panel scatter (temperature curve) + cold-day-order bars."""
    scatter = data["scatter"]
    by_low_5 = data["by_low_5"]
    record = data["biggest_days"][0]
    cold_order = data["cold_day_order"]

    total_days = len(scatter)
    oct_nov = [(lo, c) for lo, c, m in scatter if m in (10, 11)]
    dec_may = [(lo, c) for lo, c, m in scatter if m not in (10, 11)]

    # Compute exact bin center x for each by_low_5 bin from scatter lows
    curve_x = []
    curve_y = []
    for row in by_low_5:
        lo = row["low"]
        if lo == 5:
            xs_bin = [x for x, _, _ in scatter if x < 10]
        elif lo == 65:
            xs_bin = [x for x, _, _ in scatter if x >= 65]
        else:
            xs_bin = [x for x, _, _ in scatter if lo <= x < lo + 5]
        cx = sum(xs_bin) / len(xs_bin) if xs_bin else lo + 2.0
        curve_x.append(cx)
        curve_y.append(row["median"])

    first_row = cold_order[0]
    last_row = cold_order[-1]

    fig, (ax_l, ax_r) = plt.subplots(
        1,
        2,
        figsize=(11.4, 5.45),
        facecolor=BG_WHITE,
        gridspec_kw={"width_ratios": [1.32, 1.0], "wspace": 0.24},
    )
    fig.subplots_adjust(left=0.068, right=0.972, top=0.77, bottom=0.155)

    add_header_and_source(
        fig,
        "Same Cold Night, 2.5x More Complaints Before Boilers Settle",
        (
            f"All {total_days:,} heat-season days (2016-26): complaints surge in deep freezes, "
            f"and the first 35-44\u00b0F nights trigger {first_row['median_ratio_to_own_midwinter']:.1f}x "
            "midwinter volume"
        ),
        left=0.045,
    )

    # ---------------- Left panel: Scatter + median curve ----------------
    ax_l.yaxis.grid(True, color=GRID_LIGHT, linewidth=0.85, zorder=0)
    ax_l.set_axisbelow(True)

    # Subtle shaded band linking to the 35-44F right panel (flush with 6,000 gridline)
    left_ylim_top = 6400
    ax_l.axvspan(35, 44, ymin=0.0, ymax=6000.0 / left_ylim_top, color=BAND_TINT, alpha=0.95, zorder=1)
    ax_l.text(
        39.5,
        5860,
        "35-44\u00b0F band\n(right panel)",
        ha="center",
        va="top",
        fontsize=7.8,
        color=MUTED_GRAY,
        linespacing=1.25,
        zorder=2,
    )

    ax_l.scatter(
        [p[0] for p in dec_may],
        [p[1] for p in dec_may],
        s=13,
        color=SLATE_COOL,
        alpha=0.28,
        edgecolors="none",
        zorder=2,
    )
    ax_l.scatter(
        [p[0] for p in oct_nov],
        [p[1] for p in oct_nov],
        s=17,
        color=TERRACOTTA,
        alpha=0.58,
        edgecolors="none",
        zorder=3,
    )

    # Median curve from by_low_5 with crisp white casing
    curve_halo = [pe.Stroke(linewidth=4.0, foreground=BG_WHITE), pe.Normal()]
    ax_l.plot(
        curve_x,
        curve_y,
        color=INK_DARK,
        linewidth=2.1,
        zorder=5,
        path_effects=curve_halo,
    )

    # Highlight record day: Feb 8, 2026: 6,042 (3F)
    rec_dt = datetime.strptime(record["date"], "%Y-%m-%d")
    rec_date_str = f"{rec_dt.strftime('%b')} {rec_dt.day}, {rec_dt.year}"
    ax_l.scatter(
        [record["low"]],
        [record["complaints"]],
        s=46,
        facecolor=INK_DARK,
        edgecolor=BG_WHITE,
        linewidth=1.4,
        zorder=6,
    )
    ax_l.annotate(
        f"Record day: {rec_date_str}\n{record['complaints']:,} complaints ({record['low']}\u00b0F)",
        xy=(record["low"] + 1.0, record["complaints"]),
        xytext=(11.5, 5880),
        ha="left",
        va="top",
        fontsize=8.2,
        fontweight="medium",
        color=INK_DARK,
        linespacing=1.3,
        arrowprops=dict(
            arrowstyle="-|>",
            color=INK_DARK,
            lw=0.95,
            shrinkA=3,
            shrinkB=4,
        ),
        zorder=7,
    )

    # Clean legend in open upper-right of left panel
    left_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=TERRACOTTA,
            markeredgecolor="none",
            markersize=5.8,
            alpha=0.85,
            label="Oct-Nov",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=SLATE_COOL,
            markeredgecolor="none",
            markersize=5.8,
            alpha=0.65,
            label="Dec-May",
        ),
        Line2D(
            [0],
            [0],
            color=INK_DARK,
            linewidth=2.0,
            label="5\u00b0F bin median",
        ),
    ]
    ax_l.legend(
        handles=left_handles,
        loc="upper right",
        bbox_to_anchor=(0.99, 0.97),
        frameon=True,
        facecolor=BG_WHITE,
        edgecolor=GRID_LIGHT,
        framealpha=0.95,
        fontsize=8.2,
        handlelength=1.4,
        handletextpad=0.5,
        borderpad=0.45,
    )

    ax_l.set_title(
        "Daily complaints vs. Central Park low temperature",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
        color=INK_DARK,
        pad=11,
    )
    ax_l.set_xlabel("Daily low temperature (\u00b0F)", fontsize=8.8, color=SUBTITLE_INK, labelpad=6)
    ax_l.set_xlim(-1, 77)
    ax_l.set_xticks([0, 10, 20, 30, 40, 50, 60, 70])
    ax_l.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{int(v)}\u00b0"))
    ax_l.set_ylim(0, left_ylim_top)
    ax_l.set_yticks([0, 1500, 3000, 4500, 6000])
    ax_l.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda v, _: "0" if v == 0 else f"{int(v):,}")
    )
    ax_l.tick_params(axis="y", labelsize=8.6, length=0, pad=5)
    ax_l.tick_params(axis="x", labelsize=8.6, length=3, color=SPINE_LIGHT, pad=4)
    ax_l.spines["top"].set_visible(False)
    ax_l.spines["right"].set_visible(False)
    ax_l.spines["left"].set_visible(False)
    ax_l.spines["bottom"].set_color(SPINE_LIGHT)

    # ---------------- Right panel: Cold-day order bars ----------------
    ax_r.yaxis.grid(True, color=GRID_LIGHT, linewidth=0.85, zorder=0)
    ax_r.set_axisbelow(True)

    r_xs = list(range(len(cold_order)))
    r_labels = [f"Days\n{row['nth_cold_day']}" for row in cold_order]
    r_medians = [row["median"] for row in cold_order]
    r_ratios = [row["median_ratio_to_own_midwinter"] for row in cold_order]

    r_colors = [TERRACOTTA, TERRACOTTA_SOFT, SLATE_BAR, SLATE_BAR, SLATE_COOL]
    r_bars = ax_r.bar(r_xs, r_medians, width=0.58, color=r_colors, edgecolor="none", zorder=3)

    for i, (bar, med, ratio) in enumerate(zip(r_bars, r_medians, r_ratios)):
        cx = bar.get_x() + bar.get_width() / 2.0
        is_first = i == 0
        # Standard half-up rounding (e.g. 988.5 -> 989)
        med_str = f"{int(med + 0.5):,}"
        ratio_str = f"{ratio:.1f}x"
        ax_r.text(
            cx,
            med + 125,
            med_str,
            ha="center",
            va="bottom",
            fontsize=9.2 if is_first else 8.7,
            fontweight="bold" if is_first else "medium",
            color=TERRACOTTA if is_first else INK_DARK,
            zorder=4,
        )
        ax_r.text(
            cx,
            med + 35,
            ratio_str,
            ha="center",
            va="bottom",
            fontsize=8.0,
            fontweight="bold" if is_first else "normal",
            color=TERRACOTTA if is_first else MUTED_GRAY,
            zorder=4,
        )

    # Explanatory note in open top-right area of right panel (left-aligned prose)
    ax_r.text(
        2.15,
        2450,
        (
            "Same 35-44\u00b0F lows:\n"
            f"Drops from {int(first_row['median'] + 0.5):,} to {int(last_row['median'] + 0.5):,}.\n"
            "Multiples compare to each\n"
            "winter's Dec-Feb median."
        ),
        ha="left",
        va="top",
        fontsize=8.1,
        color=SUBTITLE_INK,
        linespacing=1.35,
        bbox=dict(
            boxstyle="round,pad=0.45",
            facecolor=BAND_TINT,
            edgecolor=GRID_LIGHT,
            linewidth=0.85,
        ),
        zorder=5,
    )

    ax_r.set_title(
        "Median complaints on 35-44\u00b0F nights by cold-day order",
        loc="left",
        fontsize=10.5,
        fontweight="bold",
        color=INK_DARK,
        pad=11,
    )
    ax_r.set_xlabel(
        "Order of 35-44\u00b0F cold nights within a winter",
        fontsize=8.8,
        color=SUBTITLE_INK,
        labelpad=6,
    )
    ax_r.set_xticks(r_xs)
    ax_r.set_xticklabels(r_labels, fontsize=8.5, color=SUBTITLE_INK)
    ax_r.get_xticklabels()[0].set_fontweight("bold")
    ax_r.get_xticklabels()[0].set_color(TERRACOTTA)

    # Match top gridline height (2,500) exactly with left panel (6,000)
    ax_r.set_ylim(0, 2500.0 * (left_ylim_top / 6000.0))
    ax_r.set_yticks([0, 500, 1000, 1500, 2000, 2500])
    ax_r.yaxis.set_major_formatter(
        mticker.FuncFormatter(lambda v, _: "0" if v == 0 else f"{int(v):,}")
    )
    ax_r.tick_params(axis="y", labelsize=8.6, length=0, pad=5)
    ax_r.tick_params(axis="x", length=0, pad=5)
    ax_r.spines["top"].set_visible(False)
    ax_r.spines["right"].set_visible(False)
    ax_r.spines["left"].set_visible(False)
    ax_r.spines["bottom"].set_color(SPINE_LIGHT)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, facecolor=BG_WHITE)
    plt.close(fig)


def main() -> None:
    configure_style()
    with RESULTS_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    outputs = [
        ("ten_winters_trend.png", render_ten_winters_trend),
        ("persistence_ladder.png", render_persistence_ladder),
        ("october_effect_and_temp.png", render_october_effect_and_temp),
    ]
    for filename, fn in outputs:
        out_path = CHARTS_DIR / filename
        fn(data, out_path)
        size_kb = out_path.stat().st_size / 1024.0
        print(f"wrote {out_path} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
