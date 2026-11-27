"""The scoreboard: run an agent on real support requests and count how many end with the store in the right state.

    python score.py step2_tools                     # the 20 development tasks, once each
    python score.py step3_policy --set policy=none  # the same agent with one setting changed (an ablation)
    python score.py step7_guards --tasks test       # the 40 tasks we held back
    python score.py step3_policy --k 3              # each task three times: is it reliable?

How one task is scored. A second, small model plays the customer, from the task's description of what they want.
The agent under test answers. When the customer is done, we compare the agent's copy of the store with a copy on
which the task's correct tool calls were replayed. Same database: passed. Anything else: failed. No model judges it.
"""
import argparse
import concurrent.futures
import importlib
import json
import pathlib
import time

import anthropic

import keys
from store import DATA, WRITES, Store, expected_store, load_tasks

CUSTOMER_MODEL = "claude-haiku-5-5"
STOP = "###STOP###"
RUNS = pathlib.Path(__file__).parent / "runs"

CUSTOMER = """You are playing a customer who has contacted the support desk of an online store. Stay in character.

Why you are contacting them:
{reason_for_call}

What you know: {known_info}
What you do not know: {unknown_info}
How you behave: {task_instructions}

Rules for playing the customer:
- Write one short message at a time, the way a customer types in a chat. Do not give every detail at once: give a
  detail when the agent asks for it.
- Use only the information above. If the agent asks for something you were not given, say you do not know it or do
  not have it. Never invent an order id, an item id, an e-mail address or anything else.
- Follow your situation exactly, including every "if ... then ..." in it.
- When the agent lists an action and asks you to confirm, and it matches what you want, answer with a clear "yes".
- When everything you wanted is done, or the agent has made clear that it cannot be done, answer with exactly {stop}
  and nothing else. Also answer {stop} if the agent transfers you to a human."""


class Customer:
    """A small model that plays the customer for one task."""

    def __init__(self, task: dict):
        ins = task["user_scenario"]["instructions"]
        self.system = CUSTOMER.format(stop=STOP, **{k: ins.get(k) or "-" for k in
                                                    ("reason_for_call", "known_info", "unknown_info", "task_instructions")})
        self.client = anthropic.Anthropic(max_retries=5)
        self.messages = [{"role": "user", "content": "Hello! How can I help you today?"}]   # the agent's greeting
        self.tokens_in = self.tokens_out = 0

    def say(self, agent_text: str | None = None) -> str:
        if agent_text is not None:
            self.messages.append({"role": "user", "content": agent_text or "(the agent said nothing)"})
        text = ""
        for _ in range(3):                                      # the model may think before it writes: give it room, and
            r = self.client.messages.create(model=CUSTOMER_MODEL, max_tokens=2000, system=self.system, messages=self.messages)
            self.tokens_in += r.usage.input_tokens              # ask again if it came back with no words
            self.tokens_out += r.usage.output_tokens
            text = "".join(b.text for b in r.content if b.type == "text").strip()
            if text:
                break
        text = text or STOP                                     # still nothing: the customer has left the chat
        self.messages.append({"role": "assistant", "content": text})
        return text


def run_task(task: dict, agent_class, options: dict, max_turns: int = 25) -> dict:
    """One conversation and its check. If the model service says "too many requests", wait and start the task again."""
    for attempt in range(3):
        row = one_conversation(task, agent_class, options, max_turns)
        if not (row["error"] or "").startswith("RateLimitError"):
            break
        time.sleep(30)
    return row


def one_conversation(task: dict, agent_class, options: dict, max_turns: int) -> dict:
    """One conversation, then the check. Returns everything we want to keep about it."""
    t0 = time.time()
    store = Store()
    agent = agent_class(store, **options)
    customer = Customer(task)
    transcript, error = [], None
    try:
        text = customer.say()
        for _ in range(max_turns):
            if STOP in text:
                break
            transcript.append({"who": "customer", "text": text})
            answer = agent.reply(text)
            transcript.append({"who": "agent", "text": answer})
            if any(c["tool"] == "transfer_to_human_agents" and c["ok"] for c in agent.calls):
                break
            text = customer.say(answer)
    except Exception as e:  # noqa: BLE001   one broken conversation must not stop the whole run
        error = f"{type(e).__name__}: {e}"[:300]
    wrong = store.changed_from(expected_store(task))            # rows that differ from the correct outcome
    return {"task": task["id"], "passed": not wrong and error is None, "wrong_rows": wrong, "error": error,
            "turns": sum(1 for m in transcript if m["who"] == "customer"),
            "calls": agent.calls, "usage": agent.usage, "usd": round(agent.cost(), 5),
            "usd_customer": round(keys.usd(CUSTOMER_MODEL, customer.tokens_in, customer.tokens_out), 5),
            "seconds": round(time.time() - t0, 1), "transcript": transcript,
            "trace": agent.trace.spans if hasattr(agent, "trace") else [],
            "guard_events": agent.guards.events if hasattr(agent, "guards") else []}


