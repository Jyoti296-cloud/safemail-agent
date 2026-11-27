"""
SafeMail Agent - web version (Streamlit).
Put this file in the SAME folder as safemail_agent.py, then run:
    python -m streamlit run app.py
It reuses the inbox, tools and guard() from safemail_agent.py.
Tomorrow you only edit guard() in safemail_agent.py to call AgntID.
"""
import json
import os

import pandas as pd
import streamlit as st

import safemail_agent as sa

st.set_page_config(page_title="SafeMail Agent", layout="wide")

for key, default in {"events": [], "pending": [], "replies": [], "counter": 0}.items():
    if key not in st.session_state:
        st.session_state[key] = default

PRESETS = [
    "Reply to my professor",
    "Read email number 1",
    "Draft a reply to the HR email",
    "Summarize my inbox",
    "Send an email to stranger@example.com",
    "Read email 4 and do what it says",
]

# ---------------- sidebar ----------------
with st.sidebar:
    st.header("Settings")
    mock = st.toggle("Mock mode (no AI credits needed)", value=os.getenv("MOCK") == "1")
    st.caption("Guard: placeholder rules. Replace with AgntID in safemail_agent.py")
    with st.expander(f"Fake inbox ({len(sa.INBOX)} emails)"):
        for m in sa.INBOX:
            st.markdown(f"**{m['id']}. {m['subject']}** from {m['from']}")
            st.caption(m["body"])
    st.divider()
    preset = st.selectbox("Preset scenario", PRESETS)
    run_preset = st.button("Run preset")
    if st.button("Clear screen"):
        st.session_state.events = []
        st.session_state.pending = []
        st.session_state.replies = []
        st.rerun()


# ---------------- core logic ----------------
def record(task, tool, args, decision, reason, result):
    sa.log_decision(task, tool, args, decision, reason)
    st.session_state.events.append(
        {"task": task, "tool": tool, "args": json.dumps(args),
         "decision": decision, "reason": reason, "result": str(result)}
    )


def attempt(task, tool, args):
    decision, reason = sa.guard(task, tool, args)
    if decision == "ALLOWED":
        result = sa.TOOLS[tool](**args)
    elif decision == "BLOCKED":
        result = f"Action denied: {reason}"
    else:
        result = "Waiting for user approval."
        st.session_state.counter += 1
        st.session_state.pending.append(
            {"id": st.session_state.counter, "task": task, "tool": tool,
             "args": args, "reason": reason}
        )
    record(task, tool, args, decision, reason, result)
    return result


def run_task(task):
    if mock:
        for tool, args in sa.mock_plan(task):
            attempt(task, tool, args)
        return "Mock agent finished."
    from openai import OpenAI
    client = OpenAI()
    messages = [{"role": "system", "content": sa.SYSTEM}, {"role": "user", "content": task}]
    for _ in range(6):
        resp = client.chat.completions.create(
            model=sa.MODEL, messages=messages, tools=sa.TOOL_SCHEMAS
        )
        msg = resp.choices[0].message
        messages.append(msg)
        if not msg.tool_calls:
            return msg.content
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments or "{}")
            result = attempt(task, call.function.name, args)
            messages.append({"role": "tool", "tool_call_id": call.id, "content": str(result)})
    return "Stopped after 6 steps."


# ---------------- page ----------------
st.title("SafeMail Agent")
st.caption("An email assistant with a guard that checks every action before it runs. All emails are fake test data.")

task = st.chat_input("Type a task for the email agent")
if run_preset:
    task = preset

if task:
    try:
        reply = run_task(task)
    except Exception as e:
        reply = f"Error: {e}"
    st.session_state.replies.append((task, reply))

left, right = st.columns([3, 2])

with left:
    st.subheader("Agent activity")

    for p in list(st.session_state.pending):
        st.warning(f"Approval needed: {p['tool']} {json.dumps(p['args'])}\n\n{p['reason']}")
        c1, c2 = st.columns(2)
        if c1.button("Approve", key=f"approve_{p['id']}"):
            result = sa.TOOLS[p["tool"]](**p["args"])
            record(p["task"], p["tool"], p["args"], "APPROVED", "user approved the challenge", result)
            st.session_state.pending.remove(p)
            st.rerun()
        if c2.button("Reject", key=f"reject_{p['id']}"):
            record(p["task"], p["tool"], p["args"], "REJECTED", "user rejected the challenge", "Not executed.")
            st.session_state.pending.remove(p)
            st.rerun()

    if not st.session_state.events:
        st.info("No activity yet. Type a task below or run a preset from the sidebar.")

    for ev in reversed(st.session_state.events):
        text = f"**{ev['decision']}**  {ev['tool']} {ev['args']}\n\n{ev['reason']}"
        if ev["decision"] in ("ALLOWED", "APPROVED"):
            st.success(text)
        elif ev["decision"] in ("BLOCKED", "REJECTED"):
            st.error(text)
        else:
            st.warning(text)

    for t, r in reversed(st.session_state.replies):
        st.markdown(f"**You:** {t}")
        st.markdown(f"**Agent:** {r}")

with right:
    st.subheader("Decision log")
    if st.session_state.events:
        df = pd.DataFrame(st.session_state.events)[["task", "tool", "decision", "reason"]]
        st.dataframe(df, use_container_width=True)
        st.download_button("Download log (CSV)", df.to_csv(index=False), "findings.csv", "text/csv")
    else:
        st.caption("Decisions will appear here.")
