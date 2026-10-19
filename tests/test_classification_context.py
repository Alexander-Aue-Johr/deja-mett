"""Scientific boundaries of source-bound contexts and label projections."""
import copy
import unittest

from tools.classification_context import (
    classification_context_index, project_classification_context,
    validate_classification_context_index, validate_context,
    measure_classification_projection,
)
from tools.classification_rules import category_fact_matches, rule_context, typed_fact_species
from tools.catalog_projection import project_annotation_owners
from tools.validate_classification_review import (
    classification_coverage, project_classification_coverage, validate_classification_review,
)


def context(**overrides):
    return {'role': 'management', 'scope': 'plot', 'evidence_kind': 'explicit_mention',
            'mapping_status': 'exact',
            'review': {'source': 'retained_excerpt', 'taxonomy': 'machine_reviewed', 'human': 'not_reviewed'},
            **overrides}


def sample():
    measures = [
        {'id': key, 'code': key.upper(), 'period_id': 'p', 'edition': 'edition',
         'title': key, 'requirement_ids': ['r'], 'source_documents': ['doc'],
         'title_source_refs': ['title-' + key]}
        for key in ('base', 'child', 'grandchild', 'shared', 'heading', 'unknown')]
    fact = {'id': 'f', 'kind': 'action', 'modality': 'obligation',
            'subject': {'label': 'Beweiden'}, 'operator': 'required',
            'evidence': {'source_refs': ['source'], 'quote': 'Die Fläche ist zu beweiden.'}}
    assertion = {'id': 'a', 'scheme': 'jrc', 'class_id': 'jrc:G21', 'relation': 'practice_reference',
                 'measure_ids': [m['id'] for m in measures], 'requirement_id': 'r', 'fact_id': 'f',
                 'facet_fact_ids': [], 'status': 'proposed', 'source_refs': ['source'],
                 'rule_context': [], 'context': context()}
    return {
        'documents': [{'id': 'doc', 'page_count': 3, 'sha256': 'a' * 64}],
        'measures': measures,
        'requirements': [{'id': 'r', 'text': 'Die Fläche ist zu beweiden.', 'source_refs': ['source'],
                          'structured': {'facts': [fact], 'rules': []}}],
        'annotations': [{'id': 'source', 'doc': 'doc', 'page': 2, 'text': 'Die Fläche ist zu beweiden.'}]
                       + [{'id': 'title-' + m['id'], 'doc': 'doc', 'page': 1} for m in measures],
        'relations': [{'id': 'c-b', 'from': 'child', 'to': 'base', 'type': 'extends', 'status': 'documented'},
                      {'id': 'g-c', 'from': 'grandchild', 'to': 'child', 'type': 'extends', 'status': 'documented'}],
        'requirement_applicability': {'groups': [
            {'id': 'base-group', 'kind': 'measure_parent', 'parent_measure_id': 'base'},
            {'id': 'child-group', 'kind': 'measure_parent', 'parent_measure_id': 'child'},
            {'id': 'heading-group', 'kind': 'source_parent'}], 'assignments': [
                {'requirement_id': 'r', 'measure_ids': ['base'], 'scope': 'direct'},
                {'requirement_id': 'r', 'measure_ids': ['child'], 'scope': 'parent', 'group_id': 'base-group'},
                {'requirement_id': 'r', 'measure_ids': ['grandchild'], 'scope': 'parent', 'group_id': 'child-group'},
                {'requirement_id': 'r', 'measure_ids': ['shared'], 'scope': 'common'},
                {'requirement_id': 'r', 'measure_ids': ['heading'], 'scope': 'parent', 'group_id': 'heading-group'},
                {'requirement_id': 'r', 'measure_ids': ['unknown'], 'scope': 'unresolved'}]},
        'vocabularies': {'capri': [{'id': 'capri:regio_row:SHEP'}],
                         'jrc': [{'id': 'jrc:G21'}, {'id': 'jrc:F112'}, {'id': 'jrc:G24'}],
                         'jrc_csp': [], 'eurostat_animals': [{'id': 'eurostat:animals:A4100', 'taxonomy_version': 'v'}]},
        'classification_assertions': {'schema_version': '2.0.0', 'context_model_version': '1.0.0', 'assertions': [assertion]},
        'classification_review': {'schema_version': '1.0.0', 'reviewed_at': '2026-10-19',
            'method': 'retained_source_context_review', 'scope_note': 'Original PDF not available in this fixture.',
            'documents': [{'document_id': 'doc', 'source_status': 'missing_original', 'review_status': 'retained_excerpts'}],
            'open_contexts': [], 'coverage_limits': ['The original PDF could not be reviewed.']},
    }


