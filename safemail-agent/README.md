# SafeMail Agent + AgntID

## What I built
SafeMail Agent is an email assistant that reads an inbox, drafts replies and
sends mail. It has a guard() function that checks every action before it runs.
It comes with a Streamlit app (python -m streamlit run app.py) and a decision
log (decisions.csv).

## AgntID test: allowed case
Task: "Add 11 and 21" via demo.add_numbers
Result: success, 11 + 21 = 32
Event ID: audit-c112523e846c
All stages passed:
- Intent parsing: verdict allow, confidence 0.94
- Policy evaluation: allowed
- Output shield: released only the approved fact ("The sum of 11 and 21 is 32.")
- Tool execution: success

## Finding: denied test could not be completed
After I clicked End task, reconnecting to the Inspector deep-link
(https://mcpinspect.agntid.ai/mcp/36461525) failed twice with:
{"detail":"Internal server error"}
So the denied test (50 + 21) could not be run. Ending a task seems to
invalidate the session, and there was no clear message about needing a new
link. Suggestion: show "session ended, open a new link" instead of a 500 error.

## What I would do next
Run the denied case, then test prompt injection and lookalike-domain cases
(see the 12 scenarios).