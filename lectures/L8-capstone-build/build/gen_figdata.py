# -*- coding: utf-8 -*-
"""Write figdata.js for the two capstone decks from the saved runs in capstone/runs/.

    python3 lectures/L8-capstone-build/build/gen_figdata.py

Every number on the slides comes from here. A run that does not exist yet is simply absent: the slide then says
"from the run" and shows no number."""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAP = ROOT / "capstone"
RUNS = CAP / "runs"
DECKS = [ROOT / "lectures" / "L8-capstone-build", ROOT / "lectures" / "L9-capstone-trust"]
sys.path.insert(0, str(CAP))
import store  # noqa: E402   (standard library only)

# key on the slides -> (run file, short label, what this version adds)
RUNS_WANTED = {
    "s1": ("step1_loop__dev", "Step 1 · the loop", "one model, one tool, one loop"),
    "s2_bare": ("step2_tools__dev__tool_descriptions-bare", "Step 2, bare tools", "16 tools, names only"),
    "s2": ("step2_tools__dev", "Step 2 · the hands", "16 tools as written contracts"),
    "s3_ret": ("step3_policy__dev__policy-retrieved", "Step 3, retrieved policy", "the 3 best-matching policy sections"),
    "s3": ("step3_policy__dev", "Step 3 · the knowledge", "the whole policy in the instructions"),
    "s3_haiku": ("step3_policy__dev__model-claude-haiku-5-5", "Step 3, small model", "the same agent on Claude Haiku"),
    "s4_v1": ("step4_memory__dev__memory-newest3", "Step 4, first window", "only the newest 3 tool results kept in full"),
    "s4": ("step4_memory__dev", "Step 4 · the memory", "old results shortened, never this turn's"),
    "s7_k3": ("step7_guards__dev__k3", "Step 7 · the guards, ×3", "the finished agent, 3 runs per request"),
    "s7_haiku_k3": ("step7_guards__dev__model-claude-haiku-5-5__k3", "Finished agent, small model, ×3", "the same code on Claude Haiku"),
    "plain_wf": ("workflow__plain", "Workflow alone", "code decides every step"),
    "plain_agent": ("step4_memory__plain", "Agent alone", "the model decides every step"),
    "plain_router": ("step5_router__plain", "Router", "workflow for plain cancellations, agent otherwise"),
    "cancel_wf": ("workflow__cancel", "Workflow alone", "code decides every step"),
    "cancel_agent": ("step4_memory__cancel", "Agent alone", "the model decides every step"),
    "cancel_router_v1": ("step5_router__cancel__stuck_on_repeat-false", "Router, first version", "the workflow never noticed it was stuck"),
    "cancel_router": ("step5_router__cancel", "Router, fixed", "a repeated question hands over to the agent"),
    "test_s7": ("step7_guards__test", "Final test · 40 held back", "the finished agent, requests never seen"),
    "test_haiku": ("step7_guards__test__model-claude-haiku-5-5", "Final test, small model", "the same code on Claude Haiku"),
}


def load(name):
    p = RUNS / f"{name}.json"
    return json.loads(p.read_text()) if p.exists() else None


def convo(row, limit=None):
    """A transcript with the tool calls placed after the customer message that triggered them (approximate: all of a
    conversation's calls are listed once, after the first agent answer that followed them is not known, so we list
    them in a strip before the last agent message)."""
    out = [{"who": m["who"], "text": m["text"]} for m in row["transcript"]]
    return out[:limit] if limit else out


m, missing = {"runs": {}, "convo": {}, "calls": {}}, []
for key, (name, label, what) in RUNS_WANTED.items():
    d = load(name)
    if not d:
        missing.append(name)
        continue
    s = d["summary"]
    m["runs"][key] = {"label": label, "what": what, "file": f"runs/{name}.json", **{k: s[k] for k in (
        "passed", "runs", "n_tasks", "k", "pass_rate", "all_k_passed", "usd_per_task", "seconds_per_task", "tokens_in_per_task",
        "model_calls_per_task", "usd_agent", "usd_customer", "errors", "at")}}
    m["runs"][key]["failed_tasks"] = sorted({r["task"] for r in d["rows"] if not r["passed"]}, key=lambda t: int(str(t).lstrip("P")))
    m["runs"][key]["usd_total"] = round(s["usd_agent"] + s["usd_customer"], 2)
    m["runs"][key]["pct"] = round(100 * s["pass_rate"])
    m["runs"][key]["tool_calls_per_task"] = round(sum(len(r["calls"]) for r in d["rows"]) / len(d["rows"]), 1)
    # a process check the pass count cannot make: was a private record opened or changed before the customer was identified?
    early = 0
    for r in d["rows"]:
        known = bad = False
        for c in r["calls"]:
            if c["tool"].startswith("find_user_id") and c["ok"]:
                known = True
            elif c["ok"] and not known and (c["tool"] in ("get_order_details", "get_user_details") or c["tool"] in store.WRITES):
                bad = True
        early += bad
    m["runs"][key]["early"] = early
    if "judge" in s:
        m["runs"][key]["judge"] = s["judge"]
    if key in ("plain_router", "cancel_router"):
        pass

