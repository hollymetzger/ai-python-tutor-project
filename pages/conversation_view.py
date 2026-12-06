import json
import os

import streamlit as st

st.title("Conversation History")
st.page_link("app.py", label="Back to tutor")

if not os.path.exists("logs/conversations.jsonl"):
    st.write("No conversations logged yet.")
    st.stop()

with open("logs/conversations.jsonl", encoding="utf-8") as f:
    entries = [json.loads(line) for line in f]

st.write(f"{len(entries)} logged interactions")

for e in entries:
    with st.chat_message("user"):
        st.caption(f"{e['time']} | Mode: {e['mode']}")
        st.markdown(e["student_input"])
    with st.chat_message("assistant"):
        st.markdown(e["tutor_response"])
        st.caption(f"{e['input_tokens']} in / {e['output_tokens']} out tokens | ${e['cost_usd']:.5f}")
