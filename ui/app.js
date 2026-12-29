const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
async function api(name, body = {}) {
  const r = await fetch("/api/" + name, { method: "POST", headers: { "Content-Type": "application/json", "X-App": "1" }, body: JSON.stringify(body) });
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}
async function busy(out, label, fn) {
  out.innerHTML = `<div class="load"><i></i><span>${esc(label)}</span></div>`;
  try { const html = await fn(); if (html !== undefined) out.innerHTML = html; }
  catch (e) { out.innerHTML = `<p class="err">${esc(e.message)}</p>`; }
}
api("status").then((s) => { const el = $("#model"); if (el) { el.textContent = s.model || "no model running"; el.classList.toggle("off", !s.model); } });


let mode = "dense", info = null, pages = [];
const body = () => ({ question: $("#q").value, company: $("#company").value, mode });
function show(n) {
  const p = pages[n];
  const words = [...new Set($("#q").value.toLowerCase().match(/[a-z]{5,}/g) || [])];
  let text = esc(p.text);
  if (words.length) text = text.replace(new RegExp(`\\b(${words.join("|")})`, "gi"), "<mark>$1</mark>");
  $$(".tabs button").forEach((b, i) => b.classList.toggle("on", i === n));
  $(".page").innerHTML = text;
  $(".page").scrollTop = 0;
}
$("#find").onclick = () => busy($("#out"), "Searching every page", async () => {
  $("#ans").innerHTML = ""; $("#answerbox").hidden = true;
  const r = await api("search", body());
  pages = r.pages;
  $("#ms").textContent = `${r.ms} ms`;
  $("#out").innerHTML = `<div class="tabs">${pages.map((p, i) => `<button>${i + 1}. ${esc(p.doc.replaceAll("_", " "))} · p${p.page}</button>`).join("")}</div><div class="page"></div>`;
  $$(".tabs button").forEach((b, i) => (b.onclick = () => show(i)));
  show(0);
  $("#answerbox").hidden = false;
});
$("#ask").onclick = () => busy($("#ans"), "The model is reading the top three pages", async () => {
  const r = await api("ask", body());
  return `<div class="said">${esc(r.answer)}</div>` + (r.citation ? `<span class="cite">${esc(r.citation.doc.replaceAll("_", " "))} · page ${r.citation.page}</span><p class="warn">The citation shows which page was read. It does not prove the number is right, so check it.</p>` : `<p class="warn">No citation, so no answer.</p>`);
});
$$("#modes button").forEach((b) => (b.onclick = () => { mode = b.dataset.m; $$("#modes button").forEach((x) => x.classList.toggle("on", x === b)); }));
$("#q").onkeydown = (e) => { if (e.key === "Enter") $("#find").click(); };
busy($("#lib"), "Reading 12,000 pages. The first start takes a little while.", async () => {
  info = await api("info");
  $("#stat").textContent = `${info.filings} filings · ${info.pages.toLocaleString()} pages`;
  $("#company").innerHTML = `<option value="">All companies</option>` + info.companies.map((c) => `<option>${esc(c)}</option>`).join("");
  $("#res").innerHTML = `<table><tr><th>Scope</th><th>Search</th><th>Right page first</th><th>In top 5</th><th>In top 20</th></tr>${info.results.map((r) => `<tr><td>${r.scope}</td><td>${{ dense: "Meaning", bm25: "Keyword", hybrid: "Hybrid" }[r.mode]}</td><td>${pct(r["page_hit@1"])}</td><td>${pct(r["page_hit@5"])}</td><td>${pct(r["page_hit@20"])}</td></tr>`).join("")}</table>`;
  setTimeout(() => $$("#lib button").forEach((b) => (b.onclick = () => {
    const q = info.questions[b.dataset.n];
    $("#q").value = q.q; $("#company").value = q.company;
    $("#gold").innerHTML = `<div><b>Reference answer:</b> ${esc(q.gold)} · <b>Evidence:</b> ${esc(q.where.join(", ").replaceAll("_", " "))}</div>`;
    $$("#lib button").forEach((x) => x.classList.toggle("on", x === b));
  })));
  return info.questions.map((q, n) => `<button data-n="${n}"><b>${esc(q.company)}</b>${esc(q.q.slice(0, 90))}${q.q.length > 90 ? "…" : ""}</button>`).join("");
});
