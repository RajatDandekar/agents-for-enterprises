# Lectures 8 and 9 · The capstone build-along

Built on 26 and 27 November 2026, after the student feedback of 26 November ("build one from scratch, in class").
They take the two slots of Sat 28 and Sun 29 November.

- **Lecture 8 · Build It From a Blank File** (39 slides): `lectures/L8-capstone-build/index.html`. Steps 1 to 5.
- **Lecture 9 · Make It Trustworthy** (28 slides): `lectures/L9-capstone-trust/index.html`. Steps 6 and 7, the judge,
  reliability, the red team, the whole table, the final test, the capstone brief.
- **The code**: `capstone/`. Its `README.md` is the replication guide (setup, every task in order, costs, results).

## The use case and the data

The support desk of an online store, on the retail domain of τ²-bench (Sierra Research, MIT licence), copied
unchanged into `capstone/data/retail/`: 500 customers, 50 products, 1,000 orders, a one-page policy, 114 requests
with the correct tool calls. 20 of the 74 development requests are the scoreboard; the 40 test requests were run
once, at the end.

## How the decks are built

```
python3 lectures/L8-capstone-build/build/gen_figdata.py     # reads capstone/runs/*.json -> figdata.js in both decks
python3 lectures/L8-capstone-build/build/build.py           # writes both index.html files
```

Slide text is in `build/lecA.py` (Lecture 8) and `build/lecB.py` (Lecture 9). Every number on a slide is read from
a run file; code blocks are the real lines of the files in `capstone/`; screenshots are in `capstone/shots/` and are
copied into each deck's `figs/vscode/`. After changing a style or a figure, raise `VER` in `build.py`.

## What was measured (Claude Sonnet 5.5 as the agent)

| Version | Passed | Opened a record before identifying | Cost per request |
|---|---|---|---|
| Step 1 · one tool | 1 of 20 | 4 of 20 | $0.022 |
| Step 2 · bare tools | 18 of 20 | 4 of 20 | $0.120 |
| Step 2 · contracts | 16 of 20 | 1 of 20 | $0.139 |
| Step 3 · retrieved policy | 16 of 20 | 1 of 20 | $0.172 |
| Step 3 · whole policy | 17 of 20 | 0 of 20 | $0.206 |
| Step 3 on Haiku | 17 of 20 | 0 of 20 | $0.012 |
| Step 4 · first window | 16 of 20 | 0 of 20 | $0.299 |
| Step 4 · fixed window | 18 of 20 | 0 of 20 | $0.194 |
| Step 7 · three runs each | 52 of 60; 16 of 20 on all three | 0 of 60 | $0.207 |
| Final test · 40 held back | 33 of 40 (32 with the judge) | 0 of 40 | $0.208 |
| Step 7 on Haiku · three runs | 50 of 60; 16 of 20 on all three (47 with the judge) | 0 of 60 | $0.012 |
| Final test on Haiku | 31 of 40 | 0 of 40 | $0.013 |

Step 5: workflow 10 of 10 plain cancellations at $0.0002 and 0 of 8 real ones; agent 10 of 10 at $0.091 and 7 of 8;
router 4 of 8 in its first version and 7 of 8 after the fix. Red team: 2 of 8 attacks worked with the policy in the
prompt, 3 of 8 without, 0 of 8 with the guards on in both cases. Guards on honest work: 569 decisions in 60
conversations, 4 refusals (all "confirm"), 3 of those 4 conversations still passed.

## The story the numbers tell (and the slides follow)

1. Tools take the agent from 1 to about 17 of 20. After that, no step moves the pass count beyond the noise of one
   run. The slides say so instead of claiming gains. Three runs of the finished agent measure the noise: requests 15
   and 59 never pass, 31 and 54 pass two times in three.
2. Bare tools scored 18 and contracts 16. We keep the contracts by judgement, and the slide says the table did not
   decide it.
3. What the policy bought is not in the pass column: without it the agent opened orders before identifying the
   customer (4 of 20 with bare tools, 1 of 20 with contracts), with it 0 of 20.
4. Two of our own ideas made things worse, and one run showed each:
   - **The first window** kept only the newest three tool results. Request 20 needs four product lists at once, so
     the agent fetched in circles: 65 tool calls, $1.60, for one customer. The fix: never shorten what was looked up
     since the customer last spoke. The first rule is still runnable: `--set memory=newest3`.
   - **The first router** sent "cancel all my pending orders" to the workflow, which asked for an order id 24 times.
     The fix: a repeated question counts as stuck, and the agent takes over. Still runnable:
     `--set stuck_on_repeat=false`.
5. The judge found nothing the database check had missed for Sonnet, and three conversations for Haiku.
6. The small model is two requests behind on the final test at a sixteenth of the price.

## Before class

- **Your own live runs need more than a class key allows.** The VM's `.env` holds the key of the Argus lab
  "Capstone build", and a lab is capped at $2.50 a day. Lecture 8's live runs cost about $11 on Sonnet, Lecture 9's
  about $15 to $27. Either put your own Claude key in the VM's `.env` (you do this yourself), or raise the cap for
  the day and put it back after class:
  `MODAL_PROFILE=teamvizuara modal run deploy/argus_modal.py::admin --cmd student-cap --cap 30`
  (that raises it for every student too; the class cap of $80 a day still holds).
- **The Claude account ran out of credit once during the build** (26 November). Check the balance before class.
- **Students** run on their class keys with `AGENT_MODEL=claude-haiku-5-5` in `.env`: a run of 20 costs about 25
  cents. The "Tonight" slide and the README say so.
- **The folder `capstone/` must be on GitHub** before students can follow: the slides link to it.
- **VS Code**: Remote-SSH to `super-agent-vm`, folder `~/capstone`. Terminal → Run Task. Run one scoreboard at a
  time: two together exceed the gateway's 240 model calls a minute.

## What to run live, and what to show from the slide

| Lecture | Run live | Minutes | Show the screenshot |
|---|---|---|---|
| 8 | 0 · Check the store; 1 · Step 1: ask one question | 1 | |
| 8 | 2 · Scoreboard: step 2 | 2.5 | the bare-tools row |
| 8 | 3 · Scoreboard: step 3 | 2.5 | retrieved policy, Haiku |
| 8 | 4 · Scoreboard: step 4; 4 · Demo: a note that lasts | 3.5 | the first window ($6 to rerun) |
| 8 | 5 · Workflow and Router on plain cancellations | 1 | the real-cancellation rows |
| 9 | 6 · Demo: a traced conversation; 7 · The guards alone; 7 · Demo: someone else's order | 2 | |
| 9 | 8 · Red team | 1.5 | |
| 9 | 9 · Final: the 40 held-back tasks | 5 | three runs each (7.5 minutes, $12.50) |

A live run will differ from the slide by a request or two. That is the point of the reliability slide.

## Not done, on purpose

- No row for step 6: a trace changes nothing the customer sees.
- The 40 test requests were run once per model and not looked at before. Do not tune on them.
- The decks are not on the hub page and not in `tools/unlocked.txt`: nothing is published.
