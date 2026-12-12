import test from 'node:test';
import assert from 'node:assert/strict';
import {commitChangelogHTML, releaseTag} from '../web/js/changelog.js';

const escapeHTML = value => String(value).replaceAll('&', '&amp;')
  .replaceAll('<', '&lt;').replaceAll('>', '&gt;').replaceAll('"', '&quot;');
const history = {git_history: {head: 'bbbbbbb'}, commits: [
  {hash: 'bbbbbbb', sequence: 2, subject: 'docs: <script>', body: '<img src=x>',
    committed_at: '2026-01-01T10:00:00Z', tags: []},
  {hash: 'aaaaaaa', sequence: 1, subject: 'feat: original subject', body: '',
    committed_at: '2026-01-02T10:00:00Z', tags: ['app/v0.1.0', 'data/hh/0.1.1']},
]};
const render = options => commitChangelogHTML(history, {escapeHTML, ...options});

test('tags distinguish app, state data and correction versions', () => {
  assert.equal(releaseTag('app/v0.1.0').family, 'app');
  assert.equal(releaseTag('data/hh/0.1.1').region, 'HH');
  assert.equal(releaseTag('data/hh/0.1.1').patch, true);
  assert.equal(releaseTag('checkpoint').family, 'other');
});

test('every commit and direct tag is rendered in snapshot order with escaped original text', () => {
  const html = render();
  assert.equal((html.match(/data-changelog-commit=/g) || []).length, 2);
  assert.ok(html.indexOf('commit-bbbbbbb') < html.indexOf('commit-aaaaaaa'));
  assert.match(html, /app\/v0.1.0/);
  assert.match(html, /data\/hh\/0.1.1/);
  assert.match(html, /release-tag-patch/);
  assert.match(html, /&lt;script&gt;/);
  assert.match(html, /&lt;img src=x&gt;/);
  assert.doesNotMatch(html, /<script>|<img/);
});

test('filters select direct tags, countries and untagged commits without hiding mixed tags', () => {
  assert.doesNotMatch(render({kind: 'data'}), /data-changelog-commit="bbbbbbb"/);
  assert.match(render({region: 'HH'}), /data-changelog-commit="aaaaaaa"/);
  assert.match(render({tag: 'data/hh/0.1.1'}), /app\/v0.1.0/);
  assert.doesNotMatch(render({kind: 'untagged'}), /data-changelog-commit="aaaaaaa"/);
  assert.match(render({region: 'BB'}), /Keine passenden Commits/);
});
