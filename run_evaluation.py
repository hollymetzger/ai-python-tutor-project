import csv
import json
import os
import random

from tutor import ask

with open("evaluation/eval_inputs.json", encoding="utf-8") as f:
    items = json.load(f)

# send every input to both the baseline and the specialized prompts
records = []
for item in items:
    for config in ["baseline", "specialized"]:
        print(item["id"], config)
        r = ask(item["mode"], item["input"], specialized=(config == "specialized"), log=False)
        records.append({"id": item["id"], "mode": item["mode"], "config": config,
                        "student_input": item["input"], "response": r["text"],
                        "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"],
                        "cost_usd": r["cost_usd"], "latency_s": r["latency_s"]})

os.makedirs("results", exist_ok=True)
with open("results/evaluation_raw.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

# scoring sheet: shuffled so the scorer doesn't see which prompt made each response
random.seed(42)
rows = records[:]
random.shuffle(rows)
key = {}
with open("results/scoring_sheet.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["item_id", "mode", "student_input", "response",
                     "correctness", "clarity", "educational_usefulness"])
    for i, r in enumerate(rows, 1):
        item_id = f"R{i:02d}"
        key[item_id] = {"id": r["id"], "config": r["config"]}
        writer.writerow([item_id, r["mode"], r["student_input"], r["response"], "", "", ""])

with open("results/scoring_key.json", "w", encoding="utf-8") as f:
    json.dump(key, f, indent=2)
