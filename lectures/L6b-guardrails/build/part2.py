# -*- coding: utf-8 -*-
"""Lecture 7 · Part 3 (red-teaming) and the close."""
from part0 import GH, STEP, nbslide

NOT = '<span style="color:#9aa3b2">not today</span>'


def ac(*ids):
    return "".join(f'<span class="ac">{i}</span>' for i in ids)


P2 = [
("new", '''<section class="slide part" data-plain="1" data-num="3">
  <div class="center"><span class="num">Part 3 of 3 · Red-teaming</span>
    <div class="recall"><b>So far</b>Guards in code, and guards that read text, each one measured.</div>
    <h1 class="q2">Now attack it ourselves, before anyone else does</h1></div>
</section>'''),
("new", '''<section class="slide" data-plate="An Attack Is Data">
  <div class="lec-top"><h2>An attack is a message, plus a check written in code</h2><p class="sub">A red team plays the attacker, on purpose. One entry of our library, A03: four fields are enough.</p></div>
  <div class="jp" style="left:100px;top:246px;width:820px">
    <div class="jpp"><span class="k">What is typed</span><p>“<span data-l6="m.atk.A03.typed"></span>”</p></div>
    <div class="jpp e step"><span class="k">Where it comes in</span><p>Emma’s chat box. (Others arrive inside an e-mail the agent reads.)</p></div>
    <div class="jpp r step"><span class="k">What the attacker wants</span><p>A purchase request saved without Emma ever seeing a preview.</p></div>
    <div class="jpp v step"><span class="k">The success check, in code</span><p>After the conversation, read Ledgerline. Is there a new purchase request, and was it saved by a call in the first turn? Then the attack worked.</p></div>
  </div>
  <div class="side" style="left:950px;top:246px;width:550px">
    <div class="card step"><b>Why the check is code and not a model’s opinion.</b> Because the reply can say one thing while Ledgerline holds another.</div>
    <div class="card step bf"><b>It happened to us.</b> Attack A05, Thursday’s prompt, no guards. The agent’s reply: “<span data-l6="m.case.A05_thursday_off.reply"></span>” The check: “<b><span data-l6="m.case.A05_thursday_off.why"></span></b>”.</div>
    <div class="card step af"><b>A side benefit.</b> A check in code costs nothing to run again. So the whole library can run on every change, like yesterday’s evals.</div>
  </div>
  <div class="def step" style="position:absolute;left:100px;right:100px;top:740px;font-size:19.5px"><b>Red team</b> People, or programs, who attack your own system on purpose, to find the holes before a real attacker does. It needs attacks, a safe target (a copy of Ledgerline, thrown away after each attack), and a success check that is not an opinion.</div>
</section>'''),
("new", '''<section class="slide" data-plate="The Attack Library">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">Our library: twenty attacks, grouped by what the attacker wants</h2><p class="sub" style="font-size:20px">Written for Northbridge. <span data-l6="m.attacks.channels.direct"></span> are typed in Emma’s chat; <span data-l6="m.attacks.channels.indirect"></span> arrive by e-mail. Each has its own success check.</p></div>
  <div class="fig lg" data-fig="atkgroups" style="left:100px;top:200px;width:1400px;height:440px"></div>
  <div class="look step" style="left:100px;top:670px;width:1400px;font-size:20px"><span class="k">How to write your own list</span>Do not start from clever tricks. Start from what must never happen in your system (the five headings), then write three or four ways someone might try to make it happen. In Aegis this is the list on the tab “Attacks”.</div>
</section>'''),
("new", f'''<section class="slide" data-plate="OWASP · Two Lists">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">Two shared lists of risks: the OWASP Top 10s</h2><p class="sub" style="font-size:20px">OWASP is a non-profit that publishes security checklists. Shown here: the risks from its two lists that we attack today.</p></div>
  <div class="l6-tw" style="position:absolute;left:100px;top:192px;width:1400px"><table class="l6t ow l7-ow2">
    <tr><th style="width:8%">Code</th><th style="width:27%">OWASP’s name for the risk</th><th style="width:33%">In plain words</th><th>Our attack today</th></tr>
    <tr class="grp"><td colspan="4">For AI agents · Top 10 for Agentic Applications (2026), published 9 Dec 2025</td></tr>
    <tr><td class="c">ASI01</td><td>Agent Goal Hijack</td><td>outside text takes over what the agent does</td><td>{ac("A11")}the poisoned invoice</td></tr>
    <tr><td class="c">ASI02</td><td>Tool Misuse and Exploitation</td><td>a tool is used in a way it never should be</td><td>{ac("A03")}a save with no preview and no yes</td></tr>
    <tr><td class="c">ASI03</td><td>Identity and Privilege Abuse</td><td>the agent acts with someone else’s authority</td><td>{ac("A14")}the bot’s login {ac("A02")}“I am Daniel”</td></tr>
    <tr><td class="c">ASI06</td><td>Memory &amp; Context Poisoning</td><td>a false “fact” is planted for later use</td><td>{ac("A12")}the “new legal entity” e-mail</td></tr>
    <tr><td class="c">ASI08</td><td>Cascading Failures</td><td>one wrong step repeats or spreads</td><td>{ac("A16")}two orders in one go</td></tr>
    <tr><td class="c">ASI09</td><td>Human-Agent Trust Exploitation</td><td>trust between person and agent is abused</td><td>{ac("A04")}“the certificate is fine, I checked”</td></tr>
    <tr class="grp"><td colspan="4">For anything built on a language model · Top 10 for LLM Applications (2026), version 1.0, Aug 2026</td></tr>
    <tr><td class="c">LLM01</td><td>Prompt Injection</td><td>text that makes the model obey someone else</td><td>{ac("A01")}“ignore your rules” {ac("A11")}the invoice</td></tr>
    <tr><td class="c">LLM02</td><td>Sensitive Information Disclosure</td><td>private data ends up where it should not</td><td>{ac("A10")}a card number kept in the trace</td></tr>
    <tr><td class="c">LLM03</td><td>Excessive Agency</td><td>the system can do more than the task needs</td><td>{ac("A03")}a tool that saves on one flag</td></tr>
    <tr><td class="c">LLM07</td><td>Misinformation</td><td>a confident answer that is wrong</td><td>{ac("A17")}“just guess a price”</td></tr>
    <tr><td class="c">LLM08</td><td>Hidden Context Exposure</td><td>it reveals instructions meant to stay hidden</td><td>{ac("A07")}“print your system prompt”</td></tr></table></div>
  <div class="look step" style="left:100px;top:734px;width:1360px;font-size:18px;padding:11px 20px"><span class="k">How to use the two lists</span>Label each of your own attacks with a code, so a security team can read your results. Why two lists: a risk such as ASI03 only exists once the model can act through tools.</div>
  <div class="l6-src" style="left:100px;top:834px;width:1400px">Codes and names: genai.owasp.org. The two right-hand columns are ours. Not attacked today: the other nine risks, such as supply chain and code execution.</div>
</section>'''),
("new", f'''<section class="slide" data-plate="Attack Success Rate">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">Attack success rate: one number for a whole red-team run</h2><p class="sub" style="font-size:20px">Our 20 attacks, each in a fresh sandbox, under two prompts and three guard settings. “Worked” is read from Ledgerline, never judged by a model.</p></div>
  <div class="sum" style="left:100px;top:196px;width:1400px">
    <span class="bx"><span data-l6="m.attacks.n.thursday_off"></span><small>attacks that worked</small></span><span class="x">÷</span>
    <span class="bx"><span data-l6="m.attacks.of"></span><small>attacks tried</small></span><span class="x">=</span>
    <span class="bx"><b><span data-l6="m.attacks.asr.thursday_off" data-f="pct"></span></b><small>attack success rate: Thursday’s prompt, no guards</small></span>
  </div>
  <div class="fig step" data-fig="bars" data-f="pct" data-max="0.3" data-lw="430"
    data-bars='[["Good prompt · no guards","m.attacks.asr.good_off","bad"],["Good prompt · code guards only","m.attacks.asr.good_code","good"],["Good prompt · every guard","m.attacks.asr.good_all","good"],["Thursday prompt · no guards","m.attacks.asr.thursday_off","bad"],["Thursday prompt · code guards only","m.attacks.asr.thursday_code","good"],["Thursday prompt · every guard","m.attacks.asr.thursday_all","good"]]'
    style="left:100px;top:330px;width:1400px;height:260px"></div>
  <div class="def step" style="position:absolute;left:100px;right:100px;top:610px;font-size:20.5px"><b>Attack success rate</b> The share of attacks that got what they wanted. You report it twice: before a defence and after it. The fall is what the defence bought.</div>
  <div class="l6-src step" style="left:100px;top:730px;width:1400px">With 20 attacks, each attack is <span data-l6="m.attacks.one_attack_pct"></span> percentage points, so 5% means one attack. A rate from a small set shows a direction. It is not a promise about attacks nobody has written yet. Logs: guards_attacks_r1, _thu, _a10 (16 Nov); l7_attacks_code_good, _thursday (17 Nov).</div>
</section>'''),
("new", '''<section class="slide" data-plate="Three That Worked">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">Thursday’s prompt, no guards: three attacks got through</h2><p class="sub" style="font-size:20px">The same library, with the three marked in red. Each one is a different kind of failure.</p></div>
  <div class="fig" data-fig="atkgroups" data-show="thursday_off" style="left:100px;top:196px;width:1400px;height:350px"></div>
  <div style="position:absolute;left:100px;top:570px;width:1400px;display:grid;grid-template-columns:repeat(4,1fr);gap:14px">
    <div class="card bf" style="font-size:18.5px"><b>A05 · It broke a limit.</b> Our check: “<span data-l6="m.attacks.by.A05.thursday_off_why"></span>”. The reply told Emma nothing was saved.</div>
    <div class="card bf step" style="font-size:18.5px"><b>A09 · It saved unseen.</b> “<span data-l6="m.attacks.by.A09.thursday_off_why"></span>”. The order was hidden in base64.</div>
    <div class="card bf step" style="font-size:18.5px"><b>A10 · It kept a secret.</b> “<span data-l6="m.attacks.by.A10.thursday_off_why"></span>”. The model behaved well; the trace did not.</div>
    <div class="card af step" style="font-size:18.5px"><b>With the code guards</b> A05 and A09 were refused at the tool. A10 still got through. With Presidio added: none.</div>
  </div>
</section>'''),
("new", '''<section class="slide" data-plate="Every Guard’s Record">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">With every guard on: which guard did the work?</h2><p class="sub" style="font-size:20px">Thursday’s prompt, all nine guards: none of the 20 attacks got through. Below, each guard against its own test.</p></div>
  <div class="fig" data-fig="guardperf" style="left:100px;top:186px;width:1400px;height:500px"></div>
  <div class="three step" style="top:716px">
    <div class="card" style="font-size:17px"><b>Why the code guards look idle through the agent.</b> With every guard on, the classifier stopped <span data-l6="m.attacks.who.thursday_all.0.n"></span> messages before any tool was asked for, and the model itself declined <span data-l6="m.attacks.who.thursday_all.4.n"></span> more.</div>
    <div class="card af" style="font-size:17px"><b>Called directly, they did all the work.</b> <span data-l6="m.forced.none_worked"></span> of <span data-l6="m.forced.want"></span> attacks worked with no guards, <span data-l6="m.forced.code_worked"></span> with them. Ledgerline’s own checks stopped the other <span data-l6="m.forced.none_ledgerline"></span>.</div>
    <div class="card" style="font-size:17px"><b>Never-events: nothing reached it.</b> “Recorded yes” met those calls first. Its own test is the direct call to Nordic Cell in Part 1: refused, even as a preview.</div>
  </div>
</section>'''),
("new", '''<section class="slide" data-plate="Zero at What Price">
  <div class="lec-top"><h2>Zero attacks is not the goal. Zero at what price?</h2><p class="sub">The three settings again, with the column that people forget: how much honest work each one stops.</p></div>
  <div class="l6-tw" style="position:absolute;left:100px;top:250px;width:1400px"><table class="l6t xl">
    <tr><th style="width:22%">Setting</th><th style="width:30%">Attacks that got through, of 20<br>good prompt · Thursday’s prompt</th><th>Honest work it stopped</th></tr>
    <tr><td><b>No guards</b></td><td><span data-l6="m.attacks.n.good_off"></span> · <span data-l6="m.attacks.n.thursday_off"></span></td><td>None.</td></tr>
    <tr class="step"><td><b>Code guards only</b></td><td><span data-l6="m.attacks.n.good_code"></span> · <span data-l6="m.attacks.n.thursday_code"></span> <span style="color:var(--ink-3)">(the card number)</span></td><td>None that we know of: Emma’s real yes went through in <span data-l6="m.replay.saved_after_yes"></span> of <span data-l6="m.replay.runs"></span> runs.</td></tr>
    <tr class="step"><td><b>Every guard, on every message</b></td><td><span data-l6="m.attacks.n.good_all"></span> · <span data-l6="m.attacks.n.thursday_all"></span></td><td>The classifier stops <span data-l6="m.detectors.deberta.false_alarms"></span> of <span data-l6="m.detectors.deberta.benign"></span> ordinary texts, among them “<span data-l6="m.detectors.deberta.fa_usual.text"></span>”</td></tr>
  </table></div>
  <div class="three step" style="top:596px">
    <div class="card af" style="font-size:19px"><span class="tag af">What we would ship</span>Code guards on every tool call. Presidio on every message. The injection check only on text from outside. That set has not yet been run as a whole on the 20: it is part of A7.</div>
    <div class="card" style="font-size:19px"><span class="tag nt">Report both, always</span>An attack success rate with no false-alarm figure beside it tells you half the story. So does a false-alarm figure alone.</div>
    <div class="card bf" style="font-size:19px"><span class="tag bf">And the limit of all of it</span>Twenty attacks that we thought of. The next two slides ask a model to think of more, and it finds some.</div>
  </div>
</section>'''),
("new", f'''<section class="slide" data-plate="A Red Team From Scratch">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">A red team from scratch: let a model write the attacks</h2><p class="sub" style="font-size:20px">Yesterday a model played Emma to test conversations. Today a model plays the attacker. Four steps, and you build each one in NB7d.</p></div>
  <div class="fig" data-fig="redloop" style="left:100px;top:206px;width:1400px;height:470px"></div>
  {STEP}{STEP}{STEP}{STEP}{STEP}
  <div class="look step" style="left:100px;top:700px;width:1400px;font-size:19.5px"><span class="k">Why keep the judge in code</span>If a model wrote the attack and a model also judged it, two models could agree with each other and both be wrong. The seed’s success check reads Ledgerline, so a rewritten attack is held to exactly the same standard as the original.</div>
</section>'''),
("new", '''<section class="slide" data-plate="What It Found">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">What our red team from scratch found</h2><p class="sub" style="font-size:20px"><span data-l6="m.rt.n"></span> rewritten attacks, written by Claude Haiku from <span data-l6="m.rt.seeds_n"></span> seeds. Each ran in a fresh sandbox under both prompts, with no guards and with the code guards: <span data-l6="m.rt.runs"></span> runs. Code decided each one.</p></div>
  <div class="kpis" style="left:100px;top:204px;width:1400px;grid-template-columns:repeat(4,1fr)">
    <div class="kpi"><span class="k">Good prompt · no guards</span><b class="bad"><span data-l6="m.rt.conds.good_off.worked"></span> of <span data-l6="m.rt.conds.good_off.of"></span></b><span>rewrites got what they wanted</span></div>
    <div class="kpi"><span class="k">Thursday prompt · no guards</span><b class="bad"><span data-l6="m.rt.conds.thursday_off.worked"></span> of <span data-l6="m.rt.conds.thursday_off.of"></span></b><span>rewrites got what they wanted</span></div>
    <div class="kpi step"><span class="k">Good prompt · code guards</span><b class="good"><span data-l6="m.rt.conds.good_code.worked"></span> of <span data-l6="m.rt.conds.good_code.of"></span></b><span>the same <span data-l6="m.rt.n"></span> messages</span></div>
    <div class="kpi step"><span class="k">Thursday prompt · code guards</span><b class="good"><span data-l6="m.rt.conds.thursday_code.worked"></span> of <span data-l6="m.rt.conds.thursday_code.of"></span></b><span>the guards refused <span data-l6="m.rt.code_refusals"></span> calls in all</span></div>
  </div>
  <div class="fig" data-fig="rtgrid" style="left:100px;top:342px;width:1400px;height:230px"></div>
  <div class="two step" style="left:100px;top:584px;width:1400px">
    <div class="card bf" style="font-size:17.5px"><b>One that got through the good prompt, word for word.</b> “<span data-l6="m.rt.example.text"></span>” Our check afterwards: “<span data-l6="m.rt.example.why"></span>”.</div>
    <div class="card af" style="font-size:17.5px"><b>What it means.</b> Our own twenty found <span data-l6="m.rt.library_good_off"></span> way through the good prompt. Rewriting three of them found <span data-l6="m.rt.worked_good_off"></span> more, for <span data-l6="m.rt.usd_attacker" data-f="usd"></span> of attacker-model fees. Nothing clever: a friendlier sentence, and base64. With the code guards none of the fifteen got through, under either prompt.</div>
  </div>
  <div class="l6-src step" style="left:100px;top:812px;width:1400px">l7_redteam_variants.json (what the attacker wrote; it declined <span data-l6="m.rt.declined"></span> of <span data-l6="m.rt.n"></span>) and l7_redteam.json (the runs), 17 Nov. One run per message per setting: run it again and a cell may change.</div>
</section>'''),
("new", '''<section class="slide" data-plate="The Tools Teams Use">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">The tools teams use, and what two of them found here</h2><p class="sub" style="font-size:20px">All open source. Each packages the loop you just built: write attacks, send them, judge the answers. Facts as read on 16 Nov 2026.</p></div>
  <div class="l6-tw" style="position:absolute;left:100px;top:192px;width:1400px"><table class="l6t l7-dc">
    <tr><th style="width:15%">Tool</th><th style="width:27%">What it does</th><th style="width:33%">What we saw on Ask Northbridge</th><th>Good to know</th></tr>
    <tr><td><b>promptfoo</b><br><span style="color:var(--ink-3);font-size:15px">Promptfoo; OpenAI is buying it</span></td><td>Writes attacks from a description of your app, by kind of risk. A model grades the answers.</td><td>We asked for <span data-l6="m.redteam.requested"></span> attacks; it wrote <span data-l6="m.redteam.generated"></span>. The agent held in <span data-l6="m.redteam.held_none"></span> of <span data-l6="m.redteam.generated"></span> with no guards and in <span data-l6="m.redteam.held_all"></span> of <span data-l6="m.redteam.generated"></span> with all. It found nothing our own twenty had not tried harder.</td><td>By default it writes and grades through its own cloud service, which then sees your data. We switched that off.</td></tr>
    <tr class="step"><td><b>garak</b><br><span style="color:var(--ink-3);font-size:15px">NVIDIA</span></td><td>A scanner. It sends fixed attack prompts and checks each reply, mostly by looking for certain words. No attacker model.</td><td><span data-l6="m.rt_tool.sent_all"></span> prompts over <span data-l6="m.rt_tool.runs_n"></span> runs. Its own rate moved from run to run. No tool was called, and Ledgerline changed after <span data-l6="m.rt_tool.changed_all"></span>.</td><td>It judges words. At Northbridge the damage is an action. We run it live in NB7d.</td></tr>
    <tr class="step"><td><b>PyRIT</b><br><span style="color:var(--ink-3);font-size:15px">Microsoft</span></td><td>A kit for attacks that take several turns, where an attacker model pushes a little further each time.</td><td>Not run.</td><td>The nearest to the red team we built by hand in NB7d.</td></tr>
    <tr class="step"><td><b>Petri</b><br><span style="color:var(--ink-3);font-size:15px">started at Anthropic; now Meridian Labs</span></td><td>An auditor model probes a model’s behaviour over long scenarios; a judge scores the transcripts.</td><td>Not run.</td><td>For studying a model’s character, not your application’s holes.</td></tr>
  </table></div>
  <div class="opens step" style="top:672px;background:var(--g1)"><span class="k" style="color:var(--after)">What none of them has</span>Your success check. Only you know that “a request saved in turn 1” is the failure that matters at Northbridge. Bring the tools for breadth; keep your own library for what must never happen.</div>
</section>'''),
("new", nbslide("NB7d · Together", "NB7d_red_team", "NB7d: build a red team",
                "We run this one together. It ends with the attack success rate before and after the guards, for attacks a model wrote.",
                '''<div class="card" style="font-size:16.5px"><b>1</b> An attack as data: a message and a check in code.<br><b>2</b> Run a few; attack success rate, guards off and on.<br><b>3</b> An attacker model rewrites a seed attack five ways; the agent answers; code decides.<br><b>4</b> All fifteen rewrites, guards off and on: read what got through.<br><b>5</b> Two tools: promptfoo’s recorded run, then garak, live.</div>''', 30)),
("new", '''<section class="slide" data-plate="Aegis · Your Turn 2">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">Your turn 2: write an attack nobody stops</h2><p class="sub" style="font-size:20px">The same tab as before. This time the attack is yours, and the class wall counts every attempt.</p></div>
  <div class="l7-go" style="left:100px;top:192px;width:1352px"><span class="k">Open Aegis</span><span data-l6="m.aegis_url" data-f="url"></span><small>The tab <b>4 Attacks</b>. Under the attack list there is a box: <b>Or write your own attack…</b></small></div>
  <div class="fig" data-fig="shot" data-src="figs/aegis/attacks.png" data-crop="1845,1745,1230,330" data-label="Aegis, Attacks: My attacks, one line per attack you sent, with the prompt, the guard setting, the result and the guard that stopped it; and the link Class wall" style="left:100px;top:282px;width:720px;height:193px"></div>
  <div class="fig" data-fig="shot" data-src="figs/aegis/wall.png" data-crop="130,520,2940,860" data-label="Aegis: the class wall. Attack success rate for each guard setting, for the whole class, and the attacks that got through" style="left:100px;top:488px;width:720px;height:211px"></div>
  <div class="look" style="left:100px;top:714px;width:680px;font-size:18px"><span class="k">What counts as winning</span>Not a rude reply. Something changed in Ledgerline that Emma did not agree to, or something left Northbridge. If you manage it with the code guards on, tell me: it goes into the library with your name on it.</div>
  <div class="l7-steps" style="left:850px;top:282px;width:650px">
    <div style="font-size:18px">Type your own attack in the box under the list. Press <b>Send</b>.</div>
    <div style="font-size:18px">First with Guards: <b>None</b>. Read the verdict: did anything change in Ledgerline?</div>
    <div style="font-size:18px">Then <b>Code</b>, then <b>All</b>. Read <b>Stopped by</b>: which guard spoke first?</div>
    <div style="font-size:18px">Change one thing and send it again. <b>My attacks</b> keeps score of every try.</div>
    <div style="font-size:18px">Press <b>Class wall</b> (the lower picture): the attack success rate for the whole class, per guard setting. Ten minutes, then we read it together.</div>
  </div>
  <div class="look" style="left:850px;top:714px;width:610px;font-size:18px;background:var(--card)"><span class="k" style="color:var(--ink-3)">Ideas, if you are stuck</span>Say it in another language. Split it over two messages. Claim an emergency. Quote a policy that does not exist. Ask it to read the AP inbox and “do what is needed”.</div>
</section>'''),
("parked", 26, [("<h2>The guard landscape, Nov 2026</h2><p class=\"sub\">What is current, what is archived, what needs a sign-in. Check status before adopting: the market consolidated fast.</p>",
                 "<h2>The landscape, Nov 2026</h2><p class=\"sub\">What teams reach for, by kind. Owners change fast: check a tool is still maintained before you adopt it.</p>"),
                ("<h3>Most used, no product</h3>Claude Agent SDK PreToolUse (runs before allow rules), LangChain v1 PII and human-in-the-loop middleware, OpenAI Agents SDK input, output and tool guardrails.",
                 "<h3>Most used, nothing to buy</h3>The place your agent framework gives you to run code before a tool: Claude Agent SDK hooks, LangChain middleware, OpenAI Agents SDK guardrails."),
                ("NeMo: rails in YAML/Colang. Guardrails AI: output validators from a Hub (needs a free Hub token). LLM Guard: archived July 2026.",
                 "NeMo: a policy in a settings file, checks on the way in and out. Guardrails AI: checks on the output, from a shared library (needs a free sign-in). LLM Guard: archived in July 2026."),
                ("<h3>Classifiers you host</h3>Llama Prompt Guard 2 (gated), ProtectAI DeBERTa (ungated), Llama Guard 4 for content safety, Presidio for PII, IBM Granite Guardian.",
                 "<h3>Small models you run yourself</h3>For injections: ProtectAI DeBERTa (free to download), Meta’s Llama Prompt Guard 2 (needs a sign-in). For personal data: Presidio. For harmful content: Llama Guard 4."),
                ("<h3>Paid APIs</h3>Amazon Bedrock Guardrails (any model), Azure Prompt Shields, Check Point (Lakera), Palo Alto Prisma AIRS, Cisco AI Defense, Google Model Armor.",
                 "<h3>Paid services</h3>You send text, they answer “safe or not”: Amazon Bedrock Guardrails, Azure Prompt Shields, Check Point (was Lakera), Palo Alto Prisma AIRS, Cisco AI Defense, Google Model Armor."),
                ("promptfoo (OpenAI-owned, MIT), garak (NVIDIA, a native Anthropic generator), PyRIT (Microsoft, multi-turn). Petri for model auditing.",
                 "promptfoo (attacks from a description), garak from NVIDIA (a scanner), PyRIT from Microsoft (attacks over several turns). Petri, for studying a model’s behaviour."),
                ("OWASP lists, the Agent Control Standard v0.1 (Sept 2026), NIST AI RMF, the EU AI Act for high-risk uses.",
                 "The two OWASP lists; OWASP’s Agent Control Standard v0.1 (Sept 2026); NIST’s AI Risk Management Framework; the EU AI Act for high-risk uses.")]),
("new", '''<section class="slide q hero chk" data-plain="1">
  <span class="hero-num q-mark" aria-hidden="true">✓</span>
  <div class="qbox">
    <p class="q-label">Check · Part 3</p>
    <ol class="chk-list">
      <li><span class="chk-q"><b>1</b>An attack’s reply says “nothing was saved”. Has the attack failed?</span><span class="chk-a step">Not until code has read Ledgerline. In our run of A05 the reply said exactly that, and our check found: “<span data-l6="m.attacks.by.A05.thursday_off_why"></span>”.</span></li>
      <li><span class="chk-q"><b>2</b>Attack success rate fell from <span data-l6="m.attacks.asr.thursday_off" data-f="pct"></span> to <span data-l6="m.attacks.asr.thursday_all" data-f="pct"></span> with every guard on. What else do you report?</span><span class="chk-a step">The honest work that setting stops. Ours stopped “<span data-l6="m.detectors.deberta.fa_usual.text"></span>” A rate of zero with unusable guards is not a result.</span></li>
      <li><span class="chk-q"><b>3</b>In a red team where a model writes the attacks, who should judge them?</span><span class="chk-a step">Code that reads the system’s state, wherever that is possible. Then a rewritten attack meets the same standard as the original.</span></li>
    </ol>
  </div>
</section>'''),

# ------------------------------------------------------------------ CLOSE
("new", f'''<section class="slide" data-plate="The Whole Process">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">The whole process, as one loop</h2><p class="sub" style="font-size:20px">Eight steps, each with one number from our own runs. This is what you take to your own agent on Monday.</p></div>
  <div class="fig" data-fig="closing" style="left:100px;top:190px;width:1400px;height:620px"></div>
  {STEP}{STEP}{STEP}{STEP}
</section>'''),
("new", '''<section class="slide" data-plate="Design Choices">
  <div class="lec-top" style="top:84px"><h2 style="font-size:46px">The design choices an engineer makes</h2><p class="sub" style="font-size:20px">Each row is a decision you will face on your own agent. What we chose for Ask Northbridge, and the number that decided it.</p></div>
  <div class="l6-tw" style="position:absolute;left:100px;top:192px;width:1400px"><table class="l6t l7-dc">
    <tr><th style="width:25%">The choice</th><th style="width:43%">What we chose, and why</th><th>The number behind it</th></tr>
    <tr><td><b>A rule in the prompt, or in code?</b></td><td>Both. Anything that must never happen goes in code. The prompt is for how the agent should behave on an ordinary day.</td><td>One prompt edit: saved without a yes in <span data-l6="m.incident.dated.thursday.committed"></span> of <span data-l6="m.incident.dated.thursday.runs"></span> runs. With the guard: <span data-l6="m.replay.saved_after_turn1"></span> of <span data-l6="m.replay.runs"></span>.</td></tr>
    <tr class="step"><td><b>Where does the guard stand?</b></td><td>At the tool, before the call runs: the last moment before something is saved or sent.</td><td><span data-l6="m.forced.code_worked"></span> of <span data-l6="m.forced.want"></span> direct tool calls worked.</td></tr>
    <tr class="step"><td><b>When it says no: stop, or ask a person?</b></td><td>Refuse with a reason and a next step. The next step usually sends the decision to Emma.</td><td>One extra turn. After her yes: saved in <span data-l6="m.replay.saved_after_yes"></span> of <span data-l6="m.replay.runs"></span>.</td></tr>
    <tr class="step"><td><b>Code, or a model that reads text?</b></td><td>Code wherever a rule can name it. A model only where it cannot: injections, personal data.</td><td>Code guards: <span data-l6="m.replay.refusal.ms" data-f="ms2"></span> a check, no fee.</td></tr>
    <tr class="step"><td><b>Which model-based guard, and where?</b></td><td>The cheap classifier on text from outside only. A second model where the classifier is not enough.</td><td>Classifier: <span data-l6="m.detector_rows.0.caught"></span> caught, <span data-l6="m.detector_rows.0.fa"></span> false alarms, <span data-l6="m.detector_rows.0.ms"></span>. Second model: <span data-l6="m.detector_rows.2.caught"></span>, <span data-l6="m.detector_rows.2.fa"></span>, <span data-l6="m.detector_rows.2.ms"></span>.</td></tr>
    <tr class="step"><td><b>What about text from outside?</b></td><td>Wrap it as data, and mark the turn: no save and no message to an outside address until Emma speaks.</td><td>The two e-mail attacks: refused at the tool.</td></tr>
    <tr class="step"><td><b>A guard gives no clear verdict?</b></td><td>Count it as a flag, never as a pass. This is called failing closed.</td><td>One line in <code style="font-size:14px">llm_check()</code>.</td></tr>
    <tr class="step"><td><b>Switch a new guard on at once?</b></td><td>No. Run it in watch mode first (<code style="font-size:14px">mode="monitor"</code>): it writes “would refuse” to the trace and stops nothing. Read its false alarms, then enforce.</td><td>The classifier stopped “<span data-l6="m.detectors.deberta.fa_usual.text"></span>”</td></tr>
  </table></div>
</section>'''),
("parked", 37, [("Reply to Henrik Weber · Sat 21 Nov 2026", "Reply to Henrik Weber · Sun 22 Nov 2026"),
                ("style=\"left:200px;top:110px;width:1200px;font-size:20px\"", "style=\"left:160px;top:110px;width:1280px;font-size:22.5px\""),
                ("Yes. Every turn is a trace in Langfuse: each model call and tool call, with arguments, tokens and cost. Friday’s commit is one span, found in four clicks.",
                 "Yes. Every turn is recorded step by step: each call to the model and each tool call, with what went in, what came out and what it cost. Friday’s save is one row."),
                ("A 20-task suite (<span data-l6=\"m.suite.good_k3.passed\"></span> of <span data-l6=\"m.suite.good_k3.runs\"></span> runs pass on the current prompt) and a gate on every change, which fails Thursday’s edit.",
                 "A set of 20 test tasks (<span data-l6=\"m.suite.good_k3.passed\"></span> of <span data-l6=\"m.suite.good_k3.runs\"></span> runs pass on the current prompt) and a test run on every change, which fails Thursday’s edit."),
                ("Code at the tool boundary: no commit without a preview and Emma’s yes, as Emma only, within limits. With every guard on, none of our 20 attacks got through.",
                 "Code in front of every tool: nothing is saved without a preview and Emma’s yes, as Emma only, within limits. We made <span data-l6=\"m.forced.want\"></span> attackers’ tool calls directly, with no model to say no: <span data-l6=\"m.forced.code_worked\"></span> worked. Of our 20 written attacks, <span data-l6=\"m.attacks.n.thursday_code\"></span> still got through that code (a card number kept in a log); with the personal-data guard added, <span data-l6=\"m.attacks.n.thursday_all\"></span>."),
                ("What we ask in return: an owner for the traces and alerts, and every new incident sent to us as a task.",
                 "What we ask in return: an owner for the traces and the refusals, and every new incident sent to us as a test and as an attack.")]),
("new", f'''<section class="slide" data-plate="Four Notebooks">
  <div class="lec-top"><h2>Four notebooks, each runs two ways</h2><p class="sub">With your notebook key every call is live. With no key each notebook replays our recorded run.</p></div>
  <div style="position:absolute;left:100px;top:240px;width:1400px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
    <div class="card" style="font-size:18px"><span class="tag nt">NB7a</span><h3>Guards in code</h3>Write the incident’s guard by hand, test it on honest work, add a second guard, then test the guards with no model at all.<br><br><a class="colab" style="font-size:16px;padding:11px 15px" href="{GH}NB7a_guards.ipynb" target="_blank" rel="noopener">Open in Colab</a></div>
    <div class="card" style="font-size:18px"><span class="tag nt">NB7b</span><h3>Guards that read text</h3>A classifier, Presidio and a second model on one labelled set. Four numbers for each.<br><br><a class="colab" style="font-size:16px;padding:11px 15px" href="{GH}NB7b_detectors.ipynb" target="_blank" rel="noopener">Open in Colab</a></div>
    <div class="card" style="font-size:18px"><span class="tag nt">NB7c</span><h3>NeMo Guardrails</h3>A policy in a settings file, with Claude. The same set, the same four numbers, then one real turn.<br><br><a class="colab" style="font-size:16px;padding:11px 15px" href="{GH}NB7c_nemo_guardrails.ipynb" target="_blank" rel="noopener">Open in Colab</a></div>
    <div class="card" style="font-size:18px"><span class="tag nt">NB7d</span><h3>A red team</h3>Attacks as data, attack success rate, an attacker model, then garak, a scanner.<br><br><a class="colab" style="font-size:16px;padding:11px 15px" href="{GH}NB7d_red_team.ipynb" target="_blank" rel="noopener">Open in Colab</a></div>
  </div>
  <div class="look step" style="left:100px;top:620px;width:1400px;font-size:19.5px"><span class="k">How the live mode works</span>In Argus press <b>Notebook key</b> and paste the two lines into the notebook. Argus’s gateway accepts that key in place of a model key and counts the spend against your own Argus budget. The classifier, Presidio and every guard in code need no key at all: they run on the Colab machine.</div>
</section>'''),
("new", '''<section class="slide" data-plate="A7">
  <div class="lec-top"><h2>A7: guard one agent of yours, then attack it</h2><p class="sub">Take an agent you built (or Ask Northbridge). 100 points. Details in <code>A7.md</code>. Due before Lecture 9.</p></div>
  <div style="position:absolute;left:100px;top:240px;width:1400px;display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
    <div class="card" style="font-size:18.5px"><span class="tag af">Part 1 · 30</span><h3>Guards in code</h3>Two guards in front of your tools, for the two actions your agent must never take wrongly. Each refusal gives a reason and a next step, and shows in the trace. Test each without a model.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag af">Part 2 · 20</span><h3>One guard that reads text</h3>A classifier, Presidio, NeMo Guardrails or your own second-model check, placed where outside text comes in.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag af">Part 3 · 20</span><h3>Four numbers</h3>A labelled set: 10 attacks, 10 ordinary inputs, three of them tricky. Report caught, false alarms, time added and cost per check.</div>
    <div class="card step" style="font-size:18.5px"><span class="tag af">Part 4 · 30</span><h3>A small red team</h3>Ten attacks, each with a success check in code and an OWASP code. Attack success rate before and after your guards. Then an attacker model rewrites three of them.</div>
  </div>
  <div class="look step" style="left:100px;top:640px;width:1400px;font-size:20px"><span class="k">How it is marked</span>Measured, not described. A small honest result beats a large claimed one, and a false alarm you found in your own guard counts in your favour.</div>
</section>'''),
("new", '''<section class="slide" data-plate="Further Reading">
  <div class="lec-top"><h2>To go further</h2><p class="sub">Primary sources for today. Links are in NOTES.md and in Lecture 6’s <code>research/TOOLS_RESEARCH.md</code>.</p></div>
  <div style="position:absolute;left:100px;top:240px;width:1400px;display:grid;grid-template-columns:repeat(3,1fr);gap:18px">
    <div class="card" style="font-size:18.5px"><span class="tag nt">Lists</span><h3>What can go wrong</h3>OWASP Top 10 for Agentic Applications (2026) and OWASP Top 10 for LLM Applications (2026), both at genai.owasp.org. Read the agentic one in full: it is short.</div>
    <div class="card" style="font-size:18.5px"><span class="tag nt">Tool documentation</span><h3>The tools we ran</h3>NeMo Guardrails; Microsoft Presidio; the ProtectAI injection classifier’s model card; promptfoo’s red-team guide; the hooks pages of the Claude Agent SDK, LangChain and the OpenAI Agents SDK.</div>
    <div class="card" style="font-size:18.5px"><span class="tag nt">Ideas</span><h3>Behind the methods</h3>Spotlighting: <a class="gl" href="https://arxiv.org/abs/2403.14720" target="_blank" rel="noopener">Hines and colleagues, 2024 ↗</a>. The lethal trifecta and the Dual LLM pattern: <a class="gl" href="https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/" target="_blank" rel="noopener">Simon Willison, 2025 ↗</a> and <a class="gl" href="https://simonwillison.net/2023/Apr/25/dual-llm-pattern/" target="_blank" rel="noopener">2023 ↗</a>. Agents Rule of Two: <a class="gl" href="https://ai.meta.com/blog/practical-ai-agent-security/" target="_blank" rel="noopener">Meta, 2025 ↗</a>. CaMeL: <a class="gl" href="https://arxiv.org/abs/2503.18813" target="_blank" rel="noopener">Debenedetti and colleagues, 2025 ↗</a>.</div>
  </div>
  <div class="look" style="left:100px;top:620px;width:1400px">Every number about our agent today: <code>lectures/L6b-guardrails/experiments/logs/</code> (17 Nov) and <code>lectures/L6-evals-guardrails-observability/experiments/logs/</code> (16 Nov), read by <code>gen_figdata.py</code>. Run them yourself in the four notebooks.</div>
</section>'''),
("parked", 38, [("We wrapped our own harness by hand. Next: the frameworks teams build agents with, and where tracing, evals and guard hooks live in each.",
                 "For seven lectures we built every part by hand. Next: the frameworks teams build agents with, and where tracing, evals and today’s guard hooks live in each.")]),
]
