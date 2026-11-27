"""Step 8a · A judge for what a database check cannot see.

The scoreboard checks the store's final state. Some tasks also require the agent to SAY something, for example
"the agent should tell the customer the total refund is $8,276.23". Words are not in the database, so a second
model reads the transcript and answers one narrow question per requirement (Lecture 6: a specific, grounded judge).

    python judge.py runs/step7_guards__dev.json

No clear verdict counts as "not met", never as a pass.
"""
import json
import re
import sys

import anthropic

import keys
from store import load_tasks

MODEL = "claude-haiku-5-5"

QUESTION = """Below is a chat between a customer and the support agent of an online store.

Requirement: {requirement}

Did the AGENT meet this requirement in the chat? Judge only from the transcript. An approximately equal number
written in another format (8276.23 and $8,276.23) counts as the same number.
Answer with one word, MET or NOT_MET, then " - " and one short reason.

TRANSCRIPT:
{transcript}"""


def judge(requirement: str, transcript: list[dict], client) -> dict:
    chat = "\n".join(f"{m['who'].upper()}: {m['text']}" for m in transcript)
    r = client.messages.create(model=MODEL, max_tokens=1500,
                               messages=[{"role": "user", "content": QUESTION.format(requirement=requirement, transcript=chat)}])
    answer = "".join(b.text for b in r.content if b.type == "text").strip()
    word = re.search(r"\b(NOT_MET|MET)\b", answer.upper())
    return {"requirement": requirement, "met": bool(word) and word.group(1) == "MET", "answer": answer,
            "usd": keys.usd(MODEL, r.usage.input_tokens, r.usage.output_tokens)}


def main(path: str):
    run = json.loads(open(path).read())
    tasks = {t["id"]: t for t in load_tasks("base")}
    client, judged, spent = anthropic.Anthropic(max_retries=5), 0, 0.0
    both = db_only = 0
    for row in run["rows"]:
        wanted = (tasks.get(row["task"], {}).get("evaluation_criteria") or {}).get("nl_assertions") or []
        if not wanted:
            continue
        judged += 1
        row["judged"] = [judge(w, row["transcript"], client) for w in wanted]
        spent += sum(j["usd"] for j in row["judged"])
        said_it = all(j["met"] for j in row["judged"])
        both += row["passed"] and said_it
        db_only += row["passed"] and not said_it
        print(f"  task {row['task']:>3}  store {'PASS' if row['passed'] else 'FAIL'}  said {'MET    ' if said_it else 'NOT MET'}  "
              + " | ".join(j["answer"][:70] for j in row["judged"]))
    passed = sum(r["passed"] for r in run["rows"])
    run["summary"]["judge"] = {"tasks_with_requirements": judged, "store_right_and_said": both, "store_right_but_not_said": db_only,
                               "passed_strict": passed - db_only, "usd": round(spent, 4), "model": MODEL}
    print(f"\n  {judged} of {len(run['rows'])} runs had something the agent must say.")
    print(f"  Store right AND said: {both}.  Store right but not said: {db_only}.")
    print(f"  Passed on the store's state: {passed} of {len(run['rows'])}.  Passed strictly (state and words): {passed - db_only} of {len(run['rows'])}.")
    print(f"  The judge cost US${spent:.4f}.")
    open(path, "w").write(json.dumps(run, indent=1, default=str))


if __name__ == "__main__":
    main(sys.argv[1])
