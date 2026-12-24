"use strict";

const {questions, models, runs, docs, sources} = benchmark;
const keys = Object.keys(questions);
const paired = ["en+uz", "uz+en", "rrf", "mean"];
const decode = item => item.groups.map(g => [g].flat().map(i => benchmark.docIds[i]));
const variants = {en: "English", uz: "Uzbek Latin", "uz-Cyrl": "Uzbek Cyrillic", "uz-converted": "Converted to Latin"};
const conditions = ["uz", "uz-Cyrl", "uz-converted"];
const $ = id => document.getElementById(id);
const text = (id, value) => { $(id).textContent = value; };
const part = (tag, value, className) => {
  const elem = document.createElement(tag);
  elem.textContent = value;
  if (className) elem.className = className;
  return elem;
};
let state;
let expanded = false;

function readState() {
  const [tab, id, query, corpus, retriever] = location.hash.slice(1).split("/");
  return {
    tab: ["study","sources","search"].includes(tab) ? tab : "explore",
    id: keys.includes(id) ? id : "q02",
    query: Object.hasOwn(variants, query) ? query : "uz",
    corpus: ["uz", ...paired].includes(corpus) ? corpus : "en",
    retriever: models[retriever] && /^[0-2]$/.test(retriever) ? Number(retriever) : 0
  };
}

function link(changes) {
  const {tab, id, query, corpus, retriever} = {...state, ...changes};
  return "#" + [tab, id, query, corpus, retriever].join("/");
}
function change(changes) {
  const to = link(changes);
  if (location.hash !== to) location.hash = to;
}
function scale(value) {
  const track = part("span", "", "track");
  const fill = part("span", "", "fill");
  fill.style.width = (value * 100) + "%";
  track.append(fill);
  return track;
}

function showDocument(key, view = state.corpus, fromPair = false) {
  const doc = docs[key];
  const positive = questions[state.id].labels.includes(key);
  const meta = sources[key];
  text("publisher", meta.publisher + " · Source checked " + meta.checked);
  text("status", fromPair || ["sources", "search"].includes(state.tab) ? meta.destination : positive ? "Labeled relevant" : "Outside the pilot relevance set");
  text("doc-title", doc.name);
  text("body-en", doc.en);
  text("body-uz", doc.uz);
  $("source").href = doc.source;
  $("doc-title").after($(view.startsWith("uz") ? "body-uz" : "body-en"));
  document.querySelector("dialog").showModal();
}

function renderRanking() {
  const {query, corpus, retriever, id} = state;
  const system = models[retriever];
  const results = runs[query + "/" + corpus][system];
  const groups = decode(results.items[id]);
  const labels = questions[id].labels;
  text("rank-title", system);
  text("mean", "Mean over " + keys.length + " questions · " + results.mean.toFixed(3));
  const list = $("list");
  list.replaceChildren();
  const allTied = groups.length === 1;
  if (allTied) {
    list.append(part("p", "All " + groups[0].length + " programs tie. No query terms matched the corpus.", "tie"));
  }
  let start = 1;
  for (const group of groups) {
    const last = start + group.length - 1;
    const rank = group.length === 1 ? String(start) : start + "–" + last;
    if (!expanded && start > 5) break;
    if (!expanded && group.length > 1 && last > 5) {
      if (!allTied) list.append(part("p", group.length + " programs share ranks " + rank + ".", "tie"));
      break;
    }
    for (const key of group) {
      const row = part("button", "", "doc");
      row.append(part("span", rank, "rank"), part("span", docs[key].name));
      row.append(labels.includes(key) ? part("span", "✓ Relevant", "mark") : part("span", "↗", "arrow"));
      row.onclick = () => showDocument(key);
      list.append(row);
    }
    start = last + 1;
  }
  $("more").setAttribute("aria-expanded", expanded);
  text("more", expanded ? "Collapse rankings ↑" : "Inspect all " + Object.keys(docs).length + " programs ↓");
}

function renderQuestion() {
  const {id, query, corpus} = state;
  const item = questions[id];
  const converted = query === "uz-converted";
  $("question").value = id;
  text("query-label", converted ? "Cyrillic → Latin · rule-based conversion" : variants[query] + " question");
  text("query", item[query]);
  $("query").lang = converted ? "uz" : query;
  const translation = converted ? "uz-Cyrl" : query === "en" ? "uz" : "en";
  $("translation").lang = translation;
  text("translation", item[translation]);
  text("matches", item.labels.map(key => docs[key].name).join(" · "));
  text("why", item.rationale);
  const direction = runs[query + "/" + corpus];
  for (const [i, model] of models.entries()) {
    const button = $("models").children[i];
    const value = direction[model].items[id].ndcg;
    button.setAttribute("aria-pressed", i === state.retriever);
    button.replaceChildren(part("span", model), scale(value), part("span", value.toFixed(3), "score"));
  }
  renderRanking();
}

