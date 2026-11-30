"""
Release Board results: every chart for the slides and the blog, from one data snapshot.

    python tools/make_charts.py --data snapshot.csv --snapshot 2026-11-30T23:59Z --out charts/
    python tools/make_charts.py --data snapshot.csv --poll1 poll1_groups.csv --confusion classifier_cv.csv
    python tools/make_charts.py --sample --out charts-sample/       # invented data, watermarked

Input: one row per play with the columns in storage.FIELDS (the Streamlit app writes exactly
these; if José's database names a column differently, map it in COLUMN_MAP below).
  --poll1      optional CSV: group,n (Poll 1 respondents per inferred group)
  --confusion  optional CSV: true,pred (cross-validated classifier predictions from Poll 1)

Output (PNG, 1600x900 for slides; blog can use them as they are):
  final_by_group, rounds_by_group, block_heatmap, evidence_by_round, condition_by_group,
  group_mix, class_vs_online, plays_over_time, plays_by_channel, confusion_matrix
plus tables/*.csv (the numbers behind every chart) and summary.md (key figures for the text).

Colours follow the dataviz checks: decisions use a diverging blue / grey / red set (validated
for colour-blind separation); single-series bars use one blue; heatmaps one-hue ramps with every
value printed. Charts made from --sample carry a SAMPLE DATA watermark.
"""
from __future__ import annotations

import argparse
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import content as C  # noqa: E402

COLUMN_MAP: dict[str, str] = {}  # e.g. {"decision_final": "final_decision"}

# ------------------------------------------------------------------ style tokens
INK, INK2, INK3 = "#0E1A2B", "#44546A", "#5E6E84"
GRID, AXIS, SURFACE = "#E7E7E7", "#C2C2C2", "#FFFFFF"
DEC = {"approve": "#257DE0", "conditions": "#A8A8A8", "block": "#EC4647"}
DEC_TEXT = {"approve": "#FFFFFF", "conditions": INK, "block": "#FFFFFF"}
SERIES1 = "#257DE0"
BLUE_RAMP = ["#EAF3FE", "#CCE3FD", "#9DC8F7", "#6AABF1", "#338CED", "#2370CD", "#1757AC", "#0E3D7E"]
RED_RAMP = ["#FDF0F0", "#FBD5D5", "#F6A9A9", "#F07F80", "#EC4647", "#C8302F", "#9E2223", "#6F1718"]
GROUPS = list(C.GROUPS)
GLABEL = {g: C.GROUPS[g]["label"]["en"] for g in GROUPS}
DLABEL = {k: C.DECISIONS[k]["en"] for k in C.DECISIONS}
FLABEL = {k: C.FINAL_DECISIONS[k]["en"] for k in C.FINAL_DECISIONS}
ROUNDS = [r["id"] for r in C.ROUNDS]
RTITLE = {r["id"]: f"Round {i}: {r['title']['en']}" for i, r in enumerate(C.ROUNDS, 1)}
RTITLE["final"] = "Final: allow it in Portugal?"

for fam in ("Inter",):
    if any(fam in f.name for f in font_manager.fontManager.ttflist):
        plt.rcParams["font.family"] = fam
plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 200, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
    "xtick.color": INK3, "ytick.color": INK2, "text.color": INK, "axes.titlecolor": INK,
    "font.size": 10.5, "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
})
W_IN, H_IN = 8.0, 4.5  # x 200 dpi = 1600 x 900 px
PX = 1 / 200 * 72      # one output pixel in points


# ------------------------------------------------------------------ data
def load(path: Path, snapshot: str | None) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        rows = [{COLUMN_MAP.get(k, k): v for k, v in r.items()} for r in csv.DictReader(f)]
    if snapshot:
        rows = [r for r in rows if r.get("ts_utc", "") <= snapshot]
    return [r for r in rows if r.get("group") in GROUPS]


def shares(rows, col):
    c = Counter(r[col] for r in rows if r.get(col))
    n = sum(c.values())
    return {k: (c.get(k, 0) / n if n else 0.0) for k in ("approve", "conditions", "block")}, n


def pct(x):
    return f"{round(100 * x)}%"


