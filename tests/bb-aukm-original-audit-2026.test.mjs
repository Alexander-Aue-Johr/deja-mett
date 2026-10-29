import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {factText, structuredRuleText} from '../web/js/semantics.js';

const requirements = JSON.parse(readFileSync(new URL('../data/requirements.json', import.meta.url), 'utf8'));

test('BB minimum documentation fields render as cumulative obligations', () => {
  const requirement = requirements.find(row => row.id === 'req-bb-all-plot-records-2026');
  const fact = requirement.structured.facts.find(row => row.id.endsWith('-record-fields'));
  const text = factText(fact);
  assert.match(text, /^Pflicht:/);
  assert.match(text, /erforderlich/);
  for (const item of fact.subject.items) assert.ok(text.includes(item.label));
  assert.equal(text.split(' und ').length - 1 >= 5, true);
  assert.equal(text.includes(' – aus '), false);
});

test('BB authority power is displayed separately from consent to shortening', () => {
  const requirement = requirements.find(row => row.id === 'req-bb-3110-use-pause-exception-2026');
  const authority = requirement.structured.facts.find(row => row.id.endsWith('-pause-adaptation'));
  const text = factText(authority);
  assert.match(text, /^Erlaubnis:/);
  assert.match(text, /Zuständig: zuständige Naturschutzbehörde/);
  assert.match(text, /weder bereits ergangene Entscheidung/);
  const shortening = requirement.structured.rules.find(row => row.id.endsWith('-pause-shortening-consent'));
  const ruleText = structuredRuleText(shortening, requirement.structured);
  assert.match(ruleText, /hat der Verkürzung zugestimmt/);
  assert.doesNotMatch(ruleText, /besondere Artenschutzaspekte/);
});
