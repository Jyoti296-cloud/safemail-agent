# SafeMail Agent

An email assistant agent with a guard that checks every action before it runs.
Each action gets one of three decisions: ALLOWED, BLOCKED or CHALLENGED
(needs user approval), with a reason.

Built for the AgntID hackathon to test how runtime permission checks handle
risky intent, prompt injection and edge cases. All emails are fake test data.

## Features
- Email tools: read inbox, draft reply, send, forward
- guard() function that decides allow, block or challenge for each tool call
- Streamlit web app with live activity cards and a decision log
- Mock mode, so it runs without an LLM API key
- Downloadable CSV log of every decision

## Run it
pip install streamlit pandas
python -m streamlit run app.py

## Findings
(To be filled in after testing with AgntID.)