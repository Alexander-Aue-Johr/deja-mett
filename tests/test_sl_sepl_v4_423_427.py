"""Source-driven SEPL V4 regressions: 423/427 and shared combination rules.

Expected values derive from physical PDF pages 74–82, 120–124 and 148–154.
These checks guard the recorded statements; they do not establish eligibility
or claim that external regulations and individual protected-area plans were read.
"""
import json
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
LEG = 'sl-2023-legu-2026'
NAT = 'sl-2023-n2k-2026'
DOC = 'doc-sl-sepl-2023-2027-v4'
NEW = {'sl-2023-akul-2026', 'sl-2023-mblueh-2026', LEG, NAT}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


if (PROJECT / 'data/requirements.json').exists():
    ROWS = {
        'measures': [read(PROJECT / 'data/measures' / (mid + '.json')) for mid in [LEG, NAT]],
        'requirements': read(PROJECT / 'data/requirements.json'),
        'annotations': read(PROJECT / 'data/annotations.json'),
        'assignments': read(PROJECT / 'data/requirement_applicability.json')['assignments'],
        'relations': read(PROJECT / 'data/relations.json'),
    }
else:
    # Authoring review can run the same source tests before canonical integration.
    ROWS = read(HERE / 'sl_v4_423_427_fragment.json')

MEASURES = {x['id']: x for x in ROWS['measures']}
REQS = {x['id']: x for x in ROWS['requirements']}
ANNS = {x['id']: x for x in ROWS['annotations']}
FACTS = {f['id']: f for r in ROWS['requirements'] for f in r.get('structured', {}).get('facts', [])}
RELATIONS = {x['id']: x for x in ROWS['relations']}


def req(slug):
    return REQS['req-sl-v4-' + slug]


def fact(slug):
    return FACTS['fact-sl-v4-' + slug]


def rule(requirement_slug, rule_slug):
    return next(x for x in req(requirement_slug)['structured']['rules'] if x['id'] == 'rule-sl-v4-' + rule_slug)


def fact_ids(tree):
    if tree.get('op') == 'fact':
        return {tree['fact_id']}
    if tree.get('op') == 'not':
        return fact_ids(tree['arg'])
    return set().union(*(fact_ids(x) for x in tree.get('args', [])))


def evaluate(tree, true_ids):
    if tree['op'] == 'fact':
        return tree['fact_id'] in true_ids
    if tree['op'] == 'not':
        return not evaluate(tree['arg'], true_ids)
    values = [evaluate(x, true_ids) for x in tree.get('args', [])]
    return all(values) if tree['op'] == 'all' else any(values)


def assigned_measures(slug):
    return {mid for x in ROWS['assignments'] if x['requirement_id'] == req(slug)['id'] for mid in x['measure_ids']}


