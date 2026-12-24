"use strict";

// Local search shares the corpus and letter map with the Python benchmark.
// No saved questions, judgments, document names or source fields enter the index.
function toLatin(text) {
  const chars = Array.from(text.normalize("NFC"));
  return chars.map((ch, i) => {
    const letter = ch.toLowerCase();
    if (!Object.hasOwn(benchmark.letters, letter)) return ch;
    let value = benchmark.letters[letter];
    const prev = chars[i - 1] || "";
    const next = chars[i + 1] || "";
    if (letter === "е" && (!/\p{L}/u.test(prev) || /[аеёиоуўэюяъь]/iu.test(prev))) value = "ye";
    if (ch === letter) return value;
    if (/\p{Lu}/u.test(prev + next)) return value.toUpperCase();
    return value.slice(0, 1).toUpperCase() + value.slice(1);
  }).join("");
}

function tokenize(text, method) {
  const normalized = text.normalize("NFC").toLowerCase().replace(/[‘’ʻʼ\x60´＇]/gu, "'");
  const words = normalized.match(/[\p{L}\p{N}]+(?:'[\p{L}\p{N}]+)*/gu) || [];
  if (method === "word") return words;
  return words.flatMap(word => {
    const chars = Array.from("^" + word + "$");
    return chars.slice(2).map((_, i) => chars.slice(i, i + 3).join(""));
  });
}

function buildIndex(corpus, view, method) {
  const df = new Map();
  const index = Object.entries(corpus).map(([key, doc]) => {
    const terms = tokenize(view.split("+").map(lang => doc[lang]).join("\n"), method);
    const counts = new Map();
    for (const t of terms) counts.set(t, (counts.get(t) || 0) + 1);
    for (const t of counts.keys()) df.set(t, (df.get(t) || 0) + 1);
    return {key, counts, length: terms.length};
  });
  const n = index.length;
  const average = index.reduce((total, row) => total + row.length, 0) / n || 1;
  const idf = new Map();
  for (const [term, count] of df) idf.set(term, Math.log1p((n - count + 0.5) / (count + 0.5)));
  return text => {
    const terms = [...new Set(tokenize(text, method))].filter(t => idf.has(t)).sort();
    const results = index.map(({key, counts, length}) => {
      const norm = 1.2 * (1 - 0.75 + 0.75 * length / average);
      let score = 0;
      for (const t of terms) {
        const tf = counts.get(t) || 0;
        score += idf.get(t) * tf * 2.2 / (tf + norm);
      }
      return {key, score};
    });
    results.sort((a, b) => b.score - a.score || (a.key < b.key ? -1 : 1));
    let first = 0;
    for (let i = 0; i < n; i++) {
      if (results[i].score !== results[first].score) first = i;
      results[i].rank = first + 1;
    }
    return results;
  };
}

function highlighted(body, lang, method, queryTerms) {
  const p = part("p", "");
  p.lang = lang;
  let shared = 0;
  for (const token of body.split(/([\p{L}\p{N}]+(?:['‘’\x60´＇][\p{L}\p{N}]+)*)/gu)) {
    const overlap = tokenize(token, method).filter(t => queryTerms.has(t)).length;
    p.append(overlap ? part("mark", token) : token);
    shared += overlap;
  }
  return {p, shared};
}

function setupSearch() {
  const input = $("live-query");
  const results = $("live-results");
  const indexes = new Map();
  const options = {"live-view": "en+uz", "live-method": "trigram"};
  let hits = [];
  let shown = 0;
  let terms;

  function addResults() {
    const view = options["live-view"];
    const method = options["live-method"];
    const limit = shown + 5;
    while (shown < hits.length && (shown < limit || hits[shown].rank <= limit)) {
      const {key, score, rank} = hits[shown++];
      const doc = docs[key];
      const row = part("article", "", "card hit");
      const header = part("div", "", "line");
      const title = part("button", rank + ". " + doc.name);
      const summaries = view.split("+").map(lang => highlighted(doc[lang], lang, method, terms));
      const best = summaries.sort((a, b) => b.shared - a.shared)[0].p;
      title.onclick = () => showDocument(key, best.lang);
      header.append(title, part("span", score.toFixed(2), "score"));
      const source = part("a", "Official source ↗");
      source.href = doc.source;
      source.target = "_blank";
      source.rel = "noopener noreferrer";
      const foot = part("div", "", "line");
      const read = part("button", "Read both summaries");
      read.onclick = title.onclick;
      foot.append(read, source);
      row.append(header, best, foot);
      results.append(row);
    }
    $("more-results").hidden = shown >= hits.length;
  }

  function render() {
    const view = options["live-view"];
    const method = options["live-method"];
    const raw = input.value.trim();
    const query = $("convert").checked ? toLatin(raw) : raw;
    $("converted").hidden = raw === query;
    text("converted", query === raw ? "" : "→ " + query);
    const cacheKey = method + "/" + view;
    if (!indexes.has(cacheKey)) indexes.set(cacheKey, buildIndex(docs, view, method));
    terms = new Set(tokenize(query, method));
    hits = query ? indexes.get(cacheKey)(query).filter(hit => hit.score > 0) : [];
    shown = 0;
    results.replaceChildren();
    text("result-count", !query ? "Start with a question" :
      hits.length ? hits.length + (hits.length === 1 ? " text match" : " text matches") : "No matching text");
    if (!hits.length) {
      const tip = !query ? "Try a topic, a study location or a funding need." :
        "Try a different spelling, search both languages or turn on Cyrillic conversion.";
      results.append(part("p", tip, "empty"));
    }
    addResults();
  }

  for (const group of Object.keys(options)) {
    const buttons = $(group).children;
    for (const button of buttons) button.onclick = () => {
      options[group] = button.dataset.value;
      for (const b of buttons) b.setAttribute("aria-pressed", b === button);
      render();
    };
  }
  const samples = [
    "online master’s degree laptop and internet access",
    "Shvetsiyada magistratura kontraktini qoplaydigan grant",
    "Оксфордда қисман бандлик асосида магистратура"
  ];
  Array.from($("examples").querySelectorAll("button")).forEach((button, i) => {
    button.onclick = () => { input.value = samples[i]; render(); };
  });
  input.oninput = render;
  $("convert").onchange = render;
  $("clear-query").onclick = () => { input.value = ""; render(); input.focus(); };
  $("more-results").onclick = addResults;
  return {render};
}
