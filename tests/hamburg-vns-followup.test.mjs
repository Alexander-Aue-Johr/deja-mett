import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {UNIT_LABELS, mainPayments, valueSatisfies} from '../web/js/model.js';
import {evaluateAst} from '../web/js/semantics.js';

const requirements = JSON.parse(readFileSync(
  new URL('../data/requirements.json', import.meta.url), 'utf8'));
const vns = requirements.filter(item => item.id.startsWith('req-hh-vns-'));
const facts = new Map(vns.flatMap(item => item.structured.facts)
  .map(item => [item.id, item]));
const measure = JSON.parse(readFileSync(
  new URL('../data/measures/hh-2023-vns-2024.json', import.meta.url), 'utf8'));
const assertions = JSON.parse(readFileSync(
  new URL('../data/classification_assertions.json', import.meta.url), 'utf8')).assertions;

function fact(slug) {
  return facts.get(`fact-hh-vns-${slug}`);
}

test('VNS force-majeure notice counts Werktage and cannot be supplied as Arbeitstage', () => {
  const notice = fact('gewalt-anzeigefrist');
  assert.equal(UNIT_LABELS[notice.unit], 'Werktage');
  assert.equal(valueSatisfies(notice, 15, 'workday'), true);
  assert.equal(valueSatisfies(notice, 16, 'workday'), false);
  assert.equal(valueSatisfies(notice, 15, 'working_day'), false);
  assert.equal(valueSatisfies(notice, 15, 'day'), false);
  assert.match(notice.temporal.relative_to, /in der Lage/);
});

test('GH and GI annual mowing dates retain their inclusive boundaries and date label', () => {
  for (const [slug, before, boundary] of [
    ['gh-mahdtermin', '2027-05-31', '2027-06-01'],
    ['gi-frueher-termin', '2027-05-31', '2027-06-01'],
    ['gi-spaeter-termin', '2027-06-30', '2027-07-01'],
  ]) {
    const date = fact(slug);
    assert.equal(UNIT_LABELS[date.unit], 'Datum');
    assert.equal(valueSatisfies(date, before, 'date'), false);
    assert.equal(valueSatisfies(date, boundary, 'date'), true);
  }
});

test('The power to grant a stocking exception does not establish a concrete grant', () => {
  const grazing = vns.find(item => item.id === 'req-hh-vns-beweidung');
  const rule = grazing.structured.rules.find(item =>
    item.id === 'rule-hh-vns-besatz-bis-juni-alternative');
  const ordinary = {
    [fact('rinder-bis-juni').id]: false,
    [fact('pferd-bis-juni').id]: false,
  };
  const actualGrant = fact('besatzabweichung-gestattet').id;
  const authorityPower = fact('abweichung-gestattbar').id;
  assert.equal(evaluateAst(rule.then, {...ordinary, [authorityPower]: true}), null);
  assert.equal(evaluateAst(rule.then, {...ordinary, [actualGrant]: false}), false);
  assert.equal(evaluateAst(rule.then, {...ordinary, [actualGrant]: true}), true);
  assert.equal(evaluateAst(rule.then, {
    ...ordinary, [fact('rinder-bis-juni').id]: true, [actualGrant]: false,
  }), true);
  assert.equal(valueSatisfies(fact('rinder-bis-juni'), 3, 'head/ha'), false);
  for (const slug of ['rinder-bis-juni', 'pferd-bis-juni', 'besatz-juli-november']) {
    const limit = fact(slug);
    assert.equal(limit.exception_status, 'documented');
    assert.equal(limit.exceptions.length, 1);
    assert.deepEqual(limit.exceptions[0].evidence.source_refs,
      ['a-hh-vns-besatz-ausnahme-p4']);
    assert.match(limit.exceptions[0].qualifier, /keine erteilte|keine Genehmigung|nicht|fehlen|liegen nicht/);
  }
});

test('Restricted ditch-edge mowing remains distinct from the annual reed and sapling duty', () => {
  const edge = fact('grabenrand-mahd');
  const reeds = fact('schilf-jungwuchs-mahd');
  assert.equal(edge.modality, 'permission');
  assert.equal(edge.operator, 'permitted');
  assert.equal(edge.conditional, true);
  assert.equal(reeds.modality, 'obligation');
  assert.equal(reeds.temporal.recurrence, 'annual');
  const classification = assertions.find(item => item.id === 'cla-hh-vns-grabenrand-mahd');
  assert.equal(classification.context.meaning, 'permission');
  assert.equal(classification.context.applicability, 'conditional');
});

test('GI payment carries its specific VNS-only treatment without a Natura add-on', () => {
  const payment = measure.payments.find(item => item.id === 'pay-hh-vns-gi');
  assert.match(payment.conditions, /ausschließlich im Vertragsnaturschutz/);
  assert.ok(payment.source_refs.includes('a-hh-vns-natura-betraege-p5'));
  assert.equal(payment.amount, 637.31);
  assert.match(fact('praemie-gi').scope.applies_when, /ausschließlich im Vertragsnaturschutz/);
  assert.equal(mainPayments(measure).length, 4);
  assert.equal(measure.payments.some(item => item.id.includes('natura')), false);
});
