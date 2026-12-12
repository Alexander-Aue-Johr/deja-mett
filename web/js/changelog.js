/** A static Git snapshot: one visible entry per commit, including untagged work. */
const REGIONS = {
  BB: 'Brandenburg', BE: 'Berlin', BW: 'Baden-Württemberg', BY: 'Bayern',
  HB: 'Bremen', HE: 'Hessen', HH: 'Hamburg', MV: 'Mecklenburg-Vorpommern',
  NI: 'Niedersachsen', NW: 'Nordrhein-Westfalen', RP: 'Rheinland-Pfalz',
  SH: 'Schleswig-Holstein', SL: 'Saarland', SN: 'Sachsen',
  ST: 'Sachsen-Anhalt', TH: 'Thüringen',
};

export function releaseTag(tag) {
  const app = /^app\/v(\d+)\.(\d+)\.(\d+)$/.exec(tag);
  const data = /^data\/([a-z]{2})\/(\d+)\.(\d+)\.(\d+)$/.exec(tag);
  if (app) {
    return {family: 'app', region: '', version: app.slice(1).join('.'), patch: Number(app[3]) > 0};
  }
  if (data) {
    return {family: 'data', region: data[1].toUpperCase(),
      version: data.slice(2).join('.'), patch: Number(data[4]) > 0};
  }
  return {family: 'other', region: '', version: '', patch: false};
}

function link(params = {}) {
  const query = new URLSearchParams(Object.entries(params).filter(([, value]) => value));
  return '#changelog' + (query.size ? '?' + query : '');
}

function tagHTML(tag, h) {
  const info = releaseTag(tag);
  const context = info.family === 'app' ? 'App' :
    info.family === 'data' ? 'Daten · ' + (REGIONS[info.region] || info.region) : 'Tag';
  const title = context + (info.patch ? ' · Korrekturversion' : '');
  return `<a class="release-tag release-tag--${info.family}" href="${h(link({tag}))}" title="${h(title)}">` +
    `<span class="release-tag-name">${h(tag)}</span>` +
    (info.patch ? '<span class="release-tag-patch">Korrektur</span>' : '') + '</a>';
}

function dateLabel(value) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : new Intl.DateTimeFormat('de-DE', {
    day: 'numeric', month: 'short', year: 'numeric', timeZone: 'Europe/Berlin',
  }).format(date);
}

export function commitChangelogHTML(history, {escapeHTML: h, kind = '', region = '', tag = '', commit = ''}) {
  const commits = history.commits || [];
  const rows = commits.filter(row => {
    const tags = row.tags || [];
    if (commit && row.hash !== commit) return false;
    if (tag && !tags.includes(tag)) return false;
    if (kind === 'untagged' && tags.length) return false;
    if (['app', 'data'].includes(kind) && !tags.some(value => releaseTag(value).family === kind)) return false;
    return !region || tags.some(value => releaseTag(value).region === region);
  });
  const countries = [...new Set(commits.flatMap(row => row.tags || [])
    .map(value => releaseTag(value).region).filter(Boolean))].sort();
  const taggedCount = commits.filter(row => row.tags?.length).length;
  const totalTags = commits.reduce((total, row) => total + (row.tags?.length || 0), 0);
  const tabs = [['', 'Alle Commits'], ['app', 'App'], ['data', 'Länderdaten'], ['untagged', 'Ohne Tag']];
  const filters = tabs.map(([value, label]) =>
    `<a href="${h(link({kind: value}))}" class="history-filter"${kind === value && !tag && !commit && !region ? ' aria-current="page"' : ''}>${label}</a>`).join('');
  const regionFilters = countries.map(value =>
    `<a href="${h(link({kind: 'data', region: value}))}" class="history-region" title="${h(REGIONS[value] || value)}"${region === value ? ' aria-current="page"' : ''}>${h(value)}</a>`).join('');
  const active = tag ? tag : region ? REGIONS[region] || region : commit ? commit.slice(0, 7) : '';
  const entries = rows.map(row => {
    const type = /^(\w+)(?:\([^)]*\))?!?:/.exec(row.subject)?.[1] || 'change';
    const typeLabel = {feat: 'Erweiterung', fix: 'Korrektur', docs: 'Dokumentation',
      refactor: 'Umstrukturierung', perf: 'Leistung', test: 'Tests', chore: 'Pflege', build: 'Build'}[type] || 'Änderung';
    const tone = type === 'feat' ? 'feature' : type === 'fix' ? 'fix' : 'neutral';
    return `<article class="commit-entry" id="commit-${h(row.hash)}" data-changelog-commit="${h(row.hash)}">` +
      `<div class="commit-number" aria-label="Commit ${row.sequence}">${row.sequence}</div>` +
      `<div class="commit-card"><div class="commit-meta"><span class="commit-kind commit-kind--${tone}">${typeLabel}</span>` +
      `<time datetime="${h(row.committed_at)}">${h(dateLabel(row.committed_at))}</time>` +
      `<a class="commit-hash" href="${h(link({commit: row.hash}))}" title="${h(row.hash)}">${h(row.hash.slice(0, 7))}</a></div>` +
      `<h2>${h(row.subject)}</h2><div class="commit-tags">` +
      (row.tags?.length ? row.tags.map(value => tagHTML(value, h)).join('') : '<span class="commit-untagged">Kein direkter Versions-Tag</span>') + '</div>' +
      (row.body ? `<details class="commit-description"><summary>Commitbeschreibung</summary><div>${h(row.body)}</div></details>` : '') +
      '</div></article>';
  }).join('');
  return `<section class="history-overview" aria-label="Historienübersicht">` +
    `<div><span class="history-eyebrow">Die Entwicklung von Déjà METT</span><h2>Jede Änderung hat ihren Platz.</h2>` +
    '<p>Ein Eintrag pro Commit, mit dem ursprünglichen Text und allen direkten Tags. Neueste Änderungen stehen oben.</p></div>' +
    `<dl class="history-stats"><div><dt>Commits</dt><dd>${commits.length}</dd></div><div><dt>Versions-Tags</dt><dd>${totalTags}</dd></div>` +
    `<div><dt>Ohne Tag</dt><dd>${commits.length - taggedCount}</dd></div></dl></section>` +
    '<div class="history-legend"><span class="history-key history-key--app">App-Version</span><span class="history-key history-key--data">Länderdaten</span>' +
    '<span class="history-key history-key--patch">Korrekturversion</span></div>' +
    '<p class="history-note">Versionsnummern kennzeichnen Bearbeitungsstände, keine Vollständigkeit. Auch Commits ohne Tag gehören zur Historie.</p>' +
    `<nav class="history-filters" aria-label="Historie filtern">${filters}</nav>` +
    `<nav class="history-regions" aria-label="Datenhistorie nach Bundesland">${regionFilters}</nav>` +
    `<div class="history-result-count" aria-live="polite">${rows.length} von ${commits.length} Commits` +
    (active ? ` · <strong>${h(active)}</strong> <a href="#changelog">Filter aufheben</a>` : '') + '</div>' +
    (rows.length ? `<div class="commit-timeline">${entries}</div>` :
      '<div class="empty"><h2>Keine passenden Commits</h2><a href="#changelog">Alle Commits anzeigen</a></div>') +
    `<p class="history-snapshot">Git-Stand <code>${h((history.git_history?.head || '').slice(0, 7))}</code> · ${commits.length} Commits · Betreff und Beschreibung aus Git.</p>`;
}
