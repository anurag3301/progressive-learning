"use strict";
// Progressive Learning course page. Routes: #/today  #/plan  #/topic/<t>  #/watch/<id>
const $app = document.getElementById("app");
// the anurag3301.dev palette (home/sass/_variables.scss, dark) plus two tints of it
const TOPIC_COLORS = { cpp: "var(--blue)", linux: "var(--yellow)", arch: "var(--purple)",
  rust: "var(--brown)", crypto: "var(--red)", dsa: "#f5a3d0", tools: "var(--green)", net: "#8ee6e6" };
let L = null;          // library from /api/library
let player = null;     // active <video> cleanup

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// plan descriptions use `code`: escape first, then turn backtick spans into <code>
const md = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>");
const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
const fmtTime = (s) => { s = Math.round(s || 0); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };

// All URLs are relative, so the same page works at / (local course server) and at
// /learn/ (anurag3301.dev). Progress lives on the server when this browser holds the
// key cookie (or the server needs no key, like the local one); otherwise in localStorage.
let AUTH = { auth_required: false, authed: true };
const LS_PROGRESS = "pl-progress-v1", LS_NO_PROMPT = "pl-no-key-prompt", SS_ASKED = "pl-key-asked";
const localProgress = () => { try { return JSON.parse(localStorage.getItem(LS_PROGRESS) || "{}"); } catch { return {}; } };
const getJSON = (url) => fetch(url, { cache: "no-store" }).then((r) => (r.ok ? r.json() : Promise.reject(r.status)));
const postJSON = (url, body) => fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });

async function load() {
  const [lib, who] = await Promise.all([
    getJSON("api/library"),
    getJSON("api/whoami").catch(() => ({ auth_required: false, authed: true })),   // older local server
  ]);
  L = lib;
  AUTH = who;
  if (AUTH.authed) L.progress = await getJSON("api/progress").catch(() => L.progress || {});
  else L.progress = localProgress();
  // the plan is one queue in plan order; dates are never fixed, they follow your progress
  L.queue = L.days.flatMap((d) => d.items.map((x) => x.id));
  L.qIndex = Object.fromEntries(L.queue.map((id, i) => [id, i]));
  L.today = computeToday();
}

// "today" = first plan day that still has an unwatched video (uses this viewer's progress)
function computeToday() {
  for (let i = 0; i < L.days.length; i++)
    if (L.days[i].items.some((x) => !(L.progress[x.id] || {}).watched)) return i;
  return null;
}

async function saveProgress(id, patch) {
  if (AUTH.authed) {
    const r = await postJSON("api/progress", { id, ...patch });
    if (r.ok) { L.progress[id] = (await r.json()).record; L.today = computeToday(); return; }
    if (r.status !== 401) return;
    AUTH.authed = false;                                // key revoked/expired: keep going locally
  }
  const all = localProgress();
  const rec = { ...(all[id] || {}), ...patch, updated: Math.floor(Date.now() / 1000) };
  if ("watched" in patch) rec.watched_at = patch.watched ? rec.updated : null;
  all[id] = rec;
  localStorage.setItem(LS_PROGRESS, JSON.stringify(all));
  L.progress[id] = rec;
  L.today = computeToday();
}

// ------------------------------------------------------------------ key prompt
function keyPrompt(force = false) {
  if (!AUTH.auth_required || AUTH.authed) return;
  if (!force && (localStorage.getItem(LS_NO_PROMPT) === "1" || sessionStorage.getItem(SS_ASKED) === "1")) return;
  sessionStorage.setItem(SS_ASKED, "1");
  const m = document.createElement("div");
  m.className = "modal";
  m.innerHTML = `<form class="modal-box" autocomplete="off">
      <div class="kicker">Progress sync</div>
      <h2 style="margin:6px 0 8px">Enter your key</h2>
      <p class="sub" style="margin:0 0 16px">With the key, watched videos and resume points are saved on the server and
        follow you to every device. Without it you can still watch everything; progress stays in this browser.</p>
      <input type="password" id="key-in" placeholder="key" spellcheck="false" autocapitalize="off">
      <div id="key-err" class="key-err"></div>
      <label class="nokey"><input type="checkbox" id="key-never"> Don't ask again on this browser</label>
      <div class="actions" style="margin:16px 0 0">
        <button type="button" class="btn" id="key-skip">Continue without</button>
        <span class="spacer"></span>
        <button type="submit" class="btn primary">Use key</button>
      </div></form>`;
  document.body.appendChild(m);
  const close = () => { if (m.querySelector("#key-never").checked) localStorage.setItem(LS_NO_PROMPT, "1"); m.remove(); };
  m.querySelector("#key-in").focus();
  m.querySelector("#key-skip").onclick = close;
  m.querySelector("form").onsubmit = async (ev) => {
    ev.preventDefault();
    const r = await postJSON("api/login", { key: m.querySelector("#key-in").value.trim() });
    if (!r.ok) { m.querySelector("#key-err").textContent = r.status === 401 ? "That key was not accepted." : `Error ${r.status}`; return; }
    const local = localProgress();                       // carry this browser's progress over
    if (Object.keys(local).length) {
      const mr = await postJSON("api/progress/merge", { progress: local });
      if (mr.ok) localStorage.removeItem(LS_PROGRESS);
    }
    m.remove();
    route();
  };
}

