# Repeat Deviation Guard
An AI agent that remembers pharma manufacturing deviations and warns when a proposed fix has failed before. All data is made up; QA makes the final decision.

## Run
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and add your keys.
3. `streamlit run app.py`

Without both keys the app runs in an offline test mode that does not use Hindsight.

## How Hindsight is used
- `retain` stores every closed case with root cause, fix and outcome.
- `recall` retrieves related cases for a new deviation.
- A Groq model turns only those records into advice. The memory toggle shows the difference.

## Limits
Prototype only: not validated for regulated use, and no user login or audit trail.
