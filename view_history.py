import html
import json

with open("logs/conversations.jsonl", encoding="utf-8") as f:
    entries = [json.loads(line) for line in f]

page = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Tutor Conversation History</title>
<style>
  body { font-family: sans-serif; max-width: 800px; margin: 2em auto; padding: 0 1em; }
  .entry { border: 1px solid #ccc; border-radius: 6px; padding: 1em; margin-bottom: 1.5em; }
  .info { color: #666; font-size: 0.85em; }
  .student { background: #eef4ff; padding: 0.5em; }
  .tutor { background: #f6f6f6; padding: 0.5em; }
  pre { white-space: pre-wrap; margin: 0; font-family: inherit; }
</style>
</head>
<body>
<h1>Tutor Conversation History</h1>
"""

for e in entries:
    page += f"""<div class="entry">
<p class="info">{html.escape(e["time"])} | Mode: {html.escape(e["mode"])} |
{e["input_tokens"]} in / {e["output_tokens"]} out tokens | ${e["cost_usd"]:.5f}</p>
<p><b>Student</b></p>
<div class="student"><pre>{html.escape(e["student_input"])}</pre></div>
<p><b>Tutor</b></p>
<div class="tutor"><pre>{html.escape(e["tutor_response"])}</pre></div>
</div>
"""

page += "</body>\n</html>\n"

with open("history.html", "w", encoding="utf-8") as f:
    f.write(page)
print("Saved history.html with", len(entries), "entries")
