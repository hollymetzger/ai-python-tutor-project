import streamlit as st

from detect_mode import detect_mode
from prompts import AUTO, MODE_DESCRIPTIONS, MODES
from tutor import MODEL, ask

st.title("Intro Python Tutor")

if "messages" not in st.session_state:
    st.session_state.messages = []   # what is shown on screen
    st.session_state.history = []    # what is sent to the model
    st.session_state.totals = {"requests": 0, "input": 0, "output": 0, "cost": 0.0}

choice = st.sidebar.radio("Tutor mode", [AUTO] + MODES)   # first option = default
st.sidebar.caption(MODE_DESCRIPTIONS[choice])
if st.sidebar.button("New conversation"):
    st.session_state.clear()
    st.rerun()

prompt = st.chat_input("Ask the tutor...")
if prompt:
    if choice == AUTO:
        mode = detect_mode(prompt)
        label = f"{mode} (auto)"
    else:
        mode = choice
        label = mode
    with st.spinner("Thinking..."):
        result = ask(mode, prompt, st.session_state.history)

    st.session_state.history.append({"role": "user", "content": prompt})
    st.session_state.history.append({"role": "assistant", "content": result["text"]})
    meta = f"{result['input_tokens']} in / {result['output_tokens']} out tokens, {result['latency_s']:.1f}s, ${result['cost_usd']:.5f}"
    st.session_state.messages.append({"role": "user", "content": f"**[{label}]** {prompt}"})
    st.session_state.messages.append({"role": "assistant", "content": result["text"], "meta": meta})

    t = st.session_state.totals
    t["requests"] += 1
    t["input"] += result["input_tokens"]
    t["output"] += result["output_tokens"]
    t["cost"] += result["cost_usd"]

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if "meta" in m:
            st.caption(m["meta"])

t = st.session_state.totals
st.sidebar.divider()
st.sidebar.write(f"Model: {MODEL}")
st.sidebar.write(f"Requests: {t['requests']}")
st.sidebar.write(f"Input tokens: {t['input']}")
st.sidebar.write(f"Output tokens: {t['output']}")
st.sidebar.write(f"Estimated cost: ${t['cost']:.5f}")