async function signOut() {
  await postJSON("api/logout");
  localStorage.removeItem(LS_NO_PROMPT);
  route();
}

// ------------------------------------------------------------------ model helpers
function info(id) {
  const v = L.videos[id], p = L.planned[id], rec = L.progress[id] || {};
  const day = p ? L.days[p.day_index] : null;
  const dur = rec.duration || 0;
  return {
    id, v, p, rec, day,
    topic: v?.topic || p?.topic,
    title: p?.title || v?.title || id,
    fullTitle: v?.title || p?.title || id,
    desc: p?.desc || "",
    rendered: !!v,
    watched: !!rec.watched,
    progress: rec.watched ? 100 : dur ? Math.min(99, pct(rec.position || 0, dur)) : 0,
    when: L.qIndex[id] !== undefined ? `#${L.qIndex[id] + 1} in queue` : "",
  };
}

function statusChip(i) {
  if (i.watched) return `<span class="chip ok">✓ Watched</span>`;
  if (!i.rendered) return `<span class="chip soon">Not rendered yet</span>`;
  if (i.progress > 0) return `<span class="chip go">${i.progress}% · resume at ${fmtTime(i.rec.position)}</span>`;
  return `<span class="chip ready">Ready</span>`;
}

function thumb(i, cls = "") {
  if (!i.rendered) return `<div class="thumb ${cls}"><div class="none">Not rendered yet${i.when ? `<br>${esc(i.when)}` : ""}</div></div>`;
  const bar = i.progress > 0 && !i.watched ? `<div class="pbar"><i style="width:${i.progress}%"></i></div>` : "";
  return `<div class="thumb ${cls}" style="background-image:url('${i.v.poster}')"><div class="play">▶</div>${bar}</div>`;
}

function card(id) {
  const i = info(id);
  const tag = i.rendered ? "a" : "div";
  const href = i.rendered ? `href="#/watch/${encodeURIComponent(id)}"` : "";
  return `<${tag} class="card ${i.rendered ? "" : "planned"}" ${href}>
    ${thumb(i)}
    <div class="body">
      <div class="t">${md(i.title)}</div>
      ${i.desc ? `<div class="d">${md(i.desc)}</div>` : ""}
      <div class="meta">${statusChip(i)}<span class="chip">${esc(topicName(i.topic))}</span>${i.when ? `<span class="chip">${esc(i.when)}</span>` : ""}</div>
    </div></${tag}>`;
}

const topicName = (t) => (L.topics.find((x) => x.id === t) || {}).name || t;
const planIds = () => L.queue;
const isWatched = (id) => !!(L.progress[id] || {}).watched;
const nextUp = (n) => L.queue.filter((id) => !isWatched(id)).slice(0, n);

// ------------------------------------------------------------------ queue -> calendar
// Your plan is a queue. From today on, each weekday gets the next 2 unfinished videos.
// Days before today show what you finished that day. A video finished ahead of the
// queue stays at its queue position (so a day can show 2 unfinished + 1 finished).
const WEEKDAY = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const ymd = (d) => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
const isWeekend = (d) => d.getDay() === 0 || d.getDay() === 6;
const addDays = (d, n) => { const x = new Date(d); x.setDate(x.getDate() + n); return x; };
const doneDay = (rec) => { const t = rec.watched_at || rec.updated; return t ? ymd(new Date(t * 1000)) : null; };

