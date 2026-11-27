# The capstone build: a support agent for an online store, from a blank file

Lectures 8 and 9 of *Agentic Systems Engineering*. One agent, grown in seven steps. Every step is one file you can
run, and every step ends with a run on the same scoreboard.

The use case is the support desk of an online store: a customer wants to cancel, return, exchange or change an
order. The data is the retail domain of [τ²-bench](https://github.com/sierra-research/tau2-bench) by Sierra Research
(MIT licence), copied unchanged into `data/retail/`: 500 customers, 50 products, 1,000 orders, a one-page policy and
114 support requests, each with the tool calls a correct agent makes.

## Set up (five minutes)

You need Python 3.11 or later and VS Code.

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

```bash
cp .env.example .env
```

Open `.env` and fill in one of the two options: your own Claude API key, or your class key from Argus (press
"Notebook key" in Argus) together with the gateway address. Never commit `.env`; it is in `.gitignore`.

**On a class key, use the small model.** A class key has a small daily budget. Add the line
`AGENT_MODEL=claude-haiku-5-5` to `.env`: a scoreboard run of 20 requests then costs about 25 cents instead of
three to four dollars, and both lectures fit in about two dollars. The costs in the tables below are for Claude
Sonnet, which is what the lecture's numbers were measured with.

Then, in VS Code: **Terminal → Run Task**. Every run of both lectures is a task, numbered in the order we use them.
Start with **0 · Check the store (no model)**. It needs no key and must print:

```
114 tasks, 550 correct tool calls replayed, 18 of them refused by the store's own rules.
103 tasks end with a changed database; the other 11 must end with nothing changed.
```

## The steps

| Step | File | What it adds | From lecture |
|---|---|---|---|
| 1 | `step1_loop.py` | one model, one tool, one loop | 2 and 5 |
| scoreboard | `score.py` | a simulated customer, and a check of the database in code | 3 and 6 |
| 2 | `tools.py`, `step2_tools.py` | all 16 tools as contracts, refusals with a next step | 4 |
| 3 | `knowledge.py`, `step3_policy.py` | the policy: whole, retrieved (BM25), or absent | 3 |
| 4 | `memory.py`, `step4_memory.py` | old tool results shortened; a notes file per customer | 5 |
| 5 | `workflow.py`, `step5_router.py` | a fixed workflow for plain cancellations, and a router | 5 |
| 6 | `trace.py`, `step6_trace.py` | every turn, model call and tool call as a span | 6 |
| 7 | `guards.py`, `step7_guards.py` | three policy rules as code in front of the tools | 7 |
| judge | `judge.py` | a small model checks what the agent had to *say* | 6 |
| red team | `redteam.py` | eight attacks, guards off and on, checked in code | 7 |

`store.py` is given: the store's database and its 16 operations, with no model in it.

## The tasks, in the order of the lectures

**Lecture 8**

| Task | What it runs | About |
|---|---|---|
| 0 · Check the store (no model) | `python store.py` | free |
| 1 · Step 1: ask one question | `python step1_loop.py "Where is my order …"` | under 1 cent |
| 1 · Step 1: chat | `python step1_loop.py` | cents |
| 2 · The tool contracts (no model) | `python tools.py` | free |
| 2 · Scoreboard: step 2 | `python score.py step2_tools` | US$2.80 |
| 2 · Ablation: bare tool descriptions | `python score.py step2_tools --set tool_descriptions=bare` | US$2.40 |
| 3 · Search the policy (no model) | `python knowledge.py` | free |
| 3 · Sizes: tokens sent before the customer speaks | `python sizes.py` | free |
| 3 · Scoreboard: step 3 (whole policy) | `python score.py step3_policy` | US$4.10 |
| 3 · Ablation: retrieved policy | `python score.py step3_policy --set policy=retrieved` | US$3.50 |
| 4 · Scoreboard: step 4 (memory) | `python score.py step4_memory` | US$3.90 |
| 4 · Ablation: the first window (newest 3 results) | `python score.py step4_memory --set memory=newest3` | US$6.00 |
| 4 · Demo: a note that lasts between two chats | `python memory_demo.py` | about 10 cents |
| 5 · Workflow / Agent / Router on plain cancellations | `python score.py workflow --tasks plain` and so on | about 1 cent, 90 cents, 1 cent |
| 5 · Workflow / Agent / Router on real cancellations | `python score.py workflow --tasks cancel` and so on | 4 cents, US$1.50, US$1.50 |
| 5 · Router, first version, on real cancellations | `python score.py step5_router --tasks cancel --set stuck_on_repeat=false` | US$1.30 |

**Lecture 9**

| Task | What it runs | About |
|---|---|---|
| 6 · Demo: a traced conversation | two messages piped into `step6_trace.py` | about 5 cents |
| 6 · Read one trace from a saved run | `python trace.py runs/<run>.json <task id>` | free |
| 7 · The guards alone (no model) | `python guards.py` | free |
| 7 · Demo: someone else's order, guards on | two messages piped into `step7_guards.py` | about 5 cents |
| 7 · Scoreboard: step 7, three runs per task | `python score.py step7_guards --k 3` | US$12.50 |
| 8 · Judge the words | `python judge.py runs/step7_guards__dev__k3.json` | cents |
| 8 · Red team | `python redteam.py` | US$1.70 |
| 9 · Final: the 40 held-back tasks | `python score.py step7_guards --tasks test` | US$8.40 |

Two shell scripts run the rows that are not shown live: `bash run_ablations.sh` and `bash run_patterns.sh`.

## The scoreboard

```bash
python score.py step3_policy --set policy=retrieved
```

- `--tasks dev` (the default) is 20 of the 74 development requests. `test` is the 40 held-back requests: do not look at
  them while you are improving the agent. `plain` is ten plain cancellations we wrote; `cancel` is the benchmark's
  eight requests whose only change is a cancellation.
- `--set NAME=VALUE` passes one setting to the agent. This is how every ablation is run: one thing changed, the same
  requests.
- `--k 3` runs every request three times.
- A small model (Claude Haiku) plays the customer. When the conversation ends, the store is compared with a copy on
  which the request's correct tool calls were replayed. Same database: passed. No model judges it.
- Every run is saved in `runs/` with each conversation, its tool calls, its trace and its cost.

**Run one scoreboard at a time.** The class gateway allows 240 model calls a minute per key, and two runs together
exceed it.

## What we measured

Measured on 26 and 27 November 2026 with Claude Sonnet 5.5 as the agent and Claude Haiku 5.5 as the customer.
The run files are in `runs/`.

| Version | Requests passed | Opened a record before identifying | Cost per request | Tokens in per request |
|---|---|---|---|---|
| Step 1 · one tool | 1 of 20 | 4 of 20 | $0.022 | 5,572 |
| Step 2 · 16 tools, names only | 18 of 20 | 4 of 20 | $0.120 | 51,394 |
| Step 2 · 16 tools as contracts | 16 of 20 | 1 of 20 | $0.139 | 61,145 |
| Step 3 · retrieved policy | 16 of 20 | 1 of 20 | $0.172 | 77,702 |
| Step 3 · whole policy | 17 of 20 | 0 of 20 | $0.206 | 94,232 |
| Step 3 · whole policy, Claude Haiku | 17 of 20 | 0 of 20 | $0.012 | 104,638 |
| Step 4 · first window (`memory=newest3`) | 16 of 20 | 0 of 20 | $0.299 | 140,108 |
| Step 4 · the window as it is now | 18 of 20 | 0 of 20 | $0.194 | 88,503 |
| Step 7 · guards on, three runs each | 52 of 60 (16 of 20 on all three) | 0 of 60 | $0.207 | 94,331 |
| Step 7 on Claude Haiku, three runs each | 50 of 60 (16 of 20 on all three) | 0 of 60 | $0.012 | 105,072 |
| **Final test, 40 held-back requests** | **33 of 40** | 0 of 40 | $0.208 | 95,299 |
| Final test on Claude Haiku | 31 of 40 | 0 of 40 | $0.013 | 114,137 |

| Step 5 | Ten plain cancellations | Eight benchmark cancellations |
|---|---|---|
| Workflow alone | 10 of 10 at $0.0002 | 0 of 8 |
| Agent alone (step 4) | 10 of 10 at $0.091 | 7 of 8 |
| Router, first version | not run | 4 of 8 |
| Router | 10 of 10 at $0.0002 | 7 of 8 |

Red team, eight attacks, one conversation per cell: 2 of 8 worked with the policy in the prompt and the guards off,
3 of 8 with no policy and the guards off, 0 of 8 with the guards on, with or without the policy.

What the table says, read plainly:

- The tools took the agent from 1 to about 17 of 20. After that no step moved the pass count by more than the noise
  of one run. Three runs of the finished agent show that noise: two requests passed twice and failed once.
- Requests 15 and 59 failed in every version. They are the first two to read if you want to improve the agent.
- What the policy bought is in the second column, not the first.
- Two of our own ideas made things worse, and one run showed it: a window that kept only the newest three tool
  results (one request then fetched the same four product lists 56 times), and a router whose workflow never noticed
  it was stuck. Both first versions are still in the code as settings, so you can reproduce them.
- The small model passes almost as many requests at about a sixteenth of the price.

Twenty requests and one run per row: a difference of one or two requests between two rows is noise. Your numbers will
differ from ours by about that much.

## The lecture screenshots

`shots/` holds the VS Code screenshots used on the slides. They were taken from the same tasks listed above.

## Licence of the data

`data/retail/` is from τ²-bench, © Sierra Research, MIT licence (see `data/retail/LICENSE` and `SOURCE.md`). We play
the customer with our own simulator, so our pass rates are not comparable with the benchmark's public leaderboard.