class SaarlandSeplV4LeguNatura(unittest.TestCase):
    def test_official_codes_and_physical_pages(self):
        for mid, code, page in [(LEG, '423', 120), (NAT, '427', 148)]:
            m = MEASURES[mid]
            self.assertEqual(m['code'], code)
            self.assertEqual(m['region'], 'SL')
            self.assertEqual(m['source_documents'], [DOC])
            self.assertEqual(m['record_scope'], 'measure')
            self.assertEqual(m['extraction_status'], 'partial')
            self.assertIn('24.06.2026', m['edition'])
            self.assertTrue(any(ANNS[a]['page'] == page and 'SEPL-Code' in ANNS[a]['quote'] and code in ANNS[a]['quote'] for a in m['code_source_refs']))

    def test_legu_one_rate_covers_arable_area_not_only_legume_plots(self):
        payments = MEASURES[LEG]['payments']
        self.assertEqual(len(payments), 1)
        p = payments[0]
        self.assertEqual((p['amount'], p['unit'], p['basis'], p['period']), (29, 'ha', 'area', 'year'))
        self.assertIn('Gesamte Ackerfläche', p['conditions'])
        self.assertIn('GLÖZ', p['conditions'])
        self.assertEqual(fact('legu-praemienflaeche')['scope']['excluded_area_type'], 'unproductive_gloez8_area')
        self.assertIn('Prämienzahlung', fact('legu-gloez8-ausschluss')['subject']['label'])
        self.assertNotIn('legume', fact('legu-praemienflaeche')['value'].lower())

    def test_annual_five_crops_and_ten_to_thirty_percent_share(self):
        n = fact('legu-hauptfruchtanzahl')
        self.assertEqual((n['operator'], n['value'], n['unit']), ('gte', 5, 'crop_species'))
        self.assertEqual(n['temporal']['recurrence'], 'annual')
        self.assertEqual(n['scope']['area_basis'], 'arable_land')
        f = fact('legu-hauptfruchtanteil')
        self.assertEqual((f['operator'], f['value'], f['max_value']), ('between', 10, 30))
        self.assertEqual(f['scope']['numerator'], 'each_main_crop')
        self.assertEqual(f['scope']['denominator'], 'arable_land')
        self.assertEqual(f['temporal']['recurrence'], 'annual')

    def test_gross_grained_share_is_arable_land_and_mixture_is_optional(self):
        f = fact('legu-grosskornanteil')
        self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', 10, 'percent'))
        self.assertEqual(f['scope']['denominator'], 'arable_land')
        self.assertIn('large_grained', f['scope']['numerator'])
        self.assertEqual((fact('legu-gemengeoption')['operator'], fact('legu-gemengeoption')['modality']), ('permitted', 'permission'))
        mixture = fact('legu-gemengeanteil')
        self.assertEqual((mixture['operator'], mixture['value']), ('gte', 50))
        self.assertEqual(mixture['scope']['denominator'], 'mixture_area')
        self.assertTrue(mixture['conditional'])
        r = rule('legu-grosskorn-und-gemenge', 'legu-gemenge-bedingungen')
        self.assertEqual(r['implication'], 'necessary_condition')
        required = {fact('legu-gemengeanteil')['id'], fact('legu-gemenge-dokumentation')['id']}
        self.assertEqual(fact_ids(r['then']), required)
        self.assertTrue(evaluate(r['then'], required))
        for missing in required:
            self.assertFalse(evaluate(r['then'], required - {missing}))

    def test_cereal_and_roughage_are_caps_not_required_crop_choices(self):
        for slug, cap, numerator in [('legu-getreideanteil', 66, 'cereals'), ('legu-raufutteranteil', 40, 'roughage_mixtures_containing_legumes')]:
            f = fact(slug)
            self.assertEqual((f['operator'], f['value'], f['unit']), ('lte', cap, 'percent'))
            self.assertEqual(f['scope']['numerator'], numerator)
            self.assertEqual(f['scope']['denominator'], 'arable_land')
        self.assertEqual(fact('legu-nichtproduktive-hauptfrucht')['operator'], 'prohibited')
        self.assertEqual(fact('legu-nichtproduktive-hauptfrucht')['subject']['label'], 'Anrechnung nichtproduktiver Flächen als Hauptfruchtart')

    def test_later_cohorts_override_regular_five_year_commitment(self):
        self.assertEqual(fact('legu-laufzeit-regulaer')['value'], 5)
        for slug, amount in [('legu-laufzeit-2025', 4), ('legu-laufzeit-ab-2026', 3)]:
            f = fact(slug)
            self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', amount, 'year'))
            self.assertTrue(f['conditional'])
        self.assertEqual(fact('legu-kohorte-2025')['value'], '2025-01-01')
        self.assertEqual((fact('legu-kohorte-ab-2026')['operator'], fact('legu-kohorte-ab-2026')['value']), ('gte', '2026-01-01'))
        exception_rule = rule('legu-kulturen-und-laufzeit', 'legu-laufzeit-regelausnahme')
        later = {fact('legu-kohorte-2025')['id'], fact('legu-kohorte-ab-2026')['id']}
        self.assertEqual(exception_rule['exception']['op'], 'any')
        self.assertEqual(fact_ids(exception_rule['exception']), later)
        self.assertFalse(evaluate(exception_rule['exception'], set()))
        for one_cohort in later:
            self.assertTrue(evaluate(exception_rule['exception'], {one_cohort}))
        self.assertIn(exception_rule['id'], fact('legu-laufzeit-regulaer')['exceptions'][0]['rule_ids'])

    def test_early_start_years_do_not_include_2024_and_require_timely_application(self):
        self.assertEqual(fact('legu-fruehbeginn-jahre')['value'], [2023, 2025, 2026, 2027])
        self.assertEqual(fact('legu-fruehbeginn-datum')['value'], '01-01')
        self.assertEqual(fact('legu-fruehbeginn-antrag')['value'], '05-15')
        r = rule('legu-beginn', 'legu-fruehbeginn-voraussetzungen')
        self.assertEqual(r['condition']['op'], 'all')
        expected = {fact('legu-fruehbeginn-jahre')['id'], fact('legu-fruehbeginn-antrag')['id']}
        self.assertEqual(fact_ids(r['condition']), expected)
        for absent in expected:
            self.assertFalse(evaluate(r['condition'], expected - {absent}))
        exception_rule = rule('legu-beginn', 'legu-beginn-ausnahme')
        self.assertEqual(exception_rule['exception']['op'], 'any')
        self.assertFalse(evaluate(exception_rule['exception'], set()))
        self.assertFalse(evaluate(exception_rule['exception'], {fact('legu-fruehbeginn-behoerde')['id']}))
        authorization = fact('legu-fruehbeginn-zulassung-erteilt')
        self.assertEqual(authorization['modality'], 'condition')
        self.assertEqual(authorization['operator'], 'required')
        self.assertTrue(evaluate(exception_rule['exception'], {authorization['id']}))
        self.assertTrue(evaluate(exception_rule['exception'], expected))
        for absent in expected:
            self.assertFalse(evaluate(exception_rule['exception'], expected - {absent}))
        exception = fact('legu-beginn-vor-antrag')['exceptions'][0]
        self.assertIn(authorization['id'], exception['condition_fact_ids'])
        self.assertNotIn(fact('legu-fruehbeginn-behoerde')['id'], exception['condition_fact_ids'])
        self.assertIn(exception_rule['id'], fact('legu-beginn-vor-antrag')['exceptions'][0]['rule_ids'])

    def test_oer2_conditions_remain_required_without_oer2_payment(self):
        self.assertEqual(fact('legu-oer2-immer')['modality'], 'condition')
        self.assertIn('auch ohne', fact('legu-oer2-immer')['subject']['label'])
        self.assertEqual(fact('legu-ohne-oer2')['modality'], 'permission')
        self.assertIn('in jedem Fall', req('legu-oer2-bedingungen')['text'])
        self.assertIn('GAK', req('legu-zusaetzliche-regeln')['text'])
        self.assertIn('Ministerium', req('legu-grosskorn-und-gemenge')['text'])
        self.assertIn('fehlt', req('legu-grosskorn-und-gemenge')['review']['reason'])

    def test_bagatelles_are_annual_money_with_post_award_exceptions(self):
        for slug, amount in [('legu-bagatelle', 200), ('n2k-bagatelle', 150)]:
            f = fact(slug)
            self.assertEqual((f['operator'], f['value'], f['unit']), ('gte', amount, 'EUR/year'))
            self.assertEqual(f['dimension'], 'payment_threshold')
            self.assertEqual(f['exception_status'], 'documented')
            self.assertIn('Unterschreitung', f['exceptions'][0]['label'])
            self.assertIn('unbeachtlich', f['exceptions'][0]['label'])
        self.assertFalse(any(p['basis'] == 'operation' for m in MEASURES.values() for p in m['payments']))

    def test_natura_alternative_national_sites_and_arable_grassland(self):
        self.assertEqual(set(fact('n2k-nutzungsarten')['value']), {'Grünland', 'Ackerflächen'})
        self.assertEqual(set(fact('n2k-schutzgebietskulisse')['value']), {'Natura 2000-Gebiet', 'Naturschutzgebiet des Landes'})
        self.assertEqual(fact('n2k-land-saarland')['value'], 'Saarland')
        r = rule('n2k-kulisse-und-puffer', 'n2k-kulisse-und-beschraenkung')
        need = {fact('n2k-land-saarland')['id'], fact('n2k-schutzgebietskulisse')['id'], fact('n2k-ordnungsrechtliche-beschraenkung')['id']}
        self.assertEqual(fact_ids(r['body']), need)
        self.assertFalse(evaluate(r['body'], need - {fact('n2k-ordnungsrechtliche-beschraenkung')['id']}))

    def test_natura_buffer_is_area_over_perimeter_times_factor(self):
        f = fact('n2k-pufferfaktor')
        self.assertEqual((f['value'], f['unit']), (3.33, 'factor'))
        self.assertIn('Fläche / Umfang', fact('n2k-pufferformel')['value'])
        self.assertIn('3,33', fact('n2k-pufferformel')['value'])
        self.assertIn('indirekt', fact('n2k-pufferbegrenzung')['subject']['label'])
        self.assertIn('Schlages', fact('n2k-pufferbegrenzung')['scope']['applies_when'])
        self.assertIn('höherwertige', fact('n2k-hoeherwertiger-lebensraum')['subject']['label'])

    def test_natura_annual_aid_has_no_aukm_minimum_years_or_early_start_bar(self):
        f = fact('n2k-jaehrlich')
        self.assertEqual((f['value'], f['unit'], f['temporal']['recurrence']), (1, 'year', 'annual'))
        self.assertNotIn(NAT, assigned_measures('common-vorhabensbeginn-kontext'))
        self.assertEqual(fact('n2k-vorhabensbeginn-ausnahme')['modality'], 'exception')
        self.assertIn('nicht', fact('n2k-vorhabensbeginn-ausnahme')['subject']['label'])
        self.assertIn('außerhalb', fact('n2k-keine-gak')['value'])
        self.assertNotIn(NAT, assigned_measures('common-gak-baseline'))

    def test_natura_documentation_is_all_actions_with_date_and_production_on_request(self):
        document = fact('n2k-art-datum-dokumentation')
        self.assertIn('Art und Datum', document['subject']['label'])
        self.assertIn('sämtlicher', document['subject']['label'])
        provide = fact('n2k-dokumentation-vorlegen')
        self.assertTrue(provide['conditional'])
        self.assertIn('Verlangen', provide['scope']['applies_when'])

    def test_natura_examples_do_not_create_general_management_bans(self):
        own = [r for r in ROWS['requirements'] if r['id'].startswith('req-sl-v4-n2k-')]
        practice_topics = {'fertilisation', 'plant_protection', 'mowing', 'grazing'}
        self.assertFalse(any(f['subject']['normalized']['topic'] in practice_topics for r in own for f in r['structured']['facts']))
        self.assertIn('Beispiele', req('n2k-gegenstand-und-arrondierung')['review']['reason'])
        self.assertIn('Schutzgebietsverordnung', fact('n2k-plan-einhalten')['subject']['label'])

    def test_natura_rates_are_alternatives_and_125_requires_gap_change(self):
        payments = MEASURES[NAT]['payments']
        self.assertEqual([(p['amount'], p['kind']) for p in payments], [(200, 'base'), (150, 'variant'), (125, 'variant')])
        self.assertEqual({p['unit'] for p in payments}, {'ha'})
        self.assertEqual({p['period'] for p in payments}, {'year'})
        conditional = next(p for p in payments if p['amount'] == 125)
        self.assertIn('Erst ab entsprechender Änderung des GAP-SP', conditional['conditions'])
        self.assertIn('nicht', conditional['conditions'])
        self.assertEqual(req('n2k-praemien')['review']['status'], 'reviewed_ambiguous')
        self.assertEqual(fact('n2k-oer4-aenderungsvorbehalt')['modality'], 'condition')
        self.assertEqual(fact('n2k-abzug-oer4')['value'], 75)
        self.assertEqual(fact('n2k-abzug-oer5')['value'], 50)
        self.assertEqual(fact('n2k-abzug-oeko')['value'], 50)
        for name in ['oer4', 'oer5', 'oeko']:
            self.assertGreater(fact('n2k-abzug-' + name)['value'], 0)
            self.assertTrue(fact('n2k-abzug-' + name)['conditional'])

    def test_annual_application_deadline_matches_both_programmes(self):
        for slug in ['legu-antragsfrist', 'n2k-antragsfrist']:
            f = fact(slug)
            self.assertEqual((f['operator'], f['value'], f['unit']), ('lte', '05-15', 'date'))
            self.assertEqual(f['temporal']['recurrence'], 'annual')

    def test_rhineland_palatinate_reservation_is_not_natura_eligibility(self):
        self.assertEqual(fact('legu-betriebssitz')['value'], 'Saarland')
        self.assertEqual(set(fact('legu-flaechenlaender')['value']), {'Saarland', 'Rheinland-Pfalz'})
        self.assertEqual(assigned_measures('common-betriebssitzprinzip'), {LEG})
        self.assertEqual(fact('common-rlp-zustimmung')['modality'], 'condition')
        self.assertIn('nicht dokumentiert', fact('common-rlp-zustimmung')['scope']['unresolved'])
        self.assertNotIn('Saarland', req('n2k-empfaenger')['text'])

    def test_prohibited_labels_name_the_activity_without_a_second_negation(self):
        # semantics.factText supplies "nicht zulässig" from the operator.
        # A negative subject label would reverse the human-readable result.
        expected = {
            'legu-ausgleichsausschluss': 'Förderung rechtlich verpflichteter gleichartiger Ausgleichs-/Ersatzflächen oder angemeldeter ökologischer Vorrangflächen',
            'legu-beginn-vor-antrag': 'Vorhabensbeginn vor Antragstellung',
            'legu-gloez8-ausschluss': 'Prämienzahlung für unproduktive GLÖZ-8-Flächen',
            'legu-nichtproduktive-hauptfrucht': 'Anrechnung nichtproduktiver Flächen als Hauptfruchtart',
            'n2k-kein-zusatzausgleich': 'Separater Ausgleich für weitere obligatorische gebietsspezifische Einschränkungen',
            'common-nur-ueber-baseline': 'ELER-Vergütung allein für bereits aus der Konditionalität resultierende Verpflichtungen',
            'common-keine-kuenstlichen-voraussetzungen': 'Erlangen eines Fördervorteils durch Umgehung oder künstlich entgegen Förderzielen geschaffene Voraussetzungen',
        }
        for slug, label in expected.items():
            self.assertEqual(fact(slug)['operator'], 'prohibited')
            self.assertEqual(fact(slug)['subject']['label'], label)

    def test_common_section_boundaries_do_not_capture_successive_provisions(self):
        residence = req('common-betriebssitzprinzip')['text']
        evasion = req('common-umgehungsverbot')['text']
        self.assertIn('4.1.1.12', residence)
        self.assertNotIn('4.1.1.13', residence)
        self.assertNotIn('4.1.1.15', residence)
        self.assertNotIn('4.1.1.17', residence)
        self.assertIn('4.1.1.15', evasion)
        self.assertNotIn('4.1.1.16', evasion)
        self.assertNotIn('4.1.1.17', evasion)
        self.assertEqual({ANNS[a]['page'] for a in req('common-betriebssitzprinzip')['source_refs']}, {80, 81})

    def test_no_unrelated_area_minimum_in_legu_or_natura(self):
        own = [r for r in ROWS['requirements'] if r['id'].startswith(('req-sl-v4-legu-', 'req-sl-v4-n2k-'))]
        minima = [f for r in own for f in r['structured']['facts'] if f.get('dimension') == 'area' and f.get('operator') in {'gte', 'gt'}]
        self.assertEqual(minima, [])