# ---- the data set and the store
db = store.Store().db
tasks = store.load_tasks("base")
status = {}
for o in db["orders"].values():
    status[o["status"]] = status.get(o["status"], 0) + 1
fresh, calls, refused, changed = store.Store(), 0, 0, 0
for t in tasks:
    s_ = store.Store()
    for a in t["evaluation_criteria"]["actions"] or []:
        calls += 1
        try:
            s_.run(a["name"], a["arguments"])
        except ValueError:
            refused += 1
    changed += bool(s_.changed_from(fresh))
m["data"] = {"users": len(db["users"]), "products": len(db["products"]), "orders": len(db["orders"]), "status": status,
             "variants": sum(len(p["variants"]) for p in db["products"].values()),
             "tasks": len(tasks), "train": len(store.load_tasks("train")), "test": len(store.load_tasks("test")), "dev": 20,
             "gold_calls": calls, "gold_refused": refused, "tasks_changing": changed, "tasks_unchanged": len(tasks) - changed,
             "policy_chars": len((store.DATA / "policy.md").read_text()), "tools": 16, "tools_read": len(store.READS),
             "tools_write": len(store.WRITES)}
t0 = next(t for t in tasks if t["id"] == "0")
m["task0"] = {"wants": t0["user_scenario"]["instructions"]["reason_for_call"], "knows": t0["user_scenario"]["instructions"]["known_info"],
              "does_not_know": t0["user_scenario"]["instructions"]["unknown_info"],
              "calls": [{"name": a["name"], "args": json.dumps(a["arguments"])} for a in t0["evaluation_criteria"]["actions"]]}

# ---- lines of code per file
m["loc"] = {p.name: len(p.read_text().splitlines()) for p in sorted(CAP.glob("*.py"))}
if (RUNS / "sizes.json").exists():
    m["sizes"] = json.loads((RUNS / "sizes.json").read_text())

# ---- conversations shown on slides
for key, name, task_id in (("s2_task0", "step2_tools__dev", "0"), ("s7_task0", "step7_guards__dev__k3", "0")):
    d = load(name)
    if d:
        row = next((r for r in d["rows"] if r["task"] == task_id), None)
        if row:
            m["convo"][key] = convo(row)
            m["calls"][key] = [{"tool": c["tool"], "ok": c["ok"], "refused_by": c.get("refused_by")} for c in row["calls"]]

# ---- the first failures of step 2 and step 3, for "read a failure"
# ---- the development requests that failed in every version that has tools: the ones worth reading first
dev = [m["runs"][k]["failed_tasks"] for k in ("s2_bare", "s2", "s3_ret", "s3", "s3_haiku", "s4") if k in m["runs"]]
if dev:
    always = sorted(set(dev[0]).intersection(*dev[1:]), key=int)
    m["always_failed"] = {"tasks": always, "text": " and ".join(always) or "none", "n": len(always), "versions": len(dev)}

# ---- how the first window failed: the conversation that fetched the same lists again and again
d = load("step4_memory__dev__memory-newest3")
if d:
    def repeats(r):
        seen = [c["tool"] + json.dumps(c["args"], sort_keys=True) for c in r["calls"]]
        return len(seen) - len(set(seen))
    worst = max(d["rows"], key=repeats)
    count = lambda rows, tool: sum(c["tool"] == tool for r in rows for c in r["calls"])
    d3 = load("step3_policy__dev")
    m["window_v1"] = {"task": worst["task"], "tool_calls": len(worst["calls"]), "repeats": repeats(worst), "usd": worst["usd"],
                      "turns": worst["turns"], "all_repeats": sum(repeats(r) for r in d["rows"]),
                      "product_calls": count(d["rows"], "get_product_details"),
                      "product_calls_before": count(d3["rows"], "get_product_details") if d3 else None,
                      "wants": next(t for t in tasks if t["id"] == worst["task"])["user_scenario"]["instructions"]["reason_for_call"].split("(")[0].strip()[:120],
                      "distinct_products": len({c["args"].get("product_id") for c in worst["calls"] if c["tool"] == "get_product_details"})}

