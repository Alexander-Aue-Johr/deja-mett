import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import { fileURLToPath, pathToFileURL } from 'node:url';

const projectRoot = path.resolve(process.env.DEJAMETT_TEST_ROOT ||
  path.dirname(path.dirname(fileURLToPath(import.meta.url))));
const requirements = new Map(JSON.parse(readFileSync(
  path.join(projectRoot, 'data/requirements.json'), 'utf8',
)).map(requirement => [requirement.id, requirement]));
const { evaluateAst, ruleFactIds } = await import(pathToFileURL(
  path.join(projectRoot, 'web/js/semantics.js'),
));
const { valueSatisfies } = await import(pathToFileURL(
  path.join(projectRoot, 'web/js/model.js'),
));

function factsBySubject(requirement) {
  return Object.fromEntries(requirement.structured.facts.map(fact => [fact.subject.id, fact]));
}

// These are source-grounded checks of individual recorded rules. They do not
// decide eligibility or resolve individual permits, conservation exclusions,
// retained subareas, or the rotation of those subareas.

test('D.1 annual use allows grazing or mowing with removal, without requiring both', () => {
  // HALM 2 directive, physical pages 18–19, D.1.3.2 d.
  const requirement = requirements.get('req-he-d-1-annual-use-2026');
  const facts = factsBySubject(requirement);
  const rule = requirement.structured.rules.find(item =>
    item.id === 'rule-he-d-1-annual-use-use-2026');

  for (const [graze, mow, remove, expected] of [
    [true, false, false, true],
    [false, true, true, true],
    [false, true, false, false],
    [false, false, true, false],
    [false, false, false, false],
    [true, true, true, true],
  ]) {
    assert.equal(evaluateAst(rule.body, {
      [facts.graze.id]: graze,
      [facts.mow.id]: mow,
      [facts.remove.id]: remove,
    }), expected, JSON.stringify({ graze, mow, remove }));
  }
});

test('D.1 mandatory annual use includes May 1 and September 30', () => {
  // Directive p. 18, D.1.3.2 d; overview dated 10.08.2026, p. 13.
  // This is the window for the annual minimum. The overview explicitly allows
  // additional uses outside it; a failed probe here is not a general use ban.
  const facts = factsBySubject(requirements.get('req-he-d-1-annual-use-2026'));
  for (const [date, expected] of [
    ['04-30', false],
    ['05-01', true],
    ['09-30', true],
    ['10-01', false],
  ]) {
    assert.equal(valueSatisfies(facts.start, date) && valueSatisfies(facts.end, date),
      expected, date);
  }
  assert.equal(facts.start.modality, 'obligation');
  assert.equal(facts.end.modality, 'obligation');
});

test('D.1 C permits maintenance fertilisation without requiring an application', () => {
  // Directive p. 18, D.1.3.1 C a–c: at most once in five years, with a soil
  // sample no more than 24 months old. Actual nutrient results remain external.
  const facts = factsBySubject(requirements.get('req-he-d-1-c-conservation-fertilisation-2026'));
  assert.equal(facts.maintenance.modality, 'permission');
  assert.equal(facts.maintenance.operator, 'permitted');
  assert.equal(facts.maintenance.conditional, true);
  assert.deepEqual(facts.frequency.temporal.period, { value: 5, unit: 'year' });

  for (const [applications, expected] of [[0, true], [1, true], [2, false]]) {
    assert.equal(valueSatisfies(facts.frequency, applications, 'count'), expected,
      `${applications} applications within the commitment`);
  }
  for (const [months, expected] of [[24, true], [25, false]]) {
    assert.equal(valueSatisfies(facts['test-age'], months, 'month'), expected,
      `${months}-month-old sample`);
  }
});

test('D.1 lime exceptions depend on an approval and survive every connected rule path', () => {
  // Directive pp. 17–18, D.1.3.1 A/B/D/E b. This checks the ordinary lime
  // restriction only; the separate burnt-lime/mixed-lime ban remains in place.
  for (const variant of ['a', 'b', 'd', 'e']) {
    const requirement = requirements.get(`req-he-d-1-${variant}-fertiliser-2026`);
    const facts = factsBySubject(requirement);
    const ban = facts['lime-ban'];
    const approval = facts['lime-approval'];
    assert.equal(approval.modality, 'condition');
    assert.match(approval.subject.label, /genehmigt/);
    assert.equal(facts['burnt-lime-ban'].modality, 'prohibition');

    const connectedRules = requirement.structured.rules.filter(rule =>
      ruleFactIds(rule).includes(ban.id));
    assert.ok(connectedRules.length, variant);
    const paths = connectedRules.map(rule => {
      if (rule.kind === 'unless') return { op: 'any', args: [rule.body, rule.exception] };
      if (rule.kind === 'if') {
        return { op: 'any', args: [{ op: 'not', arg: rule.condition }, rule.then] };
      }
      if (rule.kind === 'require') return rule.body;
      assert.fail(`Unexpected lime rule kind: ${rule.kind}`);
    });
    for (const [restrictionSatisfied, granted, expected] of [
      [false, false, false],
      [false, true, true],
      [false, null, null],
      [true, false, true],
    ]) {
      assert.equal(evaluateAst({ op: 'all', args: paths }, {
        [ban.id]: restrictionSatisfied,
        [approval.id]: granted,
      }), expected, `${variant}: restriction=${restrictionSatisfied}, approval=${granted}`);
    }
  }
});
