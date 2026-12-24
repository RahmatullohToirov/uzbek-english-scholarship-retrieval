"use strict";

const {questions, models, runs, docs, sources} = benchmark;
const keys = Object.keys(questions);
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
    tab: ["study","sources"].includes(tab) ? tab : "explore",
    id: keys.includes(id) ? id : "q02",
    query: Object.hasOwn(variants, query) ? query : "uz",
    corpus: corpus === "uz" ? "uz" : "en",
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

function showDocument(key) {
  const doc = docs[key];
  const positive = questions[state.id].labels.includes(key);
  const meta = sources[key];
  text("publisher", meta.publisher + " · Source checked " + meta.checked);
  text("status", state.tab === "sources" ? meta.destination : positive ? "Labeled relevant" : "Outside the pilot relevance set");
  text("doc-title", doc.name);
  text("body-en", doc.en);
  text("body-uz", doc.uz);
  $("source").href = doc.source;
  $("doc-title").after($("body-" + state.corpus));
  document.querySelector("dialog").showModal();
}

function renderRanking() {
  const {query, corpus, retriever, id} = state;
  const system = models[retriever];
  const results = runs[query + "/" + corpus][system];
  const groups = results.items[id].groups;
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
  const label = corpus === "uz" ? "Uzbek" : "English";
  text("finding", "E5 scored " + raw + " with Cyrillic questions and " + restored + " after conversion.");
  text("evidence", "With " + label + " summaries, the original Latin questions scored " + original +
    ". The paired change from Cyrillic to converted input was " + delta.toFixed(3) +
    ", with a 95% bootstrap interval of " + low.toFixed(3) + " to " + high.toFixed(3) + ".");
  const lexical = runs["uz-Cyrl/" + corpus][models[1]];
  text("ties", "Both BM25 systems tie all " + Object.keys(docs).length +
    " documents for every raw Cyrillic query. The expected score of " +
    lexical.mean.toFixed(3) + " comes from averaging over ties.");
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

function render() {
  state = readState();
  expanded = false;
  const study = state.tab === "study";
  for (const tab of ["study", "explore", "sources"]) {
    $(tab).hidden = state.tab !== tab;
    const anchor = $(tab + "-link");
    anchor.href = link({tab});
    if (state.tab === tab) anchor.setAttribute("aria-current", "page");
    else anchor.removeAttribute("aria-current");
  }
  $("controls").hidden = state.tab === "sources";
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
    for (const btn of $(group).children) btn.setAttribute("aria-pressed", state[key] === btn.dataset.value);
  }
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
  for (const button of $(group).children) button.onclick = () => change({[key]: button.dataset.value});
}
for (const [id, delta] of [["prev", -1], ["next", 1]]) {
  $(id).onclick = () => change({id: keys[(keys.indexOf(state.id) + delta + keys.length) % keys.length]});
}
$("question").onchange = event => change({id: event.target.value});
$("more").onclick = () => { expanded = !expanded; renderRanking(); };
window.addEventListener("hashchange", render);
render();
