# Where this data comes from

The four files in this folder are copied unchanged from the retail domain of **τ²-bench** by Sierra Research
(`data/tau2/domains/retail/` in https://github.com/sierra-research/tau2-bench, MIT licence, copied on 26 Nov 2026):

- `db.json`: the store's database: 500 customers, 50 products with their variants, 1,000 orders.
- `policy.md`: the store's policy for its support agents.
- `tasks.json`: 114 support requests. Each has what the customer wants, and the tool calls a correct agent would make.
- `split_tasks.json`: which tasks are for developing (74) and which are held back for the final test (40).

`../../store.py` is our own short port of the benchmark's store logic (`src/tau2/domains/retail/tools.py`), written
with the Python standard library only. We run the customer with our own simulator, so our pass rates are **not**
comparable with the benchmark's public leaderboard. They are comparable with each other, which is what we need.

`../plain_cancellations.json` is **ours**, not the benchmark's: ten plain "please cancel my order" requests written
from the store's own records, used in step 5 to compare a fixed workflow with an agent.