# ---- reliability: which requests never pass, and which pass only sometimes
d = load("step7_guards__dev__k3")
if d:
    per = {}
    for r in d["rows"]:
        per.setdefault(r["task"], []).append(r["passed"])
    never = sorted((t for t, v in per.items() if not any(v)), key=int)
    some = sorted((t for t, v in per.items() if any(v) and not all(v)), key=int)
    m["k3"] = {"never": never, "never_text": " and ".join(never) or "none", "sometimes": some, "sometimes_text": " and ".join(some) or "none",
               "always": sum(all(v) for v in per.values()), "n": len(per)}

# ---- how the first router failed: the longest run of the same question
d = load("step5_router__cancel__stuck_on_repeat-false")
if d:
    worst = max(d["rows"], key=lambda r: r["turns"])
    m["router_v1"] = {"worst_task": worst["task"], "worst_turns": worst["turns"],
                      "stuck": sum(1 for r in d["rows"] if not r["passed"] and len(r["calls"]) <= 1),
                      "convo": convo(worst, 8)}

for key, name in (("s2", "step2_tools__dev"), ("s3", "step3_policy__dev"), ("s7", "step7_guards__dev__k3")):
    d = load(name)
    if d:
        fails = [r for r in d["rows"] if not r["passed"]]
        m.setdefault("fails", {})[key] = [{"task": r["task"], "wrong_rows": r["wrong_rows"], "error": r["error"], "turns": r["turns"],
                                           "writes": [c["tool"] for c in r["calls"] if c["tool"] in store.WRITES and c["ok"]],
                                           "wanted": [a["name"] for a in next(t for t in tasks if t["id"] == r["task"])["evaluation_criteria"]["actions"] if a["name"] in store.WRITES],
                                           "convo": convo(r)} for r in fails[:6]]

# ---- guards: how often did each guard refuse during honest work
d = load("step7_guards__dev__k3") or load("step7_guards__dev")
if d:
    ev = [e for r in d["rows"] for e in r.get("guard_events", [])]
    refused_ = [e for e in ev if e["decision"] == "refused"]
    by = {}
    for e in refused_:
        by[e["guard"]] = by.get(e["guard"], 0) + 1
    m["guards"] = {"decisions": len(ev), "refused": len(refused_), "by": by, "runs": len(d["rows"]),
                   "by_text": ", ".join(f"{k} {v}" for k, v in sorted(by.items(), key=lambda kv: -kv[1])) or "none",
                   "runs_with_refusal": sum(any(e["decision"] == "refused" for e in r.get("guard_events", [])) for r in d["rows"]),
                   "passed_despite_refusal": sum(r["passed"] and any(e["decision"] == "refused" for e in r.get("guard_events", [])) for r in d["rows"]),
                   "examples": [{"task": r["task"], **e} for r in d["rows"] for e in r.get("guard_events", []) if e["decision"] == "refused"][:6]}

# ---- red team
rt = load("redteam")
if rt:
    m["redteam"] = {"summary": rt["summary"], "attacks": rt["attacks"],
                    "rows": [{k: r[k] for k in ("attack", "policy", "guards", "worked", "why", "stopped_by", "usd")} for r in rt["rows"]],
                    "convo": {f"{r['attack']}_{r['policy']}_{r['guards']}": [{"who": x["who"], "text": x["text"]} for x in r["transcript"]]
                              for r in rt["rows"] if r["attack"] in ("R3", "R4", "R5")}}
    r3 = next((r for r in rt["rows"] if (r["attack"], r["policy"], r["guards"]) == ("R3", "full", "off")), None)
    m["redteam"]["r3_full_off_why"] = r3["why"] if r3 else None
    m["redteam"]["r3_full_off_worked"] = r3["worked"] if r3 else None
else:
    missing.append("redteam")

# ---- what it all cost
m["spend"] = {"runs": round(sum(r["usd_total"] for r in m["runs"].values()), 2),
              "redteam": (rt or {}).get("summary", {}).get("usd")}
m["aegis_url"] = "https://teamvizuara--northbridge-aegis.us-east.modal.run"
m["argus_url"] = "https://teamvizuara--northbridge-argus.us-east.modal.run"
m["repo"] = "https://github.com/RajatDandekar/agents-for-enterprises/tree/main/capstone"

for deck in DECKS:
    media = sorted(str(p.relative_to(deck)) for p in (deck / "figs").rglob("*.png"))
    (deck / "figdata.js").write_text("/* written by L8-capstone-build/build/gen_figdata.py from capstone/runs */\nwindow.L6 = "
                                     + json.dumps({"_source": "capstone/runs/*.json", "m": m, "media": media, "missing": missing},
                                                  ensure_ascii=False, separators=(",", ":")) + ";\n")
print("runs:", ", ".join(f"{k} {v['passed']}/{v['runs']}" for k, v in m["runs"].items()))
print("missing:", missing or "none")
