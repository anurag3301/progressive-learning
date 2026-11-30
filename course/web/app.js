"use strict";
// Progressive Learning course page. Routes: #/today  #/plan  #/topic/<t>  #/watch/<id>
const $app = document.getElementById("app");
const TOPIC_COLORS = { cpp: "var(--blue)", linux: "var(--yellow)", arch: "var(--purple)",
  rust: "#ff9e64", crypto: "var(--red)", tools: "var(--green)", net: "#7dcfff" };
const DAY_NAMES = { Mon: "Monday", Tue: "Tuesday", Wed: "Wednesday", Thu: "Thursday", Fri: "Friday", Sat: "Saturday", Sun: "Sunday" };
let L = null;          // library from /api/library
let player = null;     // active <video> cleanup

const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
// plan descriptions use `code`: escape first, then turn backtick spans into <code>
const md = (s) => esc(s).replace(/`([^`]+)`/g, "<code>$1</code>");
const pct = (a, b) => (b ? Math.round((100 * a) / b) : 0);
const fmtTime = (s) => { s = Math.round(s || 0); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`; };

async function load() {
  const r = await fetch("/api/library", { cache: "no-store" });
  L = await r.json();
}

async function saveProgress(id, patch) {
  const r = await fetch("/api/progress", { method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id, ...patch }) });
  if (r.ok) { const j = await r.json(); L.progress[id] = j.record; }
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
    when: day ? `Week ${day.week} · ${day.day}` : "",
  };
}

function statusChip(i) {
  if (i.watched) return `<span class="chip ok">✓ Watched</span>`;
  if (!i.rendered) return `<span class="chip soon">Not rendered yet</span>`;
  if (i.progress > 0) return `<span class="chip go">${i.progress}% · resume at ${fmtTime(i.rec.position)}</span>`;
  return `<span class="chip ready">Ready</span>`;
}

