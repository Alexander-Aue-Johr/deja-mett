import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {factText, requirementStructuredView, structuredRuleText} from '../web/js/semantics.js';
import {paymentText} from '../web/js/model.js';

const requirements = JSON.parse(readFileSync(new URL('../data/requirements.json', import.meta.url), 'utf8'));
const added = requirements.filter(requirement => requirement.id.startsWith('req-sl-v4-'));

test('SEPL V4 prohibitions stay prohibitions when source quotations are unavailable', () => {
  const prohibitions = added.flatMap(requirement => requirement.structured.facts)
    .filter(fact => fact.operator === 'prohibited');
  assert.ok(prohibitions.length > 0);
  for (const original of prohibitions) {
    const fact = structuredClone(original);
    delete fact.evidence;
    assert.doesNotMatch(fact.subject.label, /^(?:kein(?:e|er|en)?|nicht|verbot|verzicht|ausschluss)\b/i,
      `${fact.id}: the subject must name the prohibited action, not negate it twice`);
    assert.match(factText(fact), /nicht zulässig/, fact.id);
  }
  const excludedPayment = prohibitions.find(fact => fact.id === 'fact-sl-v4-legu-gloez8-ausschluss');
  assert.match(factText(excludedPayment), /Prämienzahlung für unproduktive GLÖZ-8-Flächen.*nicht zulässig/);
});

test('Common assignment exception renders both approval and the protected funding purpose', () => {
  const requirement = structuredClone(added.find(item => item.id === 'req-sl-v4-common-abtretung'));
  delete requirement.text;
  for (const item of [...requirement.structured.facts, ...requirement.structured.rules]) delete item.evidence;
  const rendered = structuredRuleText(requirement.structured.rules[0], requirement.structured);
  assert.match(rendered, /nicht zulässig/);
  assert.match(rendered, /AUSSER WENN/);
  assert.match(rendered, /Zustimmung.* UND .*nicht gefährdet/);
  const view = requirementStructuredView(requirement);
  assert.ok(view.rules.length);
  assert.doesNotMatch([...view.facts, ...view.rules].map(item => item.label).join('\n'), /Unaufgelöster Faktenverweis/);
});

test('SEPL V4 hectare payments retain their amounts, denominator and annual period in the UI', () => {
  const expected = {akul: [850, 350], mblueh: [767, 267], legu: [29], n2k: [200, 150, 125]};
  for (const [key, amounts] of Object.entries(expected)) {
    const measure = JSON.parse(readFileSync(new URL(`../data/measures/sl-2023-${key}-2026.json`, import.meta.url), 'utf8'));
    assert.deepEqual(measure.payments.map(payment => payment.amount), amounts);
    for (const payment of measure.payments) {
      assert.equal(paymentText(payment), `${payment.amount} € / ha / Jahr`);
    }
  }
});
