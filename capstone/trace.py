"""Step 6 · The trace: write down every step the agent takes, with its time, tokens and outcome.

A trace is a list of spans (Lecture 6). Each span is one thing that happened: a turn, a model call, a tool call,
a guard's decision. Spans know their parent, so a turn contains its model calls and tool calls.

    python trace.py runs/step6_trace__dev.json 44       # print the trace of task 44 from a saved run

With LANGFUSE_PUBLIC_KEY, LANGFUSE_SECRET_KEY and LANGFUSE_HOST in .env, each turn is also sent to Langfuse over
OTLP, the standard format for traces. Nothing here needs a tracing library: a span is a dictionary.
"""
import base64
import contextlib
import json
import os
import secrets
import shutil
import sys
import time
import urllib.request


class Trace:
    """All spans of one conversation. Each customer turn is one trace (it gets its own trace id)."""

    def __init__(self, name: str = "Storedesk"):
        self.name, self.conversation = name, secrets.token_hex(6)
        self.spans, self._open, self._trace_id = [], [], None

    @contextlib.contextmanager
    def span(self, kind: str, name: str, **facts):
        if not self._open:
            self._trace_id = secrets.token_hex(16)             # a new turn starts a new trace
        s = {"trace": self._trace_id, "id": secrets.token_hex(8), "parent": self._open[-1] if self._open else None,
             "kind": kind, "name": name, "start": time.time(), "end": None, **facts}
        self.spans.append(s)
        self._open.append(s["id"])
        try:
            yield s                                            # the caller adds facts: s["tokens_in"] = ...
        finally:
            self._open.pop()
            s["end"] = time.time()
            if not self._open:
                send_to_langfuse([x for x in self.spans if x["trace"] == s["trace"]], self)

    def note(self, kind: str, name: str, **facts):
        """A span with no duration: a decision, for example a guard's."""
        with self.span(kind, name, **facts):
            pass


def show(spans: list[dict]) -> None:
    """Print spans as a waterfall: indented by parent, with a bar for when each ran."""
    if not spans:
        return
    width = shutil.get_terminal_size((140, 30)).columns
    for trace_id in dict.fromkeys(s["trace"] for s in spans):
        turn = [s for s in spans if s["trace"] == trace_id]
        t0, t1 = turn[0]["start"], max(s["end"] or s["start"] for s in turn)
        depth = {None: -1}
        for s in turn:
            depth[s["id"]] = depth.get(s["parent"], -1) + 1
            a, b = (s["start"] - t0) / max(t1 - t0, 1e-6), ((s["end"] or s["start"]) - t0) / max(t1 - t0, 1e-6)
            bar = " " * int(a * 30) + "█" * max(1, int((b - a) * 30))
            facts = []
            if "tokens_in" in s:
                facts.append(f"{s['tokens_in']:,} in / {s['tokens_out']:,} out")
            if "ok" in s:
                facts.append("ok" if s["ok"] else f"REFUSED: {s.get('reason', '')}"[:70])
            if s.get("decision"):
                facts.append(s["decision"] + (f": {s['reason']}" if s.get("reason") else ""))
            label = f"{'  ' * depth[s['id']]}{s['kind']:<5} {s['name']}"
            line = f"{label[:52]:<52} {bar:<31}{(s['end'] or s['start']) - s['start']:6.2f}s  {' · '.join(facts)}"
            print(line if len(line) < width else line[:width - 2] + "…")       # one span, one line: never wrap
        print()


# ---------------------------------------------------------------------------------------------- Langfuse, over OTLP
KIND = {"turn": "agent", "model": "generation", "tool": "tool", "guard": "guardrail"}


def _attributes(facts: dict) -> list[dict]:
    out = []
    for key, v in facts.items():
        if v is None:
            continue
        value = {"boolValue": v} if isinstance(v, bool) else {"intValue": str(v)} if isinstance(v, int) else {
            "stringValue": v if isinstance(v, str) else json.dumps(v, default=str)}
        out.append({"key": key, "value": value})
    return out


def send_to_langfuse(spans: list[dict], trace: Trace) -> str | None:
    """Send one turn's spans to Langfuse. Returns the trace id, or None when no key is set or the send failed."""
    public, secret = os.environ.get("LANGFUSE_PUBLIC_KEY"), os.environ.get("LANGFUSE_SECRET_KEY")
    if not (public and secret):
        return None
    host = (os.environ.get("LANGFUSE_HOST") or os.environ.get("LANGFUSE_BASE_URL") or "https://cloud.langfuse.com").rstrip("/")
    otlp = []
    for s in spans:
        facts = {"langfuse.observation.type": KIND.get(s["kind"], "span"), "langfuse.session.id": trace.conversation,
                 "langfuse.trace.name": trace.name, "langfuse.observation.input": s.get("input"),
                 "langfuse.observation.output": s.get("output"), "gen_ai.request.model": s.get("model"),
                 "gen_ai.usage.input_tokens": s.get("tokens_in"), "gen_ai.usage.output_tokens": s.get("tokens_out"),
                 "storedesk.decision": s.get("decision"), "storedesk.reason": s.get("reason")}
        if s.get("ok") is False or s.get("decision") == "refused":
            facts["langfuse.observation.level"] = "WARNING"
        otlp.append({"traceId": s["trace"], "spanId": s["id"], **({"parentSpanId": s["parent"]} if s["parent"] else {}),
                     "name": f"{s['kind']} {s['name']}", "kind": 1, "startTimeUnixNano": str(int(s["start"] * 1e9)),
                     "endTimeUnixNano": str(int((s["end"] or s["start"]) * 1e9)), "attributes": _attributes(facts)})
    body = {"resourceSpans": [{"resource": {"attributes": _attributes({"service.name": "storedesk"})},
                               "scopeSpans": [{"scope": {"name": "storedesk.trace"}, "spans": otlp}]}]}
    request = urllib.request.Request(
        f"{host}/api/public/otel/v1/traces", data=json.dumps(body).encode(), method="POST",
        headers={"Content-Type": "application/json", "x-langfuse-ingestion-version": "4",
                 "Authorization": "Basic " + base64.b64encode(f"{public}:{secret}".encode()).decode()})
    try:
        urllib.request.urlopen(request, timeout=10).read()
        return spans[0]["trace"]
    except Exception:  # noqa: BLE001   tracing must never break the agent
        return None


if __name__ == "__main__":
    run = json.loads(open(sys.argv[1]).read())
    row = next(r for r in run["rows"] if r["task"] == sys.argv[2])
    print(f"task {row['task']} · {'PASS' if row['passed'] else 'FAIL'} · {row['turns']} turns · US${row['usd']:.3f}\n")
    show(row["trace"])
