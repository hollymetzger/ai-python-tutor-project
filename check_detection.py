import json

from detect_mode import detect_mode

with open("evaluation/eval_inputs.json", encoding="utf-8") as f:
    items = json.load(f)

correct = 0
for item in items:
    guess = detect_mode(item["input"])
    if guess == item["mode"]:
        correct += 1
    print(item["id"], item["mode"], "->", guess)
print(correct, "of", len(items), "detected correctly")
