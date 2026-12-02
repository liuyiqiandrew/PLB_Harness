"""Plot the initial and replication results after report.py finishes."""
import json
from pathlib import Path

import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ARMS = {
    "general_standard": "General + standard",
    "general_discriminating": "General + discriminating",
    "two_approach_standard": "Two approaches + standard",
    "two_approach_discriminating": "Two approaches + discriminating",
}
EFFECTS = {
    "discriminating_after_general": "Reviewer change after general solver",
    "discriminating_after_two_approach": "Reviewer change after two approaches",
    "interaction": "Difference between reviewer gains",
}
WAVES = (
    ("initial", "Original (39 per configuration)", "#4771a0", "o"),
    ("replication", "Replication (65)", "#bd5d28", "s"),
    ("combined", "Pooled (104)", "#222222", "D"),
)


def plot(results, output):
    fig, (left, right) = plt.subplots(1, 2, figsize=(13, 4.7), gridspec_kw={"wspace": .92})
    for offset, (wave, label, color, marker) in zip((-.19, 0, .19), WAVES):
        arms = results[wave]["arms"]
        rates = [100 * arms[a]["on_time"] / arms[a]["attempts"] for a in ARMS]
        left.scatter(rates, [i + offset for i in range(len(ARMS))], color=color, marker=marker,
                     s=42, label=label, zorder=3)
        for i, arm in enumerate(ARMS):
            possible = 100 * arms[arm]["on_time_unknown"] / arms[arm]["attempts"]
            if possible:
                left.hlines(i + offset, rates[i], rates[i] + possible, color=color, linewidth=2)
        for i, key in enumerate(EFFECTS):
            result = results[wave]["effects"][key]
            low, high = result.get("fixed_roster_95_pp_including_unknowns", result["fixed_roster_95_pp"])
            right.hlines(i + offset, low, high, color=color, linewidth=1.5)
            right.plot(result["pp"], i + offset, color=color, marker=marker, markersize=6)
    for ax, names, title in ((left, ARMS.values(), "On-time pass rate"), (right, EFFECTS.values(), "Paired reviewer effects")):
        ax.set_yticks(range(len(names)), labels=list(names))
        ax.set_ylim(len(names) - .5, -.5)
        ax.set_title(title, loc="left", fontweight="bold", pad=12)
        ax.grid(axis="x", color="#dddddd", linewidth=.7)
        ax.set_axisbelow(True)
        ax.tick_params(axis="both", length=0, pad=6)
        ax.spines[["top", "right", "left"]].set_visible(False)
    left.set_xlim(left=0)
    left.set_xlabel("Percent of all planned workflows")
    right.axvline(0, color="#888888", linewidth=1, zorder=0)
    right.set_xlabel("Difference in percentage points")
    fig.subplots_adjust(left=.21, right=.98, top=.78, bottom=.24)
    fig.legend(*left.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False)
    fig.text(.02, .035, "Dots count confirmed passes. Intervals resample paired attempts within each task and cohort and allow both outcomes for missing grades.",
             fontsize=10, color="#444444")
    fig.savefig(output, dpi=170, bbox_inches="tight", pad_inches=.2)
    plt.close(fig)


if __name__ == "__main__":
    plot(json.loads((HERE / "results.json").read_text()), HERE / "replication.png")