function renderStudy() {
  const {corpus} = state;
  $("bars").replaceChildren();
  for (const [i, model] of models.entries()) {
    const block = part("div", "");
    for (const query of conditions) {
      const value = runs[query + "/" + corpus][model].mean;
      const bar = part("button", "", "bar");
      bar.setAttribute("aria-label", model + ", " + variants[query] + ", " + value.toFixed(3));
      bar.append(scale(value), part("span", value.toFixed(3), "score"));
      bar.onclick = () => change({tab: "explore", query, retriever: i});
      block.append(bar);
    }
    $("bars").append(part("h4", model), block);
  }
  const [original, raw, restored] = conditions.map(query => runs[query + "/" + corpus][models[0]].mean.toFixed(3));
  const [delta, low, high] = benchmark.changes[corpus];
  const label = {
    "uz": "Uzbek summaries", "en": "English summaries",
    "en+uz": "English first", "uz+en": "Uzbek first",
    "rrf": "rank fusion", "mean": "scores averaged over both orders"
  }[corpus];
  text("finding", "E5 scored " + raw + " with Cyrillic questions and " + restored + " after conversion.");
  text("evidence", "With " + label + ", the original Latin questions scored " + original +
    ". The paired change from Cyrillic to converted input was " + delta.toFixed(3) +
    ", with a 95% bootstrap interval of " + low.toFixed(3) + " to " + high.toFixed(3) + ".");
  const lexical = runs["uz-Cyrl/" + corpus][models[1]];
  text("ties", "Both BM25 systems tie all " + Object.keys(docs).length +
    " documents for every raw Cyrillic query. The expected score of " +
    lexical.mean.toFixed(3) + " comes from averaging over ties.");
  const combined = paired.includes(corpus);
  $("study-details").href = "https://github.com/RahmatullohToirov/uzbek-english-scholarship-retrieval/blob/main/experiments/" +
    (combined ? "bilingual" : "scripts") + "/summary.md";
  text("study-details", combined ? "Compare bilingual methods ↗" : "Paired differences and intervals ↗");
  text("exact", benchmark.exact);
  text("total", keys.length);
}

