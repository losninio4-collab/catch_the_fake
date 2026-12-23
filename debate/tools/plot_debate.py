# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Plot the "Catch the fake" game: writes debate.png and the generated block of debate.md.

Reads scoreboard.csv (final results, after the humans' decisions) and inbox-*/rN-x-4-score.json
(status and correction cosine of each fake, as scored). r0-a has no scoreboard row: left out.
debate.md is the hand-written final report: only the text between the two MARKERS is replaced,
and if the markers are missing nothing is written to it.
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
AGENTS = ("agent-a", "agent-b")
COLORS = {"agent-a": "#257de0", "agent-b": "#f47230"}  # validated categorical slots 1 and 2
INK, MUTED, GRID = "#1f1f1f", "#6b6b6b", "#e2e2e2"
MARKERS = ("<!-- plot_debate.py:start -->", "<!-- plot_debate.py:end -->")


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
                  "cos": f["correction_cosine"]} for f in score["fakes"]]
        moved = int(row["half"]) - score["half"]  # flagged fakes the humans moved to half
        flagged = {int(r.split(":")[0].split()[1]) for r in score["reasons"]}
        for f in fakes:
            f["reviewed"] = f["id"] in flagged  # needs_review: the humans decided
            if moved > 0 and f["status"] == "caught" and f["reviewed"]:
                f["status"], moved = "half", moved - 1
        if moved:
            sys.exit(f"{tid}: cannot match scoreboard row to {tid}-4-score.json")
        turns.append({"id": tid, "row": row, "fakes": fakes, "flag": score["needs_review"]})
    return turns


def style(ax, title, ylabel):
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(side in ("left", "bottom"))
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.set_axisbelow(True)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_title(title, loc="left", fontsize=11, color=INK)
    ax.set_ylabel(ylabel, color=MUTED, fontsize=9)


def plot(turns, path):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={"width_ratios": [1, 1.3]})
    rounds = sorted({int(t["row"]["round"]) for t in turns})
    n_of = {int(t["row"]["round"]): t["row"]["N"] for t in turns}
    for k, agent in enumerate(AGENTS):
        for t in (t for t in turns if t["row"]["detector"] == agent):
            x, s = int(t["row"]["round"]) + (k - 0.5) * 0.36, float(t["row"]["score"])
            a1.bar(x, s, width=0.34, color=COLORS[agent], edgecolor="white", linewidth=2)
            a1.text(x, s + 0.2, f"{s:.1f}", ha="center", fontsize=9, color=INK)
    a1.set_xticks(rounds, [f"round {r}\nN = {n_of[r]}" for r in rounds])
    a1.set_ylim(0, 11.5)
    style(a1, "Score of each agent as detector", "score (0-10)")

    dots = [(i + (k - (len(t["fakes"]) - 1) / 2) * 0.13, t, f) for i, t in enumerate(turns)
            for k, f in enumerate(t["fakes"]) if f["cos"] is not None]  # side by side
    for x, t, f in dots:
        c, full = COLORS[t["row"]["detector"]], f["status"] == "caught"
        a2.scatter(x, f["cos"], s=60, zorder=3, linewidths=2, color=c if full else "white",
                   edgecolors="white" if full else c)
        if f["reviewed"]:
            a2.annotate(f"fake {f['id']}: {f['cos']:.3f} (humans: {f['status']})", (x, f["cos"]),
                        xytext=(-8, -3), textcoords="offset points", ha="right", fontsize=8,
                        color=INK)
    a2.axhline(CORRECT, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    a2.text(len(turns) - 0.5, CORRECT + 0.005, "caught threshold 0.80", ha="right",
            va="bottom", fontsize=8, color=MUTED)
    a2.set_xticks(range(len(turns)), [f"{t['id']}\n{t['row']['detector'][-1].upper()} detects"
                                      for t in turns])
    a2.set_xlim(-0.5, len(turns) - 0.5)
    a2.set_ylim(0.75, 1.02)
    style(a2, "Correction cosine of every fake (hollow = half)", "cosine(correction, truth)")

    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[a]) for a in AGENTS]
    fig.legend(handles, ["AGENT-A as detector", "AGENT-B as detector"], loc="upper right",
               ncol=2, frameon=False, fontsize=9)
    fig.text(0.01, 0.01, "Final results after the humans' decisions. "
             "Source: scoreboard.csv, inbox-*/rN-x-4-score.json.", fontsize=8, color=MUTED)
    fig.tight_layout(rect=(0, 0.04, 1, 0.93))
    fig.savefig(path, dpi=150, facecolor="white")


def block(turns):
    out = ["| Turn | Faker | Detector | N | Caught | Half | Missed | FP | Score | needs_review |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    for t in turns:
        r = t["row"]
        out.append(f"| {t['id']} | {r['faker']} | {r['detector']} | {r['N']} | {r['caught']} | "
                   f"{r['half']} | {r['missed']} | {r['fp']} | {r['score']} | "
                   f"{'yes' if t['flag'] else 'no'} |")
    totals = {a: sum(float(t["row"]["score"]) for t in turns if t["row"]["detector"] == a)
              for a in AGENTS}
    out += ["", "Total score as detector: " + ", ".join(f"{a} {v:.1f}" for a, v in totals.items())
            + "."]
    cos = [f["cos"] for t in turns for f in t["fakes"] if f["cos"] is not None]
    out.append(f"Correction cosines: lowest {min(cos):.4f}; {sum(c >= CORRECT for c in cos)} of "
               f"{len(cos)} at or above {CORRECT:.2f}.")
    return "\n".join(out)


def update_md(turns, path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read()
    start, end = (text.find(m) for m in MARKERS)
    if start < 0 or end < start:
        return print(f"{path}: markers not found, debate.md left unchanged") or False
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text[:start + len(MARKERS[0])] + "\n" + block(turns) + "\n" + text[end:])
    return True


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    turns = read_turns()
    plot(turns, os.path.join(DEBATE, "debate.png"))
    done = update_md(turns, os.path.join(DEBATE, "debate.md"))
    return print(f"wrote debate.png{' and the debate.md block' if done else ''} ({len(turns)} turns)") or 0


if __name__ == "__main__":
    sys.exit(main())