# ------------------------------------------------------------------ figure helpers
def new_fig(title, subtitle=None, sample=False, h=H_IN):
    fig = plt.figure(figsize=(W_IN, h))
    fig.patch.set_facecolor(SURFACE)
    fig.text(0.04, 0.95, title, fontsize=15, fontweight="bold", color=INK, va="top")
    if subtitle:
        fig.text(0.04, 0.885, subtitle, fontsize=10, color=INK3, va="top")
    if sample:
        fig.text(0.5, 0.5, "SAMPLE DATA · NOT RESULTS", fontsize=40, fontweight="bold", color="#EC4647",
                 alpha=0.13, ha="center", va="center", rotation=18, zorder=100)
    return fig


def footer(fig, text):
    fig.text(0.04, 0.03, text, fontsize=8, color=INK3, va="bottom")


def clean_axes(ax, grid_axis="x"):
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(length=0)
    if grid_axis:
        ax.grid(axis=grid_axis, color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)


def px_per_data(ax):
    fig = ax.figure
    fig.canvas.draw()
    bb = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    return bb.width / abs(x1 - x0), bb.height / abs(y1 - y0)


def rbar(ax, x, y, w, h, color, radius_px=4, round_end=True):
    """Bar with a 4px rounded data end (square at the baseline) - drawn as a rounded box
    plus a square patch over its baseline half."""
    sx, sy = px_per_data(ax) if not hasattr(ax, "_rb_scale") else ax._rb_scale
    ax._rb_scale = (sx, sy)
    rx = radius_px / sx
    box = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={rx}",
                         mutation_aspect=(sx / sy), linewidth=0, facecolor=color)
    ax.add_patch(box)
    if not round_end or w <= 2 * rx:
        return
    ax.add_patch(plt.Rectangle((x, y), min(w, 2 * rx), h, linewidth=0, facecolor=color))


def segmented(ax, y, parts, height, gap_px=2, label_min_px=34):
    """Tall segmented bar (a whole split into parts): 4px corners on every block, 2px surface gap,
    share printed inside at the leading edge when it fits."""
    sx, sy = px_per_data(ax) if not hasattr(ax, "_rb_scale") else ax._rb_scale
    ax._rb_scale = (sx, sy)
    gap = gap_px / sx
    x = 0.0
    for key, v in parts:
        if v <= 0:
            continue
        w = v * 100
        ww = max(w - gap, 0.0001)
        box = FancyBboxPatch((x, y - height / 2), ww, height, boxstyle=f"round,pad=0,rounding_size={4 / sx}",
                             mutation_aspect=(sx / sy), linewidth=0, facecolor=DEC[key])
        ax.add_patch(box)
        if ww * sx >= label_min_px:
            ax.text(x + 6 / sx, y, pct(v), ha="left", va="center", fontsize=9.5, fontweight="bold", color=DEC_TEXT[key])
        x += w


def decision_legend(fig, labels, y=0.83, x=0.04):
    handles = [plt.Rectangle((0, 0), 1, 1, color=DEC[k]) for k in ("approve", "conditions", "block")]
    fig.legend(handles, [labels[k] for k in ("approve", "conditions", "block")], loc="upper left",
               bbox_to_anchor=(x, y), ncol=3, frameon=False, fontsize=9.5, handlelength=1.0, handleheight=1.0,
               columnspacing=1.6, labelcolor=INK2)


def save(fig, out: Path, name: str):
    p = out / f"{name}.png"
    fig.savefig(p, facecolor=SURFACE)
    plt.close(fig)
    print("  chart", p.name)


def write_table(out: Path, name: str, header: list, rows: list):
    (out / "tables").mkdir(exist_ok=True)
    with (out / "tables" / f"{name}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ------------------------------------------------------------------ charts
def stacked_rows(ax, rows_spec, title=None, row_px=44, bar_px=26):
    """rows_spec: [(label, n, shares_dict)] top to bottom."""
    k = len(rows_spec)
    ax.set_xlim(0, 100)
    ax.set_ylim(k - 0.5, -0.5)
    ax.set_yticks(range(k))
    ax.set_yticklabels([f"{lab}  " for lab, _, _ in rows_spec], fontsize=10)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=8.5)
    clean_axes(ax, grid_axis=None)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="x", length=0)
    _, sy = px_per_data(ax)
    h = bar_px / sy
    for i, (lab, n, sh) in enumerate(rows_spec):
        segmented(ax, i, [(d, sh[d]) for d in ("approve", "conditions", "block")], h)
        ax.text(101, i, f"n={n}", va="center", ha="left", fontsize=8.5, color=INK3)
    if title:
        ax.set_title(title, fontsize=11, pad=8)


