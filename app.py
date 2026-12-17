import os
import datetime as dt
import streamlit as st
from dotenv import load_dotenv
from data import CASES, as_text

load_dotenv()

def get_config(key, default=None):
    try:
        return st.secrets.get(key, os.getenv(key, default))
    except Exception:
        return os.getenv(key, default)

LIVE = bool(
    get_config("HINDSIGHT_API_KEY")
    and get_config("GROQ_API_KEY")
)

BANK = get_config("BANK_ID", "repeat-deviation-guard")
EQUIPMENT = ["Tablet Press 3", "Tablet Press 1", "Coating Pan 2"]
st.set_page_config(page_title="Repeat Deviation Guard", page_icon="💊", layout="wide")
st.session_state.setdefault("local", [])

def hindsight(method, **kw):
    from hindsight_client import Hindsight
    client = Hindsight(base_url=get_config("HINDSIGHT_URL", "https://api.hindsight.vectorize.io"),
                       api_key=get_config("HINDSIGHT_API_KEY"))
    try:
        return getattr(client, method)(bank_id=BANK, **kw)
    finally:
        client.close()

def save(text):
    if LIVE:
        hindsight("retain", content=text)
    else:
        st.session_state.local.append(text)

def recall(equipment, problem):
    if LIVE:
        found = hindsight("recall", query=f"Past deviations, fixes and recurrence for {equipment}: {problem}")
        return [r.text for r in found.results][:12]
    return [t for t in st.session_state.local if equipment in t]

def advise(equipment, problem, history):
    if not LIVE:
        return ("**Offline test mode.** Add API keys to get AI advice.\n\n" +
                ("Review the past cases below, especially fixes marked FAILED."
                 if history else "No history. Check material, machine settings and operator steps."))
    from groq import Groq
    past = "\n".join(history) or "No past cases available."
    prompt = f"""You help a pharma QA investigator. Equipment: {equipment}. New deviation: {problem}
Past records:
{past}
Reply in short sections: Seen before? / Fixes that failed / Fixes that worked / Check first.
Cite case IDs from the records only. If there are no records, say so and give general checks.
Never invent history. The QA person makes the final decision."""
    out = Groq(api_key=get_config("GROQ_API_KEY")).chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{"role": "user", "content": prompt}])
    return out.choices[0].message.content

st.title("Repeat Deviation Guard")
st.write("Warns QA when a proposed fix has already failed. All data here is made up.")

with st.sidebar:
    st.header("Memory")
    use_memory = st.toggle("Use Hindsight memory", value=True)
    st.write("Connected to Hindsight and Groq" if LIVE else "Offline test mode (not Hindsight)")
    if st.button(f"Load {len(CASES)} sample cases"):
        try:
            with st.spinner("Saving cases"):
                for c in CASES:
                    save(as_text(c))
            st.success("Sample cases saved")
        except Exception as e:
            st.error(f"Could not save: {e}")
    st.caption("Load once per memory bank.")

check, close, how = st.tabs(["Check a deviation", "Close a case", "How memory works"])

with check:
    equipment = st.selectbox("Equipment", EQUIPMENT)
    problem = st.text_area("What went wrong?", "Tablet weight variation outside limits during compression")
    if st.button("Investigate", type="primary") and problem.strip():
        try:
            with st.spinner("Checking"):
                history = recall(equipment, problem) if use_memory else []
                answer = advise(equipment, problem, history)
            left, right = st.columns([3, 2])
            left.subheader("Advice")
            left.markdown(answer)
            right.subheader(f"Recalled memories: {len(history)}")
            for h in history:
                right.info(h)
        except Exception as e:
            st.error(f"Check your keys and internet, then retry. Details: {e}")

with close:
    with st.form("close", clear_on_submit=True):
        cid = st.text_input("Case ID", "DEV-101")
        eq = st.selectbox("Equipment ", EQUIPMENT)
        prob = st.text_input("Problem")
        cause = st.text_input("Root cause")
        fix = st.text_input("Fix applied (CAPA)")
        result = st.radio("Did the fix work?", ["WORKED", "FAILED"], horizontal=True)
        if st.form_submit_button("Save to memory"):
            if all([cid, prob, cause, fix]):
                try:
                    save(as_text((cid, str(dt.date.today()), eq, prob, cause, fix, result)))
                    st.success(f"{cid} saved. Investigate again to see it used.")
                except Exception as e:
                    st.error(f"Could not save: {e}")
            else:
                st.warning("Fill in every field.")

with how:
    st.markdown("""1. **Retain:** each closed case is saved with its cause, fix and outcome.
2. **Recall:** a new deviation pulls up related past cases.
3. **Advise:** the AI model uses only those records and flags failed fixes.

Turn memory off in the sidebar to compare.""")