const normalize = value => value.normalize("NFC").toLowerCase().replace(/[‘’ʻʼ`']/g, "");
const sortedKeys = Object.keys(docs).sort((a,b) => docs[a].name.localeCompare(docs[b].name, "en"));
const searchable = {};
for (const key of sortedKeys) {
  const {name, en, uz} = docs[key];
  searchable[key] = normalize([name, en, uz, sources[key].publisher, sources[key].destination].join(" "));
}
for (const name of [...new Set(Object.values(sources).map(x => x.destination))].sort()) {
  $("destination").add(new Option(name, name));
}
function renderSources() {
  const words = normalize($("search-source").value).trim().split(/\s+/);
  const location = $("destination").value;
  const edition = $("edition").value;
  const rows = sortedKeys.filter(key =>
    (!location || sources[key].destination === location) &&
    (!edition || sources[key].edition === edition) &&
    words.every(word => searchable[key].includes(word)));
  const catalog = $("catalog");
  catalog.replaceChildren();
  text("source-count", rows.length + " of " + sortedKeys.length + " programs");
  if (!rows.length) catalog.append(part("p", "No matching programs. Try fewer words or clear the filters."));
  for (const key of rows) {
    const meta = sources[key];
    const block = part("article", "", "card program");
    const more = part("button", "Read both summaries");
    more.onclick = () => showDocument(key);
    const source = part("a", "Official source ↗");
    source.href = docs[key].source;
    source.target = "_blank";
    source.rel = "noopener noreferrer";
    const foot = part("div", "", "line");
    foot.append(more, source);
    block.append(part("div", meta.destination + " · Pilot " + meta.edition, "kicker"),
      part("h3", docs[key].name), part("p", meta.publisher), foot);
    catalog.append(block);
  }
}
for (const name of ["search-source", "destination", "edition"]) $(name).oninput = renderSources;
$("clear").onclick = () => {
  for (const name of ["search-source", "destination", "edition"]) $(name).value = "";
  renderSources();
  $("search-source").focus();
};
text("counts", keys.length + " paired questions · " + sortedKeys.length + " programs");

function renderBilingual() {
  const {corpus, query, id, retriever} = state;
  const model = models[retriever];
  const top = (view, key) => runs[query + "/" + view][model].items[key].groups[0];
  for (const button of $("ordering").children) {
    button.setAttribute("aria-pressed", button.dataset.value === corpus);
  }
  const other = corpus === "en+uz" ? "uz+en" : "en+uz";
  const flips = keys.filter(key => JSON.stringify(top(corpus, key)) !== JSON.stringify(top(other, key)));
  const compared = corpus === "mean" ? "Compared with joining English first, averaging both orders changes" :
    corpus === "rrf" ? "Compared with joining English first, rank fusion changes" :
    "Swapping the summaries changes";
  const winner = [top(other, id)].flat();
  const alt = winner.length === 1 ? docs[benchmark.docIds[winner[0]]].name : winner.length + " tied programs";
  const label = other === "en+uz" ? "English first" : "Uzbek first";
  text("order-note", compared + " the top result for " + flips.length + " of " + keys.length +
    " questions with " + model + ". " + (flips.includes(id) ? label + " ranks " + alt + " first." : "The top result here stays the same."));
  $("next-change").hidden = !flips.length;
  $("next-change").onclick = () => change({id: flips.find(key => keys.indexOf(key) > keys.indexOf(id)) || flips[0]});
}

function render() {
  state = readState();
  expanded = false;
  const study = state.tab === "study";
  for (const tab of ["study", "explore", "sources", "search"]) {
    $(tab).hidden = state.tab !== tab;
    const anchor = $(tab + "-link");
    anchor.href = link({tab});
    if (state.tab === tab) anchor.setAttribute("aria-current", "page");
    else anchor.removeAttribute("aria-current");
  }
  const bilingual = paired.includes(state.corpus);
  $("controls").hidden = ["sources", "search"].includes(state.tab);
  $("bilingual-options").hidden = !bilingual || $("controls").hidden;
  if (state.tab === "search") {
    text("headline", "Search the scholarships");
    text("caption", "Search all " + sortedKeys.length + " programs in your browser. Your question stays on this device.");
    liveSearch.render();
    return;
  }
  if (state.tab === "sources") {
    text("headline", "Scholarship sources");
    text("caption", "Browse the programs behind the benchmark. Check the official pages for current terms and deadlines.");
    renderSources();
    return;
  }
  $("question-controls").hidden = $("variant-controls").hidden = study;
  text("headline", study ? "Does the script matter?" : "Which scholarship comes first?");
  text("caption", study ?
    "The same " + keys.length + " questions, written in Latin and Cyrillic. Only the query text changes within each comparison." :
    "Compare three retrieval methods on the same question. Select a program to read both summaries.");
  for (const [group, key] of [["variants", "query"], ["corpus", "corpus"]]) {
    const value = key === "corpus" && bilingual ? "both" : state[key];
    for (const btn of $(group).children) btn.setAttribute("aria-pressed", value === btn.dataset.value);
  }
  $("order-note").parentElement.hidden = study;
  if (bilingual) renderBilingual();
  if (study) renderStudy();
  else renderQuestion();
}

for (const id of keys) {
  const option = new Option("Q" + id.slice(1) + " of " + keys.length, id);
  option.title = questions[id].en;
  $("question").add(option);
}
for (const [i, model] of models.entries()) {
  const button = part("button", model, "model");
  button.onclick = () => change({retriever: i});
  $("models").append(button);
}
for (const [group, key] of [["variants", "query"], ["corpus", "corpus"]]) {
  for (const button of $(group).children) button.onclick = () => {
    const value = button.dataset.value;
    change({[key]: value === "both" ? "en+uz" : value});
  };
}
for (const button of $("ordering").children) button.onclick = () => change({corpus: button.dataset.value});
for (const [id, delta] of [["prev", -1], ["next", 1]]) {
  $(id).onclick = () => change({id: keys[(keys.indexOf(state.id) + delta + keys.length) % keys.length]});
}
$("question").onchange = event => change({id: event.target.value});
$("more").onclick = () => { expanded = !expanded; renderRanking(); };
const liveSearch = setupSearch();
window.addEventListener("hashchange", render);
render();

function renderContrast() {
  const [qlang, dlang] = $("contrast-direction").value.split("-");
  const model = $("contrast-model").value;
  const rows = contrasts.rows.filter(r =>
    r.query_lang === qlang && r.doc_lang === dlang && r.system === model);
  const pair = $("contrast-pair").value;
  const results = $("contrast-results");
  results.replaceChildren();
  const program = key => {
    const button = part("button", contrasts.names[key]);
    button.onclick = () => showDocument(key, dlang, true);
    return button;
  };
  const wins = {}, first = {};
  for (const r of rows) {
    const id = r.id.slice(0, -1);
    if (r.outcome === "win") wins[id] = (wins[id] || 0) + 1;
    if (r.first) first[id] = (first[id] || 0) + 1;
    if (id !== pair) continue;
    const panel = document.createElement("div");
    const question = part("h3", contrasts.questions.find(q => q.id === r.id)[qlang]);
    question.lang = qlang;
    const verdict = {win:"Target ahead", tie:"Equal scores", loss:"Alternative ahead"}[r.outcome];
    const top = r.top.split(",");
    panel.append(question, part("small", "Intended program"), program(r.target),
      part("small", "Alternative"), program(r.foil),
      part("strong", verdict + " · " + (r.margin > 0 ? "+" : "") + r.margin.toFixed(4)),
      part("small", "First across all 72"));
    panel.append(top.length === 1 ? program(top[0]) : part("span", top.length + " programs tied"));
    results.append(panel);
  }
  const both = counts => Object.values(counts).filter(n => n === 2).length;
  text("contrast-stat", "Across 20 pairs, both targets beat their alternatives in " + both(wins)
    + " pairs and ranked first overall in " + both(first) + ". The margin is target score minus alternative score.");
}

for (const q of contrasts.questions.filter(q => q.id.endsWith("a"))) {
  const key = q.id.slice(0, -1);
  $("contrast-pair").add(new Option(key + " · " + contrasts.names[q.target], key));
}
for (const field of ["contrast-pair", "contrast-direction", "contrast-model"]) {
  $(field).onchange = renderContrast;
}
renderContrast();