def chart_final_by_group(rows, out, sample, tag):
    spec = [("Everyone", *reversed(shares(rows, "final_decision")))]
    spec = [("Everyone", shares(rows, "final_decision")[1], shares(rows, "final_decision")[0])]
    table = [["Everyone", spec[0][1]] + [round(100 * spec[0][2][d], 1) for d in DEC]]
    for g in GROUPS:
        sub = [r for r in rows if r["group"] == g]
        sh, n = shares(sub, "final_decision")
        spec.append((GLABEL[g], n, sh))
        table.append([GLABEL[g], n] + [round(100 * sh[d], 1) for d in DEC])
    fig = new_fig("Should FSD (Supervised) be allowed on Portuguese roads?",
                  "Final decision, by inferred stakeholder group. Share of players.", sample)
    decision_legend(fig, FLABEL)
    ax = fig.add_axes([0.25, 0.14, 0.68, 0.62])
    stacked_rows(ax, spec)
    footer(fig, tag)
    save(fig, out, "final_by_group")
    write_table(out, "final_by_group", ["row", "n", "yes_%", "yes_with_conditions_%", "no_%"], table)


def chart_rounds_by_group(rows, out, sample, tag):
    fig = new_fig("Decisions round by round", "Approve / approve with conditions / block, by inferred group",
                  sample, h=5.4)
    decision_legend(fig, DLABEL, y=0.86)
    cols = ROUNDS + ["final"]
    table = []
    for i, rid in enumerate(cols):
        r_, c_ = divmod(i, 2)
        left = 0.19 + c_ * 0.41
        bottom = 0.44 - r_ * 0.37
        ax = fig.add_axes([left, bottom, 0.37, 0.27])
        col = f"{rid}_decision" if rid != "final" else "final_decision"
        spec = [("Everyone", shares(rows, col)[1], shares(rows, col)[0])]
        for g in GROUPS:
            sh, n = shares([r for r in rows if r["group"] == g], col)
            spec.append((GLABEL[g], n, sh))
            table.append([rid, GLABEL[g], n] + [round(100 * sh[d], 1) for d in DEC])
        stacked_rows(ax, spec, title=RTITLE[rid], bar_px=16)
        ax.tick_params(axis="y", labelsize=8.5)
        if c_ == 1:
            ax.set_yticklabels([])
        ax.set_xticks([])
        for t in ax.texts:
            if t.get_text().startswith("n="):
                t.set_visible(False)
    footer(fig, tag)
    save(fig, out, "rounds_by_group")
    write_table(out, "rounds_by_group", ["round", "group", "n", "approve_%", "conditions_%", "block_%"], table)


def chart_block_heatmap(rows, out, sample, tag):
    cols = ROUNDS + ["final"]
    data = []
    for g in GROUPS:
        line = []
        for rid in cols:
            col = f"{rid}_decision" if rid != "final" else "final_decision"
            sh, _ = shares([r for r in rows if r["group"] == g], col)
            line.append(sh["block"])
        data.append(line)
    spread = [max(d[j] for d in data) - min(d[j] for d in data) for j in range(len(cols))]
    jmax = max(range(len(cols)), key=lambda j: spread[j])
    fig = new_fig("Where the groups disagree most",
                  f"Share who would block, by group. Biggest gap: {RTITLE[cols[jmax]].split(':')[0]} "
                  f"({round(100 * spread[jmax])} points between groups).", sample)
    ax = fig.add_axes([0.24, 0.17, 0.70, 0.60])
    cmap = LinearSegmentedColormap.from_list("block", RED_RAMP)
    vmax = max(0.6, max(max(d) for d in data))
    ax.imshow(data, cmap=cmap, vmin=0, vmax=vmax, aspect="auto", extent=(-0.5, len(cols) - 0.5, len(GROUPS) - 0.5, -0.5))
    for j, v in enumerate(spread):  # the gap row is a different unit (points), so it gets no colour
        ax.add_patch(plt.Rectangle((j - 0.5, len(GROUPS) - 0.5), 1, 1, facecolor="#F0F2F5", edgecolor="none"))
    for i, line in enumerate(data + [spread]):
        for j, v in enumerate(line):
            dark = i < len(data) and v / vmax > 0.55
            label = pct(v) if i < len(data) else f"{round(100 * v)} pts"
            ax.text(j, i, label, ha="center", va="center", fontsize=10.5, fontweight="bold" if i == len(data) else "normal",
                    color="#FFFFFF" if dark else INK)
    ax.set_xlim(-0.5, len(cols) - 0.5)
    ax.set_ylim(len(GROUPS) + 0.5, -0.5)
    ax.set_xticks(range(len(cols)))
    ax.set_xticklabels([RTITLE[c].split(":")[0] if c != "final" else "Final" for c in cols], fontsize=10)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(GROUPS) + 1))
    ax.set_yticklabels([GLABEL[g] for g in GROUPS] + ["Gap between groups"], fontsize=10)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([x - 0.5 for x in range(1, len(cols))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(GROUPS) + 1)], minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=3)
    ax.tick_params(which="both", length=0)
    ax.axhline(len(GROUPS) - 0.5, color=SURFACE, linewidth=6)
    footer(fig, tag)
    save(fig, out, "block_heatmap")
    write_table(out, "block_share", ["group"] + cols, [[GLABEL[g]] + [round(100 * v, 1) for v in d] for g, d in zip(GROUPS, data)]
                + [["gap_points"] + [round(100 * v, 1) for v in spread]])