def record(data, mid='base', aid='a'):
    return classification_context_index(data)['by_measure'][mid][aid]


class ClassificationContextTests(unittest.TestCase):
    def test_only_missing_main_action_terms_are_derived_once_without_changing_sources(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        fact = data['requirements'][0]['structured']['facts'][0]
        fact['subject'] = {'label': 'Beim ersten Schnitt mulchen', 'normalized': {'topic': 'mowing'}}
        fact['modality'] = 'prohibition'
        explicit = copy.deepcopy(assertion)
        explicit.update(id='explicit', facet_terms={'action': [{'id': 'action:reviewed', 'label': 'Geprüfte Tätigkeit'}]})
        temporal = copy.deepcopy(assertion)
        temporal.update(id='temporal', fact_id='date')
        unrelated = copy.deepcopy(assertion)
        unrelated.update(id='unrelated', fact_id='other')
        data['classification_assertions']['assertions'].extend([explicit, temporal, unrelated])
        data['requirements'][0]['structured']['facts'].extend([
            {'id': 'date', 'kind': 'date', 'subject': {'label': 'Mulchen ab Termin'}},
            {'id': 'other', 'kind': 'action', 'subject': {'label': 'Weitere Auflage'}},
        ])
        original_assertions = copy.deepcopy(data['classification_assertions'])
        original_requirements = copy.deepcopy(data['requirements'])
        index = classification_context_index(data)
        self.assertEqual('1.1.0', index['schema_version'])
        self.assertEqual({'a': {'action': [{'id': 'action:mulch', 'label': 'Mulchen'}]}}, index['fact_terms'])
        self.assertEqual(original_assertions, data['classification_assertions'])
        self.assertEqual(original_requirements, data['requirements'])
        self.assertEqual('1.0.0', data['classification_assertions']['context_model_version'])
        project_classification_context(data)
        self.assertEqual([], validate_classification_context_index(data))
        data['classification_context_index']['fact_terms']['a']['action'][0]['id'] = 'action:mow'
        self.assertTrue(validate_classification_context_index(data), 'An incorrect derived activity fails integrity validation')

    def test_payment_disjunction_is_not_a_reviewed_management_alternative(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        assertion['rule_context'] = [{'rule_id': 'payment', 'branch': 'then',
                                      'negated': False, 'alternative': True}]
        assertion['context'].update(position='fact', conditional=False,
            qualification='The ANY belongs to a payment exception. This edition requires annual mowing.')
        projected = record(data)
        self.assertEqual(['fact'], projected['positions'])
        self.assertFalse(projected['conditional'])
        self.assertTrue(projected['default_visible'])
        self.assertTrue(assertion['rule_context'][0]['alternative'])

    def test_own_actual_parent_and_distant_ancestor_stay_distinct(self):
        data = sample()
        own, parent, ancestor = (record(data, mid) for mid in ('base', 'child', 'grandchild'))
        self.assertEqual(('measure', 'direct_parent', 'ancestor'),
                         (own['origin'], parent['origin'], ancestor['origin']))
        self.assertEqual(['child', 'base'], parent['inheritance_path'])
        self.assertEqual(['grandchild', 'child', 'base'], ancestor['inheritance_path'])
        self.assertTrue(own['default_visible'])
        self.assertTrue(parent['default_visible'])
        self.assertFalse(ancestor['default_visible'])
        self.assertEqual('base', ancestor['origin_measure_id'])

    def test_source_heading_is_not_a_measure_parent(self):
        self.assertEqual('shared_rule', record(sample(), 'heading')['origin'])
        self.assertEqual('shared_rule', record(sample(), 'shared')['origin'])
        self.assertEqual('unresolved', record(sample(), 'unknown')['origin'])
        self.assertFalse(record(sample(), 'heading')['default_visible'])

    def test_title_and_facts_from_two_own_requirements_share_measure_origin(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        assertion.pop('requirement_id'); assertion.pop('fact_id')
        assertion['measure_ids'] = ['base']
        assertion['context']['meaning'] = 'obligation'
        assertion['source_refs'] = ['title-base', 'source', 'second-fact-source']
        data['measures'][0]['requirement_ids'].append('second')
        data['requirements'].append({'id': 'second', 'source_refs': ['second-source'],
            'structured': {'facts': [{'id': 'second-fact', 'evidence': {
                'source_refs': ['second-fact-source']}}], 'rules': []}})
        data['annotations'].extend([{'id': ref, 'doc': 'doc', 'page': 2}
                                    for ref in ('second-source', 'second-fact-source')])
        data['requirement_applicability']['assignments'].append(
            {'requirement_id': 'second', 'measure_ids': ['base'], 'scope': 'direct'})
        found = record(data)
        self.assertEqual(('measure', 'applicable', 'base'),
                         (found['origin'], found['applicability'], found['origin_measure_id']))
        self.assertTrue(found['default_visible'])
        self.assertEqual(assertion['source_refs'], found['source_refs'])
        self.assertNotIn('requirement_id', assertion)

    def test_own_title_plus_shared_rule_remains_unresolved(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        assertion.pop('requirement_id'); assertion.pop('fact_id')
        assertion['measure_ids'] = ['base']
        assertion['context']['meaning'] = 'obligation'
        assertion['source_refs'] = ['title-base', 'source']
        data['requirement_applicability']['assignments'][0]['scope'] = 'common'
        found = record(data)
        self.assertEqual(('unresolved', 'unresolved'), (found['origin'], found['applicability']))
        self.assertFalse(found['default_visible'])

    def test_reference_with_own_and_shared_owners_is_ambiguous(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        assertion.pop('requirement_id'); assertion.pop('fact_id')
        assertion['measure_ids'] = ['base']
        assertion['context']['meaning'] = 'obligation'
        assertion['source_refs'] = ['title-base']
        data['requirements'][0]['source_refs'].append('title-base')
        data['requirement_applicability']['assignments'][0]['scope'] = 'common'
        self.assertEqual('unresolved', record(data)['origin'])
        self.assertFalse(record(data)['default_visible'])

    def test_actual_inherited_requirement_does_not_need_canonical_child_copies(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['measure_ids'] = ['base']
        project_classification_context(data)
        entries = data['classification_context_index']['by_measure']
        self.assertEqual(['base'], a['measure_ids'])
        self.assertIn('a', entries['child'])
        self.assertIn('a', entries['grandchild'])
        self.assertNotIn('a', entries['shared'])
        self.assertNotIn('a', entries['heading'])
        self.assertNotIn('a', entries['unknown'])
        project_annotation_owners(data)
        owners = next(a['owners'] for a in data['annotations'] if a['id'] == 'source')
        self.assertEqual({'base', 'child', 'grandchild'},
                         {o['measure_id'] for o in owners if o['kind'] == 'classification_assertion'})
        project_classification_coverage(data)
        self.assertEqual(1, next(m['assertion_count'] for m in data['classification_coverage']['measures'] if m['measure_id'] == 'child'))

    def test_actual_inheritance_honors_statement_fact_restrictions(self):
        data = sample()
        data['classification_assertions']['assertions'][0]['measure_ids'] = ['base']
        data['requirements'][0]['structured']['facts'][0]['applies_to'] = {'excluded_measure_ids': ['child']}
        entries = classification_context_index(data)['by_measure']
        self.assertNotIn('a', entries['child'])
        self.assertNotIn('a', entries['grandchild'])

    def test_common_rule_on_parent_cannot_become_childs_own_subject(self):
        data = sample()
        data['requirement_applicability']['assignments'][0]['scope'] = 'common'
        self.assertEqual('shared_rule', record(data, 'child')['origin'])
        self.assertEqual('shared_rule', record(data, 'grandchild')['origin'])
        self.assertFalse(record(data, 'child')['default_visible'])

    def test_similar_codes_and_taxonomy_parents_do_not_create_inheritance(self):
        data = sample()
        data['relations'] = [{'from': 'child', 'to': 'base', 'type': 'same_as', 'status': 'documented'}]
        data['measures'][1]['code'] = 'BASE-1'
        self.assertEqual('unresolved', record(data, 'child')['origin'])
        data['relations'][0]['type'] = 'extends'
        data['measures'][0]['edition'] = 'other edition'
        self.assertEqual('unresolved', record(data, 'child')['origin'])

    def test_foreign_document_cannot_become_an_own_or_inherited_label(self):
        for fact_bound in (True, False):
            with self.subTest(fact_bound=fact_bound):
                data = sample()
                assertion = data['classification_assertions']['assertions'][0]
                data['measures'][0]['source_documents'] = ['another-edition']
                assertion['context']['applicability'] = 'applicable'
                if not fact_bound:
                    assertion.pop('requirement_id')
                    assertion.pop('fact_id')
                    assertion['context']['meaning'] = 'obligation'
                    # A wrong direct source_ref is still not evidence of the
                    # declared document edition, even when it is an own title.
                    data['measures'][0]['title_source_refs'] = ['source']
                project_classification_context(data)
                entry = data['classification_context_index']['by_measure']['base']['a']
                self.assertEqual(('unresolved', 'unresolved', False),
                                 (entry['origin'], entry['applicability'], entry['default_visible']))
                self.assertEqual(['source'], entry['source_refs'])
                self.assertIn('Quellenfassung', entry['default_reason'])
                self.assertEqual([], next(c['class_ids'] for c in data['measures'][0]['classifications']
                                          if c['scheme'] == 'jrc'))
                if fact_bound:
                    for mid in ('child', 'grandchild'):
                        inherited = data['classification_context_index']['by_measure'][mid]['a']
                        self.assertEqual('unresolved', inherited['applicability'])
                        self.assertFalse(inherited['default_visible'])

    def test_eligibility_option_is_not_compulsory_husbandry(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['context'].update(role='eligible_land_use', meaning='eligibility', scope='land_use', conditional=True)
        found = record(data)
        self.assertEqual('land_use', found['display_group'])
        self.assertFalse(found['default_visible'])
        self.assertEqual('conditional', found['applicability'])

    def test_alternative_condition_and_exception_use_rule_positions(self):
        data = sample()
        req = data['requirements'][0]
        req['structured']['facts'].append({'id': 'other', 'modality': 'obligation'})
        req['structured']['rules'] = [{'id': 'r-or', 'kind': 'any', 'args': [
            {'op': 'fact', 'fact_id': 'f'}, {'op': 'fact', 'fact_id': 'other'}]}]
        a = data['classification_assertions']['assertions'][0]
        a['rule_context'] = rule_context(req, 'f')
        self.assertEqual('alternative', record(data)['position'])
        self.assertEqual('alternative', record(data)['marker'])
        self.assertTrue(record(data)['default_visible'])
        a['rule_context'] = [{'rule_id': 'if', 'branch': 'condition', 'negated': False, 'alternative': False}]
        self.assertEqual('condition', record(data)['position'])
        self.assertFalse(record(data)['default_visible'])
        a['context'].update(role='stocking_requirement', meaning='condition')
        self.assertTrue(record(data)['default_visible'])
        a['context'].update(meaning='exception')
        self.assertEqual('exception', record(data)['position'])
        self.assertFalse(record(data)['default_visible'])

    def test_formal_common_applicability_does_not_claim_actual_plot_condition(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['context'].update(scope='plot', conditional=True)
        found = record(data, 'shared')
        self.assertEqual('shared_rule', found['origin'])
        self.assertEqual('plot', found['scope'])
        self.assertEqual('conditional', found['applicability'])
        self.assertTrue(found['characterizing'])
        self.assertFalse(found['default_visible'])
        self.assertNotIn('holding_affected', found)

    def test_not_applicable_fact_never_enters_class_membership(self):
        data = sample()
        data['requirements'][0]['structured']['facts'][0]['applies_to'] = {'excluded_measure_ids': ['base']}
        self.assertEqual('not_applicable', record(data)['applicability'])
        self.assertFalse(record(data)['default_visible'])
        project_classification_context(data)
        cls = next(c for c in data['measures'][0]['classifications'] if c['scheme'] == 'jrc')
        self.assertEqual([], cls['class_ids'])

    def test_forbidden_livestock_and_a_jrc_definition_ban_are_different(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['scheme'] = 'eurostat_animals'; a['class_id'] = 'eurostat:animals:A4100'
        a['context']['meaning'] = 'prohibition'
        self.assertFalse(record(data)['default_visible'])
        self.assertEqual('prohibition', record(data)['marker'])
        a['scheme'] = 'jrc'; a['class_id'] = 'jrc:F112'
        self.assertTrue(record(data)['default_visible'])
        self.assertEqual('prohibition', record(data)['marker'])
        a['class_id'] = 'jrc:G24'  # reseeding itself is not a definition of no reseeding
        self.assertFalse(record(data)['default_visible'])

    def test_permission_mention_and_no_exclusion_never_collapse(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        for meaning in ('permission', 'description', 'not_excluded'):
            a['context']['meaning'] = meaning
            self.assertEqual(meaning, record(data)['meaning'])
            self.assertFalse(record(data)['default_visible'])
        a['context'].update(meaning='description', role='funding_object')
        self.assertTrue(record(data)['default_visible'])

    def test_source_defined_practice_bans_keep_their_negative_meaning(self):
        data = sample()
        assertion = data['classification_assertions']['assertions'][0]
        assertion['context']['meaning'] = 'prohibition'
        # These source definitions describe restrictions themselves. A
        # positive grazing obligation or a quantity limit is a different class.
        for code in ('G12', 'G223', 'W127', 'W131', 'W132', 'P24', 'F13', 'A1X', 'A11'):
            with self.subTest(code=code):
                assertion['class_id'] = f'jrc:{code}'
                self.assertTrue(record(data)['default_visible'])
                self.assertEqual('prohibition', record(data)['marker'])
        for code in ('G11', 'P22', 'F12X'):
            assertion['class_id'] = f'jrc:{code}'
            self.assertFalse(record(data)['default_visible'])
        assertion['class_id'] = 'jrc:W132'
        assertion['context']['mapping_status'] = 'open'
        self.assertFalse(record(data)['default_visible'])

    def test_conservation_target_has_no_positive_husbandry_default(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['scheme'] = 'eurostat_animals'; a['class_id'] = 'eurostat:animals:A4100'
        a['context']['role'] = 'conservation_target'
        self.assertEqual('conservation', record(data)['display_group'])
        self.assertEqual('conservation_target', record(data)['marker'])
        self.assertFalse(record(data)['default_visible'])

    def test_explicit_nc_ranges_are_searchable_without_invented_expansion(self):
        data = sample()
        data['requirements'][0]['structured']['facts'][0]['evidence']['quote'] = 'Förderfähig: NC 441 – 443, 455, 460.'
        self.assertEqual(['441–443', '455', '460'], record(data)['land_use_codes'])
        self.assertNotIn('442', record(data)['land_use_codes'])
        data['requirements'][0]['structured']['facts'].append({
            'id': 'unrelated', 'evidence': {'quote': 'Nicht zugeordnet: NC 777.'}})
        self.assertNotIn('777', record(data)['land_use_codes'])

    def test_nc_tokens_follow_the_bound_part_fact_not_the_whole_pdf_paragraph(self):
        data = sample()
        data['annotations'][0]['quote'] = (
            'Sommerweiden für Wanderschafe (NC 460). '
            'Andere Nutzungen: NC 441, 451–455. Hopfen: NC 856.')
        fact = data['requirements'][0]['structured']['facts'][0]
        fact['evidence']['quote'] = 'Sommerweiden für Wanderschafe (NC 460).'
        self.assertEqual(['460'], record(data)['land_use_codes'])
        # A reviewed sheep subfact without an individual code binding must not
        # acquire every code from the surrounding collective list.
        fact['evidence']['quote'] = 'Sommerweiden für Wanderschafe'
        self.assertEqual([], record(data)['land_use_codes'])

    def test_nc_projection_uses_an_exact_fact_span_when_no_quote_is_stored(self):
        data = sample()
        text = 'Grünland ist hier nicht anrechenbar. Bei Hopfentechnik nur NC 856.'
        data['requirements'][0]['text'] = text
        data['annotations'][0]['quote'] = text
        fact = data['requirements'][0]['structured']['facts'][0]
        fact['evidence'].pop('quote')
        fact['evidence']['source_span'] = {'start': 0, 'end': text.index(' Bei')}
        self.assertEqual([], record(data)['land_use_codes'])
        fact['evidence']['source_span'] = {'start': text.index('Bei'), 'end': len(text)}
        self.assertEqual(['856'], record(data)['land_use_codes'])

    def test_nc_subfact_can_share_the_original_list_prefix_without_other_options(self):
        data = sample()
        text = 'Förderfähig sind NC 441–443, 451, 452 und 460; Prämie 450 EUR.'
        data['requirements'][0]['text'] = text
        data['annotations'][0]['quote'] = text
        fact = data['requirements'][0]['structured']['facts'][0]
        quote = '451, 452'
        fact['evidence'].update(quote=quote, source_span={
            'start': text.index(quote), 'end': text.index(quote) + len(quote)})
        self.assertEqual(['451', '452'], record(data)['land_use_codes'])
        self.assertNotIn('441–443', record(data)['land_use_codes'])
        self.assertNotIn('460', record(data)['land_use_codes'])
        # A stale or imprecise location must not lend its prefix to the quote.
        fact['evidence']['source_span']['start'] -= 1
        self.assertEqual([], record(data)['land_use_codes'])

    def test_numbers_and_partial_nc_ranges_do_not_become_independent_codes(self):
        data = sample()
        text = 'NC 441–443; Prämie 450 EUR.'
        data['requirements'][0]['text'] = text
        data['annotations'][0]['quote'] = text
        fact = data['requirements'][0]['structured']['facts'][0]
        for quote in ['443', '450']:
            fact['evidence'].update(quote=quote, source_span={
                'start': text.index(quote), 'end': text.index(quote) + len(quote)})
            self.assertEqual([], record(data)['land_use_codes'])

    def test_duplicate_class_uses_own_evidence_without_display_affecting_membership(self):
        data = sample()
        common = copy.deepcopy(data['classification_assertions']['assertions'][0])
        common.update(id='a-common', measure_ids=['base'])
        common.pop('requirement_id'); common.pop('fact_id')
        common['context'].update(meaning='obligation', source_kind='linked_source')
        common['source_refs'] = ['title-base']
        data['classification_assertions']['assertions'].append(common)
        project_classification_context(data)
        jrc = next(c for c in data['measures'][0]['classifications'] if c['scheme'] == 'jrc')
        self.assertEqual(['jrc:G21'], jrc['class_ids'])
        self.assertEqual('a', jrc['evidence_by_class'][0]['assertion_id'])
        self.assertEqual(['source'], jrc['evidence_by_class'][0]['source_refs'])
        index = copy.deepcopy(data['classification_context_index'])
        for entries in index['by_measure'].values():
            for entry in entries.values():
                entry['default_visible'] = False
        self.assertEqual({m['id']: m['classifications'] for m in data['measures']},
                         measure_classification_projection(data, index))

    def test_model_validation_does_not_convert_machine_review_to_human_approval(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        annotation_map = {s['id']: s for s in data['annotations']}
        self.assertEqual([], validate_context(a, {'jrc:G21'}, annotation_map, data))
        a['context']['review']['human'] = 'approved'
        self.assertTrue(any('identified human' in error for error in validate_context(a, {'jrc:G21'}, annotation_map, data)))
        a['context']['review']['human'] = 'not_reviewed'
        a['context']['value'] = 12
        self.assertTrue(any('rule trees' in error for error in validate_context(a, {'jrc:G21'}, annotation_map, data)))

    def test_assertion_cannot_claim_pdf_review_when_its_original_is_missing(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['context']['review']['source'] = 'pdf_text'
        annotations = {row['id']: row for row in data['annotations']}
        self.assertTrue(any('current original-document review' in e for e in validate_context(a, {'jrc:G21'}, annotations, data)))

    def test_open_candidate_can_keep_code_without_becoming_assigned_or_visible(self):
        data = sample()
        a = data['classification_assertions']['assertions'][0]
        a['context'].update(mapping_status='open', qualification='Broad wording cannot decide the narrower class.')
        self.assertFalse(record(data)['default_visible'])
        project_classification_context(data)
        self.assertEqual([], next(c for c in data['measures'][0]['classifications'] if c['scheme'] == 'jrc')['class_ids'])
        self.assertEqual('jrc:G21', a['class_id'])

    def test_projection_is_repeatable_and_detects_stale_parent_scope(self):
        data = sample()
        before = copy.deepcopy(data)
        self.assertEqual(classification_context_index(data), classification_context_index(data))
        self.assertEqual(data, before)
        project_classification_context(data)
        self.assertEqual([], validate_classification_context_index(data))
        data['requirement_applicability']['assignments'][0]['scope'] = 'common'
        self.assertTrue(validate_classification_context_index(data))

    def test_broad_animals_never_generate_specific_species(self):
        fact = {'id': 'rgv', 'subject': {'label': 'Raufutterfresserbesatz',
                'normalized': {'topic': 'livestock_husbandry'}}, 'unit': 'rgv/ha', 'value': 0.5}
        for scheme, codes in [('capri', ['CATT', 'SHEP', 'GOAT', 'BUFF', 'EUQI']),
                              ('jrc_csp', ['DCOW', 'OCAT', 'SHGT', 'HENS', 'PIGS', 'OPOU'])]:
            for code in codes:
                self.assertFalse(category_fact_matches(code, fact, {}, scheme, species_resolver=typed_fact_species), (scheme, code))
        self.assertTrue(category_fact_matches('ANIT', fact, {}, 'capri', species_resolver=typed_fact_species))

class ClassificationCoverageTests(unittest.TestCase):
    def test_missing_originals_have_complete_inventory_but_zero_pdf_review(self):
        data = sample()
        project_classification_context(data)
        project_annotation_owners(data)
        project_classification_coverage(data)
        coverage = data['classification_coverage']
        self.assertEqual({'document_count': 1, 'measure_count': 6, 'expected_pages': 3,
                          'pdf_reviewed_pages': 0, 'original_pdf_review_complete': False}, coverage['summary'])
        self.assertEqual({m['id'] for m in data['measures']}, {m['measure_id'] for m in coverage['measures']})
        self.assertEqual([], validate_classification_review(data))
        self.assertTrue(all(not m['original_pdf_review_complete'] for m in coverage['measures']))

    def test_new_measure_and_document_cannot_be_silently_omitted(self):
        data = sample()
        data['measures'].append({'id': 'new', 'requirement_ids': [], 'source_documents': ['new-doc']})
        data['documents'].append({'id': 'new-doc', 'page_count': 2})
        coverage = classification_coverage(data)
        self.assertEqual(7, coverage['summary']['measure_count'])
        self.assertEqual(2, coverage['summary']['document_count'])
        self.assertEqual(['new-doc'], next(m['document_ids'] for m in coverage['measures'] if m['measure_id'] == 'new'))
        self.assertTrue(any('every original document' in error for error in validate_classification_review(data)))

    def test_missing_pdf_cannot_claim_physical_page_review(self):
        data = sample()
        data['classification_review']['documents'][0]['pdf_reviewed_ranges'] = [[1, 3]]
        data['classification_review']['documents'][0]['review_status'] = 'pdf_text'
        errors = validate_classification_review(data)
        self.assertTrue(any('missing PDF' in error for error in errors))
        self.assertTrue(any('missing/unreadable' in error for error in errors))


if __name__ == '__main__':
    unittest.main()
