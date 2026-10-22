"""Source regressions for historical NAU/BAU W2–W5 (December 2010 edition).

These protect alternatives, crop-specific dates, approval reservations and payment
bases. They do not certify present-day eligibility or the missing annual matrix.
"""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def norm(value):
    return re.sub(r'[^a-zäöüß0-9]', '', value.casefold())


class NiNau2010WaterMeasures(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        read = lambda name: json.loads((ROOT / 'data' / name).read_text())
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.relations = read('relations.json')
        cls.measures = {c: read(f'measures/ni-2007-nau-{c}-2010.json')
                        for c in ('w2', 'w3', 'w4', 'w5')}
        cls.facts = {f['id']: f for r in cls.requirements.values()
                     for f in r.get('structured', {}).get('facts', [])}

    def req(self, slug):
        return self.requirements['req-ni-nau-2010-' + slug]

    def fact(self, slug):
        return self.facts['fact-ni10-' + slug]

    def test_four_single_historical_records_cover_both_explicit_regions(self):
        for code, measure in self.measures.items():
            with self.subTest(code=code):
                self.assertEqual(set(measure['region_ids']), {'NI', 'HB'})
                self.assertEqual(measure['period_id'], 'p2007')
                self.assertIn('02.12.2010', measure['edition'])
                self.assertIn('01.10.2010', measure['edition'])
                self.assertEqual(measure['record_scope'], 'measure')
        self.assertEqual(len({m['id'] for m in self.measures.values()}), 4)

    def test_wrrl_application_and_transfer_are_separate_twenty_five_percent_rules(self):
        for slug, event in [('application', 'application'),
                            ('transfer', 'Übertragung der Verpflichtung')]:
            f = self.fact('w-wrrl-' + slug + '-share')
            self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 25, 'percent'))
            self.assertEqual(f['scope']['area_basis'], 'arable_area')
            self.assertIn('gesamte Ackerfläche', f['scope']['denominator'])
            self.assertEqual(f['temporal']['reference_event'], event)
            r = self.req('w-wrrl-' + slug)
            self.assertTrue(any(x.get('implication') == 'necessary_condition'
                                for x in r['structured']['rules']))

    def test_w2_five_percent_and_legume_exception_are_not_flattened(self):
        f = self.fact('w2-minimum-share')
        self.assertEqual((f['value'], f['operator'], f['unit']), (5, 'gte', 'percent'))
        self.assertIn('bei Antragstellung', f['scope']['denominator'])
        rules = {r['id']: r for r in self.req('w2-crop-and-minimum')['structured']['rules']}
        cover = rules['rule-ni10-w2-cover-alternatives']
        self.assertEqual(cover['kind'], 'any')
        self.assertEqual({x['fact_id'] for x in cover['args']},
                         {'fact-ni10-w2-cover-crop', 'fact-ni10-w2-undersown-crop'})
        legume = rules['rule-ni10-w2-legume-local-exception']
        self.assertEqual(legume['kind'], 'unless')
        self.assertEqual(legume['exception']['op'], 'all')
        self.assertEqual({x['fact_id'] for x in legume['exception']['args']},
                         {'fact-ni10-w2-organic', 'fact-ni10-w2-legume-mixture'})
        self.assertEqual(self.fact('w2-sow-deadline')['value'], '09-15')
        self.assertEqual(self.fact('w2-removal-earliest')['value'], '03-15')
        self.assertEqual(self.fact('w2-removal-earliest')['temporal']['year_offset'], 1)
        self.assertEqual(self.fact('w2-next-use-deadline')['value'], '05-31')
        self.assertEqual(self.fact('w2-next-use-deadline')['temporal']['year_offset'], 1)

    def test_w2_payment_options_and_annex_are_inside_one_measure(self):
        payments = self.measures['w2']['payments']
        self.assertEqual(sorted(p['amount'] for p in payments), [85, 110])
        self.assertTrue(all(p['kind'] == 'variant' for p in payments))
        rel = next(r for r in self.relations if r['id'] == 'rel-ni-nau-2010-w2-c')
        self.assertEqual(rel['to'], 'ni-2007-nau-c-2010')
        self.assertEqual(rel['combination']['mode'], 'not_determined')
        self.assertEqual(self.fact('w2-annex7c-species')['value'],
                         ['Gras', 'Grünroggen', 'Markstammkohl', 'Winterraps', 'Winterrübsen'])
        self.assertEqual({self.annotations[a]['page'] for a in
                          self.req('w2-annex7c')['source_refs']}, {44})

    def test_grazing_sheep_exceptions_do_not_become_livestock_obligations(self):
        for code in ['w2', 'w4']:
            ban = self.fact(code + '-grazing-ban')
            exception = self.fact(code + '-sheep-exception')
            self.assertEqual(ban['modality'], 'prohibition')
            self.assertEqual(exception['modality'], 'exception')
            self.assertEqual(exception['animal_types'], ['sheep'])
            self.assertEqual(ban['exceptions'][0]['condition_fact_ids'], [exception['id']])
            matches = [a for a in self.assertions if a.get('fact_id') == exception['id']]
            self.assertEqual({a['scheme'] for a in matches},
                             {'capri', 'jrc_csp', 'eurostat_animals'})
            self.assertTrue(all(a['context']['position'] == 'exception' for a in matches))
            self.assertTrue(all(a['context']['review']['human'] == 'not_reviewed' for a in matches))
        self.assertEqual(self.fact('w2-biomass-use')['modality'], 'permission')

    def test_w3_two_distinct_march_limits_and_explicit_permissions(self):
        till, nitrogen = self.fact('w3-tillage-end'), self.fact('w3-nitrogen-end')
        self.assertEqual((till['value'], nitrogen['value']), ('03-15', '03-01'))
        self.assertEqual(till['temporal']['year_offset'], 1)
        self.assertEqual(nitrogen['temporal']['year_offset'], 1)
        self.assertEqual(self.fact('w3-stubble-mulch')['modality'], 'permission')
        self.assertEqual(self.fact('w3-liming')['modality'], 'permission')
        self.assertEqual(self.fact('w3-spring-crop')['value'], 'Sommerung nach Mais')
        self.assertEqual(self.measures['w3']['payments'][0]['amount'], 30)

    def test_w3_w4_crop_area_exception_requires_the_unproven_eu_approval(self):
        for code in ['w3', 'w4']:
            req = self.req(code + '-area-reduction-eu')
            rule = next(r for r in req['structured']['rules']
                        if r['id'] == 'rule-ni10-' + code + '-approved-area-payment-exception')
            self.assertEqual(rule['condition']['op'], 'all')
            self.assertIn('fact-ni10-' + code + '-eu-approval',
                          {n['fact_id'] for n in rule['condition']['args']})
            self.assertIn('nicht belegt', self.fact(code + '-eu-approval')['value'])
            recovery = next(r for r in req['structured']['rules']
                            if r['id'] == 'rule-ni10-' + code + '-recovery-necessary')
            self.assertEqual(recovery['implication'], 'necessary_condition')
            self.assertIn({'op': 'not', 'arg': {'op': 'fact',
                          'fact_id': 'fact-ni10-' + code + '-all-crop-area-complies'}},
                          recovery['then']['args'])

    def test_w4_following_crop_controls_retention_but_not_nitrogen_end(self):
        winter, spring = self.fact('w4-winter-earliest'), self.fact('w4-spring-earliest')
        self.assertEqual((winter['value'], winter['temporal']['year_offset']), ('10-01', 0))
        self.assertEqual((spring['value'], spring['temporal']['year_offset']), ('03-15', 1))
        self.assertEqual(self.fact('w4-nitrogen-end')['value'], '11-01')
        rules = self.req('w4-tillage-and-successor')['structured']['rules']
        local = next(r for r in rules if r['id'] == 'rule-ni10-w4-retention-until-local-date')
        self.assertEqual(local['kind'], 'unless')
        self.assertEqual(local['exception']['op'], 'any')
        self.assertTrue(all(x['op'] == 'all' for x in local['exception']['args']))
        rape = next(a for a in self.assertions if a['id'] == 'cla-ni10-w4-capri-rape-precrop')
        self.assertEqual(rape['class_id'], 'capri:regio_row:RAPE')
        self.assertEqual(rape['context']['mapping_status'], 'qualified')

    def test_w5_seed_quantity_dates_and_same_year_crop_sequence(self):
        f = self.fact('w5-seed-rate')
        self.assertEqual((f['operator'], f['value'], f['max_value'], f['unit']),
                         ('between', 10, 12, 'kg/ha'))
        self.assertEqual(self.fact('w5-sow-deadline')['value'], '08-15')
        self.assertEqual(self.fact('w5-removal-earliest')['value'], '10-10')
        self.assertEqual(self.fact('w5-removal-earliest')['temporal']['year_offset'], 0)
        self.assertEqual(self.fact('w5-winter-cereal')['temporal']['year_offset'], 0)
        nitrogen = self.req('w5-nitrogen')['structured']['rules'][0]
        self.assertEqual(nitrogen['kind'], 'all')
        self.assertEqual({x['fact_id'] for x in nitrogen['args']},
                         {'fact-ni10-w5-nitrogen-ban-turnip', 'fact-ni10-w5-nitrogen-ban-cereal'})
        self.assertEqual(self.measures['w5']['payments'][0]['amount'], 70)

    def test_w4_tillage_dates_do_not_invent_permission_for_other_removal(self):
        r = self.req('w4-tillage-and-successor')
        other = self.fact('w4-other-removal')
        self.assertEqual(other['modality'], 'prohibition')
        self.assertIn('anderweitig zu beseitigen', other['evidence']['quote'])
        for date in ('w4-winter-earliest', 'w4-spring-earliest'):
            self.assertNotIn(other['id'], self.fact(date)['temporal']['related_action_ids'])
        self.assertFalse(any(rule['id'] == 'rule-ni10-w4-other-removal-until-local-date'
                             for rule in r['structured']['rules']))
        self.assertEqual(self.fact('w4-volunteer-retain')['evidence']['quote'],
                         'den aufgelaufenen Ausfallraps nicht umzubrechen')

    def test_taxonomy_boundaries_respect_seasonal_and_cover_crop_definitions(self):
        ids = {m['id'] for m in self.measures.values()}
        rows = [a for a in self.assertions if set(a['measure_ids']) & ids]
        self.assertFalse(any(a['class_id'] == 'jrc:S12' for a in rows))
        own = [a for a in rows if (a.get('requirement_id') or '').startswith('req-ni-nau-2010-w')]
        self.assertFalse(any(a['class_id'] in {'jrc:F111', 'jrc:F112'} for a in own))
        w5 = {a['class_id'] for a in own if a['measure_ids'] == [self.measures['w5']['id']]}
        self.assertIn('jrc:S23X', w5)
        self.assertNotIn('jrc:S231', w5)
        self.assertNotIn('jrc:S232', w5)
        self.assertFalse(any(a['scheme'] == 'eurostat_animals' and
                             a['measure_ids'] in [[self.measures['w3']['id']], [self.measures['w5']['id']]]
                             for a in own))

    def test_every_w_fact_span_matches_its_current_canonical_text(self):
        for req in self.requirements.values():
            if not req['id'].startswith('req-ni-nau-2010-w'):
                continue
            for fact in req['structured']['facts']:
                with self.subTest(fact=fact['id']):
                    ev = fact['evidence']
                    span = ev['source_span']
                    self.assertEqual(req['text'][span['start']:span['end']], ev['quote'])
                    self.assertTrue(ev['source_refs'])
                    self.assertTrue(all(a in self.annotations for a in ev['source_refs']))

    def test_original_pdf_numeric_and_annex_evidence_when_original_is_present(self):
        pdf = ROOT / 'web/pdf/doc-ni-nau-bau-2010-fassung-2010.pdf'
        if not pdf.exists():
            self.skipTest('Original-PDF nicht verfügbar; keine Originalquellenprüfung behauptet.')
        try:
            import fitz
        except ImportError:
            self.skipTest('PyMuPDF nicht verfügbar; Datenregressionen bleiben separat ausführbar.')
        with fitz.open(pdf) as doc:
            self.assertEqual(len(doc), 49)
            self.assertIn(norm('Geändert durch RdErl. d. ML v. 2. 12. 2010'), norm(doc[0].get_text()))
            for page, phrases in [(34, ['110 EUR je ha', '85 EUR je ha', 'mindestens 5 v. H.']),
                                  (35, ['30 EUR je ha', '15. März', '1. März', 'Europäische Kommission']),
                                  (36, ['50 EUR je ha', '1. Oktober', '15. März', '1. November']),
                                  (37, ['70 EUR je ha', '10 bis 12 kg je ha', '15. August', '10. Oktober']),
                                  (44, ['Anlage 7 c', 'Gras', 'Grünroggen', 'Markstammkohl', 'Winterraps', 'Winterrübsen'])]:
                text = norm(doc[page - 1].get_text())
                for phrase in phrases:
                    self.assertIn(norm(phrase), text, (page, phrase))


if __name__ == '__main__':
    unittest.main()
