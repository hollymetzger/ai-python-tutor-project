import re

# a message counts as code if it has a code fence, a def line,
# a line like "if x > 5:" / "for i in range(3):", or a line starting with print( / return / import
CODE_PATTERNS = [
    r"```",
    r"\bdef \w+\(",
    r"^\s*(for|while|if|elif|else|try|except|class)\b.*:\s*$",
    r"^\s*(print\(|return\b|import \w+)",
]
FEEDBACK_WORDS = ["feedback", "my solution", "my attempt", "i wrote", "how did i do", "review",
                  "is this good", "is this right", "is that right", "is it right", "is it correct", "check my"]
ERROR_WORDS = ["error", "traceback", "bug", "wrong", "doesn't work", "not working"]
EXERCISE_WORDS = ["practice", "exercise", "quiz", "problem about"]
EXAMPLE_WORDS = ["example", "sample", "show me"]


def has_code(text):
    return any(re.search(p, text, re.MULTILINE) for p in CODE_PATTERNS)


def detect_mode(text):
    t = text.lower()
    code = has_code(text)
    # code plus a request for feedback = Code Reviewer, other code or error talk = Error Debugger
    if code and any(w in t for w in FEEDBACK_WORDS):
        return "Code Reviewer"
    if code or any(w in t for w in ERROR_WORDS):
        return "Error Debugger"
    if any(w in t for w in EXERCISE_WORDS):
        return "Exercise Creator"
    if any(w in t for w in EXAMPLE_WORDS):
        return "Example Generator"
    return "Concept Explainer"   # "explain" and everything else