def chart_evidence(rows, out, sample, tag):
    import textwrap
    table = []
    n = len(rows) or 1
    for i, rnd in enumerate(C.ROUNDS, 1):
        rid = rnd["id"]
        c = Counter()
        for r in rows:
            for e in (r.get(f"{rid}_evidence") or "").split("|"):
                if e:
                    c[e] += 1
        items = sorted(rnd["evidence"], key=lambda e: c.get(e, 0))
        vals = [100 * c.get(e, 0) / n for e in items]
        fig = new_fig(f"Round {i}: which evidence did people demand?",
                      f"{rnd['title']['en']} · share of players who picked each item (one or two each)", sample)
        ax = fig.add_axes([0.40, 0.12, 0.52, 0.66])
        ax.set_xlim(0, max(50, max(vals) * 1.2))
        ax.set_ylim(-0.6, len(items) - 0.4)
        clean_axes(ax, grid_axis=None)
        ax.spines["bottom"].set_visible(False)
        ax.set_xticks([])
        ax.set_yticks(range(len(items)))
        ax.set_yticklabels(["\n".join(textwrap.wrap(rnd["evidence"][e]["en"], 40)) + "  " for e in items], fontsize=9.6, color=INK2)
        _, sy = px_per_data(ax)
        h = min(24 / sy, 0.6)
        for y, (e, v) in enumerate(zip(items, vals)):
            rbar(ax, 0, y - h / 2, v, h, SERIES1)
            ax.text(v + 0.8, y, f"{round(v)}%", va="center", fontsize=10, fontweight="bold", color=INK)
            table.append([rid, e, c.get(e, 0), round(v, 1)])
        del ax._rb_scale
        footer(fig, tag)
        save(fig, out, f"evidence_r{i}")
    write_table(out, "evidence_by_round", ["round", "item", "picks", "share_of_players_%"], table)


def chart_conditions(rows, out, sample, tag):
    conds = list(C.FINAL["conditions"])
    data = []
    for g in GROUPS:
        sub = [r for r in rows if r["group"] == g]
        c = Counter(r["final_condition"] for r in sub)
        n = len(sub) or 1
        data.append([c.get(k, 0) / n for k in conds])
    allc = Counter(r["final_condition"] for r in rows)
    order = sorted(range(len(conds)), key=lambda j: -allc.get(conds[j], 0))
    data = [[line[j] for j in order] for line in data]
    labels = [C.FINAL["conditions"][conds[j]]["en"] for j in order]
    top = labels[0]
    fig = new_fig("The single condition that matters most",
                  f"Share of each group choosing it. Most chosen overall: “{top}”.", sample)
    ax = fig.add_axes([0.18, 0.08, 0.78, 0.52])
    cmap = LinearSegmentedColormap.from_list("blue", BLUE_RAMP)
    vmax = max(0.5, max(max(d) for d in data))
    ax.imshow(data, cmap=cmap, vmin=0, vmax=vmax, aspect="auto")
    for i, line in enumerate(data):
        for j, v in enumerate(line):
            ax.text(j, i, pct(v), ha="center", va="center", fontsize=10.5, color="#FFFFFF" if v / vmax > 0.55 else INK)
    ax.set_xticks(range(len(labels)))
    import textwrap
    ax.set_xticklabels(["\n".join(textwrap.wrap(lab, 17)) for lab in labels], fontsize=8.4)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(GROUPS)))
    ax.set_yticklabels([GLABEL[g] for g in GROUPS], fontsize=10)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([x - 0.5 for x in range(1, len(labels))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(GROUPS))], minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=3)
    ax.tick_params(which="both", length=0)
    footer(fig, tag)
    save(fig, out, "condition_by_group")
    write_table(out, "condition_by_group", ["group"] + [conds[j] for j in order],
                [[GLABEL[g]] + [round(100 * v, 1) for v in d] for g, d in zip(GROUPS, data)])


