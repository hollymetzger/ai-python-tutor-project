# Intro Python Tutor

An AI tutor for beginner Python students, built with the OpenAI API and Streamlit.

## Install
```
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Edit `.env` with your API key, name of your chosen model, and its token prices.

## Use
```
streamlit run app.py
```
Type a question or paste code. "Auto detect" picks a mode for you, or choose Concept Explainer, Example Generator, Error Debugger, Code Reviewer, or Exercise Creator. Conversations are logged to `logs/`.

Created by Holly Metzger for COSC 461 with Dr. Li at Towson University, 2026.