class SaarlandSeplV4CommonAndMatrices(unittest.TestCase):
    def test_same_area_matrix_has_documented_eler_relations(self):
        relations = [r for r in ROWS['relations'] if r['id'].startswith('rel-sl-v4-') and r.get('to')]
        self.assertEqual(len(relations), 18)
        expected_positive = {
            frozenset({'sl-2023-akul-2026', LEG}), frozenset({'sl-2023-mblueh-2026', LEG}),
            *(frozenset({mid, 'sl-2023-oeko-2026'}) for mid in NEW),
        }
        for r in relations:
            pair = frozenset({r['from'], r['to']})
            self.assertEqual(r['type'], 'combinable' if pair in expected_positive else 'incompatible')
            self.assertEqual((r['status'], r['scope']), ('documented', 'same_area'))
            self.assertEqual(r['combination']['mode'], 'not_determined')
            self.assertTrue(any(ANNS[a]['page'] == 77 for a in r['source_refs']))

    def test_oer_matrix_retains_each_declared_cell(self):
        positive = {'akul': {'1a', '2', '7'}, 'mblueh': {'1a', '2', '7'}, 'legu': {'2', '7'}, 'n2k': {'4', '5', '7'}}
        for key, allowed in positive.items():
            for oer in ['1a', '1b', '1c', '1d', '2', '3', '4', '5', '6', '7']:
                r = RELATIONS[f'rel-sl-v4-{key}-oer{oer}-matrix']
                self.assertEqual(r['type'], 'combinable' if oer in allowed else 'incompatible')
                self.assertEqual(r['target_external']['code'], 'ÖR ' + oer)
                self.assertTrue(any(ANNS[a]['page'] == 78 for a in r['source_refs']))
                self.assertEqual(r['combination']['mode'], 'not_determined')

    def test_mblueh_oer2_contradiction_has_both_documented_sources(self):
        matrix = RELATIONS['rel-sl-v4-mblueh-oer2-matrix']
        specific = RELATIONS['rel-sl-v4-mblueh-oer2-fachtext']
        self.assertEqual(matrix['type'], 'combinable')
        self.assertEqual(specific['type'], 'incompatible')
        self.assertEqual(matrix['conflict_group'], specific['conflict_group'])
        self.assertEqual(matrix['status'], 'documented')
        self.assertEqual(specific['status'], 'documented')
        self.assertTrue(any(ANNS[a]['page'] == 113 for a in specific['source_refs']))
        self.assertIn('ungeklärt', specific['combination']['note'])

    def test_multiple_deductions_keep_special_rate_exception_and_gap_precedence(self):
        f = fact('common-abzuege-addieren')
        self.assertIn('Mehr als zwei', f['scope']['applies_when'])
        self.assertEqual(f['exception_status'], 'documented')
        self.assertIn('konkreten Kombinationsfall', f['exceptions'][0]['label'])
        self.assertIn('GAP-SP', fact('common-gap-sp-vorrang')['subject']['label'])
        self.assertNotIn(100, [p['amount'] for p in MEASURES[NAT]['payments']])
        self.assertNotIn(75, [p['amount'] for p in MEASURES[NAT]['payments']])

    def test_recovery_and_interest_thresholds_have_distinct_comparators(self):
        recovery = fact('common-rueckforderungsschwelle')
        interest = fact('common-zinsschwelle')
        self.assertEqual((recovery['operator'], recovery['value']), ('lte', 250))
        self.assertEqual((interest['operator'], interest['value']), ('lt', 250))
        self.assertEqual(recovery['unit'], 'EUR')
        self.assertEqual(interest['unit'], 'EUR')
        self.assertTrue(recovery['conditional'])
        self.assertIn('ha-Schwellenwert', req('common-kleinstbetraege')['text'])

    def test_missing_annexes_remain_unverified_not_zero_payment(self):
        r = req('common-anlagenverweise')
        self.assertEqual(r['review']['status'], 'reviewed_ambiguous')
        self.assertIn('nicht enthalten', r['review']['reason'])
        self.assertEqual({ANNS[a]['page'] for a in r['source_refs']}, {250, 251})
        self.assertFalse(any(p['amount'] == 0 for m in MEASURES.values() for p in m['payments']))

    def test_facts_keep_exact_evidence_with_page_bound_sources(self):
        new_reqs = [r for r in ROWS['requirements'] if r['id'].startswith('req-sl-v4-') and r['id'] in {a['requirement_id'] for a in ROWS['assignments'] if LEG in a['measure_ids'] or NAT in a['measure_ids']}]
        for r in new_reqs:
            for f in r['structured']['facts']:
                e = f['evidence']
                self.assertEqual(e['quote'], r['text'][e['source_span']['start']:e['source_span']['end']])
                self.assertTrue(e['source_refs'])
                for a in e['source_refs']:
                    self.assertEqual(ANNS[a]['doc'], DOC)
                    self.assertTrue(ANNS[a]['boxes'])
                    self.assertTrue(ANNS[a]['text_runs'])


if __name__ == '__main__':
    unittest.main()