function thumb(i, cls = "") {
  if (!i.rendered) return `<div class="thumb ${cls}"><div class="none">Planned for ${esc(i.when || "later")}</div></div>`;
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
const planIds = () => L.days.flatMap((d) => d.items.map((x) => x.id));

// ------------------------------------------------------------------ sidebar
function renderSide(route) {
  const nav = document.getElementById("topic-nav");
  nav.innerHTML = L.topics.map((t) => {
    const ready = t.videos.filter((id) => L.videos[id]);
    const done = ready.filter((id) => (L.progress[id] || {}).watched).length;
    return `<a href="#/topic/${t.id}" data-nav="topic/${t.id}">
      <span class="dot" style="background:${TOPIC_COLORS[t.id] || "var(--dim)"}"></span>${esc(t.name)}
      <span class="cnt">${done}/${ready.length}</span></a>`;
  }).join("");
  document.querySelectorAll("[data-nav]").forEach((a) => a.classList.toggle("on", route.startsWith(a.dataset.nav)));
  const ids = planIds(), done = ids.filter((id) => (L.progress[id] || {}).watched).length;
  document.getElementById("overall").innerHTML =
    `<div style="margin-bottom:8px">${done} of ${ids.length} planned videos watched</div><div class="bar"><i style="width:${pct(done, ids.length)}%"></i></div>`;
}

// ------------------------------------------------------------------ views
function viewToday() {
  const ids = planIds();
  const watched = ids.filter((id) => (L.progress[id] || {}).watched).length;
  const rendered = Object.keys(L.videos).length;
  const stats = `<div class="stats">
    <div class="stat"><b>${watched}<span style="font-size:15px;color:var(--dim)"> / ${ids.length}</span></b><span>plan videos watched</span><div class="bar"><i style="width:${pct(watched, ids.length)}%"></i></div></div>
    <div class="stat"><b>${rendered}</b><span>videos rendered</span></div>
    <div class="stat"><b>${L.today === null ? "—" : `Day ${L.today + 1}`}</b><span>of ${L.days.length} in the plan</span></div>
  </div>`;
  if (L.today === null) {
    return `<div class="kicker">Today</div><h1>All caught up</h1><p class="sub">Every planned video is watched.</p>${stats}
      <div class="done-banner">Plan complete. Time to draft the next plan from SCOPE.md.</div>`;
  }
  const d = L.days[L.today];
  const next = L.days[L.today + 1];
  const allReady = d.items.every((x) => L.videos[x.id]);
  return `<div class="kicker">Week ${d.week} · ${DAY_NAMES[d.day] || d.day}${d.date ? ` · ${d.date}` : ""}</div>
    <h1>Today's videos</h1>
    <p class="sub">${esc(d.week_title)}${allReady ? "" : " · some of today's videos are not rendered yet"}</p>
    ${stats}${syncLine()}
    <h2>Watch today</h2>
    <div class="cards">${d.items.map((x) => card(x.id)).join("")}</div>
    ${next ? `<h2>Coming up · Week ${next.week} ${DAY_NAMES[next.day] || next.day}</h2>
      <div class="cards">${next.items.map((x) => card(x.id)).join("")}</div>` : ""}`;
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

function viewPlan() {
  const weeks = [];
  L.days.forEach((d, idx) => {
    let w = weeks.find((x) => x.plan === d.plan && x.week === d.week);
    if (!w) weeks.push((w = { plan: d.plan, week: d.week, title: d.week_title, dates: d.dates, days: [] }));
    w.days.push({ ...d, idx });
  });
  return `<div class="kicker">Plan</div><h1>The schedule</h1>
    <p class="sub">Two videos per working day. "Today" is the first day with an unwatched video.</p>` +
    weeks.map((w) => {
      const ids = w.days.flatMap((d) => d.items.map((x) => x.id));
      const done = ids.filter((id) => (L.progress[id] || {}).watched).length;
      const now = w.days.some((d) => d.idx === L.today);
      return `<div class="week ${now ? "now" : ""}"><div class="week-h"><b>Week ${w.week}</b><span>${esc(w.dates)} · ${esc(w.title)}</span>
        <div class="bar"><i style="width:${pct(done, ids.length)}%"></i></div></div>
        <div class="days">${w.days.map((d) => `<div class="day ${d.idx === L.today ? "today" : ""}">
          <div class="dh"><span>${esc(d.day)}${d.date ? ` · ${d.date.slice(5)}` : ""}</span>${d.idx === L.today ? "<b style='color:var(--blue)'>today</b>" : ""}</div>
          ${d.items.map((x) => { const i = info(x.id); const tag = i.rendered ? "a" : "div";
            return `<${tag} class="pill ${i.rendered ? "" : "planned"}" ${i.rendered ? `href="#/watch/${encodeURIComponent(x.id)}"` : ""} title="${esc(x.desc)}">
              <span class="check ${i.watched ? "on" : ""}">✓</span><span>${md(i.title)}</span></${tag}>`; }).join("")}
        </div>`).join("")}</div></div>`;
    }).join("");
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

function viewWatch(id) {
  const i = info(id);
  if (!i.rendered) return `<h1>Not rendered yet</h1><p class="sub">${esc(id)} is planned for ${esc(i.when)}.</p>`;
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
      ${i.v.transcript ? `<details class="tx"><summary>Transcript</summary><div id="tx">Loading…</div></details>` : ""}
    </div>
    <div class="up"><h3 id="up-h">${upHeader(topic, list)}</h3>${side}</div></div>`;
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
  const push = (extra = {}) => saveProgress(id, { position: v.currentTime, duration: v.duration || 0, ...extra })
    .then(() => { saved.textContent = `Progress saved · ${fmtTime(v.currentTime)}`; });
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
  const tx = document.getElementById("tx");
  if (tx) fetch(`/api/transcript/${i.topic}/${id}`).then((r) => r.text()).then((t) => { tx.innerHTML = renderTranscript(t); });
  player = () => { if (!v.paused && v.currentTime > 0) push(); v.pause(); v.removeAttribute("src"); v.load(); };
}

// ------------------------------------------------------------------ router
async function route() {
  if (player) { player(); player = null; }
  const r = (location.hash || "#/today").slice(2);
  try { await load(); } catch (e) {
    $app.innerHTML = `<h1>Server not reachable</h1><p class="sub">Start it with: python course/server.py</p>`; return;
  }
  renderSide(r);
  const [view, arg] = r.split("/").map(decodeURIComponent);
  if (view === "topic") $app.innerHTML = viewTopic(arg);
  else if (view === "watch") { $app.innerHTML = viewWatch(arg); if (L.videos[arg]) wireWatch(arg); }
  else if (view === "plan") $app.innerHTML = viewPlan();
  else $app.innerHTML = viewToday();
  document.title = `${view === "watch" ? info(arg).title + " · " : ""}Progressive Learning`;
  window.scrollTo(0, 0);
}
window.addEventListener("hashchange", route);
window.addEventListener("focus", () => { if (!location.hash.startsWith("#/watch")) route(); });
route();
