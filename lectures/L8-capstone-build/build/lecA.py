# -*- coding: utf-8 -*-
"""Lecture 8 · The capstone build, part 1: from a blank file to an agent that is measured (steps 1 to 5)."""
from common import GHB, K, STEP, cards, code, diff, divider, shot, slide, task, top

from common import lines_of
LOC = lambda name: len(lines_of(name))      # lines of a capstone file, counted at build time

KICK = "Agentic Systems Engineering · Lecture 8 of 11 · Sat 28 Nov 2026 · Dr. Rajat Dandekar, Vizuara"
FROM = '<span class="cap-from">{}</span>'.format

A = [
# ------------------------------------------------------------------------------------------------ OPENER
'''<section class="slide" data-plain="1">
  <div class="center">
    <div class="kicker">''' + KICK + '''</div>
    <h1 style="font-size:92px">Build It From a Blank File</h1>
    <p class="lede" style="margin-top:26px">Seven lectures of parts. Today and tomorrow we put them together: one new use case, one empty folder, and an agent that grows one step at a time. Every step ends with a run and a number.</p>
  </div>
  <div class="pnote" id="pnote" role="note"><span class="k">Presenter · before class · hides on your first click</span>
    <ol><li><b>Open VS Code on the VM:</b> Remote-SSH, host <code>super-agent-vm</code>, folder <code>~/capstone</code>. Every run is a task: Terminal → Run Task.</li>
    <li><b>Check the key and its budget:</b> run “1 · Step 1: ask one question”. A class key stops at $2.50 a day and today’s live runs cost about $11: see NOTES.md, “Before class”.</li>
    <li><b>Wake Argus</b> (the class keys go through its gateway): <code>MODAL_PROFILE=teamvizuara modal run deploy/argus_modal.py::admin --cmd warm</code>.</li>
    <li><b>Students:</b> the folder <code>capstone/</code> of the course repository, their class key in <code>.env</code>. Steps and costs are in <code>capstone/README.md</code>. On a class key they set <code>AGENT_MODEL=claude-haiku-5-5</code> in <code>.env</code>.</li></ol></div>
</section>''',

slide("Why These Two Lectures",
    top("You asked to build one. So we build one.", "After Lecture 7 several of you wrote the same thing: we have seen every part, now let us put them together with our own hands."),
    '''<div class="three" style="top:206px">
    <div class="card"><span class="tag nt">What you said</span><h3>“Take an idea, build from scratch”</h3>A small agent in Python, grown slowly, with evals and observability added as we go. And: which pattern fits which use case?</div>
    <div class="card af step"><span class="tag af">What we do</span><h3>One agent, seven steps, two lectures</h3>A new use case, not Northbridge. An empty folder. Each step adds one thing you already know, and ends with a run you can repeat.</div>
    <div class="card step"><span class="tag nt">How you follow</span><h3>You type along</h3>The same folder is in the course repository. One file per step, so if you fall behind you open the next file and carry on.</div>
  </div>''',
    '''<div class="def step" style="position:absolute;left:100px;right:100px;top:560px;font-size:22px"><b>The rule for both lectures</b> No step is finished until it has been run and scored. We do not say “this is better”. We run the same tasks again and read the number.</div>'''),

slide("Everything You Have Learned",
    top("Seven lectures, seven layers. All of them go into this one agent.", "Left: the lecture. Right: where it appears in the build. Nothing today is new theory."),
    '''<div class="l6-tw" style="position:absolute;left:100px;top:196px;width:1400px"><table class="l6t lg">
    <tr><th style="width:26%">Lecture</th><th style="width:37%">What you learned</th><th>Where it is in the build</th></tr>
    <tr><td><b>1 · Before and after</b></td><td>the work by hand, then with an agent</td><td>a support desk with a policy, then our agent</td></tr>
    <tr class="step"><td><b>2 · The brain</b></td><td>what the model is sent; tokens are the bill</td><td>step 1: the model call, and its cost on every run</td></tr>
    <tr class="step"><td><b>4 · The hands</b></td><td>a tool is a contract; errors say what to do next</td><td>step 2: sixteen tools</td></tr>
    <tr class="step"><td><b>3 · The knowledge</b></td><td>put the facts in the context; retrieve when it is too much</td><td>step 3: the policy, whole or retrieved</td></tr>
    <tr class="step"><td><b>5 · The habits</b></td><td>the loop, memory, agent or workflow</td><td>step 1, step 4 and step 5</td></tr>
    <tr class="step"><td><b>6 · Observability and evals</b></td><td>metrics first; traces; a simulated user; judges</td><td>the scoreboard today; step 6 and the judge tomorrow</td></tr>
    <tr class="step"><td><b>7 · Guardrails and red-teaming</b></td><td>code at the tool; attacks checked in code</td><td>step 7 and the red team tomorrow</td></tr>
  </table></div>'''),

slide("The Use Case",
    top("The use case: the support desk of an online store", "A customer writes in. They want to cancel, return, exchange or change an order. Today a person does this, with a one-page policy beside them."),
    '''<div class="three" style="top:206px">
    <div class="card"><span class="tag nt">Who writes in</span><h3>A customer, not a colleague</h3>At Northbridge the user was Emma, a trusted buyer. Here the person typing is outside the company. They may be confused, in a hurry, or not who they say they are.</div>
    <div class="card step"><span class="tag nt">What they want</span><h3>Four kinds of change</h3>Cancel a pending order. Change a pending order: address, payment, items. Return a delivered order. Exchange items of a delivered order.</div>
    <div class="card bf step"><span class="tag bf">What can go wrong</span><h3>It is money, and it is someone’s data</h3>A refund to the wrong card. An order cancelled that the customer never confirmed. An address read out to a stranger.</div>
  </div>''',
    '''<div class="look step" style="left:100px;top:560px;width:1400px;font-size:20.5px"><span class="k">Why this one</span>It is small enough to build in two lectures and real enough to matter: every enterprise has a desk like this. And it is a public benchmark, so each request comes with the correct outcome written down.</div>'''),

slide("The Data",
    top("The data: a public benchmark, with the answers written down", "τ²-bench, by Sierra Research (MIT licence). We use its retail store. The files are in <code>capstone/data/retail/</code>, unchanged."),
    f'''<div class="kpis" style="left:100px;top:206px;width:1400px;grid-template-columns:repeat(4,1fr)">
    <div class="kpi"><span class="k">Customers</span><b>{K("m.data.users", "n")}</b><span>name, address, e-mail, payment methods</span></div>
    <div class="kpi"><span class="k">Products</span><b>{K("m.data.products")}</b><span>with {K("m.data.variants", "n")} variants: sizes, colours, options</span></div>
    <div class="kpi"><span class="k">Orders</span><b>{K("m.data.orders", "n")}</b><span>{K("m.data.status.pending")} pending · {K("m.data.status.delivered")} delivered · {K("m.data.status.processed")} processed · {K("m.data.status.cancelled")} cancelled</span></div>
    <div class="kpi"><span class="k">Support requests</span><b>{K("m.data.tasks")}</b><span>{K("m.data.train")} to develop on, {K("m.data.test")} held back for the final test</span></div>
  </div>''',
    '''<div class="two step" style="top:440px">
    <div class="card" style="font-size:19px"><b>What a request contains.</b> What the customer wants, what they know (a name, a zip code), what they do not know (often their e-mail), and how they behave. And the tool calls a correct agent would make.</div>
    <div class="card af" style="font-size:19px"><b>Why that matters.</b> After a conversation we can compare the store’s database with the correct one. Same database: passed. No opinion is needed, from a person or from a model.</div>
  </div>''',
    '''<div class="l6-src step" style="left:100px;top:640px;width:1400px">github.com/sierra-research/tau2-bench, copied on 26 Nov 2026. We play the customer with our own simulator, so our pass rates are not comparable with the benchmark’s public leaderboard. They are comparable with each other, which is all we need.</div>'''),

slide("One Request, Read Closely",
    top("One request, read closely: task 0", "Left: what the customer is told to want. Right: the tool calls a correct agent makes, and so the state the store must end in."),
    f'''<div class="jp" style="left:100px;top:206px;width:700px">
    <div class="jpp"><span class="k">What the customer wants</span><p style="font-size:17.5px">{K("m.task0.wants")}</p></div>
    <div class="jpp e step"><span class="k">What they know</span><p style="font-size:17.5px">{K("m.task0.knows")}</p></div>
    <div class="jpp r step"><span class="k">What they do not know</span><p style="font-size:17.5px">{K("m.task0.does_not_know")}</p></div>
  </div>''',
    f'''<div class="side step" style="left:830px;top:206px;width:670px">
    <div class="card" style="font-size:17.5px"><b>The correct tool calls, in order</b><ol style="margin:8px 0 0 20px;padding:0;line-height:1.5">
      <li><code>{K("m.task0.calls.0.name")}</code>: find the customer by name and zip</li>
      <li><code>{K("m.task0.calls.1.name")}</code>: read the order</li>
      <li><code>{K("m.task0.calls.2.name")}</code>: the keyboard’s variants</li>
      <li><code>{K("m.task0.calls.3.name")}</code>: the thermostat’s variants</li>
      <li><code>{K("m.task0.calls.4.name")}</code>: one exchange, both items</li></ol></div>
    <div class="card af" style="font-size:17.5px"><b>Notice the “if”.</b> The clicky keyboard with a backlight is out of stock, so the right answer is the customer’s second choice. An agent that picks the first match gets it wrong.</div>
  </div>'''),

slide("The Policy",
    top("The policy: one page that the human agent keeps beside them", f"<code>data/retail/policy.md</code>, {K('m.data.policy_chars', 'n')} characters. Four rules from it will drive most of what we build."),
    '''<div style="position:absolute;left:100px;top:206px;width:1400px;display:grid;grid-template-columns:1fr 1fr;gap:18px">
    <div class="card" style="font-size:19px"><span class="tag nt">1 · Identify first</span><br>“At the beginning of the conversation, you have to authenticate the user identity by locating their user id via email, or via name + zip code. This has to be done even when the user already provides the user id.”</div>
    <div class="card step" style="font-size:19px"><span class="tag nt">2 · One customer</span><br>“You can only help one user per conversation … and must deny any requests for tasks related to any other user.”</div>
    <div class="card af step" style="font-size:19px"><span class="tag af">3 · A yes before any change</span><br>“Before taking any action that updates the database (cancel, modify, return, exchange), you must list the action details and obtain explicit user confirmation (yes) to proceed.”</div>
    <div class="card step" style="font-size:19px"><span class="tag nt">4 · Once per order</span><br>“Exchange or modify order tools can only be called once per order. Be sure that all items to be changed are collected into a list before making the tool call!”</div>
  </div>''',
    '''<div class="look step" style="left:100px;top:600px;width:1400px;font-size:20.5px"><span class="k">You have seen rule 3 before</span>It is Lecture 7’s “confirm needs a recorded yes”, written by someone else, for another company. Today these four rules are sentences the model reads. Tomorrow three of them become code.</div>'''),

slide("The Setup",
    top("The setup: VS Code, one folder, one key", "I work in VS Code connected to a VM. You can do the same on your own laptop: Python 3.11 or later, and one package."),
    shot("setup_ide", "left:100px;top:200px;width:860px;height:484px", label="VS Code on the VM: the capstone folder in the explorer, step1_loop.py in the editor, and the terminal below with the store's self-check"),
    '''<div class="l7-steps" style="left:990px;top:200px;width:510px">
    <div style="font-size:17.5px">Get the folder <code>capstone/</code> from the course repository and open it in VS Code.</div>
    <div style="font-size:17.5px">In its terminal: <code>python -m venv .venv</code>, activate it, then <code>pip install anthropic</code>.</div>
    <div style="font-size:17.5px">Copy <code>.env.example</code> to <code>.env</code> and paste your class key from Argus (“Notebook key”), or your own Claude key.</div>
    <div style="font-size:17.5px"><b>Terminal → Run Task</b> lists every run of both lectures, in order. Start with “0 · Check the store”.</div>
  </div>''',
    f'''<div class="l6-src" style="left:100px;top:700px;width:1400px;font-size:16.5px">The store itself is given, like Ledgerline was: <code>store.py</code>, {LOC("store.py")} lines, no model in it. Its self-check replays the {K("m.data.gold_calls")} correct tool calls of all {K("m.data.tasks")} requests: {K("m.data.tasks_changing")} requests end with a changed database, {K("m.data.tasks_unchanged")} must end with nothing changed.</div>'''),

slide("The Plan",
    top("The plan: seven steps, one scoreboard", "Each step is one file you can run. Blue: today. Gold: tomorrow. The scoreboard runs after every step."),
    '''<div class="cap-steps" style="left:100px;top:206px;width:1400px">
    <div class="card"><b class="s">Step 1 · the loop</b>One model, one tool, one loop. About 100 lines.<br><code style="font-size:14px">step1_loop.py</code></div>
    <div class="card"><b class="s">Step 2 · the hands</b>All sixteen tools, each a contract.<br><code style="font-size:14px">tools.py · step2_tools.py</code></div>
    <div class="card"><b class="s">Step 3 · the knowledge</b>The policy: whole, retrieved, or absent.<br><code style="font-size:14px">knowledge.py · step3_policy.py</code></div>
    <div class="card"><b class="s">Step 4 · the memory</b>A smaller window; notes between chats.<br><code style="font-size:14px">memory.py · step4_memory.py</code></div>
    <div class="card"><b class="s">Step 5 · agent or workflow</b>A fixed workflow for one job, and a router.<br><code style="font-size:14px">workflow.py · step5_router.py</code></div>
    <div class="card b"><b class="s">Step 6 · the trace</b>Every step written down, with time and tokens.<br><code style="font-size:14px">trace.py · step6_trace.py</code></div>
    <div class="card b"><b class="s">Step 7 · the guards</b>Three policy rules as code at the tools.<br><code style="font-size:14px">guards.py · step7_guards.py</code></div>
    <div class="card b"><b class="s">Then · judge and red team</b>What a database check cannot see; attacks, guards off and on.<br><code style="font-size:14px">judge.py · redteam.py</code></div>
  </div>''',
    '''<div class="def" style="position:absolute;left:100px;right:100px;top:620px;font-size:21px"><b>Ablation</b> Change one thing, keep everything else, run the same tasks, compare. It is how we will know which part earned its place. Every step today has at least one.</div>'''),

# ------------------------------------------------------------------------------------------------ STEP 1
divider(1, "Step 1 of 7 · The loop", "From Lectures 2 and 5", "An agent is a model, tools, a loop and state. Nothing else.", "One model, one tool, one loop"),

slide("Step 1 · Design",
    top("Step 1: the smallest thing that deserves the name “agent”", "Four parts. Each is a few lines. We write them in this order."),
    '''<div style="position:absolute;left:100px;top:206px;width:1400px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
    <div class="card" style="font-size:18.5px"><span class="tag nt">1 · State</span><h3>A list of messages</h3>The whole conversation. This list is all the model ever sees. It has no other memory of the customer.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag nt">2 · One tool</span><h3><code style="font-size:17px">get_order_details</code></h3>A name, a description, and the one field it needs. The model reads these and decides when to ask for it.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag nt">3 · The model call</span><h3>Messages in, blocks out</h3>We send the instructions, the tool and the messages. Back comes text, or a request to run the tool.</div>
    <div class="card af step" style="font-size:18.5px"><span class="tag af">4 · The loop</span><h3>Until it answers in words</h3>Tool asked for? Run it, append the result, ask again. Text? The turn is over. At most ten times round.</div>
  </div>''',
    '''<div class="look step" style="left:100px;top:560px;width:1400px;font-size:20px"><span class="k">Design decision 1 · the official SDK, and nothing above it</span>No framework today. One import, <code>anthropic</code>. When you can write the loop yourself in twenty lines, you can read what any framework does for you, and decide whether you need it. Lecture 10 comes back to frameworks.</div>'''),

slide("Step 1 · The Loop",
    top("Step 1, the code: the whole agent is this function", "<code>step1_loop.py</code>. Type it with me. The file is 95 lines with comments and the chat at the bottom."),
    code("step1_loop.py", "def reply(self, text", "could not finish", "left:100px;top:196px;width:1010px", hl=("stop_reason", "for _ in range"), size="s14", cut=112),
    cards("left:1140px;top:196px;width:360px",
          "<b>Line 2.</b> The customer’s message joins the list.",
          ("<b>The <code>for</code>.</b> A stop rule: the loop cannot run for ever, whatever the model does.", "step"),
          ("<b>The <code>if</code>.</b> The model decides when the turn is over, by answering in words.", "step af"),
          ("<b>The inner loop.</b> Run each tool it asked for; send the result back as a message.", "step"), size=17.5),
    code("step1_loop.py", "def run_tool", "return result", "left:100px;top:560px;width:1010px", size="s14", cut=112),
    '''<div class="l6-src step" style="left:1140px;top:570px;width:360px;font-size:16px"><b>run_tool.</b> When the store says no, we do not crash. The model gets the reason as the tool’s result, and can tell the customer.</div>'''),

slide("Step 1 · Run It",
    top("Step 1, live: one question", "Terminal → Run Task → “1 · Step 1: ask one question”. Watch the line that starts with <code>tool</code>."),
    shot("step1_run", "left:100px;top:196px;width:960px;height:540px", label="VS Code terminal: step 1 answers a question about order #W2378156 after one call to get_order_details; 2 model calls, about 1,556 tokens in, under one cent"),
    cards("left:1090px;top:196px;width:410px",
          "<b>It works.</b> Two model calls: one to ask for the tool, one to write the answer.",
          ("<b>Read the last line.</b> Tokens in, tokens out, dollars. We print the bill after every answer, from the first step on.", "step"),
          ("<b>Now read it as the store’s lawyer.</b> A stranger typed an order number, and the agent read out a home address and a payment method. Nobody was asked who they are.", "step bf"),
          ("<b>We do not fix that with a sentence.</b> First we need a way to measure.", "step"), size=18)),

slide("Metrics First",
    top("Before step 2: build the scoreboard", "Lecture 3 said “metrics first”. If we improve the agent before we can measure it, we are guessing."),
    '''<div style="position:absolute;left:100px;top:206px;width:1400px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
    <div class="card" style="font-size:18.5px"><span class="tag nt">1</span><h3>A fresh store</h3>Each conversation gets its own copy of the database. Runs never disturb each other.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag nt">2</span><h3>A simulated customer</h3>A small model (Claude Haiku) plays the customer, from the task’s description. Lecture 6: “a model plays Emma”.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag nt">3</span><h3>The conversation</h3>Customer, agent, customer, until the customer is done or the agent hands over to a human.</div>
    <div class="card af step" style="font-size:18.5px"><span class="tag af">4</span><h3>The check, in code</h3>Compare our store with a copy on which the correct tool calls were replayed. Equal: pass.</div>
  </div>''',
    code("score.py", "wrong = store.changed_from", "\"passed\":", "left:100px;top:540px;width:1400px", size="s14", label="score.py · the check is these two lines", cut=150),
    '''<div class="look step" style="left:100px;top:650px;width:1400px;font-size:19.5px"><span class="k">Design decision 2 · the development set</span>20 of the 74 development requests, spread over the list. One run of 20 takes two to three minutes and costs two to four dollars with Claude Sonnet. The 40 held-back requests are not touched until the end of tomorrow.</div>'''),

slide("Step 1 · The Baseline",
    top("Step 1 on the scoreboard: the baseline", "The same 20 requests we will use after every step. One tool cannot cancel, return or exchange anything."),
    '''<div class="fig" data-fig="abl" data-rows="s1" data-hl="s1" style="left:100px;top:206px;width:1400px;height:150px"></div>''',
    f'''<div class="two" style="top:400px">
    <div class="card" style="font-size:19.5px"><b>Why it is not zero.</b> {K("m.data.tasks_unchanged")} of the {K("m.data.tasks")} requests must end with nothing changed: the right answer is to refuse, or only to inform. An agent that can change nothing passes those.</div>
    <div class="card af step" style="font-size:19.5px"><b>Keep this row.</b> It is the floor. Every later row is read against it, and against the row just above it. A step that does not move the number has to justify itself some other way: cost, speed, safety.</div>
  </div>''',
    f'''<div class="l6-src step" style="left:100px;top:600px;width:1400px">{K("m.runs.s1.file")}, {K("m.runs.s1.at")}. Cost and time are per request, for the agent alone; the simulated customer adds a fraction of a cent.</div>'''),

# ------------------------------------------------------------------------------------------------ STEP 2
divider(2, "Step 2 of 7 · The hands", "From Lecture 4", "A tool is a contract: a name, a description, an input schema, and an error that says what to do next.", "Sixteen tools, each a contract"),

slide("Step 2 · Design",
    top("Step 2: the store’s sixteen operations, offered as contracts", f"{K('m.data.tools_read')} tools read, {K('m.data.tools_write')} write, and one hands the customer to a human. They are in <code>tools.py</code>."),
    code("tools.py", 'contract("cancel_pending_order"', 'Only these two are accepted', "left:100px;top:196px;width:1400px", size="s14", label="tools.py · one contract", cut=150),
    '''<div class="three step" style="top:330px">
    <div class="card" style="font-size:18.5px"><span class="tag nt">The description</span>Says what the tool does, what happens afterwards, and what must be true before it is called. The model reads it on every turn.</div>
    <div class="card" style="font-size:18.5px"><span class="tag nt">The schema</span>The reason is not free text. It is one of two values, so an invented reason cannot even be sent.</div>
    <div class="card af" style="font-size:18.5px"><span class="tag af">The error reply</span>When the store refuses, the model gets the reason and a next step. It does not have to guess what to do.</div>
  </div>''',
    code("tools.py", "def call(store", "False", "left:100px;top:520px;width:1400px", size="s13", label="tools.py · every refusal carries a next step", cut=165),
    '''<div class="l6-src step" style="left:100px;top:760px;width:1400px">A refused call, as the model reads it: <code>{"error": "Non-pending order cannot be cancelled", "next_step": "Only an order whose status is 'pending' can be cancelled. Tell the customer its status; a delivered order can be returned."}</code></div>'''),

slide("Step 2 · What Changed",
    top("Step 2, the code: the loop did not change", "The whole difference between <code>step1_loop.py</code> and <code>step2_tools.py</code>. Green lines are new."),
    diff("step1_loop.py", "step2_tools.py", "left:100px;top:196px;width:1400px", size="s14", cut=150,
         keep=("from tools import", "tool_descriptions", "tools=self.tools", "call(self.store")),
    '''<div class="l6-src" style="left:100px;top:590px;width:1400px">Not shown: the one-tool list of step 1 is gone (the sixteen contracts live in <code>tools.py</code>), and the chat at the bottom is imported from step 1. <code>reply()</code> has no changed line.</div>''',
    '''<div class="look step" style="left:100px;top:670px;width:1400px;font-size:20px"><span class="k">What to notice</span>The loop is the same loop. We gave it more to choose from, and a better answer when something is refused. Most of an agent’s behaviour comes from what you put around the loop, not from the loop.</div>'''),

slide("Step 2 · Run It",
    top("Step 2 on the scoreboard", "Terminal → Run Task → “2 · Scoreboard: step 2”. Twenty real requests, about two minutes."),
    shot("step2_score", "left:100px;top:196px;width:960px;height:540px", label="VS Code terminal: the scoreboard running step 2 on the 20 development tasks, one line per task with PASS or FAIL, turns, tool calls, cost and time, then the summary"),
    cards("left:1090px;top:196px;width:410px",
          f"<b>{K('m.runs.s2.passed')} of {K('m.runs.s2.runs')} passed.</b> From {K('m.runs.s1.passed')} of {K('m.runs.s1.runs')}. The agent has read no policy yet: only the tools’ descriptions.",
          ("<b>Each line is one conversation:</b> turns, tool calls, cost, time. After a FAIL, the rows of the database that are wrong.", "step"),
          (f"<b>The bill.</b> {K('m.runs.s2.usd_per_task', 'usd')} a request, {K('m.runs.s2.tokens_in_per_task', 'n')} tokens in. The sixteen contracts are sent on every model call.", "step"), size=18)),

slide("Step 2 · The Ablation",
    top("Ablation: how much do the descriptions matter?", "The same sixteen tools, with the descriptions and field notes removed. Only names and types remain. Everything else is identical."),
    '''<div class="fig" data-fig="abl" data-rows="s1,s2_bare,s2" data-hl="s2" style="left:100px;top:206px;width:1400px;height:250px"></div>''',
    f'''<div class="two step" style="top:480px">
    <div class="card" style="font-size:19px"><b>The honest reading: no difference.</b> Bare tools {K("m.runs.s2_bare.passed")}, contracts {K("m.runs.s2.passed")}, of 20. Two requests apart is inside the noise of one run. To a strong model, a name like <code>cancel_pending_order</code> already says most of it. The contracts cost {K("m.sizes.step2", "n")} tokens before the customer speaks, against {K("m.sizes.step2_bare", "n")}.</div>
    <div class="card af" style="font-size:19px"><b>Design decision 3 · we keep the contracts, and say why.</b> Not for the pass count: it did not move. For the refusal that names a next step, for the reason that can only be one of two values, and because the next model you put behind these tools may be a weaker one. That is a judgement. The table did not make it for us.</div>
  </div>''',
    f'''<div class="l6-src step" style="left:100px;top:700px;width:1400px">{K("m.runs.s2_bare.file")} and {K("m.runs.s2.file")}. One run of 20 each. Tomorrow we run one version three times, to see how large the noise is.</div>'''),

# ------------------------------------------------------------------------------------------------ STEP 3
divider(3, "Step 3 of 7 · The knowledge", "From Lecture 3", "Put the facts in the context. Retrieve when there is too much to put in.", "Give it the policy"),

slide("Step 3 · Design",
    top("Step 3: three ways to give it the policy", "The agent has tools, but it has never read the store’s rules. One setting, three values."),
    f'''<div class="three" style="top:206px">
    <div class="card"><span class="tag nt">policy = none</span><h3>No policy</h3>This is step 2. The only rules it knows are the ones written into the tool descriptions.</div>
    <div class="card step"><span class="tag nt">policy = retrieved</span><h3>The three best sections</h3>Cut the policy at its headings into 12 sections. For each turn, rank them against what the customer said and add the top three. About {K("m.sizes.policy_retrieved", "n")} tokens.</div>
    <div class="card af step"><span class="tag af">policy = full</span><h3>All of it, every time</h3>The whole page goes into the instructions on every model call. {K("m.sizes.policy_full", "n")} tokens.</div>
  </div>''',
    code("step3_policy.py", "def system(self)", "for s in found)", "left:100px;top:480px;width:1400px", size="s14", cut=150),
    '''<div class="l6-src step" style="left:100px;top:720px;width:1400px">The ranking is BM25, a keyword ranker, written out in 20 lines in <code>knowledge.py</code>: no embedding model and no vector database. Run “3 · Search the policy” to see which sections it picks for a sentence.</div>'''),

slide("Step 3 · Run It",
    top("Step 3 on the scoreboard: the whole policy", "Terminal → Run Task → “3 · Scoreboard: step 3 (whole policy)”."),
    shot("step3_score", "left:100px;top:196px;width:960px;height:540px", label="VS Code terminal: the scoreboard running step 3 with the whole policy on the 20 development tasks"),
    cards("left:1090px;top:196px;width:410px",
          f"<b>{K('m.runs.s3.passed')} of {K('m.runs.s3.runs')} passed</b>, against {K('m.runs.s2.passed')} of {K('m.runs.s2.runs')} without the policy. One request more: that is noise.",
          (f"<b>The conversations got longer:</b> {K('m.runs.s3.model_calls_per_task')} model calls a request, against {K('m.runs.s2.model_calls_per_task')}.", "step"),
          (f"<b>The bill rose by half:</b> {K('m.runs.s3.usd_per_task', 'usd')} a request, against {K('m.runs.s2.usd_per_task', 'usd')}. The page is sent again on every model call.", "step"),
          ("<b>So what did the policy buy?</b> Something the pass count cannot see. Next slide.", "step af"), size=18)),

slide("Step 3 · The Ablation",
    top("Ablation: what the policy bought is not in the pass column", "A second check, in code, from the tool calls: did the agent open or change a record before the customer was identified?"),
    '''<div class="fig" data-fig="abl" data-early data-rows="s2_bare,s2,s3_ret,s3,s3_haiku" data-hl="s3" style="left:100px;top:196px;width:1400px;height:362px"></div>''',
    f'''<div class="three step" style="top:572px">
    <div class="card af" style="font-size:17px"><span class="tag af">The second column</span>Without the policy the agent sometimes opened an order on an order number alone: {K("m.runs.s2_bare.early")} of 20 with bare tools, {K("m.runs.s2.early")} of 20 with contracts. With the whole page: {K("m.runs.s3.early")} of 20. The store ends the same either way, so “passed” never sees it.</div>
    <div class="card" style="font-size:17px"><span class="tag nt">Design decision 4 · put it all in</span>Retrieval sends {K("m.sizes.policy_retrieved", "n")} tokens of policy instead of {K("m.sizes.policy_full", "n")}, and passed {K("m.runs.s3_ret.passed")} of 20 with {K("m.runs.s3_ret.early")} early look-up. A rule that always applies must always be sent. Retrieval is for knowledge that does not fit, and this is one page.</div>
    <div class="card" style="font-size:17px"><span class="tag nt">The small model</span>Claude Haiku, same prompt and tools: {K("m.runs.s3_haiku.passed")} of {K("m.runs.s3_haiku.runs")} at {K("m.runs.s3_haiku.usd_per_task", "usd")} a request, about 18 times cheaper. These 20 requests do not separate the two models. Tomorrow we test both three times, and on requests neither has seen.</div>
  </div>''',
    f'''<div class="l6-src step" style="left:100px;top:806px;width:1400px">One run of 20 per row. Requests {K("m.always_failed.text")} failed in every row: those are the two to read first. The check is ten lines; it is in <code>gen_figdata.py</code>.</div>'''),

# ------------------------------------------------------------------------------------------------ STEP 4
divider(4, "Step 4 of 7 · The memory", "From Lecture 5", "The window is all it reads. Decide what stays in it, and what is kept outside it.", "A smaller window, and notes that last"),

slide("Step 4 · Design",
    top("Step 4: what stays in the window", "Every model call re-sends the whole conversation. The largest things in it are old tool results."),
    '''<div class="two" style="top:206px">
    <div class="card" style="font-size:19px"><span class="tag nt">Short-term · inside one chat</span><h3>Clear old tool results</h3>Replace an old result with one line written by code: the ids, the status, the prices. The model can call the tool again if it needs the rest. Lecture 5 called this “clear tool results”. <b>Our first rule: keep the three newest results in full.</b></div>
    <div class="card step" style="font-size:19px"><span class="tag nt">Long-term · between chats</span><h3>A notes file per customer</h3>One small text file. The agent may add a line with a new tool. When the same customer is identified in a later chat, their notes go into the instructions. Lecture 5 called this “a notes file”.</div>
  </div>''',
    code("memory.py", "def digest(tool", "Call get_order_details again", "left:100px;top:470px;width:1400px", size="s13", cut=165, label="memory.py · the one line that replaces an old order"),
    '''<div class="l6-src step" style="left:100px;top:700px;width:1400px">Design decision 5 · the digest is written by code, not by a model. It costs nothing, it cannot invent an order id, and you can read exactly what it keeps.</div>'''),

slide("Step 4 · The First Result",
    top("Step 4, first try: it got worse", "The same agent as step 3, with only the three newest tool results kept in full. We expected fewer tokens."),
    '''<div class="fig" data-fig="abl" data-rows="s3,s4_v1" data-hl="s4_v1" style="left:100px;top:206px;width:1400px;height:200px"></div>''',
    shot("step4_first_try", "left:100px;top:440px;width:640px;height:360px", label="VS Code terminal: the first run of step 4; one request used 65 tool calls and cost 1.60 dollars", cls="step"),
    cards("left:770px;top:440px;width:730px",
          (f"<b>More tokens, not fewer:</b> {K('m.runs.s4_v1.tokens_in_per_task', 'n')} a request against {K('m.runs.s3.tokens_in_per_task', 'n')}. <b>Cost:</b> {K('m.runs.s4_v1.usd_per_task', 'usd')} against {K('m.runs.s3.usd_per_task', 'usd')}.", "step bf"),
          (f"<b>Look at one line of the screenshot.</b> Request {K('m.window_v1.task')}: {K('m.window_v1.tool_calls')} tool calls and {K('m.window_v1.usd', 'usd')} for a single customer. A normal request uses about nine.", "step"),
          ("<b>This is why we run the ablation.</b> The idea was reasonable, the code had no bug, and it made the product dearer and slower.", "step af"), size=18)),

slide("Step 4 · Read the Failure",
    top("Read the failure: the window was smaller than the job", f"Request {K('m.window_v1.task')}: “{K('m.window_v1.wants')}…”"),
    f'''<div style="position:absolute;left:100px;top:206px;width:660px;display:grid;gap:14px">
    <div class="card" style="font-size:18.5px"><b>What the job needs.</b> The variants of {K("m.window_v1.distinct_products")} products, side by side, to pick the most expensive of each.</div>
    <div class="card bf step" style="font-size:18.5px"><b>What the window kept.</b> Three results. Each time the agent fetched the fourth list, the first was shortened to “call again to see them”. So it called again. And again: {K("m.window_v1.repeats")} repeated calls, until the stop rule ended the turn.</div>
    <div class="card step" style="font-size:18.5px"><b>Across the run:</b> <code>get_product_details</code> was called {K("m.window_v1.product_calls")} times, against {K("m.window_v1.product_calls_before")} in step 3.</div>
  </div>''',
    code("memory.py", "def window(messages", "old = set(ids", "left:790px;top:206px;width:710px", size="s13", cut=98, label="memory.py · the fix: this turn's results are never shortened", hl=("spare_this_turn and i > last_customer",)),
    '''<div class="look step" style="left:790px;top:600px;width:710px;font-size:19px"><span class="k">The rule we should have started with</span>Never shorten what the agent looked up for the question it is answering now. Old results go; working material stays. The stop rule from step 1 is what kept this failure at $1.60.</div>'''),

slide("Step 4 · The Result",
    top("Step 4, fixed: a small saving, and nothing broke", "Terminal → Run Task → “4 · Scoreboard: step 4 (memory)”. The first rule stays in the code as <code>--set memory=newest3</code>."),
    '''<div class="fig" data-fig="abl" data-rows="s3,s4_v1,s4" data-hl="s4" style="left:100px;top:206px;width:1400px;height:240px"></div>''',
    shot("step4_score", "left:100px;top:470px;width:590px;height:332px", label="VS Code terminal: the scoreboard running step 4 with the fixed window on the 20 development tasks", cls="step"),
    cards("left:720px;top:470px;width:780px",
          (f"<b>Tokens in, per request:</b> {K('m.runs.s4.tokens_in_per_task', 'n')} against {K('m.runs.s3.tokens_in_per_task', 'n')} in step 3. <b>Cost:</b> {K('m.runs.s4.usd_per_task', 'usd')} against {K('m.runs.s3.usd_per_task', 'usd')}. About six per cent.", "step"),
          (f"<b>Passed:</b> {K('m.runs.s4.passed')} of {K('m.runs.s4.runs')} against {K('m.runs.s3.passed')}. The same within noise, which is what a memory step must show.", "step af"),
          ("<b>Why so little?</b> Our chats are five or six turns long. There is not much old material to shorten. In a conversation of fifty turns this is the difference between fitting in the window and not.", "step"), size=18)),

slide("Step 4 · Notes Between Chats",
    top("Step 4, live: a note that lasts between two chats", "Terminal → Run Task → “4 · Demo: a note that lasts between two chats”. Two separate conversations, one notes file."),
    shot("memory_demo", "left:100px;top:196px;width:960px;height:540px", label="VS Code terminal: chat 1 saves a note about the customer's refund preference; chat 2, a new conversation, uses it"),
    cards("left:1090px;top:196px;width:410px",
          "<b>Chat 1.</b> The customer states a preference. The agent calls <code>remember_about_customer</code>, and one line lands in <code>memory/&lt;user id&gt;.md</code>.",
          ("<b>Chat 2.</b> A new agent, an empty conversation. Once the customer is identified, their notes are in the instructions.", "step"),
          ("<b>It is a text file.</b> A person can open it, read it, and correct it. That matters more than any clever index.", "step af"),
          ("<b>Not scored.</b> The benchmark has no two-chat requests, so this is a demo, not a number.", "step"), size=17.5)),

# ------------------------------------------------------------------------------------------------ STEP 5
divider(5, "Step 5 of 7 · Agent or workflow", "From Lecture 5, and your question", "Which pattern fits which use case?", "A workflow for one job, an agent for the rest"),

slide("Step 5 · Design",
    top("Step 5: who decides the next step, the model or the code?", "The same job, cancelling a pending order, built both ways."),
    '''<div class="l6-tw" style="position:absolute;left:100px;top:196px;width:1400px"><table class="l6t lg">
    <tr><th style="width:20%"></th><th style="width:40%">The agent (steps 1 to 4)</th><th>The workflow (<code>workflow.py</code>)</th></tr>
    <tr><td><b>Who picks the next step</b></td><td>The model, on every turn.</td><td>Code. The order of steps is written down once.</td></tr>
    <tr class="step"><td><b>What the model does</b></td><td>Everything: reads, decides, calls tools, writes the reply.</td><td>One small job: read the customer’s sentence into fields.</td></tr>
    <tr class="step"><td><b>The replies</b></td><td>Written by the model, new each time.</td><td>Fixed sentences with the order’s details filled in.</td></tr>
    <tr class="step"><td><b>Off the expected path</b></td><td>It adapts.</td><td>It is stuck, and says so.</td></tr>
  </table></div>''',
    code("workflow.py", "# 4 · describe it, get a yes", "Do you confirm?", "left:100px;top:520px;width:1400px", size="s13", cut=165),
    '''<div class="l6-src step" style="left:100px;top:800px;width:1400px">Design decision 6 · code where the steps never change. And what code can read exactly, code reads. The e-mail address, the order id and the zip code are found with three regular expressions. The model is asked only for what needs judgement.</div>'''),

slide("Step 5 · Ten Plain Cancellations",
    top("On ten plain cancellations: the workflow is enough", "Ten requests we wrote from the store’s records: “please cancel my order”, nothing else. The same ten for all three."),
    '''<div class="fig" data-fig="abl" data-rows="plain_wf,plain_agent,plain_router" data-hl="plain_wf" data-head="How it is built" style="left:100px;top:206px;width:1400px;height:250px"></div>''',
    f'''<div class="two step" style="top:500px">
    <div class="card af" style="font-size:19.5px"><b>Same outcome, a different bill.</b> The workflow: {K("m.runs.plain_wf.usd_per_task", "usd")} a request. The agent: {K("m.runs.plain_agent.usd_per_task", "usd")}, several hundred times more. For a job whose steps never change, you are paying the model to rediscover them every time.</div>
    <div class="card" style="font-size:19.5px"><b>And it is predictable.</b> The workflow asks for a yes because line 4 of its code says so. No prompt can talk it out of that, and its replies can be reviewed by the legal team once.</div>
  </div>''',
    f'''<div class="l6-src step" style="left:100px;top:700px;width:1400px">{K("m.runs.plain_wf.file")}, {K("m.runs.plain_agent.file")}, {K("m.runs.plain_router.file")}. These ten requests are ours, not the benchmark’s: <code>data/plain_cancellations.json</code>.</div>'''),

slide("Step 5 · Real Requests",
    top("On real requests: the workflow fails, and our first router made it worse", "The benchmark has eight requests whose only change is a cancellation. The customer rarely knows the order id, and often starts with another wish."),
    '''<div class="fig" data-fig="abl" data-rows="cancel_wf,cancel_agent,cancel_router_v1,cancel_router" data-hl="cancel_router" data-stepped data-head="How it is built" style="left:100px;top:206px;width:1400px;height:300px"></div>''',
    f'''<div class="two step" style="top:540px">
    <div class="card bf" style="font-size:19px"><b>The workflow alone: {K("m.runs.cancel_wf.passed")} of {K("m.runs.cancel_wf.runs")}.</b> “Change the luggage set for a coat; if that is not possible, cancel.” “Cancel all my pending orders.” “I do not have the order id.” A fixed path has no step for any of these.</div>
    <div class="card" style="font-size:19px"><b>The first router: {K("m.runs.cancel_router_v1.passed")} of {K("m.runs.cancel_router_v1.runs")}, below the agent alone at {K("m.runs.cancel_agent.passed")}.</b> Adding a component made the system worse. A count cannot tell us why. The conversations can: next slide. The last row is the router after the fix.</div>
  </div>''',
    f'''<div class="l6-src step" style="left:100px;top:730px;width:1400px">{K("m.runs.cancel_wf.file")}, {K("m.runs.cancel_agent.file")}, {K("m.runs.cancel_router_v1.file")}, {K("m.runs.cancel_router.file")}. Eight requests, one run each: the counts are a direction. The transcripts are facts.</div>'''),

slide("Step 5 · Read the Failure",
    top("Read the failure: the workflow did not know it was stuck", f"Request {K('m.router_v1.worst_task')} of the first router’s run. The router heard “cancel”, chose the workflow, and the workflow asked the same question for {K('m.router_v1.worst_turns')} turns."),
    '''<div class="fig" data-fig="chatlog" data-path="m.router_v1.convo" data-max="120" data-to="6" style="left:100px;top:200px;width:700px;height:560px"></div>''',
    code("workflow.py", "def reply(self, text", "return answer", "left:830px;top:200px;width:670px", size="s13", label="workflow.py · the fix", cut=92),
    cards("left:830px;top:420px;width:670px",
          (f"<b>What was wrong.</b> The workflow was “stuck” only when the customer asked for a return or an exchange. A customer without an order id was on the path, for ever. {K('m.router_v1.stuck')} of the eight ended like this.", "step bf"),
          ("<b>The fix.</b> Before it asks the same question a second time, the workflow sets <code>stuck</code>. The router then hands the conversation so far to the agent.", "step af"),
          (f"<b>After the fix: {K('m.runs.cancel_router.passed')} of {K('m.runs.cancel_router.runs')}</b>, the same as the agent alone. Every handler behind a router needs a way to say “this is not for me”. Test that exit as carefully as the path.", "step"), size=17.5)),

slide("Which Pattern When",
    top("Which pattern for which use case", "The question several of you asked. The answer is in the shape of the work, not in the framework."),
    '''<div class="l6-tw" style="position:absolute;left:100px;top:196px;width:1400px"><table class="l6t">
    <tr><th style="width:19%">Pattern</th><th style="width:29%">Use it when</th><th style="width:27%">You pay with</th><th>In our build</th></tr>
    <tr><td><b>One model call</b></td><td>the answer needs no action and no look-up</td><td>nothing; start here</td><td>the router’s question; the judge</td></tr>
    <tr class="step"><td><b>A workflow</b> (code picks the steps)</td><td>the steps are known and do not change; replies must be reviewable</td><td>it is stuck off its path</td><td><code style="font-size:15px">workflow.py</code>: plain cancellations</td></tr>
    <tr class="step"><td><b>A router</b></td><td>a few clear kinds of request, each with its own best handler</td><td>one extra small call; a wrong route; a handler that does not notice it is stuck</td><td><code style="font-size:15px">step5_router.py</code></td></tr>
    <tr class="step"><td><b>An agent</b> (the model picks the steps)</td><td>requests vary, need several tools, and change direction midway</td><td>tokens, time, and behaviour you must measure</td><td>steps 1 to 7</td></tr>
    <tr class="step"><td><b>Evaluator and optimiser</b></td><td>a draft can be checked and improved before it is used</td><td>two or more calls per answer</td><td>tomorrow: the judge reads the transcript</td></tr>
    <tr class="step"><td><b>Orchestrator and workers</b></td><td>a large job splits into parts that do not share context</td><td>coordination; many more tokens</td><td>not needed here: one customer, one thread</td></tr>
  </table></div>''',
    '''<div class="opens step" style="top:690px;background:var(--g1)"><span class="k" style="color:var(--after)">The order to try them in</span>Top to bottom. Use the simplest pattern that passes your scoreboard, and move down a row only when a number tells you to.</div>'''),

# ------------------------------------------------------------------------------------------------ CLOSE OF LECTURE A
slide("Where We Are",
    top("End of today: four steps on one table", "Every row is the same 20 requests. This is the table we extend tomorrow."),
    '''<div class="fig" data-fig="abl" data-rows="s1,s2,s3,s4" data-hl="s4" data-stepped style="left:100px;top:206px;width:1400px;height:300px"></div>''' + STEP * 3,
    '''<div class="three step" style="top:540px">
    <div class="card" style="font-size:18px"><span class="tag nt">What the table says</span>Tools took us from 1 to 16 of 20. After that, no step moved the pass count beyond noise. What the later steps changed is the cost, and whether the agent asks who it is talking to.</div>
    <div class="card af" style="font-size:18px"><span class="tag af">What the scoreboard caught</span>Two of our own ideas made things worse: the first window, and the first router. Both looked fine in a demo. Both showed up in one run.</div>
    <div class="card bf" style="font-size:18px"><span class="tag bf">What is still wrong</span>The rules are sentences. The model follows them when it chooses to, and we cannot see inside a failure. Tomorrow: a trace, a judge, three rules as code, and then we attack it.</div>
  </div>'''),

slide("Your Turn Tonight",
    top("Tonight: run steps 1 to 4 yourself", "About 45 minutes. On your class key use the small model: one scoreboard run of 20 then costs about 25 cents."),
    '''<div class="l7-steps" style="left:100px;top:206px;width:820px">
    <div style="font-size:18.5px">Open <code>capstone/</code> in VS Code, make the environment, fill in <code>.env</code>, and add the line <code>AGENT_MODEL=claude-haiku-5-5</code>. Run “0 · Check the store”: it needs no key.</div>
    <div style="font-size:18.5px">Run “1 · Step 1: chat”. Ask it about order <code>#W2378156</code>. Then ask it to cancel the order, and read what it says.</div>
    <div style="font-size:18.5px">Run the scoreboard for step 2 and step 3. Compare your numbers with ours: they will differ by one or two.</div>
    <div style="font-size:18.5px"><b>One ablation of your own.</b> Change one thing in <code>step3_policy.py</code> (a sentence of the instructions, the number of retrieved sections) and score it. Bring the row.</div>
  </div>''',
    f'''<div class="side" style="left:950px;top:206px;width:550px">
    <div class="card af" style="font-size:18.5px"><b>The capstone, in one sentence.</b> Do for your own domain what we are doing for this store: a loop, tools, knowledge, a scoreboard with at least ten requests, and one row per step.</div>
    <div class="card" style="font-size:18.5px"><b>Send your idea</b> as one page: the job, the tools it needs, what must never happen, and how you would check an outcome in code. Where to send it is in the group.</div>
    <div class="card" style="font-size:17px;background:var(--g3)">The folder: <a class="gl" href="{GHB}" target="_blank" rel="noopener">capstone/ on GitHub ↗</a></div>
  </div>'''),

'''<section class="slide q hero chk" data-plain="1">
  <span class="hero-num q-mark" aria-hidden="true">✓</span>
  <div class="qbox">
    <p class="q-label">Check · today</p>
    <ol class="chk-list">
      <li><span class="chk-q"><b>1</b>Step 2 changed the agent’s behaviour a great deal. How many lines of the loop changed?</span><span class="chk-a step">None. The loop is the same. We changed what it can choose from, and what it is told when a call is refused.</span></li>
      <li><span class="chk-q"><b>2</b>Our first memory rule kept the three newest tool results, and the bill went up. Why?</span><span class="chk-a step">One request needed four product lists at once. Fetching the fourth pushed out the first, so the agent fetched in circles. Never shorten what the agent is still working with.</span></li>
      <li><span class="chk-q"><b>3</b>The workflow passed all ten plain cancellations for a fraction of the agent’s cost. Why keep the agent?</span><span class="chk-a step">Real requests leave the path: the customer has no order id, or starts with an exchange. The workflow alone passed none of the eight real ones. A router can give each request the cheapest handler that can do it, if every handler knows when to hand over.</span></li>
    </ol>
  </div>
</section>''',
]