def chart_group_mix(rows, poll1: dict | None, out, sample, tag):
    c = Counter(r["group"] for r in rows)
    n = sum(c.values()) or 1
    demo = {g: c.get(g, 0) / n for g in GROUPS}
    fig = new_fig("Who played: group mix", "Share of each inferred group. Ring = Poll 1 (profiling survey), dot = Release Board.", sample)
    ax = fig.add_axes([0.25, 0.16, 0.68, 0.60])
    ax.set_xlim(0, max(0.5, max(demo.values()) * 1.3) * 100)
    ax.set_ylim(len(GROUPS) - 0.5, -0.5)
    clean_axes(ax, grid_axis="x")
    ax.set_yticks(range(len(GROUPS)))
    ax.set_yticklabels([GLABEL[g] + "  " for g in GROUPS], fontsize=10)
    ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{int(v)}%"))
    table = []
    p1n = sum(poll1.values()) if poll1 else 0
    for i, g in enumerate(GROUPS):
        d = 100 * demo[g]
        if poll1:
            p = 100 * poll1.get(g, 0) / (p1n or 1)
            ax.plot([p, d], [i, i], color=AXIS, linewidth=2, zorder=1, solid_capstyle="round")
            ax.scatter([p], [i], s=90, facecolor=SURFACE, edgecolor=INK, linewidth=2, zorder=3)
        ax.scatter([d], [i], s=90, color=INK, edgecolor=SURFACE, linewidth=2, zorder=4)
        ax.text(d, i - 0.28, f"{round(d)}%", ha="center", va="bottom", fontsize=9, color=INK, fontweight="bold")
        table.append([GLABEL[g], c.get(g, 0), round(d, 1)] + ([poll1.get(g, 0), round(100 * poll1.get(g, 0) / (p1n or 1), 1)] if poll1 else []))
    from matplotlib.lines import Line2D
    h = [Line2D([], [], marker="o", linestyle="", markersize=8, markerfacecolor=INK, markeredgecolor=INK, label=f"Release Board (n={n})")]
    if poll1:
        h.insert(0, Line2D([], [], marker="o", linestyle="", markersize=8, markerfacecolor=SURFACE, markeredgecolor=INK, markeredgewidth=2, label=f"Poll 1 (n={p1n})"))
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.04, 0.83), ncol=2, frameon=False, fontsize=9.5, labelcolor=INK2)
    footer(fig, tag)
    save(fig, out, "group_mix")
    write_table(out, "group_mix", ["group", "plays", "plays_%"] + (["poll1_n", "poll1_%"] if poll1 else []), table)


def chart_class_vs_online(rows, out, sample, tag):
    cls = [r for r in rows if r.get("src") == "class"]
    onl = [r for r in rows if r.get("src") != "class"]
    if not cls:
        print("  (no plays tagged src=class yet: class_vs_online skipped)")
        return
    fig = new_fig("This class vs the online sample", "Final decision: should it be allowed on Portuguese roads?", sample)
    decision_legend(fig, FLABEL)
    ax = fig.add_axes([0.25, 0.30, 0.68, 0.38])
    a, na = shares(onl, "final_decision")[0], len(onl)
    b, nb = shares(cls, "final_decision")[0], len(cls)
    stacked_rows(ax, [("Online sample", na, a), ("This class", nb, b)], bar_px=30)
    footer(fig, tag)
    save(fig, out, "class_vs_online")
    write_table(out, "class_vs_online", ["sample", "n"] + list(DEC), [["online", na] + [round(100 * a[d], 1) for d in DEC],
                                                                        ["class", nb] + [round(100 * b[d], 1) for d in DEC]])


