import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {convertUnit, evaluateAst, factText, valueSatisfies} from '../web/js/model.js';

const requirements = JSON.parse(readFileSync(
  new URL('../data/requirements.json', import.meta.url), 'utf8'));
const notice = requirements.find(item => item.id === 'req-ni-common-6-11-2026');
const deadline = notice.structured.facts.find(
  item => item.id === 'fact-ni-common-6-11-force-majeure-notice-2026');

test('The shared AUKM force-majeure deadline retains 15 Werktage from source section 6.11', () => {
  assert.match(notice.text, /fünfzehn Werktagen/);
  assert.match(factText(deadline), /15 Werktage/);
  assert.doesNotMatch(factText(deadline), /Arbeitstage/);
  assert.equal(valueSatisfies(deadline, 15, 'workday'), true);
  assert.equal(valueSatisfies(deadline, 16, 'workday'), false);
  for (const unit of ['working_day', 'day']) {
    assert.equal(convertUnit(15, 'workday', unit), null);
    assert.equal(valueSatisfies(deadline, 15, unit), false);
  }
});

test('Hamburg reuses the corrected common source rule without a duplicate regional deadline', () => {
  for (const country of ['hh', 'ni']) {
    const measure = JSON.parse(readFileSync(new URL(
      `../data/measures/${country}-2023-aukm-bv1-2026.json`, import.meta.url), 'utf8'));
    assert.equal(measure.requirement_ids.filter(id => id === notice.id).length, 1);
  }
  assert.equal(deadline.conditional, true);
  assert.match(notice.text, /sobald .* hierzu in der Lage ist/);
});

test('AN3 repayment requires a transfer and a missing takeover, with unknown facts left unknown', () => {
  const requirement = requirements.find(
    item => item.id === 'req-hh-aukm-uebergang-ohne-uebernahme-2026');
  const rule = requirement.structured.rules.find(
    item => item.id === 'rule-hh-aukm-an3-nichtuebernahme-rueckzahlung-2026');
  const transfer = 'fact-hh-aukm-an3-bewirtschafterwechsel-2026';
  const takeover = 'fact-hh-aukm-an3-verpflichtungsuebernahme-2026';
  assert.equal(evaluateAst(rule.condition, {[transfer]: true, [takeover]: false}), true);
  assert.equal(evaluateAst(rule.condition, {[transfer]: true, [takeover]: true}), false);
  assert.equal(evaluateAst(rule.condition, {[transfer]: false, [takeover]: false}), false);
  assert.equal(evaluateAst(rule.condition, {[transfer]: true}), null);
});

test('An AUKM adaptation retains both necessary conditions without implying approval', () => {
  const requirement = requirements.find(
    item => item.id === 'req-hh-aukm-verpflichtungsanpassung-2026');
  const rule = requirement.structured.rules.find(
    item => item.id === 'rule-hh-aukm-anpassung-notwendige-voraussetzungen-2026');
  const plan = 'fact-hh-aukm-anpassung-strategieplan-2026';
  const reason = 'fact-hh-aukm-anpassung-begruendung-2026';
  assert.equal(rule.implication, 'necessary_condition');
  assert.equal(evaluateAst(rule.then, {[plan]: true, [reason]: true}), true);
  assert.equal(evaluateAst(rule.then, {[plan]: true, [reason]: false}), false);
  assert.equal(evaluateAst(rule.then, {[plan]: false, [reason]: true}), false);
  assert.equal(evaluateAst(rule.then, {[plan]: true}), null);
  assert.equal(evaluateAst(rule.condition, {[plan]: true, [reason]: true}), null);
  const request = requirement.structured.facts.find(
    item => item.id === 'fact-hh-aukm-anpassung-beantragen-2026');
  assert.equal(request.modality, 'permission');
  assert.match(request.scope.applies_when, /keine Feststellung einer erteilten Genehmigung/);
});