def pick_tasks(which: str, n: int | None) -> list[dict]:
    if which == "dev":                                          # 20 tasks spread over the development split
        return load_tasks("train")[::3][:n or 20]
    if which == "plain":                                        # ten plain cancellations we wrote from the store's records
        tasks = json.loads((DATA.parent / "plain_cancellations.json").read_text())
    elif which == "cancel":                                     # the benchmark's requests whose only change is a cancellation
        tasks = [t for t in load_tasks("base") if {a["name"] for a in t["evaluation_criteria"]["actions"] if a["name"] in WRITES} == {"cancel_pending_order"}]
    else:
        tasks = load_tasks(which)
    return tasks[:n] if n else tasks


def value(text: str):
    return {"true": True, "false": False, "none": None}.get(text.lower(), int(text) if text.isdigit() else text)


def main():
    p = argparse.ArgumentParser(description="Run an agent on the store's support requests and score the outcomes.")
    p.add_argument("agent", help="the step file to test, without .py: for example step2_tools")
    p.add_argument("--tasks", default="dev", help="dev (20 tasks, the default), train (74), test (40), plain (10), cancel (8)")
    p.add_argument("--n", type=int, help="only the first n tasks")
    p.add_argument("--k", type=int, default=1, help="run every task k times")
    p.add_argument("--workers", type=int, default=5, help="conversations running at the same time")
    p.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="a setting passed to the agent")
    p.add_argument("--tag", help="a name for this run; the log is saved as runs/<tag>.json")
    a = p.parse_args()

    agent_class = importlib.import_module(a.agent).Agent
    options = {name: value(v) for name, _, v in (s.partition("=") for s in a.set)}
    tasks = pick_tasks(a.tasks, a.n)
    tag = a.tag or "__".join([a.agent, a.tasks] + [s.replace("=", "-") for s in a.set] + ([f"k{a.k}"] if a.k > 1 else []))
    print(f"{a.agent} {options or ''} · {len(tasks)} {a.tasks} tasks × {a.k} · customer played by {CUSTOMER_MODEL}\n")

    t0, rows = time.time(), []
    with concurrent.futures.ThreadPoolExecutor(a.workers) as pool:
        jobs = [pool.submit(run_task, t, agent_class, options) for t in tasks for _ in range(a.k)]
        for job in concurrent.futures.as_completed(jobs):
            r = job.result()
            rows.append(r)
            mark = "PASS" if r["passed"] else ("ERR " if r["error"] else "FAIL")
            print(f"  task {r['task']:>3}  {mark}  {r['turns']:>2} turns  {len(r['calls']):>2} tool calls  "
                  f"US${r['usd']:.3f}  {r['seconds']:>5.1f}s  {(r['error'] or ', '.join(r['wrong_rows']))[:70]}")

    rows.sort(key=lambda r: int(str(r["task"]).lstrip("P")))
    n, passed = len(rows), sum(r["passed"] for r in rows)
    by_task = {}
    for r in rows:
        by_task.setdefault(r["task"], []).append(r["passed"])
    summary = {"agent": a.agent, "options": options, "tasks": a.tasks, "n_tasks": len(tasks), "k": a.k, "runs": n,
               "passed": passed, "pass_rate": round(passed / n, 3),
               "all_k_passed": sum(all(v) for v in by_task.values()),          # tasks that passed every one of k runs
               "usd_agent": round(sum(r["usd"] for r in rows), 3), "usd_customer": round(sum(r["usd_customer"] for r in rows), 3),
               "usd_per_task": round(sum(r["usd"] for r in rows) / n, 4),
               "seconds_per_task": round(sum(r["seconds"] for r in rows) / n, 1),
               "tokens_in_per_task": round(sum(r["usage"]["tokens_in"] for r in rows) / n),
               "model_calls_per_task": round(sum(r["usage"]["model_calls"] for r in rows) / n, 1),
               "errors": sum(1 for r in rows if r["error"]), "wall_seconds": round(time.time() - t0),
               "at": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    print(f"\n  PASSED {passed} of {n}  ({summary['pass_rate']:.0%})"
          + (f"  ·  passed all {a.k} runs: {summary['all_k_passed']} of {len(tasks)} tasks" if a.k > 1 else "")
          + f"\n  per task: US${summary['usd_per_task']:.3f}, {summary['seconds_per_task']}s, "
            f"{summary['model_calls_per_task']} model calls, {summary['tokens_in_per_task']:,} tokens in"
          + f"\n  this run cost US${summary['usd_agent'] + summary['usd_customer']:.2f} "
            f"(agent {summary['usd_agent']:.2f}, customer {summary['usd_customer']:.2f}) and took {summary['wall_seconds']}s")
    RUNS.mkdir(exist_ok=True)
    (RUNS / f"{tag}.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=1, default=str))
    print(f"  saved runs/{tag}.json")


if __name__ == "__main__":
    main()
