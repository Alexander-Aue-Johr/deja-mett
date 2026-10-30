import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { evaluateAst } from '../web/js/semantics.js';

const requirements = JSON.parse(readFileSync(new URL('../data/requirements.json', import.meta.url), 'utf8'));
const cases = [
  ['wertgruenland', 'entwicklung-jahre3bis5', 2, 3],
  ['gruenlandlebensraeume', 'entwicklung-jahre3bis5', 2, 3],
  ['umwandlung', 'jahre2bis5', 3, 4],
];

for (const [programme, phase, grazingDateNumber, mowingDateNumber] of cases) {
  const prefix = `fact-sh-${programme}-${phase}-`;
  const requirement = requirements.find(row => row.id === `req-sh-${programme}-${phase}-2026`);
  const rule = requirement.structured.rules.find(row => row.id.endsWith('-nutzungsalternative-2026'));
  const grazingDate = `${prefix}${grazingDateNumber}-2026`;
  const mowingDate = `${prefix}${mowingDateNumber}-2026`;
  const exception = `${prefix}weidezeit-ausnahme-2026`;
  const graze = `${prefix}graze-2026`;
  const mow = `${prefix}mow-2026`;
  const remove = `${prefix}remove_cuttings-2026`;

  function evaluate(overrides) {
    const values = Object.fromEntries(requirement.structured.facts.map(fact => [fact.id, false]));
    Object.assign(values, overrides);
    // Evaluate the complete rule set: an extra unconditional date rule must
    // not silently invalidate the independently valid mowing alternative.
    const nodes = requirement.structured.rules.map(item => {
      if (item.kind === 'unless') {
        return { op: 'any', args: [item.body, item.exception] };
      }
      if (item.kind === 'if') {
        return { op: 'any', args: [{ op: 'not', arg: item.condition }, item.then] };
      }
      return { op: item.kind, args: item.args };
    });
    return evaluateAst({ op: 'all', args: nodes }, values);
  }

  test(`${programme}: agreed grazing period survives the full rule set`, () => {
    assert.ok(rule);
    assert.equal(evaluate({ [graze]: true, [grazingDate]: true }), true);
    assert.equal(evaluate({ [graze]: true, [exception]: true }), true);
    assert.equal(evaluate({ [graze]: true }), false);
    assert.equal(evaluate({ [graze]: true, [exception]: null }), null);
    assert.equal(evaluate({ [exception]: true }), false);
  });

  test(`${programme}: mowing remains independent and still requires cuttings removal`, () => {
    assert.equal(evaluate({ [mow]: true, [remove]: true, [mowingDate]: true }), true);
    assert.equal(evaluate({ [mow]: true, [mowingDate]: true }), false);
    assert.equal(evaluate({ [mow]: true, [remove]: true }), false);
    assert.equal(evaluate({ [mow]: true, [exception]: true, [mowingDate]: true }), false);
  });

  test(`${programme}: the date exception is local, evidenced and has no invented date`, () => {
    const dateFact = requirement.structured.facts.find(fact => fact.id === grazingDate);
    const exceptionFact = requirement.structured.facts.find(fact => fact.id === exception);
    assert.ok(exceptionFact);
    assert.equal(dateFact.exception_status, 'documented');
    assert.equal(exceptionFact.modality, 'exception');
    assert.equal(exceptionFact.kind, 'category');
    assert.equal(exceptionFact.subject.normalized.action, undefined);
    assert.equal(exceptionFact.conditional, true);
    assert.deepEqual(exceptionFact.affects_fact_ids, [grazingDate]);
    assert.equal(exceptionFact.value, undefined);
    assert.ok(dateFact.exceptions.some(item => item.condition_fact_ids.includes(exception)));
    assert.match(exceptionFact.scope.applies_when, /Einhaltung dieser Absprache/);
    const span = exceptionFact.evidence.source_span;
    assert.equal(exceptionFact.evidence.quote, requirement.text.slice(span.start, span.end));
  });
}
