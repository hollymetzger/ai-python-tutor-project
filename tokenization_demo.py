import json
import os

import tiktoken

from prompts import BASELINE_PROMPT, GENERAL_PROMPT, MODE_PROMPTS, MODES
from tutor import MODEL

try:
    enc = tiktoken.encoding_for_model(MODEL)
except KeyError:
    enc = tiktoken.get_encoding("o200k_base")   # model not known to tiktoken

question = "Explain what a Python for loop does."
code = "for i in range(5):\n    print(i)"

results = {"model": MODEL, "encoding": enc.name, "samples": {}}
for name, text in [("question", question), ("code", code)]:
    ids = enc.encode(text)
    pieces = [enc.decode([i]) for i in ids]
    results["samples"][name] = {"text": text, "token_ids": ids,
                                "token_count": len(ids), "token_pieces": pieces}
    print(name, ids, len(ids), pieces)

# the instructions are sent with every request, so they add input tokens
results["prompt_tokens"] = {"question": len(enc.encode(question)),
                            "baseline_prompt": len(enc.encode(BASELINE_PROMPT)),
                            "general_prompt": len(enc.encode(GENERAL_PROMPT))}
for m in MODES:
    results["prompt_tokens"][m] = len(enc.encode(GENERAL_PROMPT + "\n" + MODE_PROMPTS[m]))
print(results["prompt_tokens"])

os.makedirs("results", exist_ok=True)
with open("results/tokenization.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)
