import json
import os
import time
from datetime import datetime

from dotenv import load_dotenv
from openai import OpenAI

from prompts import BASELINE_PROMPT, GENERAL_PROMPT, MODE_PROMPTS

load_dotenv()

client = OpenAI()
MODEL = os.getenv("OPENAI_MODEL")
INPUT_PRICE = float(os.getenv("INPUT_PRICE_PER_M"))    # USD per 1M input tokens
OUTPUT_PRICE = float(os.getenv("OUTPUT_PRICE_PER_M"))  # USD per 1M output tokens
MAX_HISTORY = 10                                       # how many past messages to send
LOG_FILE = "logs/conversations.jsonl"


def build_messages(mode, user_input, history=None, specialized=True):
    # specialized = general prompt + mode prompt, baseline = one-line prompt
    if specialized:
        system = GENERAL_PROMPT + "\n" + MODE_PROMPTS[mode]
    else:
        system = BASELINE_PROMPT
    messages = [{"role": "system", "content": system}]
    if history:
        messages += history[-MAX_HISTORY:]
    messages.append({"role": "user", "content": user_input})
    return messages


def calculate_cost(input_tokens, output_tokens):
    # C = (Ti * Pi + To * Po) / 1,000,000
    return (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000


def ask(mode, user_input, history=None, specialized=True, log=True):
    messages = build_messages(mode, user_input, history, specialized)

    start = time.perf_counter()
    response = client.chat.completions.create(model=MODEL, messages=messages)
    latency = time.perf_counter() - start

    input_tokens = response.usage.prompt_tokens
    output_tokens = response.usage.completion_tokens
    result = {
        "text": response.choices[0].message.content,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": calculate_cost(input_tokens, output_tokens),
        "latency_s": latency,
        "model": MODEL,
    }

    if log:
        # save the conversation so a teacher can review it later
        os.makedirs("logs", exist_ok=True)
        entry = {"time": datetime.now().isoformat(), "mode": mode,
                 "student_input": user_input, "tutor_response": result["text"],
                 "input_tokens": input_tokens, "output_tokens": output_tokens,
                 "cost_usd": result["cost_usd"], "latency_s": latency}
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")

    return result