def chart_plays(rows, out, sample, tag):
    days = Counter(r["ts_utc"][:10] for r in rows)
    ds = sorted(days)
    cum, tot = [], 0
    for d in ds:
        tot += days[d]
        cum.append(tot)
    fig = new_fig("Plays over time", f"Cumulative finished plays: {tot} by {ds[-1] if ds else '-'}", sample)
    ax = fig.add_axes([0.08, 0.16, 0.86, 0.62])
    xs = [datetime.fromisoformat(d) for d in ds]
    ax.plot(xs, cum, color=SERIES1, linewidth=2, solid_capstyle="round", solid_joinstyle="round")
    ax.fill_between(xs, cum, color=SERIES1, alpha=0.10, linewidth=0)
    if xs:
        ax.scatter([xs[-1]], [cum[-1]], s=60, color=SERIES1, edgecolor=SURFACE, linewidth=2, zorder=3)
        ax.annotate(f"{cum[-1]}", (xs[-1], cum[-1]), xytext=(6, 4), textcoords="offset points", fontsize=10, fontweight="bold", color=INK)
    clean_axes(ax, grid_axis="y")
    ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
    footer(fig, tag)
    save(fig, out, "plays_over_time")
    write_table(out, "plays_per_day", ["date", "plays", "cumulative"], [[d, days[d], c] for d, c in zip(ds, cum)])

    src = Counter(r.get("src") or "direct" for r in rows)
    items = sorted(src, key=lambda k: src[k])
    fig = new_fig("Where players came from", "Finished plays by link tag (?src=…)", sample)
    ax = fig.add_axes([0.20, 0.10, 0.72, 0.66])
    ax.set_xlim(0, max(src.values()) * 1.18)
    ax.set_ylim(-0.6, len(items) - 0.4)
    clean_axes(ax, grid_axis=None)
    ax.spines["bottom"].set_visible(False)
    ax.set_xticks([])
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([f"{k}  " for k in items], fontsize=10)
    _, sy = px_per_data(ax)
    h = min(22 / sy, 0.6)
    for y, k in enumerate(items):
        rbar(ax, 0, y - h / 2, src[k], h, SERIES1)
        ax.text(src[k] + max(src.values()) * 0.015, y, f"{src[k]}", va="center", fontsize=9.5, fontweight="bold", color=INK)
    footer(fig, tag)
    save(fig, out, "plays_by_channel")
    write_table(out, "plays_by_channel", ["src", "plays"], [[k, src[k]] for k in reversed(items)])


def chart_confusion(pairs, out, sample, tag):
    labs = GROUPS
    m = [[0] * len(labs) for _ in labs]
    for t, p in pairs:
        if t in labs and p in labs:
            m[labs.index(t)][labs.index(p)] += 1
    rown = [sum(r) or 1 for r in m]
    acc = sum(m[i][i] for i in range(len(labs))) / (sum(rown) or 1)
    fig = new_fig("How often the classifier guesses the right group",
                  f"Cross-validated on Poll 1 (n={sum(sum(r) for r in m)}). Accuracy {pct(acc)}. Rows: true group; columns: predicted.", sample, h=5.2)
    ax = fig.add_axes([0.26, 0.10, 0.62, 0.66])
    cmap = LinearSegmentedColormap.from_list("blue", BLUE_RAMP)
    frac = [[m[i][j] / rown[i] for j in range(len(labs))] for i in range(len(labs))]
    ax.imshow(frac, cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i in range(len(labs)):
        for j in range(len(labs)):
            ax.text(j, i, f"{pct(frac[i][j])}\n({m[i][j]})", ha="center", va="center", fontsize=9.5,
                    color="#FFFFFF" if frac[i][j] > 0.55 else INK, fontweight="bold" if i == j else "normal")
    ax.set_xticks(range(len(labs)))
    ax.set_xticklabels([GLABEL[g] for g in labs], fontsize=9)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(labs)))
    ax.set_yticklabels([GLABEL[g] for g in labs], fontsize=9.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_xticks([x - 0.5 for x in range(1, len(labs))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(labs))], minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=3)
    ax.tick_params(which="both", length=0)
    footer(fig, tag)
    save(fig, out, "confusion_matrix")
    write_table(out, "confusion_matrix", ["true\\pred"] + labs, [[labs[i]] + m[i] for i in range(len(labs))])


