# Data Quality Agent (Google ADK)

An AI agent built with Google's **Agent Development Kit (ADK)** and Gemini that audits CSV datasets
and explains data-quality problems in plain English.

## What it does
The agent profiles a dataset, then decides which checks to run and writes a short report with
severity and suggested fixes.

| Tool | Purpose |
|------|---------|
| `profile_dataset` | Row count, column types, null counts |
| `check_duplicates` | Duplicate records on key columns |
| `check_outliers` | Numeric outliers (IQR rule) |
| `check_allowed_values` | Invalid / misspelled categorical values |

The check logic lives in `dq_agent/checks.py` (pure pandas, unit-tested without any LLM call).
File access is restricted to `data/` to prevent path traversal.

## Sample data
`data/claims_sample.csv` is **synthetic** healthcare-style claims data with deliberately injected
issues: an extreme amount, a negative amount, a typo (`Aproved`), an invalid status, missing
patient IDs and duplicate claims.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp dq_agent/.env.example dq_agent/.env               # add your Google AI Studio API key
python -m pytest                                     # unit tests
adk web                                              # chat UI at http://localhost:8000
```
Select `dq_agent` and ask: *"Audit claims_sample.csv. Claim ID is the key; valid statuses are Approved, Denied, Pending."*

## My role
Designed the architecture, tools and guardrails, wrote the tests, and built the agent end to end.

## Ideas for next steps
- Read from S3/Athena instead of local CSV
- Add schema-contract checks and a Slack/email summary
- Add ADK evaluation sets to score agent behaviour