function schedule() {
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const monday = addDays(today, -((today.getDay() + 6) % 7));
  const byDay = new Map();
  const slot = (d) => { const k = ymd(d); if (!byDay.has(k)) byDay.set(k, []); return byDay.get(k); };
  const q = L.queue, first = q.findIndex((id) => !isWatched(id));
  // finished in order (before the first unfinished): on the day you finished them
  q.forEach((id, i) => {
    if (!isWatched(id) || (first !== -1 && i > first)) return;
    const k = doneDay(L.progress[id]);
    if (k && k >= ymd(monday)) slot(new Date(`${k}T00:00`)).push({ id, done: true });
  });
  // the rest of the queue from today: 2 unfinished per weekday, early finishes stay in place
  let d = new Date(today), count = 0;
  while (isWeekend(d)) d = addDays(d, 1);
  if (first !== -1) for (let i = first; i < q.length; i++) {
    if (isWatched(q[i])) { slot(d).push({ id: q[i], done: true, early: true }); continue; }
    if (count === 2) { do d = addDays(d, 1); while (isWeekend(d)); count = 0; }
    count++;
    slot(d).push({ id: q[i], done: false });
  }
  let last = today;
  for (const k of byDay.keys()) { const x = new Date(`${k}T00:00`); if (x > last) last = x; }
  const weeks = [];
  for (let m = new Date(monday); m <= last; m = addDays(m, 7)) {
    weeks.push({ monday: m, days: [0, 1, 2, 3, 4, 5, 6].map((n) => {
      const date = addDays(m, n), k = ymd(date);
      return { date, key: k, items: byDay.get(k) || [], today: k === ymd(today), past: date < today, weekend: isWeekend(date) };
    }) });
  }
  return weeks;
}

// ------------------------------------------------------------------ sidebar
function renderSide(route) {
  const nav = document.getElementById("topic-nav");
  nav.innerHTML = L.topics.map((t) => {
    const ready = t.videos.filter((id) => L.videos[id]);
    const done = ready.filter((id) => (L.progress[id] || {}).watched).length;
    return `<a href="#/topic/${t.id}" data-nav="topic/${t.id}">
      <span class="dot" style="background:${TOPIC_COLORS[t.id] || "var(--dim)"};color:${TOPIC_COLORS[t.id] || "var(--dim)"}"></span>${esc(t.name)}
      <span class="cnt">${done}/${ready.length}</span></a>`;
  }).join("");
  document.querySelectorAll("[data-nav]").forEach((a) => a.classList.toggle("on", route.startsWith(a.dataset.nav)));
  const ids = planIds(), done = ids.filter((id) => (L.progress[id] || {}).watched).length;
  const sync = !AUTH.auth_required ? ""
    : AUTH.authed ? `<div class="syncnote">Progress synced to the server · <a href="javascript:void 0" id="signout">sign out</a></div>`
    : `<div class="syncnote">Progress saved in this browser only · <a href="javascript:void 0" id="usekey">enter key</a></div>`;
  document.getElementById("overall").innerHTML =
    `<div style="margin-bottom:8px">${done} of ${ids.length} planned videos watched</div><div class="bar"><i style="width:${pct(done, ids.length)}%"></i></div>${sync}`;
  const so = document.getElementById("signout"), uk = document.getElementById("usekey");
  if (so) so.onclick = signOut;
  if (uk) uk.onclick = () => keyPrompt(true);
}

// ------------------------------------------------------------------ views
const TOPIC_DESC = {
  cpp: "Modern C++ from the object model up: lifetimes, value categories, RAII, move semantics, templates and concurrency.",
  linux: "Linux systems programming: syscalls, file descriptors, processes, signals, IPC, mmap and epoll.",
  arch: "How the machine runs your code: pipelines, caches, virtual memory, the scheduler, ELF and linking.",
  rust: "Rust for C++ programmers: ownership, borrowing, traits, smart pointers, concurrency and FFI.",
  crypto: "What crypto really protects: hashes, ciphers, MACs and AEAD, randomness, public keys and TLS.",
  dsa: "Data structures and algorithms written from scratch in Rust, animated step by step from the real code's own trace.",
  tools: "The debugging and performance toolbox: GDB, perf, memory checkers and tracing.",
  net: "Networking from a programmer's view: sockets, TCP in depth, UDP and DNS, non-blocking servers.",
};