# background facts from Poll 1 section A (asked in the demo too); rows may overlap
BG_FACTS = [
    ("Everyone", lambda r: True),
    ("Engineering / CS", lambda r: r.get("a1") == "yes"),
    ("Law, policy or public admin.", lambda r: r.get("a4") == "yes"),
    ("Drives regularly", lambda r: r.get("a2") == "regularly"),
    ("Mostly drives a car", lambda r: r.get("a3") == "car_driver"),
    ("Walks or cycles daily", lambda r: r.get("a5") == "daily"),
    ("Mostly on foot, bike or transit", lambda r: r.get("a3") in ("walking", "cycling", "public_transport")),
]


def chart_guess_vs_background(rows, out, sample, tag):
    """The group the demo guessed (from the ten statements) against what players said about their background."""
    rows = [r for r in rows if r.get("a1")]
    if not rows:
        print("  (no background answers in these plays: guess_vs_background skipped)")
        return
    spec, table = [], []
    for label, test in BG_FACTS:
        sub = [r for r in rows if test(r)]
        c = Counter(r["group"] for r in sub)
        n = len(sub)
        fr = [c.get(g, 0) / n if n else 0.0 for g in GROUPS]
        spec.append((label, n, fr))
        table.append([label, n] + [round(100 * f, 1) for f in fr])
    fig = new_fig("Does the guess match people's background?",
                  "Share of players with each background whom the demo placed in each group (each row = 100%). Rows overlap.",
                  sample, h=5.2)
    ax = fig.add_axes([0.30, 0.08, 0.58, 0.68])
    cmap = LinearSegmentedColormap.from_list("blue", BLUE_RAMP)
    ax.imshow([fr for _, _, fr in spec], cmap=cmap, vmin=0, vmax=1, aspect="auto")
    for i, (_, n, fr) in enumerate(spec):
        for j, f in enumerate(fr):
            ax.text(j, i, pct(f) if n else "–", ha="center", va="center", fontsize=9.5,
                    color="#FFFFFF" if f > 0.55 else INK, fontweight="bold" if i == 0 else "normal")
        ax.text(len(GROUPS) - 0.5 + 0.1, i, f"n={n}", ha="left", va="center", fontsize=8.5, color=INK3)
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([GLABEL[g] for g in GROUPS], fontsize=9)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(spec)))
    ax.set_yticklabels([s[0] for s in spec], fontsize=9.5)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([x - 0.5 for x in range(1, len(GROUPS))], minor=True)
    ax.set_yticks([y - 0.5 for y in range(1, len(spec))], minor=True)
    ax.grid(which="minor", color=SURFACE, linewidth=3)
    ax.axhline(0.5, color=SURFACE, linewidth=9)  # sets the "Everyone" baseline apart
    ax.tick_params(which="both", length=0)
    footer(fig, tag)
    save(fig, out, "guess_vs_background")
    write_table(out, "guess_vs_background", ["background", "n"] + GROUPS, table)


# ------------------------------------------------------------------ checks + summary
def bursts(rows, window_min=2, threshold=6):
    """Flag minutes with suspicious bursts of plays from the same channel (roadmap: spam check)."""
    by = defaultdict(list)
    for r in rows:
        by[r.get("src")].append(r["ts_utc"])
    flags = []
    for src, ts in by.items():
        t = sorted(datetime.fromisoformat(x.replace("Z", "+00:00")) for x in ts)
        j = 0
        for i in range(len(t)):
            while (t[i] - t[j]).total_seconds() > window_min * 60:
                j += 1
            if i - j + 1 >= threshold:
                flags.append((src, t[j].isoformat(), i - j + 1))
    return flags


