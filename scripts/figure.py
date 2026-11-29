"""Figure 1: first-page and within-cap retrieval rates by stratum and query.

Reads the JSON summary written by scripts/export_outcomes.py (main sample only;
pilots and secondary records excluded) and saves a two-panel dot-and-interval
chart using the shared house style in ../figure_style/plot_setup.py.

Usage:
    python3 -I scripts/figure.py [results/summary.json] [figures/fig1_retrieval.png]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
STYLE_DIR = ROOT.parent / "figure_style"
if str(STYLE_DIR) not in sys.path:
    sys.path.insert(0, str(STYLE_DIR))

from plot_setup import BASE_PT, PAL, figure, save, title_block  # noqa: E402

STRATA = [
    ("Standalone", "Standalone awards (n = 20 main records)", [
        ("Q1", "Q1  Exact recorded name"),
        ("Q2", "Q2  Companies House name"),
        ("Q3", "Q3  Shortened name"),
        ("Q4", "Q4  Awarding authority"),
        ("Q5", "Q5  Funded activity phrase"),
    ]),
    ("Schemes", "Subsidy schemes (n = 10 main records)", [
        ("S1", "S1  Exact scheme name"),
        ("S2", "S2  Shortened scheme name"),
        ("S3", "S3  Partial scheme name"),
        ("S4", "S4  Authority dropdown"),
    ]),
]


def _rate_label(page1: dict, within5: dict) -> str:
    obs = page1["observed"]
    hits1 = page1["hits"]
    hits5 = within5["hits"]
    pct1 = round(page1["conditional_rate"] * 100)
    if hits5 > hits1:
        pct5 = round(within5["conditional_rate"] * 100)
        return f"{hits1}/{obs} ({pct1}%; {hits5}/{obs} p1-5, {pct5}%)"
    return f"{hits1}/{obs} ({pct1}%)"


def _unobserved_label(entry: dict) -> str:
    app = entry["applicable"]
    unsup = entry["unsupported"]
    unres = entry["unresolved"]
    not_run = entry["not_run"]
    if not_run:
        return f"Incomplete ({not_run} not run)"
    if app == 0:
        return "Not applicable"
    if unsup == app:
        return f"Unsupported on route (0/{app} supported)"
    if unres:
        return f"Unresolved ({unres}/{app})"
    return "No valid observations"


def plot_summary(summary: dict, out_path: Path, allow_draft: bool = False) -> None:
    if summary.get("mode") != "final" and not allow_draft:
        raise ValueError("Refusing to plot a non-final summary without --allow-draft.")

    fig, axes = figure(
        aspect=0.86,
        nrows=2,
        ncols=1,
        sharex=True,
        gridspec_kw={"height_ratios": [len(STRATA[0][2]), len(STRATA[1][2])], "hspace": 0.42},
    )
    fig.subplots_adjust(left=0.28, right=0.965, top=0.735, bottom=0.185)

    for idx, (ax, (stratum, heading, queries)) in enumerate(zip(axes, STRATA)):
        qmap = summary["queries"][stratum]
        n_rows = len(queries)
        for y, (q, _) in enumerate(queries):
            p1 = qmap[q]["page1"]
            w5 = qmap[q]["within5"]
            ax.plot([0, 100], [y, y], color=PAL["faint"], lw=0.6, zorder=0)

            if p1["observed"] > 0 and p1["conditional_rate"] is not None:
                lo, hi = (v * 100 for v in p1["wilson"])
                rate1 = p1["conditional_rate"] * 100
                ax.plot([lo, hi], [y, y], color=PAL["ink"], lw=1.6, zorder=2)
                ax.plot(rate1, y, "o", ms=7.2, color=PAL["accent"], zorder=4)
                if w5["hits"] > p1["hits"] and w5["conditional_rate"] is not None:
                    rate5 = w5["conditional_rate"] * 100
                    ax.plot(rate5, y, "o", ms=6.8, mfc="white", mec=PAL["accent2"], mew=1.5, zorder=3)
                ax.text(104, y, _rate_label(p1, w5), va="center", ha="left",
                        fontsize=BASE_PT * 0.80, color=PAL["ink"])
            else:
                ax.text(2, y, _unobserved_label(p1), va="center", ha="left",
                        fontsize=BASE_PT * 0.80, color=PAL["muted"], style="italic")

        ax.set_yticks(range(n_rows))
        ax.set_yticklabels([label for _, label in queries], fontsize=BASE_PT * 0.86, color=PAL["ink"])
        ax.set_ylim(n_rows - 0.5, -0.6)
        ax.set_xlim(0, 152)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        for x in (25, 50, 75, 100):
            ax.axvline(x, color=PAL["faint"], lw=0.5, ls=":", zorder=0)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_bounds(0, 100)
        ax.tick_params(axis="y", length=0)
        ax.tick_params(axis="x", colors=PAL["muted"], labelbottom=(idx == 1))
        if idx == 0:
            ax.spines["bottom"].set_visible(False)
            ax.tick_params(axis="x", length=0)
        ax.set_title(heading, loc="left", fontsize=BASE_PT * 0.96, weight="demibold",
                     color=PAL["ink"], pad=8)

    handles = [
        Line2D([0], [0], marker="o", color=PAL["ink"], lw=1.6, markerfacecolor=PAL["accent"],
               markeredgecolor=PAL["accent"], markersize=7.0, label="Page 1 (95% Wilson CI)"),
        Line2D([0], [0], marker="o", linestyle="none", markerfacecolor="white",
               markeredgecolor=PAL["accent2"], markeredgewidth=1.5, markersize=6.8,
               label="Within 5 pages (if higher)"),
    ]
    axes[0].legend(handles=handles, loc="lower left", bbox_to_anchor=(0.0, 1.22),
                   ncol=2, frameon=False, fontsize=BASE_PT * 0.82, handletextpad=0.5, columnspacing=1.4)

    axes[1].set_xlabel("Page-1 retrieval rate (95% Wilson CI)",
                       x=50 / 152, ha="center", fontsize=BASE_PT * 0.84, color=PAL["muted"], labelpad=6)

    title_block(
        fig,
        "Known-item retrieval on Search for UK subsidies",
        "Share of applicable, supported main-sample entries found on page 1 and within 5 pages,\n"
        "by stratum and query rule (conditional on route support and valid responses)",
        "Source: Search for UK subsidies retrieval audit (25 Sep 2026 sample; pilots and secondary set excluded).\n"
        "Horizontal bars show 95% Wilson score intervals for page-1 retrieval.",
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    save(fig, out_path)


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("summary", nargs="?", type=Path, default=ROOT / "results" / "summary.json")
    ap.add_argument("out", nargs="?", type=Path, default=ROOT / "figures" / "fig1_retrieval.png")
    ap.add_argument("--allow-draft", action="store_true", help="plot a non-final draft summary.json")
    args = ap.parse_args(argv)
    summary = json.loads(args.summary.read_text(encoding="utf-8"))
    plot_summary(summary, args.out, allow_draft=args.allow_draft)


if __name__ == "__main__":
    main()