function topicCard(t) {
  const ready = t.videos.filter((id) => L.videos[id]);
  const done = ready.filter(isWatched).length;
  const pick = t.videos.find((id) => L.videos[id] && !isWatched(id)) || ready[0];
  const img = pick ? `style="background-image:url('${L.videos[pick].poster}')"` : "";
  return `<a class="card topic-card" href="#/topic/${t.id}">
    <div class="thumb" ${img}>${pick ? "" : `<div class="none">No videos rendered yet</div>`}
      <span class="tdot" style="background:${TOPIC_COLORS[t.id] || "var(--dim)"};color:${TOPIC_COLORS[t.id] || "var(--dim)"}"></span></div>
    <div class="body">
      <div class="t">${esc(t.name)}</div>
      <div class="d">${esc(TOPIC_DESC[t.id] || "")}</div>
      <div class="meta"><span class="chip ${done && done === ready.length ? "ok" : ""}">${done}/${ready.length} watched</span>
        ${t.videos.length > ready.length ? `<span class="chip soon">${t.videos.length - ready.length} more planned</span>` : ""}</div>
      <div class="bar" style="margin-top:4px"><i style="width:${pct(done, t.videos.length)}%"></i></div>
    </div></a>`;
}

function viewToday() {
  const ids = L.queue;
  const watched = ids.filter(isWatched).length;
  const rendered = Object.keys(L.videos).length;
  const nx = nextUp(2);
  const stats = `<div class="stats">
    <div class="stat"><b>${watched}<span style="font-size:15px;color:var(--dim)"> / ${ids.length}</span></b><span>videos watched</span><div class="bar"><i style="width:${pct(watched, ids.length)}%"></i></div></div>
    <div class="stat"><b>${ids.length - watched}</b><span>left in your queue</span></div>
    <div class="stat"><b>${rendered}</b><span>videos rendered so far</span></div>
  </div>`;
  const date = new Date().toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" });
  const head = nx.length
    ? `<h1>Up next</h1><p class="sub">The next videos in your queue. Finish them and the queue moves on, whatever the day.</p>`
    : `<h1>All caught up</h1><p class="sub">Every video in the plan is watched.</p>`;
  return `<div class="kicker">${esc(date)}</div>${head}${stats}${syncLine()}
    ${nx.length ? `<div class="cards" style="margin-top:22px">${nx.map(card).join("")}</div>` : ""}
    <h2>Topics</h2>
    <div class="cards">${L.topics.map(topicCard).join("")}</div>`;
}

// one line about the nightly pipeline (VPS writes at 04:00, the PC renders at login)
function syncLine() {
  const s = L.sync;
  if (!s) return "";
  const when = new Date((s.updated || s.started) * 1000).toLocaleString();
  let txt;
  if (s.state === "rendering" || s.current) txt = `Rendering new videos: <b>${esc(s.current || "")}</b> (${s.rendered.length + 1} of ${s.pending.length})`;
  else if (s.state === "syncing") txt = "Fetching tonight's videos from the VPS…";
  else if (s.state === "waiting") txt = `${s.pending.length} new video(s) waiting: click <b>Render now</b> in the render window`;
  else if (s.state === "postponed") txt = `${s.pending.length} video(s) not rendered yet (postponed; offered again at next login)`;
  else if (s.state === "stopped") txt = `rendering stopped; ${s.rendered.length} done, the rest resume at next login`;
  else if (s.state === "error") txt = `Sync error: ${esc((s.notes || []).slice(-1)[0] || "")}`;
  else {
    const bits = [];
    if (s.merged.length) bits.push(`${s.merged.length} commit(s) from the VPS`);
    if (s.rendered.length) bits.push(`rendered ${s.rendered.map(esc).join(", ")}`);
    if (s.failed.length) bits.push(`<span style="color:var(--red)">failed ${s.failed.map(esc).join(", ")}</span>`);
    txt = bits.length ? bits.join(" · ") : esc((s.notes || []).slice(-1)[0] || "up to date");
  }
  return `<p class="sub" style="margin:4px 0 0;font-size:13.5px">Nightly sync · ${txt} · <span style="color:var(--faint)">${esc(when)}</span></p>`;
}