def summary(rows, out, sample, snapshot):
    sh, n = shares(rows, "final_decision")
    lines = [f"# Release Board results{' (SAMPLE DATA, NOT RESULTS)' if sample else ''}", "",
             f"* Snapshot: {snapshot or 'all rows'} · finished plays: **{n}**",
             f"* Final decision, everyone: yes {pct(sh['approve'])} · yes with conditions {pct(sh['conditions'])} · no {pct(sh['block'])}"]
    for g in GROUPS:
        s2, n2 = shares([r for r in rows if r["group"] == g], "final_decision")
        lines.append(f"  * {GLABEL[g]} (n={n2}): yes {pct(s2['approve'])} · with conditions {pct(s2['conditions'])} · no {pct(s2['block'])}")
    c = Counter(r["final_condition"] for r in rows)
    if c:
        k, v = c.most_common(1)[0]
        lines.append(f"* Most chosen condition: {C.FINAL['conditions'][k]['en']} ({pct(v / n)})")
    secs = sorted(int(r["seconds"]) for r in rows if (r.get("seconds") or "").isdigit())
    if secs:
        lines.append(f"* Median time to finish: {secs[len(secs) // 2] // 60} min {secs[len(secs) // 2] % 60:02d} s (target ≤ 5 min)")
    langs = Counter(r.get("lang") for r in rows)
    lines.append("* Language: " + ", ".join(f"{k} {v}" for k, v in langs.most_common()))
    fl = bursts(rows)
    lines.append(f"* Burst check (≥6 plays from one channel within 2 min): {'none' if not fl else str(len(fl)) + ' windows, see below'}")
    for src, t, k in fl[:20]:
        lines.append(f"  * {src} from {t}: {k} plays")
    lines += ["", "Every number behind the charts is in tables/*.csv.",
              "These results describe the people who chose to play, not Portuguese society."]
    (out / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("  summary.md")


def sample_poll1_and_confusion():
    import random
    random.seed(7)
    poll1 = {"engineer": 46, "driver": 38, "pedestrian": 27, "regulator": 17}
    pairs = []
    acc = {"engineer": .70, "driver": .62, "pedestrian": .58, "regulator": .47}
    for g, k in poll1.items():
        for _ in range(k):
            pairs.append((g, g if random.random() < acc[g] else random.choice([x for x in GROUPS if x != g])))
    return poll1, pairs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "plays.csv"))
    ap.add_argument("--sample", action="store_true", help="use data/sample_plays.csv and watermark everything")
    ap.add_argument("--snapshot", default=None, help="keep plays up to this UTC time, e.g. 2026-11-30T23:59Z")
    ap.add_argument("--poll1", default=None)
    ap.add_argument("--confusion", default=None)
    ap.add_argument("--out", default="charts")
    a = ap.parse_args()
    data = ROOT / "data" / "sample_plays.csv" if a.sample else Path(a.data)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = load(data, a.snapshot)
    if not rows:
        sys.exit(f"No plays found in {data}")
    tag = (f"{'SAMPLE DATA · ' if a.sample else ''}Release Board, Group CS10 · n={len(rows)} finished plays"
           f"{' · snapshot ' + a.snapshot if a.snapshot else ''} · players chose to take part: not a representative sample")
    print(f"{len(rows)} plays from {data}")
    poll1, pairs = (None, None)
    if a.sample:
        poll1, pairs = sample_poll1_and_confusion()
    if a.poll1:
        with open(a.poll1, newline="", encoding="utf-8") as f:
            poll1 = {r["group"]: int(r["n"]) for r in csv.DictReader(f)}
    if a.confusion:
        with open(a.confusion, newline="", encoding="utf-8") as f:
            pairs = [(r["true"], r["pred"]) for r in csv.DictReader(f)]
    chart_final_by_group(rows, out, a.sample, tag)
    chart_rounds_by_group(rows, out, a.sample, tag)
    chart_block_heatmap(rows, out, a.sample, tag)
    chart_evidence(rows, out, a.sample, tag)
    chart_conditions(rows, out, a.sample, tag)
    chart_group_mix(rows, poll1, out, a.sample, tag)
    chart_guess_vs_background(rows, out, a.sample, tag)
    chart_class_vs_online(rows, out, a.sample, tag)
    chart_plays(rows, out, a.sample, tag)
    if pairs:
        chart_confusion(pairs, out, a.sample, "SAMPLE DATA · invented classifier output" if a.sample else "Poll 1 cross-validation")
    summary(rows, out, a.sample, a.snapshot)


if __name__ == "__main__":
    main()
