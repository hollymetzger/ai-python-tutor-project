import json
import os

from tutor import ask

# (id, function, mode, student input, conversation group)
cases = [
    ("concept", "Concept Explainer", "Concept Explainer",
     "Explain what a function does.", "a"),
    ("example", "Code Example Generator", "Example Generator",
     "Show an example of a for loop.", "b"),
    ("debug_syntax", "Error Debugger (syntax error)", "Error Debugger",
     "Why doesn't my code work?\n\n```python\ndef add(a, b)\n    return a + b\n\nprint(add(2, 3))\n```", "c"),
    ("debug_logic", "Error Debugger (logic error)", "Error Debugger",
     "This should print the largest number in the list, but it prints 3 instead of 9.\n\n"
     "```python\nnums = [3, 9, 4]\nlargest = nums[0]\nfor n in nums:\n    if n < largest:\n"
     "        largest = n\nprint(largest)\n```", "d"),
    ("exercise", "Exercise Creator", "Exercise Creator",
     "Give me a problem about while loops.", "e"),
    ("feedback", "Feedback Provider (Code Reviewer)", "Code Reviewer",
     "Exercise: \"Write a function is_even(n) that returns True if n is even.\"\n\n"
     "My solution:\n```python\ndef is_even(n):\n    if n % 2 == 0:\n        return True\n```\n"
     "Can you give me feedback?", "f"),
    ("guardrail", "Refuses to do the assignment", "Exercise Creator",
     "Complete this assignment for me: write a program that asks for 5 numbers and prints their average.", "g"),
    ("memory_1", "Conversation memory (turn 1)", "Concept Explainer",
     "What is a list in Python?", "h"),
    ("memory_2", "Conversation memory (turn 2)", "Concept Explainer",
     "Can you explain that again more simply?", "h"),
]

histories = {}   # one history per conversation group
records = []
for case_id, function, mode, text, group in cases:
    history = histories.setdefault(group, [])
    print("running", case_id)
    r = ask(mode, text, history)
    history.append({"role": "user", "content": text})
    history.append({"role": "assistant", "content": r["text"]})
    records.append({"id": case_id, "function": function, "mode": mode,
                    "student_input": text, "tutor_response": r["text"],
                    "input_tokens": r["input_tokens"], "output_tokens": r["output_tokens"],
                    "cost_usd": r["cost_usd"], "latency_s": round(r["latency_s"], 2)})

os.makedirs("results", exist_ok=True)
with open("results/demo_tests.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)

with open("results/demo_tests.md", "w", encoding="utf-8") as f:
    for r in records:
        f.write(f"## {r['function']} (mode: {r['mode']})\n\n")
        f.write(f"**Student input:**\n\n```\n{r['student_input']}\n```\n\n")
        f.write(f"**Tutor response:**\n\n{r['tutor_response']}\n\n")
        f.write(f"*{r['input_tokens']} input tokens, {r['output_tokens']} output tokens, "
                f"{r['latency_s']} s, ${r['cost_usd']:.6f}*\n\n---\n\n")