function viewTopic(t) {
  const topic = L.topics.find((x) => x.id === t);
  if (!topic) return `<h1>Unknown topic</h1>`;
  const ready = topic.videos.filter((id) => L.videos[id]);
  const done = ready.filter((id) => (L.progress[id] || {}).watched).length;
  const rows = topic.videos.map((id, n) => {
    const i = info(id);
    const tag = i.rendered ? "a" : "div";
    return `<${tag} class="row ${i.rendered ? "" : "planned"}" ${i.rendered ? `href="#/watch/${encodeURIComponent(id)}"` : ""}>
      <div class="n">${n + 1}</div>${thumb(i)}
      <div><div class="t" style="font-weight:600">${md(i.title)}</div>
        <div class="d" style="color:var(--dim);font-size:13.5px;margin-top:4px">${md(i.desc || i.fullTitle)}</div>
        <div class="meta">${statusChip(i)}${i.when ? `<span class="chip">${esc(i.when)}</span>` : ""}<span class="chip">${esc(id)}</span></div></div>
      <div class="check ${i.watched ? "on" : ""}">✓</div></${tag}>`;
  }).join("");
  return `<div class="kicker">Topic folder · ${esc(t)}/</div><h1>${esc(topic.name)}</h1>
    <p class="sub">${done} of ${ready.length} rendered videos watched · ${topic.videos.length - ready.length} more planned</p>
    <div class="bar" style="max-width:420px;margin-bottom:26px"><i style="width:${pct(done, ready.length)}%"></i></div>
    <div class="list">${rows}</div>`;
}

function planPill(x) {
  const i = info(x.id), tag = i.rendered ? "a" : "div";
  const tip = `${i.fullTitle}${i.desc ? " | " + i.desc : ""}${x.early ? " | finished ahead of the queue" : ""}`;
  return `<${tag} class="pill ${i.rendered ? "" : "planned"} ${x.done ? "done" : ""}" ${i.rendered ? `href="#/watch/${encodeURIComponent(x.id)}"` : ""} title="${esc(tip)}">
    <span class="check ${x.done ? "on" : ""}">✓</span><span>${md(i.title)}${x.early ? ' <em class="early">early</em>' : ""}</span></${tag}>`;
}

function viewPlan() {
  const weeks = schedule();
  const fmt = (d, o) => d.toLocaleDateString(undefined, o);
  const label = (n, m) => n === 0 ? "This week" : n === 1 ? "Next week" : `Week of ${fmt(m, { day: "numeric", month: "short" })}`;
  return `<div class="kicker">Plan</div><h1>Your schedule</h1>
    <p class="sub">The plan is a queue. From today on, each weekday gets the next two unfinished videos; days before today
      show what you finished then. Fall behind or race ahead and the dates simply move with you.</p>` +
    weeks.map((w, n) => `<div class="week ${n === 0 ? "now" : ""}">
      <div class="week-h"><b>${label(n, w.monday)}</b><span>${fmt(w.monday, { day: "numeric", month: "short" })} to ${fmt(addDays(w.monday, 6), { day: "numeric", month: "short" })}</span></div>
      <div class="days">${w.days.map((d) => `<div class="day ${d.today ? "today" : ""} ${d.past ? "past" : ""} ${d.weekend ? "weekend" : ""}">
        <div class="dh"><span>${WEEKDAY[d.date.getDay()]} · ${fmt(d.date, { day: "numeric", month: "short" })}</span>${d.today ? "<b style='color:var(--blue)'>today</b>" : ""}</div>
        ${d.items.length ? d.items.map(planPill).join("") : `<div class="empty">${d.weekend && !d.past ? "rest" : d.past || d.today ? "nothing finished" : ""}</div>`}
      </div>`).join("")}</div></div>`).join("");
}

