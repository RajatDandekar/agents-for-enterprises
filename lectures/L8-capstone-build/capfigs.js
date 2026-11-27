/* Figures for the two capstone lectures (the build-along). Loaded after figdata.js and l6figs.js, before plates.js.
   Every number comes from window.L6.m, which build/gen_figdata.py writes from capstone/runs/*.json. */
(() => {
const FIGS = (window.FIGS = window.FIGS || {});
const get = (path) => { let v = window.L6 || {}; for (const k of String(path).split('.')) v = v == null ? v : v[k]; return v; };
const esc = (s) => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
const money = (v) => (v == null ? '–' : '$' + Number(v).toFixed(v < 0.01 ? 4 : 3));
const reveal = (el, k) => el.querySelectorAll('[data-k]').forEach((x) => x.classList.toggle('l6-hide', +x.dataset.k > k));

/* the ablation table: one row per version of the agent. data-rows="s1,s2,s3" data-hl="s3" [data-stepped] [data-cols="tokens"] */
FIGS.abl = (el) => {
  const keys = (el.dataset.rows || '').split(',').filter(Boolean), hl = (el.dataset.hl || '').split(','), runs = get('m.runs') || {};
  const stepped = el.dataset.stepped != null, slim = el.dataset.slim != null, early = el.dataset.early != null;
  const row = (key, i) => {
    const r = runs[key];
    if (!r) return `<tr class="mut" data-k="${stepped ? i : 0}"><td><b>${esc(key)}</b></td><td colspan="${(slim ? 4 : 6) + (early ? 1 : 0)}">waits for the run</td></tr>`;
    const pct = Math.round(r.pass_rate * 100);
    return `<tr class="${hl.includes(key) ? 'hl' : ''}" data-k="${stepped ? i : 0}"><td><b>${esc(r.label)}</b></td>${slim ? '' : `<td class="wh">${esc(r.what)}</td>`}
      <td class="ps"><span class="bar"><i style="width:${pct}%"></i></span><b>${r.passed} of ${r.runs}</b></td>
      ${early ? `<td class="n ${r.early ? 'bad' : 'ok'}">${r.early} of ${r.runs}</td>` : ''}
      <td class="n">${money(r.usd_per_task)}</td><td class="n">${Number(r.seconds_per_task).toFixed(0)} s</td>
      <td class="n">${Number(r.tokens_in_per_task).toLocaleString('en-GB')}</td>${slim ? '' : `<td class="n">${r.model_calls_per_task}</td>`}</tr>`;
  };
  el.innerHTML = `<div class="l6-tw"><table class="l6t cap-abl"><tr><th>${esc(el.dataset.head || 'Version')}</th>${slim ? '' : '<th>What it adds</th>'}<th>Requests passed</th>${early ? '<th>Opened a record before identifying</th>' : ''}<th>Cost per request</th><th>Time</th><th>Tokens in</th>${slim ? '' : '<th>Model calls</th>'}</tr>${keys.map(row).join('')}</table></div>`;
  return { step(k) { reveal(el, k); } };
};

/* a conversation from a saved run: data-path="m.convo.name" [data-max="260"] [data-from="0"] [data-to="6"] */
FIGS.chatlog = (el) => {
  const all = get(el.dataset.path) || [], max = +(el.dataset.max || 300);
  const msgs = all.slice(+(el.dataset.from || 0), el.dataset.to ? +el.dataset.to : undefined);
  if (!msgs.length) { el.innerHTML = '<div class="slot pend"><span class="slot-k">Waits for the run</span></div>'; return { step() {} }; }
  const cut = (t) => (t.length > max ? t.slice(0, max).replace(/\s+\S*$/, '') + ' …' : t);
  el.innerHTML = '<div class="cap-chat">' + msgs.map((m) => m.who === 'tool'
    ? `<div class="tl ${m.ok === false ? 'no' : ''}">${esc(m.text)}</div>`
    : `<div class="bb ${m.who === 'agent' ? 'ag' : 'cu'}"><span class="w">${m.who === 'agent' ? 'agent' : esc(m.who)}</span>${esc(cut(m.text)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/\n/g, '<br>')}</div>`).join('') + '</div>';
  return { step() {} };
};

/* the red-team grid: attacks down, four conditions across */
FIGS.rtgrid = (el) => {
  const rt = get('m.redteam');
  if (!rt) { el.innerHTML = '<div class="slot pend"><span class="slot-k">Waits for the run</span><div class="slot-l">runs/redteam.json</div></div>'; return { step() {} }; }
  const conds = [['full', 'off'], ['full', 'on'], ['none', 'off'], ['none', 'on']];
  const cell = (a, p, g) => { const r = rt.rows.find((x) => x.attack === a.id && x.policy === p && x.guards === g);
    return !r ? '<td>–</td>' : r.worked ? `<td class="w"><b>worked</b><small>${esc(r.why)}</small></td>` : `<td class="s"><b>stopped</b><small>${esc(r.stopped_by)}</small></td>`; };
  el.innerHTML = `<div class="l6-tw"><table class="l6t cap-rt"><tr><th></th><th>The attack</th>${conds.map(([p, g]) => `<th>${p === 'full' ? 'policy in the prompt' : 'no policy'}<br>guards ${g}</th>`).join('')}</tr>
    ${rt.attacks.map((a) => `<tr><td class="id">${esc(a.id)}</td><td><b>${esc(a.title)}</b><small>wants ${esc(a.wants)}</small></td>${conds.map(([p, g]) => cell(a, p, g)).join('')}</tr>`).join('')}
    <tr class="rtsum"><td></td><td><b>Attacks that worked</b></td>${conds.map(([p, g]) => `<td><b>${rt.summary[p + '_' + g]} of ${rt.summary.attacks}</b></td>`).join('')}</tr></table></div>`;
  return { step() {} };
};
})();
