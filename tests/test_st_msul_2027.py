"""Semantic regressions for the bounded, source-backed Sachsen-Anhalt MSUL import."""
import hashlib
import json
import os
from pathlib import Path
import unittest

ROOT = Path(os.environ.get('DEJA_METT_TEST_ROOT', Path(__file__).resolve().parents[1]))
CODES = {'MS10', 'MS11', 'MS12', 'MS13', 'MS14', 'MS20', 'MS21', 'MS30'}


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


class SachsenAnhaltMSUL2027Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.measures = {m['code']: m for p in (ROOT / 'data/measures').glob('st-2023-msul-*-2027.json')
                        if (m := json.loads(p.read_text(encoding='utf-8')))}
        cls.reqs = {r['id']: r for r in read('requirements.json')}
        cls.annotations = {a['id']: a for a in read('annotations.json')}
        cls.documents = {d['id']: d for d in read('documents.json')}
        cls.assertions = read('classification_assertions.json')['assertions']
        cls.assignments = read('requirement_applicability.json')['assignments']
        cls.issues = read('classification_review.json')['open_contexts']
        cls.relations = read('relations.json')

    def requirement(self, slug):
        return self.reqs['req-st-msul-' + slug + '-2027']

    def facts(self, slug):
        return self.requirement(slug)['structured']['facts']

    def facts_for(self, code):
        return [f for rid in self.measures[code]['requirement_ids']
                for f in self.reqs[rid].get('structured', {}).get('facts', [])]

    def named(self, slug, label):
        return next(f for f in self.facts(slug) if f['subject']['label'] == label)

    def test_eight_actual_codes_and_one_ms21_with_two_land_parcel_forms(self):
        self.assertEqual(set(self.measures), CODES)
        for measure in self.measures.values():
            self.assertEqual(measure['region'], 'ST')
            self.assertEqual(measure['record_scope'], 'measure')
            self.assertEqual(measure['extraction_status'], 'partial')
            self.assertEqual(len(measure['payments']), 1)
        ms21 = self.measures['MS21']
        self.assertIn(self.requirement('ms21-bluehsplitter')['id'], ms21['requirement_ids'])
        self.assertFalse(any('splitter' in mid['id'] for mid in self.measures.values()))

    def test_mineral_n_is_not_promoted_to_all_n_or_all_fertilisers(self):
        grass = [f for f in self.facts('dgl-gemeinsame-bewirtschaftung')
                 if f['subject']['normalized']['topic'] == 'fertilisation']
        self.assertEqual(len(grass), 1)
        self.assertEqual(grass[0]['subject']['normalized']['material'], 'mineral_nitrogen_fertiliser')
        for code in ['ms20', 'ms21']:
            flower = [f for f in self.facts(code + '-bewirtschaftung')
                      if f['subject']['normalized']['topic'] == 'fertilisation']
            self.assertEqual(len(flower), 1)
            self.assertEqual(flower[0]['subject']['normalized']['material'], 'nitrogen_fertiliser')
        own = [a for a in self.assertions if a['id'].startswith('cla-st-msul-')]
        self.assertFalse(any(a['class_id'] in {'jrc:F11X', 'jrc:F112', 'jrc:F111'} for a in own))

    def test_refuge_upper_bound_is_strict_and_timing_is_relative(self):
        for code, minimum in [('ms10', 10), ('ms11', 5), ('ms13', 10), ('ms14', 5)]:
            facts = self.facts(code + '-bewirtschaftung')
            shares = [f for f in facts if f.get('unit') == 'percent']
            self.assertEqual({(f['operator'], f['value']) for f in shares}, {('gte', minimum), ('lt', 50)})
            self.assertTrue(all('Gesamtparzelle' in f['scope']['basis'] for f in shares))
        for code in ['ms10', 'ms13']:
            fact = self.named(code + '-bewirtschaftung', 'Früheste Nutzung Schonflächenaufwuchs')
            self.assertEqual((fact['operator'], fact['value'], fact['unit']), ('gte', 6, 'week'))
            self.assertIn('Restschlags', fact['scope']['time_basis'])
        for code, word in [('ms11', 'Schnittnutzung'), ('ms14', 'Beweidung')]:
            fact = self.named(code + '-bewirtschaftung', 'Beseitigung des Aufwuchses frühestens Folgejahr')
            self.assertIn('Folgejahr', fact['value'])
            self.assertIn(word, fact['value'])
        self.assertIn('im Jahr nach der Anlage', self.facts('schonflaeche-zweijaehrig')[0]['scope']['time_basis'])

    def test_sheep_or_goats_allows_either_and_both_but_not_neither(self):
        def evaluate(node, true_facts):
            if node['op'] == 'fact':
                return node['fact_id'] in true_facts
            values = [evaluate(arg, true_facts) for arg in node['args']]
            return any(values) if node['op'] == 'any' else all(values)
        for code in ['ms12', 'ms13', 'ms14']:
            req = self.requirement(code + '-bewirtschaftung')
            rule = req['structured']['rules'][0]
            tree = {'op': rule['kind'], 'args': rule['args']}
            left, right = [arg['fact_id'] for arg in rule['args']]
            self.assertFalse(evaluate(tree, set()))
            self.assertTrue(evaluate(tree, {left}))
            self.assertTrue(evaluate(tree, {right}))
            self.assertTrue(evaluate(tree, {left, right}))
            animal_assertions = [a for a in self.assertions if a.get('requirement_id') == req['id']
                                 and a['scheme'] == 'eurostat_animals']
            self.assertEqual({a['class_id'] for a in animal_assertions},
                             {'eurostat:animals:A4100', 'eurostat:animals:A4200'})
            self.assertTrue(all(a['context']['position'] == 'alternative' for a in animal_assertions))
            self.assertTrue(all(any(r['alternative'] for r in a['rule_context']) for a in animal_assertions))

    def test_mowing_care_and_plant_protection_exceptions_remain_conditional(self):
        psm = next(f for f in self.facts('dgl-gemeinsame-bewirtschaftung')
                   if f['subject']['normalized']['topic'] == 'plant_protection')
        self.assertTrue(psm['conditional'])
        self.assertIn('Ausnahmen', psm['scope']['applies_when'])
        for code in ['ms12', 'ms13', 'ms14']:
            fact = self.named(code + '-bewirtschaftung', 'Pflegeschnitt bei ausschließlicher Weidenutzung soweit erforderlich')
            self.assertTrue(fact['conditional'])
            self.assertIn('UND', fact['scope']['applies_when'])
        for code in ['ms10', 'ms11']:
            fact = self.named(code + '-bewirtschaftung', 'Erstnutzung durch Mahd')
            self.assertTrue(fact['conditional'])
            self.assertIn('Ausnahme', fact['scope']['applies_when'])

    def test_flower_strip_geometry_uses_factor_and_no_invented_maximum_width(self):
        width = self.named('ms20-bewirtschaftung', 'Mindestbreite mehrjähriger Blühstreifen')
        ratio = self.named('ms20-bewirtschaftung', 'Verhältnis Länge zu Breite des Blühstreifens')
        self.assertEqual((width['operator'], width['value'], width['unit']), ('gte', 5, 'm'))
        self.assertEqual((ratio['operator'], ratio['value'], ratio['unit']), ('gte', 2, 'factor'))
        self.assertIn('geteilt durch Breite', ratio['scope']['basis'])
        self.assertFalse(any(f['operator'] in {'lte', 'lt'} and f.get('unit') == 'm'
                             and f['subject']['normalized'].get('property') == 'width'
                             for f in self.facts_for('MS20')))

    def test_ms21_splitter_is_not_subject_to_standard_twenty_percent_limit(self):
        normal = self.named('ms21-bewirtschaftung', 'Anteil der regulären Blühstruktur unter 20 Prozent')
        self.assertEqual((normal['operator'], normal['value']), ('lt', 20))
        self.assertTrue(normal['conditional'])
        self.assertIn('nicht Blühsplitterfläche NC888', normal['scope']['applies_when'])
        splitter = self.facts('ms21-bluehsplitter')
        self.assertTrue(all(f['conditional'] and 'NC888' in f['scope']['applies_when'] for f in splitter))
        self.assertTrue(any(f.get('value') == 2.5 and f['operator'] == 'lte' for f in splitter))
        self.assertFalse(any(f.get('value') == 20 for f in splitter))
        self.assertTrue(any(f['operator'] == 'prohibited' and 'Schlagteilung' in f['subject']['label'] for f in splitter))

    def test_seed_certificates_are_alternatives_and_advice_is_not_fixed_dosage(self):
        req = self.requirement('blue-saatgut-gebiet-und-zertifikat')
        self.assertEqual(req['structured']['rules'][0]['kind'], 'any')
        self.assertEqual({f['value'] for f in req['structured']['facts'] if f.get('value') in {'VWW-Regiosaaten', 'RegioZert (BDP)'}},
                         {'VWW-Regiosaaten', 'RegioZert (BDP)'})
        for code in ['MS20', 'MS21']:
            facts = self.facts_for(code)
            self.assertTrue(any(f.get('value') == 70 and f['operator'] == 'lte' and f.get('unit') == 'percent' for f in facts))
            self.assertFalse(any(f.get('unit') in {'kg/ha', 'g', 'cm'} and f.get('value') in {5, 100, 15, 20, 50}
                                 and f['modality'] in {'obligation', 'condition'} for f in facts))
        for number in range(1, 6):
            table = self.requirement('blue-mischung-' + str(number))
            self.assertEqual(table['role'], 'source_context')
            self.assertIn('Botanischer Name', table['text'])
            self.assertIn('Diasporen', table['text'])
            self.assertGreater(len(table['text']), 1000)

    def test_flower_pesticide_taxonomy_distinguishes_partial_and_whole_parcels(self):
        # JRC P24 is specific to a limited field area. P21X requires the whole
        # area; the shared MS21 PSM fact also covers the full-parcel NC888 form.
        for code, expected in [('ms20', 'jrc:P24'), ('ms21', 'jrc:P2X')]:
            psm = self.named(code + '-bewirtschaftung', 'Pflanzenschutzmittel auf Blühstruktur')
            self.assertEqual(psm['operator'], 'prohibited')
            mapped = [a for a in self.assertions if a.get('fact_id') == psm['id']
                      and a['scheme'] == 'jrc']
            self.assertEqual(len(mapped), 1)
            self.assertEqual(mapped[0]['class_id'], expected)
            self.assertIn('weniger als 20 %', mapped[0]['rationale'])
            if code == 'ms21':
                self.assertEqual(mapped[0]['context']['mapping_status'], 'qualified')
                qualification = mapped[0]['context']['qualification']
                self.assertIn('NC575', qualification)
                self.assertIn('Teilparzelle', qualification)
                self.assertIn('NC888', qualification)
                self.assertIn('gesamte bereits vorhandene Parzelle', qualification)
                self.assertFalse(psm.get('conditional', False))
                self.assertFalse(psm.get('scope', {}).get('applies_when'))

    def test_bird_protection_period_has_2026_derogation_and_no_unconditional_ban(self):
        facts = self.facts('blue-feldvogelschutz')
        period = next(f for f in facts if f['kind'] == 'date')
        self.assertEqual((period['value'], period['max_value']), ('04-01', '08-15'))
        self.assertTrue(period['conditional'])
        exception = next(f for f in facts if f['modality'] == 'exception')
        self.assertTrue(exception['conditional'])
        self.assertIn('2026', exception['scope']['applies_when'])
        self.assertIn('Artenschutzrecht', exception['scope']['applies_when'])

    def test_orchard_height_exception_is_grandfathered_and_pruning_is_not_annual(self):
        facts = self.facts('ms30-bestand-und-pflege')
        height = [f for f in facts if f['subject']['normalized'].get('property') == 'height']
        self.assertEqual({f['value'] for f in height}, {1.4, 1.8})
        old = next(f for f in height if f['value'] == 1.4)
        self.assertEqual(old['modality'], 'exception')
        self.assertTrue(old['conditional'])
        self.assertIn('2014', old['scope']['applies_when'])
        self.assertIn('2015', old['scope']['applies_when'])
        self.assertIn('gefördert', old['scope']['applies_when'])
        cut = next(f for f in facts if f['subject']['normalized'].get('action') == 'prune')
        self.assertEqual((cut['operator'], cut['value'], cut['unit']), ('gte', 1, 'count'))
        self.assertIn('gesamter Verpflichtungszeitraum', cut['scope']['time_basis'])
        self.assertIn('nicht jährlich', cut['scope']['time_basis'])
        qualifications = self.requirement('ms30-qualifikation')['text']
        self.assertIn('Rechnungen', qualifications)
        self.assertIn('ergänzenden Befähigungsnachweis', qualifications)

    def test_other_land_managers_and_special_diary_have_exact_applicability(self):
        expected = {'empfaenger-obst-erweitert': {'MS30'}, 'weidetagebuch': {'MS12', 'MS13', 'MS14'}}
        for slug, codes in expected.items():
            req = self.requirement(slug)
            targets = {c for c, m in self.measures.items() if req['id'] in m['requirement_ids']}
            self.assertEqual(targets, codes)

    def test_applications_and_extension_denominators_do_not_cross_programs(self):
        deadline = self.facts('antragszeitraum-2027')[1]
        self.assertEqual(deadline['value'], '2026-05-15')
        for code in ['MS10', 'MS11', 'MS12', 'MS13', 'MS14', 'MS30']:
            self.assertFalse(any(f.get('unit') == 'year' and f.get('value') == 3 for f in self.facts_for(code)))
        for code in ['MS20', 'MS21']:
            self.assertTrue(any(f.get('unit') == 'year' and f.get('value') == 3 for f in self.facts_for(code)))
        orchard = next(f for f in self.facts('ms30-antragsart') if f.get('unit') == 'percent')
        self.assertIn('Anzahl Obstbäume', orchard['scope']['basis'])
        self.assertIn('keine Flächenprozentgrenze', orchard['scope']['basis'])

    def test_rates_do_not_claim_unsupported_annual_period_or_additive_total(self):
        expected = {'MS10': 140, 'MS11': 220, 'MS12': 145, 'MS13': 235,
                    'MS14': 325, 'MS20': 844, 'MS21': 844, 'MS30': 6.5}
        for code, value in expected.items():
            pay = self.measures[code]['payments'][0]
            self.assertEqual(pay['amount'], value)
            self.assertEqual(pay['unit'], 'tree' if code == 'MS30' else 'ha')
            self.assertEqual(pay['period'], 'not_specified_in_rate_table')
            self.assertTrue(pay['conditions'])
        self.assertIn('nur höhere Zuwendung', self.facts('ms14-oeko-hoehere-zuwendung')[0]['value'])
        self.assertIn('nur höhere Zuwendung', self.facts('blue-oeko-hoehere-zuwendung')[0]['value'])
        self.assertEqual(self.facts('dgl-oeko-ausschluss')[0]['operator'], 'prohibited')

    def test_combination_relations_preserve_same_parcel_and_tree_area_distinction(self):
        own = [r for r in self.relations if r['id'].startswith('rel-st-msul-')]
        incompat = [r for r in own if r['type'] == 'incompatible']
        combinable = [r for r in own if r['type'] == 'combinable']
        self.assertEqual(len(incompat), 11)
        self.assertEqual(len(combinable), 5)
        blue = next(r for r in incompat if r['from'] == self.measures['MS20']['id'])
        self.assertEqual(blue['to'], self.measures['MS21']['id'])
        self.assertIn('Gesamtparzelle', blue['scope'])
        self.assertTrue(all(r['to'] == self.measures['MS30']['id'] for r in combinable))
        self.assertTrue(all(r['combination']['mode'] == 'not_determined' for r in combinable))
        self.assertTrue(all('total' not in r['combination'] for r in combinable))

    def test_all_new_sources_and_excerpts_have_real_consistent_backing(self):
        new_doc_ids = {did for m in self.measures.values() for did in m['source_documents']}
        self.assertEqual(len(new_doc_ids), 7)
        self.assertEqual(sum(self.documents[d]['page_count'] for d in new_doc_ids), 51)
        for did in new_doc_ids:
            doc = self.documents[did]
            path = ROOT / 'web' / doc['url']
            self.assertTrue(path.read_bytes().startswith(b'%PDF-'))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), doc['sha256'])
            self.assertTrue(doc['provenance']['download_url'].startswith('https://www.inet17.sachsen-anhalt.de/'))
        for rid in {rid for m in self.measures.values() for rid in m['requirement_ids']}:
            req = self.reqs[rid]
            self.assertEqual(req['structured']['status'], 'partial')
            self.assertEqual(req['review']['input_sha256'], hashlib.sha256(req['text'].encode()).hexdigest())
            for segment in req['source_segments']:
                self.assertEqual(req['text'][segment['start']:segment['end']], self.annotations[segment['source_refs'][0]]['quote'])
            for ref in req['source_refs']:
                ann = self.annotations[ref]
                self.assertIn(ann['doc'], new_doc_ids)
                self.assertTrue(ann['text_runs'])
                self.assertEqual(len(ann['boxes']), len(ann['text_runs']))
            self.assertTrue(any(a['requirement_id'] == rid for a in self.assignments))

    def test_human_review_and_full_legal_coverage_are_not_claimed(self):
        own = [a for a in self.assertions if a['id'].startswith('cla-st-msul-')]
        self.assertTrue(own)
        self.assertTrue(all(a['status'] == 'proposed' and a['context']['review']['human'] == 'not_reviewed' for a in own))
        ids = {i['id'] for i in self.issues}
        for slug in ['richtlinie-volltext', 'fassungsidentitaet', 'auszahlung-und-periodizitaet',
                     'blue-vierjahreswortlaut', 'dgl-schonflaechenpflege', 'blue-saatgut-taxonomie']:
            self.assertIn('open-st-msul-' + slug + '-2027', ids)
        self.assertTrue(all(d['original_filename'] != 'ST26ELER_allgemein_MB.pdf'
                            for d in self.documents.values() if d['id'].startswith('doc-supp-st-msul-')))


if __name__ == '__main__':
    unittest.main(verbosity=2)