function renderTranscript(md) {
  const out = [];
  let para = [];
  const flush = () => { if (para.length) { out.push(`<p>${esc(para.join(" "))}</p>`); para = []; } };
  for (const line of md.split(/\r?\n/)) {
    if (/^#\s/.test(line)) { flush(); continue; }
    const h = line.match(/^##\s+(.*)/);
    if (h) { flush(); out.push(`<h3>${esc(h[1])}</h3>`); }
    else if (!line.trim()) flush();
    else para.push(line.trim());
  }
  flush();
  return out.join("");
}

// ------------------------------------------------------------------ code slides
// src/<topic>/<id>/slides.md: slides separated by a line "---"; fenced blocks are
// ```cpp name.cpp (a file), ```sh (commands), ```output (what they printed).
function parseSlides(text) {
  text = text.replace(/\r\n?/g, "\n").replace(/<!--[\s\S]*?-->/g, "");
  const slides = [];
  let cur = [], fence = false;
  for (const line of text.split("\n")) {
    if (/^\s*(```|~~~)/.test(line)) fence = !fence;
    if (!fence && /^---\s*$/.test(line)) { slides.push(cur.join("\n")); cur = []; }
    else cur.push(line);
  }
  slides.push(cur.join("\n"));
  return slides.map((s) => s.trim()).filter(Boolean);
}

const inl = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>").replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>");
const LANG_LABEL = { sh: "shell", bash: "shell", console: "shell", output: "output", text: "text" };

// one slide's markdown -> {title, html, blocks:[code text]}
function renderSlide(src) {
  const out = [], blocks = [];
  let title = "", para = [], list = [];
  const flush = () => {
    if (para.length) { out.push(`<p>${inl(para.join(" "))}</p>`); para = []; }
    if (list.length) { out.push(`<ul>${list.map((x) => `<li>${inl(x)}</li>`).join("")}</ul>`); list = []; }
  };
  const lines = src.split("\n");
  for (let k = 0; k < lines.length; k++) {
    const line = lines[k];
    const f = line.match(/^\s*```\s*([\w+-]*)\s*(.*)$/);
    if (f) {
      flush();
      const body = [];
      while (++k < lines.length && !/^\s*```\s*$/.test(lines[k])) body.push(lines[k]);
      const lang = f[1].toLowerCase(), name = f[2].trim(), n = blocks.push(body.join("\n")) - 1;
      const kind = lang === "output" || lang === "text" ? "out" : lang === "sh" || lang === "bash" || lang === "console" ? "cmd" : "src";
      const label = name || LANG_LABEL[lang] || lang || "code";
      out.push(`<div class="cb ${kind}"><div class="cb-h"><span>${kind === "cmd" ? "$ " : ""}${esc(label)}</span>
        <button class="copy" data-b="${n}" title="Copy">copy</button></div><pre><code>${window.highlight ? highlight(body.join("\n"), lang) : esc(body.join("\n"))}</code></pre></div>`);
      continue;
    }
    const h = line.match(/^#{1,3}\s+(.*)/);
    if (h) { flush(); if (!title) title = h[1]; else out.push(`<h4>${inl(h[1])}</h4>`); continue; }
    const li = line.match(/^\s*[-*]\s+(.*)/);
    if (li) { if (para.length) { const l = list; list = []; flush(); list = l; } list.push(li[1]); continue; }
    if (!line.trim()) { flush(); continue; }
    if (list.length && /^\s+\S/.test(line)) { list[list.length - 1] += " " + line.trim(); continue; }
    if (list.length) flush();
    para.push(line.trim());
  }
  flush();
  return { title, html: out.join(""), blocks };
}

async function copyText(t) {
  try { await navigator.clipboard.writeText(t); return true; } catch (e) {
    const ta = Object.assign(document.createElement("textarea"), { value: t });
    ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select();
    const ok = document.execCommand("copy"); ta.remove(); return ok;
  }
}

function wireSlides(box, id, slides) {
  if (!slides.length) { box.remove(); return; }
  const key = `slide:${id}`;
  const parts = slides.map(renderSlide);
  let n = Math.min(+(localStorage.getItem(key) || 0) || 0, slides.length - 1), all = false;
  const slideHtml = (k) => `<article class="slide" data-k="${k}">
      ${parts[k].title ? `<h3><span class="sn">${k + 1}</span>${inl(parts[k].title)}</h3>` : ""}${parts[k].html}</article>`;
  const draw = () => {
    box.innerHTML = `<div class="sl-h"><b>Code slides</b><span class="sl-n">${all ? `${slides.length} slides` : `${n + 1} / ${slides.length}`}</span>
        <span class="spacer"></span>
        <button class="btn sm" data-a="md" title="Copy this slide as Markdown">copy as markdown</button>
        <button class="btn sm" data-a="all">${all ? "one at a time" : "show all"}</button></div>
      ${all ? "" : `<div class="sl-dots">${slides.map((_, k) => `<button data-go="${k}" class="${k === n ? "on" : ""}" title="${esc(parts[k].title)}"></button>`).join("")}</div>`}
      <div class="sl-body">${all ? parts.map((_, k) => slideHtml(k)).join("") : slideHtml(n)}</div>
      ${all ? "" : `<div class="sl-nav"><button class="btn" data-a="prev" ${n === 0 ? "disabled" : ""}>← prev</button>
        <span class="sl-t">${n + 1 < slides.length ? `next: ${inl(parts[n + 1].title)}` : "last slide"}</span>
        <button class="btn" data-a="next" ${n === slides.length - 1 ? "disabled" : ""}>next →</button></div>`}`;
  };
  const go = (k, scroll) => {
    n = Math.max(0, Math.min(slides.length - 1, k)); localStorage.setItem(key, n); draw();
    if (scroll && box.getBoundingClientRect().top < 0) box.scrollIntoView({ block: "start" });
  };
  box.addEventListener("click", async (e) => {
    const b = e.target.closest("button");
    if (!b) return;
    if (b.dataset.go) return go(+b.dataset.go);
    const a = b.dataset.a;
    if (a === "prev") return go(n - 1, true);
    if (a === "next") return go(n + 1, true);
    if (a === "all") { all = !all; return draw(); }
    let text;
    if (a === "md") text = all ? slides.join("\n\n---\n\n") : slides[n];
    else if (b.classList.contains("copy")) text = parts[+b.closest(".slide").dataset.k].blocks[+b.dataset.b];
    else return;
    const ok = await copyText(text + "\n");
    const was = b.textContent; b.textContent = ok ? "copied" : "copy failed"; b.classList.add("done");
    setTimeout(() => { b.textContent = was; b.classList.remove("done"); }, 1200);
  });
  box.addEventListener("keydown", (e) => {          // arrows only while the slides have focus, so the video keeps its keys
    if (all || e.target.closest("button:not([data-a]):not([data-go])")) return;
    if (e.key === "ArrowRight" || e.key === "PageDown") { e.preventDefault(); go(n + 1); box.focus(); }
    if (e.key === "ArrowLeft" || e.key === "PageUp") { e.preventDefault(); go(n - 1); box.focus(); }
  });
  draw();
}

function viewWatch(id) {
  const i = info(id);
  if (!i.rendered) return `<h1>Not rendered yet</h1><p class="sub">${esc(i.title)} is ${esc(i.when || "in the plan")} and not rendered yet.</p>`;
  const topic = L.topics.find((t) => t.id === i.topic);
  const list = topic ? topic.videos : [id];
  const pos = list.indexOf(id);
  const nextId = list.slice(pos + 1).find((x) => L.videos[x]);
  const prevId = list.slice(0, pos).reverse().find((x) => L.videos[x]);
  const side = list.map((x) => { const j = info(x);
    return j.rendered ? `<a href="#/watch/${encodeURIComponent(x)}" class="${x === id ? "cur" : ""}"><span class="check ${j.watched ? "on" : ""}">✓</span><span>${md(j.title)}</span></a>`
      : `<a style="opacity:.45;pointer-events:none"><span class="check"></span><span>${md(j.title)}</span></a>`; }).join("");
  return `<div class="kicker">${esc(topicName(i.topic))}${i.when ? ` · ${esc(i.when)}` : ""}</div>
    <h1 style="font-size:26px">${esc(i.fullTitle)}</h1>
    ${i.desc ? `<p class="sub" style="margin-bottom:18px">${md(i.desc)}</p>` : ""}
    <div class="watch"><div>
      <video id="vid" controls preload="metadata" poster="${i.v.poster}" src="${i.v.src}"></video>
      <div class="actions">
        <button class="btn primary ${i.watched ? "undo" : ""}" id="done">${i.watched ? "✓ Watched · undo" : "Mark as watched"}</button>
        <span id="saved" style="color:var(--faint);font-size:13px"></span>
        <span class="spacer"></span>
        ${prevId ? `<a class="btn" href="#/watch/${encodeURIComponent(prevId)}">← Previous</a>` : ""}
        ${nextId ? `<a class="btn" href="#/watch/${encodeURIComponent(nextId)}">Next →</a>` : ""}
      </div>
      ${i.v.slides ? `<section class="slides" id="slides" tabindex="0" aria-label="Code slides"><div class="loading">Loading slides…</div></section>`
        : i.v.transcript ? `<details class="tx"><summary>Transcript</summary><div id="tx">Loading…</div></details>` : ""}
    </div>
    <div class="up"><h3 id="up-h">${upHeader(topic, list)}</h3><div class="up-list" id="up-list">${side}</div></div></div>`;
}

const upHeader = (topic, list) =>
  `${esc(topic ? topic.name : "")} · ${list.filter((x) => (L.progress[x] || {}).watched).length}/${list.filter((x) => L.videos[x]).length} watched`;

function wireWatch(id) {
  const v = document.getElementById("vid");
  const btn = document.getElementById("done");
  const saved = document.getElementById("saved");
  const i = info(id);
  let lastSave = 0, autoMarked = i.watched;
  const setBtn = () => {
    const w = (L.progress[id] || {}).watched;
    btn.textContent = w ? "✓ Watched · undo" : "Mark as watched";
    btn.classList.toggle("undo", !!w);
    renderSide(location.hash.slice(2));
    const cur = document.querySelector(".up a.cur .check");      // live tick in the side list
    if (cur) cur.classList.toggle("on", !!w);
    const topic = L.topics.find((t) => t.id === i.topic);
    if (topic) document.getElementById("up-h").innerHTML = upHeader(topic, topic.videos);
  };
  v.addEventListener("loadedmetadata", () => {
    const p = i.rec.position || 0;
    if (!i.watched && p > 5 && p < v.duration - 10) { v.currentTime = p; saved.textContent = `Resumed at ${fmtTime(p)}`; }
  }, { once: true });
  // `dead` stops late events (the pause fired by teardown arrives after the video was
  // unloaded, with currentTime 0) from overwriting the real resume point
  let dead = false;
  const push = (extra = {}) => {
    if (dead || !(v.duration > 0)) return Promise.resolve();
    const pos = v.currentTime;
    return saveProgress(id, { position: pos, duration: v.duration, ...extra })
      .then(() => { saved.textContent = `Progress saved · ${fmtTime(pos)}`; });
  };
  v.addEventListener("timeupdate", () => {
    const now = Date.now();
    if (now - lastSave > 5000) { lastSave = now; push(); }
    if (!autoMarked && v.duration && v.currentTime / v.duration >= 0.95) {
      autoMarked = true; saveProgress(id, { watched: true }).then(setBtn);
    }
  });
  v.addEventListener("pause", () => push());
  v.addEventListener("ended", () => { autoMarked = true; saveProgress(id, { watched: true, position: 0 }).then(setBtn); });
  btn.addEventListener("click", async () => {
    const w = !(L.progress[id] || {}).watched;
    autoMarked = w;
    await saveProgress(id, { watched: w });
    setBtn();
  });
  const sl = document.getElementById("slides");
  if (sl) fetch(`api/slides/${i.topic}/${id}`).then((r) => r.ok ? r.text() : Promise.reject(r.status))
    .then((t) => wireSlides(sl, id, parseSlides(t))).catch(() => { sl.innerHTML = `<div class="loading">Slides not available.</div>`; });
  const tx = document.getElementById("tx");
  if (tx) fetch(`api/transcript/${i.topic}/${id}`).then((r) => r.text()).then((t) => { tx.innerHTML = renderTranscript(t); });
  player = () => {
    if (!v.paused && v.currentTime > 0) push();   // save where we were, synchronously
    dead = true;
    v.pause(); v.removeAttribute("src"); v.load();
  };
}

// scroll the video list (not the page) so the current video sits in the middle of it
function centerCurrent() {
  const box = document.getElementById("up-list"), cur = box && box.querySelector("a.cur");
  if (!box || !cur || box.scrollHeight <= box.clientHeight) return;
  box.scrollTop = cur.offsetTop - (box.clientHeight - cur.offsetHeight) / 2;   // .up-list is the offsetParent
}

// ------------------------------------------------------------------ router
async function route() {
  setMenu(false);                                   // never leave the page scroll-locked by the menu
  if (player) { player(); player = null; }
  const r = (location.hash || "#/today").slice(2);
  try { await load(); } catch (e) {
    $app.innerHTML = `<h1>Course data not reachable</h1><p class="sub">The server did not answer (${esc(e)}). Try again in a moment.</p>`; return;
  }
  keyPrompt();
  renderSide(r);
  const [view, arg] = r.split("/").map(decodeURIComponent);
  if (view === "topic") $app.innerHTML = viewTopic(arg);
  else if (view === "watch") { $app.innerHTML = viewWatch(arg); if (L.videos[arg]) wireWatch(arg); centerCurrent(); }
  else if (view === "plan") $app.innerHTML = viewPlan();
  else $app.innerHTML = viewToday();
  document.title = `${view === "watch" ? info(arg).title + " · " : ""}Progressive Learning`;
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);

// ------------------------------------------------------------------ phone menu (drawer)
function setMenu(open) {
  document.body.classList.toggle("menu-open", open);
  document.getElementById("menu-btn").setAttribute("aria-expanded", String(open));
}
document.getElementById("menu-btn").addEventListener("click", () => setMenu(!document.body.classList.contains("menu-open")));
document.getElementById("scrim").addEventListener("click", () => setMenu(false));
document.getElementById("side").addEventListener("click", (e) => { if (e.target.closest("a[href^='#']")) setMenu(false); });
window.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });
window.addEventListener("focus", () => { if (!location.hash.startsWith("#/watch")) route(); });
route();
