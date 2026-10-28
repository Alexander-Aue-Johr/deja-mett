"""Source-inventory regressions for Saarland SEPL V4 procedures 421 and 422.

The expected limits and alternatives come from physical PDF pages 105–119;
they do not establish completeness of the source review or eligibility.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
DOC = 'doc-sl-sepl-2023-2027-v4'


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def evaluate(node, true_facts):
    if node['op'] == 'fact':
        return node['fact_id'] in true_facts
    if node['op'] == 'not':
        return not evaluate(node['arg'], true_facts)
    values = [evaluate(child, true_facts) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


class SaarlandSeplV4ArableHabitatTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in read('data/requirements.json')}
        cls.annotations = {a['id']: a for a in read('data/annotations.json')}
        cls.measures = {
            key: read(f'data/measures/sl-2023-{key}-2026.json')
            for key in ('akul', 'mblueh')
        }
        cls.facts = {
            f['id']: f
            for r in cls.requirements.values()
            for f in r.get('structured', {}).get('facts', [])
        }
        cls.rules = {
            rule['id']: rule
            for r in cls.requirements.values()
            for rule in r.get('structured', {}).get('rules', [])
        }
        cls.applicability = read('data/requirement_applicability.json')

    def fact(self, slug):
        return self.facts['fact-sl-v4-' + slug]

    def rule(self, slug):
        return self.rules['rule-sl-v4-' + slug]

    def requirement(self, slug):
        return self.requirements['req-sl-v4-' + slug]

    def test_codes_and_source_pages_identify_two_procedures_without_child_variants(self):
        for key, code, page in [('akul', '421', 105), ('mblueh', '422', 113)]:
            measure = self.measures[key]
            self.assertEqual(code, measure['code'])
            self.assertEqual('SL', measure['region'])
            self.assertEqual('measure', measure['record_scope'])
            self.assertEqual([DOC], measure['source_documents'])
            sources = [self.annotations[a] for a in measure['code_source_refs']]
            self.assertTrue(any(a['page'] == page and code in a['quote'] for a in sources))
            matching = [
                json.loads(path.read_text(encoding='utf-8'))
                for path in (ROOT / 'data/measures').glob('sl-*.json')
            ]
            self.assertEqual([measure['id']], [m['id'] for m in matching if m['code'] == code])

    def test_payment_alternatives_and_entry_thresholds_do_not_become_addons(self):
        for key, expected, threshold in [('akul', [850, 350], 250), ('mblueh', [767, 267], 267)]:
            with self.subTest(procedure=key):
                payments = self.measures[key]['payments']
                self.assertEqual(expected, [p['amount'] for p in payments])
                self.assertTrue(all(p['kind'] == 'base' for p in payments))
                self.assertTrue(all(p['basis'] == 'area' and p['unit'] == 'ha' and p['period'] == 'year' for p in payments))
                self.assertIn('Ersetzt', payments[1]['conditions'])
                boundary = self.fact(key + '-bagatellgrenze')
                self.assertEqual(threshold, boundary['value'])
                self.assertEqual('EUR/year', boundary['unit'])
                self.assertEqual('payment_threshold', boundary['dimension'])
                self.assertEqual('documented', boundary['exception_status'])
                self.assertTrue(any('Unterschreitung' in ex['label'] for ex in boundary['exceptions']))

    def test_minimum_geometries_are_conjunctive_and_have_distinct_units(self):
        expected = {
            'akul': [('mindestbreite', 21, 'm'), ('mindestlaenge', 21, 'm'), ('mindestflaeche', 0.5, 'ha')],
            'mblueh': [('mindestbreite', 5, 'm'), ('mindestflaeche', 0.1, 'ha')],
        }
        for key, limits in expected.items():
            ids = set()
            for suffix, amount, unit in limits:
                fact = self.fact(f'{key}-{suffix}')
                self.assertEqual((amount, unit, 'gte'), (fact['value'], fact['unit'], fact['operator']))
                ids.add(fact['id'])
            tree = self.rule(key + '-mindestgeometrie')['body']
            self.assertTrue(evaluate(tree, ids))
            for missing in ids:
                self.assertFalse(evaluate(tree, ids - {missing}))

    def test_area_caps_preserve_transfer_exception_without_waiving_per_parcel_payment_cap(self):
        for key in self.measures:
            percentage = self.fact(key + '-flaechenanteil-max')
            hectares = self.fact(key + '-flaeche-max')
            self.assertEqual((25, 'percent', 'lte'), (percentage['value'], percentage['unit'], percentage['operator']))
            self.assertIn('Landwirtschaftliche Fläche', percentage['scope']['denominator'])
            self.assertEqual((5, 'ha', 'lte'), (hectares['value'], hectares['unit'], hectares['operator']))
            exception = self.rule(key + '-obergrenzen-uebernahme')['exception']
            transfer = self.fact(key + '-uebernahme')['id']
            self.assertFalse(evaluate(exception, set()))
            self.assertTrue(evaluate(exception, {transfer}))
            for fact in (percentage, hectares):
                self.assertEqual('documented', fact['exception_status'])
                self.assertIn(transfer, fact['exceptions'][0]['condition_fact_ids'])
        paid_area = self.fact('mblueh-schlag-zahlungsflaeche')
        self.assertEqual((1, 'ha', 'lte'), (paid_area['value'], paid_area['unit'], paid_area['operator']))
        self.assertEqual('payment', paid_area['subject']['normalized']['object'])
        self.assertNotIn('exceptions', paid_area)
        wording = self.requirement('mblueh-foerderflaechen-obergrenzen')['text']
        self.assertIn('ist eine Fläche größer als 1 ha', wording)
        self.assertIn('Aufteilung', self.requirement('mblueh-ganze-schlaege')['text'])

    def test_early_start_requires_named_year_and_timely_application(self):
        for key in self.measures:
            self.assertEqual([2023, 2025, 2026, 2027], self.fact(key + '-vorbeginn-jahre')['value'])
            rule = self.rule(key + '-vorbeginn-jahresausnahme')
            year = self.fact(key + '-vorbeginn-jahre')['id']
            deadline = self.fact(key + '-vorbeginn-antrag')['id']
            self.assertTrue(evaluate(rule['condition'], {year, deadline}))
            self.assertFalse(evaluate(rule['condition'], {year}))
            self.assertFalse(evaluate(rule['condition'], {deadline}))
            self.assertEqual('05-15', self.fact(key + '-vorbeginn-antrag')['value'])
            self.assertEqual('01-01', self.fact(key + '-vorbeginn-ab-januar')['value'])
            self.assertEqual('documented', self.fact(key + '-vorbeginnverbot')['exception_status'])
        self.assertIn('Saarland artenreich', self.fact('akul-vorbeginn-projekte')['value'])
        self.assertNotIn('fact-sl-v4-mblueh-vorbeginn-projekte', self.facts)

    def test_duration_cohorts_and_sowing_dates_are_not_flattened(self):
        for key in self.measures:
            for suffix, operator, years in [('standard', 'eq', 5), ('2025', 'gte', 4), ('ab2026', 'gte', 3)]:
                duration = self.fact(key + '-laufzeit-' + suffix)
                self.assertEqual((years, 'year', operator), (duration['value'], duration['unit'], duration['operator']))
                self.assertTrue(duration['conditional'])
            first = self.fact(key + '-beginn-2025')['id']
            second = self.fact(key + '-beginn-ab2026')['id']
            exception = self.rule(key + '-standarddauer-ausnahme')['exception']
            self.assertFalse(evaluate(exception, set()))
            self.assertTrue(evaluate(exception, {first}))
            self.assertTrue(evaluate(exception, {second}))
            self.assertEqual('05-15', self.fact(key + '-antragsfrist')['value'])
        self.assertEqual('04-30', self.fact('akul-pflichtteile-anlagefrist')['value'])
        self.assertEqual('05-31', self.fact('mblueh-einsaatfrist')['value'])
        self.assertIn('Erstes Verpflichtungsjahr', self.fact('mblueh-einsaatfrist')['scope']['timing'])

    def test_akul_components_and_unresolved_width_and_seed_rate_stay_distinct(self):
        for tag, count, width in [('rand', 2, 3), ('blueh', 2, 6), ('licht', 1, 3)]:
            self.assertEqual(count, self.fact(f'akul-{tag}-anzahl')['value'])
            self.assertEqual(width, self.fact(f'akul-{tag}-breite')['value'])
        self.assertEqual('reviewed_ambiguous', self.requirement('akul-optionale-vegetation')['review']['status'])
        self.assertEqual('reviewed_ambiguous', self.requirement('akul-vegetationstypen-details')['review']['status'])
        self.assertEqual(5, self.fact('akul-optionale-breite')['value'])
        self.assertEqual(3, self.fact('akul-offenbreite-spezifisch')['value'])
        rate = self.fact('akul-sonnenblume-saatmenge')
        self.assertEqual((10, 12, 'kg/ha'), (rate['value'], rate['max_value'], rate['unit']))
        half = self.fact('akul-lichtacker-halbe-saatstaerke')
        self.assertEqual('Halbe Saatstärke', half['value'])
        self.assertNotIn('unit', half)
        other_rates = [f for f in self.facts.values() if f['id'].startswith('fact-sl-v4-akul-') and f.get('dimension') == 'mass_per_area']
        self.assertEqual([rate['id']], [f['id'] for f in other_rates])
        proportions = self.fact('akul-richtanteile')
        self.assertEqual('definition', proportions['modality'])
        self.assertTrue(all('circa' in item for item in proportions['value']))

    def test_optional_open_area_mulching_does_not_inherit_flower_strip_bans(self):
        opening = self.fact('akul-offen-mulchpflicht')
        flowers = self.fact('akul-blueh-mulchverbot')
        self.assertEqual(('required', 'obligation'), (opening['operator'], opening['modality']))
        self.assertEqual(('prohibited', 'prohibition'), (flowers['operator'], flowers['modality']))
        self.assertIn('Offenbereich', opening['scope']['area'])
        self.assertIn('Blühstreifen', flowers['scope']['area'])
        self.assertTrue(opening['conditional'])
        self.assertEqual('gt', self.fact('akul-randmulch-nach')['operator'])
        self.assertEqual('09-01', self.fact('akul-randmulch-nach')['value'])
        self.assertIn('01.09.', opening['temporal']['within'])
        exception_rule = self.rule('akul-blueh-neuansaat-ausnahme')
        self.assertEqual({'op': 'fact', 'fact_id': self.fact('akul-blueh-wendeverbot')['id']}, exception_rule['body'])
        self.assertNotIn('exceptions', flowers)
        conditions = exception_rule['exception']
        sowing = self.fact('akul-blueh-neuansaat')['id']
        approval = self.fact('akul-blueh-zustimmung')['id']
        self.assertTrue(evaluate(conditions, {sowing, approval}))
        self.assertFalse(evaluate(conditions, {sowing}))
        self.assertFalse(evaluate(conditions, {approval}))

    def test_chemical_and_fertiliser_prohibitions_keep_their_actual_scope(self):
        expected = {
            'akul-duengeverbot': 'fertiliser_material',
            'akul-psmverbot': 'chemical_pesticide',
            'mblueh-stickstoffverbot': 'nitrogen_fertiliser',
            'mblueh-psmverbot': 'pesticide',
        }
        for slug, material in expected.items():
            fact = self.fact(slug)
            self.assertEqual('prohibition', fact['modality'])
            self.assertEqual(material, fact['subject']['normalized']['material'])
        self.assertEqual('mechanical', self.fact('akul-invasive-beseitigen')['subject']['normalized']['method'])
        self.assertNotIn('method', self.fact('mblueh-invasive-beseitigen')['subject']['normalized'])
        self.assertEqual('prohibited', self.fact('mblueh-flaechentauschverbot')['operator'])
        self.assertEqual('definition', self.fact('mblueh-ruhe-soll')['modality'])

    def test_organic_seed_permission_requires_all_conditions_and_evidence_can_be_alternative(self):
        for key in self.measures:
            conditions = self.rule(key + '-oekosaat-ausnahme')['condition']
            facts = {self.fact(key + suffix)['id'] for suffix in ('-oekobetrieb-ausnahme', '-oekosaat-fehlt', '-oekosaat-zulassung')}
            self.assertTrue(evaluate(conditions, facts))
            for missing in facts:
                self.assertFalse(evaluate(conditions, facts - {missing}))
        choice = self.rule('mblueh-nachweisalternative')['body']
        label = self.fact('mblueh-etikett')['id']
        invoice = self.fact('mblueh-rechnung')['id']
        self.assertTrue(evaluate(choice, {label}))
        self.assertTrue(evaluate(choice, {invoice}))
        self.assertFalse(evaluate(choice, set()))

    def test_422_oer2_conflict_and_faulty_internal_references_are_visible(self):
        req = self.requirement('mblueh-kombinationsabgrenzung')
        self.assertEqual('reviewed_ambiguous', req['review']['status'])
        self.assertIn('6.2.11', req['text'])
        self.assertEqual('prohibition', self.fact('mblueh-oer2-textausschluss')['modality'])
        self.assertIn('Quellkonflikt', self.fact('mblueh-oer2-textausschluss')['scope']['interpretation'])
        measure = self.measures['mblueh']
        page_78_requirements = [
            self.requirements[rid]
            for rid in measure['requirement_ids']
            if any(self.annotations[a]['doc'] == DOC and self.annotations[a]['page'] == 78
                   for a in self.requirements[rid]['source_refs'])
        ]
        self.assertTrue(page_78_requirements, 'The contradicting combination matrix must remain source-reachable.')
        self.assertTrue(any('ÖR2' in note or 'ÖR 2' in note for note in measure['quality_notes']))
        self.assertIn('6.2.5', self.requirement('akul-kombinationsabgrenzung')['text'])
        self.assertEqual('reviewed_ambiguous', self.requirement('akul-kombinationsabgrenzung')['review']['status'])

    def test_prohibited_actions_do_not_negate_an_already_negative_subject(self):
        # factContent appends 'nicht zulässig'; its subject must name the action.
        expected = {
            'akul-blueh-mahdverbot': 'Mahd der Blühstreifen',
            'akul-blueh-mulchverbot': 'Mulchen der Blühstreifen',
            'akul-duengeverbot': 'Düngung auf der geförderten Fläche',
            'akul-aufwuchs-nutzungsverbot': 'Nutzung des Aufwuchses',
            'mblueh-ernteverbot': 'Ernte des Aufwuchses',
            'mblueh-nutzungsverbot': 'Anderweitige Nutzung des Aufwuchses',
        }
        for slug, subject in expected.items():
            fact = self.fact(slug)
            self.assertEqual('prohibited', fact['operator'])
            self.assertEqual(subject, fact['subject']['label'])
        for fact in self.facts.values():
            if not fact['id'].startswith(('fact-sl-v4-akul-', 'fact-sl-v4-mblueh-')):
                continue
            if fact['operator'] == 'prohibited':
                self.assertNotRegex(fact['subject']['label'].casefold(),
                                    r'\b(keine?r?|keinerlei|nicht|verboten|ausgeschlossen|verzichten)\b')

    def test_all_new_fact_evidence_is_exact_and_direct_requirements_have_explicit_applicability(self):
        assignments = self.applicability['assignments']
        for key, measure in self.measures.items():
            own = [rid for rid in measure['requirement_ids'] if rid.startswith('req-sl-v4-' + key + '-')]
            self.assertTrue(own)
            for rid in own:
                requirement = self.requirements[rid]
                matches = [a for a in assignments if a['requirement_id'] == rid and measure['id'] in a['measure_ids']]
                self.assertEqual(1, len(matches), rid)
                self.assertEqual('direct', matches[0]['scope'])
                for aid in requirement['source_refs']:
                    annotation = self.annotations[aid]
                    self.assertEqual(DOC, annotation['doc'])
                    self.assertTrue(annotation['boxes'])
                    self.assertTrue(annotation['text_runs'])
                for fact in requirement['structured']['facts']:
                    evidence = fact['evidence']
                    span = evidence['source_span']
                    self.assertEqual(requirement['text'][span['start']:span['end']], evidence['quote'], fact['id'])
                    self.assertTrue(evidence['source_refs'])
        details = self.requirement('akul-vegetationstypen-details')['text']
        for artefact in ('Neuo ansaat', 'Mio nisteriums', 'Selbstbegrüo nung', 'geo mulcht'):
            self.assertNotIn(artefact, details)


if __name__ == '__main__':
    unittest.main()
