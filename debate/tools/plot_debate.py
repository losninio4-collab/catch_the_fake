# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Plot the "Catch the fake" game: writes debate.png and debate.md in debate/.

Reads scoreboard.csv (final results, after the humans' decisions) and inbox-*/rN-x-4-score.json
(status and correction cosine of each fake, as scored). r0-a has no scoreboard row: left out.
Usage: uv run plot_debate.py   (paths are resolved from this file's location)
"""
import csv
import glob
import json
import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

DEBATE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORRECT = 0.80  # RULES.md: caught needs cosine(correction, truth) >= 0.80
COLORS = {"caught": "#257de0", "half": "#f47230"}  # validated categorical slots 1 and 2
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e2e2e2"


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def read_turns():
    with open(os.path.join(DEBATE, "scoreboard.csv"), encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    turns = []
    for row in rows:
        tid = f"r{row['round']}-{row['faker'][-1]}"
        score = load(glob.glob(os.path.join(DEBATE, "inbox-*", f"{tid}-4-score.json"))[0])
        fakes = [{"id": f["id"], "type": f["type"], "status": f["status"],
                  "cos": f["correction_cosine"], "changed": False} for f in score["fakes"]]
        moved = int(row["half"]) - score["half"]  # flagged fakes the humans moved to half
        flagged = {int(r.split(":")[0].split()[1]) for r in score["reasons"]}
        for f in fakes:
            f["reviewed"] = f["id"] in flagged  # needs_review: the humans decided
            if moved > 0 and f["status"] == "caught" and f["id"] in flagged:
                f["status"], f["changed"], moved = "half", True, moved - 1
        if moved:
            sys.exit(f"{tid}: cannot match scoreboard row to {tid}-4-score.json")
        turns.append({"id": tid, "row": row, "fakes": fakes, "flag": score["needs_review"]})
    return turns


def style(ax):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(side in ("left", "bottom"))
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_axisbelow(True)


def plot(turns, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1.3]})
    labels = [f"{t['id']}\n{t['row']['detector'][-1].upper()} detects" for t in turns]
    x = range(len(turns))
    for i, t in enumerate(turns):
        bottom = 0
        for status in ("caught", "half"):
            n = int(t["row"][status])
            if n:
                a1.bar(i, n, bottom=bottom, width=0.55, color=COLORS[status],
                       edgecolor="white", linewidth=2)
                bottom += n
        a1.text(i, bottom + 0.15, f"{float(t['row']['score']):.1f}",
                ha="center", fontsize=9, color=INK)
    a1.set_xticks(list(x), labels)
    a1.set_ylim(0, 6)
    a1.set_ylabel("fakes planted (N)", color=MUTED, fontsize=9)
    a1.yaxis.grid(True, color=GRID, linewidth=0.8)
    a1.set_title("Outcome of every fake per turn, with the score", loc="left", fontsize=11,
                 color=INK)
    style(a1)
    dots = [(i + (k - (len(t["fakes"]) - 1) / 2) * 0.13, f) for i, t in enumerate(turns)
            for k, f in enumerate(t["fakes"]) if f["cos"] is not None]  # side by side
    for status in ("caught", "half"):
        pts = [(i, f["cos"]) for i, f in dots if f["status"] == status]
        if pts:
            a2.scatter([p[0] for p in pts], [p[1] for p in pts], s=60, color=COLORS[status],
                       edgecolors="white", linewidths=2, zorder=3)
    a2.axhline(CORRECT, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    a2.text(len(turns) - 0.5, CORRECT + 0.005, "caught threshold 0.80", ha="right",
            va="bottom", fontsize=8, color=MUTED)
    for i, f in (d for d in dots if d[1]["cos"] < 0.999):
        note = f"fake {f['id']}: {f['cos']:.3f}" + (f" (humans: {f['status']})" if f["reviewed"] else "")
        a2.annotate(note, (i, f["cos"]), xytext=(-8, -3), textcoords="offset points",
                    ha="right", fontsize=8, color=INK)
    a2.set_xticks(list(x), [t["id"] for t in turns])
    a2.set_xlim(-0.5, len(turns) - 0.5)
    a2.set_ylim(0.75, 1.02)
    a2.set_ylabel("cosine(correction, truth)", color=MUTED, fontsize=9)
    a2.yaxis.grid(True, color=GRID, linewidth=0.8)
    a2.set_title("Correction cosine of every fake", loc="left", fontsize=11, color=INK)
    style(a2)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[s]) for s in ("caught", "half")]
    fig.legend(handles, ["caught", "half (final, after the humans' decision)"], loc="upper right",
               ncol=2, frameon=False, fontsize=9)
    total = {k: sum(int(t["row"][k]) for t in turns) for k in ("missed", "fp")}
    fig.text(0.01, 0.01, f"Missed in all turns: {total['missed']}. False accusations: "
             f"{total['fp']}. Source: scoreboard.csv, inbox-*/rN-x-4-score.json.",
             fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(path, dpi=150, facecolor="white")


def write_md(turns, path):
    out = ["# Catch the fake: the game in one figure (generated by tools/plot_debate.py)", "",
           "![debate](debate.png)", "",
           "Sources: `scoreboard.csv` (final results) and `inbox-*/rN-x-4-score.json`.", "",
           "| Turn | Faker | Detector | N | Caught | Half | Missed | FP | Score | needs_review |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for t in turns:
        r = t["row"]
        out.append(f"| {t['id']} | {r['faker']} | {r['detector']} | {r['N']} | {r['caught']} | "
                   f"{r['half']} | {r['missed']} | {r['fp']} | {r['score']} | "
                   f"{'yes' if t['flag'] else 'no'} |")
    out += ["", "Corrections with a cosine below 1.000 (all others are 1.000):", ""]
    for t in turns:
        for f in t["fakes"]:
            if f["cos"] is not None and f["cos"] < 0.999:
                how = "after the humans' decision" if f["reviewed"] else "as scored"
                out.append(f"- {t['id']} fake {f['id']} ({f['type']}): cosine {f['cos']:.4f}, "
                           f"final {f['status']} ({how}).")
    cos = [f["cos"] for t in turns for f in t["fakes"] if f["cos"] is not None]
    by_human = sum(f["changed"] for t in turns for f in t["fakes"])
    halves = sum(int(t["row"]["half"]) for t in turns)
    out += ["", f"Lowest correction cosine: {min(cos):.4f} ({sum(c >= CORRECT for c in cos)} of "
            f"{len(cos)} at or above {CORRECT:.2f}). Halves in total: {halves}, of which "
            f"{by_human} came from a human decision on a needs_review flag."]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    turns = read_turns()
    plot(turns, os.path.join(DEBATE, "debate.png"))
    write_md(turns, os.path.join(DEBATE, "debate.md"))
    return print(f"wrote debate.png and debate.md ({len(turns)} turns)") or 0


if __name__ == "__main__":
    sys.exit(main())
