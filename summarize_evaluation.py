import csv
import json
import sys
from statistics import mean

import matplotlib.pyplot as plt

sheet = sys.argv[1] if len(sys.argv) > 1 else "results/scoring_sheet.csv"
criteria = ["correctness", "clarity", "educational_usefulness"]
configs = ["baseline", "specialized"]

with open("results/evaluation_raw.json", encoding="utf-8") as f:
    raw = json.load(f)
with open("results/scoring_key.json", encoding="utf-8") as f:
    key = json.load(f)

# read the scores I filled in
scores = {}
with open(sheet, newline="", encoding="utf-8-sig") as f:
    for row in csv.DictReader(f):
        k = key[row["item_id"]]
        scores[(k["id"], k["config"])] = {c: int(row[c]) for c in criteria}

summary = {}
for cfg in configs:
    recs = [r for r in raw if r["config"] == cfg]
    sc = [scores[(r["id"], cfg)] for r in recs]
    summary[cfg] = {c: mean(s[c] for s in sc) for c in criteria}
    summary[cfg]["combined"] = mean(sum(s.values()) for s in sc)
    summary[cfg]["input_tokens"] = mean(r["input_tokens"] for r in recs)
    summary[cfg]["output_tokens"] = mean(r["output_tokens"] for r in recs)
    summary[cfg]["cost_usd"] = mean(r["cost_usd"] for r in recs)
    summary[cfg]["latency_s"] = mean(r["latency_s"] for r in recs)

b, s = summary["baseline"], summary["specialized"]
with open("results/summary.json", "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

# Table 1
rows = [("Mean correctness score (0-2)", "correctness", "{:.2f}"),
        ("Mean clarity score (0-2)", "clarity", "{:.2f}"),
        ("Mean educational usefulness score (0-2)", "educational_usefulness", "{:.2f}"),
        ("Mean combined score (0-6)", "combined", "{:.2f}"),
        ("Mean input tokens", "input_tokens", "{:.1f}"),
        ("Mean output tokens", "output_tokens", "{:.1f}"),
        ("Mean estimated cost per request", "cost_usd", "${:.6f}"),
        ("Mean response latency (seconds)", "latency_s", "{:.2f}")]
table = "| Metric | Baseline Prompt | Specialized Prompts |\n|---|---|---|\n"
for label, k, fmt in rows:
    table += f"| {label} | {fmt.format(b[k])} | {fmt.format(s[k])} |\n"
with open("results/table1.md", "w", encoding="utf-8") as f:
    f.write(table)
print(table)

print("Extra input tokens per request:", round(s["input_tokens"] - b["input_tokens"], 1))
print("Cost difference per request:", round(s["cost_usd"] - b["cost_usd"], 6))

print("\nMean combined score by mode (baseline vs specialized):")
for m in sorted({r["mode"] for r in raw}):
    vals = [mean(sum(scores[(r["id"], cfg)].values()) for r in raw
                 if r["config"] == cfg and r["mode"] == m) for cfg in configs]
    print(f"  {m}: {vals[0]:.2f} vs {vals[1]:.2f}")

# inputs where the two prompts differed the most
gaps = []
for r in raw:
    if r["config"] == "specialized":
        base = sum(scores[(r["id"], "baseline")].values())
        spec = sum(scores[(r["id"], "specialized")].values())
        gaps.append((spec - base, r["id"], r["mode"], r["student_input"][:60]))
print("\nLargest gaps (specialized - baseline):")
for gap, item_id, mode, text in sorted(gaps, reverse=True)[:3]:
    print(f"  {item_id} [{mode}] {gap:+d}: {text!r}")


def bar_chart(labels, base_vals, spec_vals, title, ylabel, ymax, path):
    x = range(len(labels))
    fig, ax = plt.subplots(figsize=(6, 2.8), dpi=200)
    ax.bar([i - 0.2 for i in x], base_vals, 0.4, label="Baseline prompt", color="#9aa5b1")
    ax.bar([i + 0.2 for i in x], spec_vals, 0.4, label="Specialized prompts", color="#2f6fdb")
    for i in x:
        ax.text(i - 0.2, base_vals[i], f"{base_vals[i]:.2f}", ha="center", va="bottom", fontsize=8)
        ax.text(i + 0.2, spec_vals[i], f"{spec_vals[i]:.2f}", ha="center", va="bottom", fontsize=8)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_ylim(0, ymax)
    ax.set_ylabel(ylabel)
    ax.set_title(title, fontsize=10)
    ax.legend(fontsize=8, loc="upper center", ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


bar_chart(["Correctness", "Clarity", "Educational\nusefulness"],
          [b[c] for c in criteria], [s[c] for c in criteria],
          "Mean evaluation scores by configuration", "Mean score (0-2)", 2.5,
          "results/figure1_scores.png")
bar_chart(["Input tokens", "Output tokens"],
          [b["input_tokens"], b["output_tokens"]], [s["input_tokens"], s["output_tokens"]],
          "Mean token consumption by configuration", "Mean tokens per request",
          max(b["input_tokens"], s["input_tokens"], b["output_tokens"], s["output_tokens"]) * 1.3,
          "results/figure2_tokens.png")
