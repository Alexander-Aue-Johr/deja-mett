"""Source-specific condition regressions for KULAP 20.11.2007 A1–A5.

These checks preserve distinctions between an administrative possibility, an
issued permit, a chosen premium and a management alternative. They do not
determine an individual holding's funding eligibility.
"""
import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


def evaluate(node, truth):
    if node['op'] == 'fact':
        return node['fact_id'] in truth
    if node['op'] == 'not':
        return not evaluate(node['arg'], truth)
    values = [evaluate(child, truth) for child in node['args']]
    return all(values) if node['op'] == 'all' else any(values)


def satisfied(rule, truth):
    if rule['kind'] == 'if':
        return not evaluate(rule['condition'], truth) or evaluate(rule['then'], truth)
    if rule['kind'] == 'require':
        return evaluate(rule['body'], truth)
    raise AssertionError(f"Unsupported test rule kind: {rule['kind']}")


class BrandenburgBerlinKULAP2007ACompletionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.assertions = {a['id']: a for a in read('classification_assertions.json')['assertions']}
        cls.annotations = {a['id']: a for a in read('annotations.json')}

    def req(self, code, slug):
        return self.requirements[f'req-bb-kulap-2007-{code}-{slug}']

    def test_a1_application_and_consent_do_not_replace_the_issued_permit(self):
        requirement = self.req('a1', 'pesticides')
        prefix = 'fact-bb-kulap-2007-a1-pesticides-'
        procedural = {prefix + item for item in ('reason', 'request', 'approval')}
        issued = prefix + 'permit-issued'
        rules = {r['id'].removeprefix('rule-bb-kulap-2007-a1-pesticides-'): r
                 for r in requirement['structured']['rules']}
        exception = rules['exception']['exception']
        use_permission = rules['permit']['condition']
        possible = rules['authorization-possible']['condition']

        # All three procedural prerequisites still do not authorize application.
        self.assertTrue(evaluate(possible, procedural))
        self.assertFalse(evaluate(exception, procedural))
        self.assertFalse(evaluate(use_permission, procedural))
        self.assertTrue(evaluate(exception, procedural | {issued}))
        self.assertTrue(evaluate(use_permission, procedural | {issued}))
        for missing in procedural:
            self.assertFalse(evaluate(exception, (procedural | {issued}) - {missing}))

        facts = {f['id']: f for f in requirement['structured']['facts']}
        possible_fact = facts[prefix + 'authorization-possible']
        self.assertEqual(possible_fact['subject']['normalized']['topic'], 'approvals')
        self.assertNotEqual(possible_fact['subject']['normalized']['action'], 'apply_pesticides')
        self.assertEqual(facts[issued]['modality'], 'condition')
        self.assertEqual(facts[prefix + 'permit']['subject']['normalized']['action'], 'apply_pesticides')
        self.assertNotEqual(rules['authorization-possible']['then']['fact_id'], issued)

    def test_a3_device_choice_is_required_only_for_the_selected_addon(self):
        requirement = self.req('a3', 'mower-addon')
        rule = requirement['structured']['rules'][0]
        prefix = 'fact-bb-kulap-2007-a3-mower-addon-'
        selected = prefix + 'addon-selected'
        device_ids = {f['id'] for f in requirement['structured']['facts']
                      if f['subject']['normalized'].get('topic') == 'machinery'}
        self.assertEqual(len(device_ids), 2)
        self.assertEqual(rule['kind'], 'if')
        self.assertEqual(rule['implication'], 'necessary_condition')
        self.assertTrue(satisfied(rule, set()))
        self.assertFalse(satisfied(rule, {selected}))
        for device in device_ids:
            self.assertTrue(satisfied(rule, {selected, device}))
            # Having the machinery does not select or promise the premium.
            self.assertFalse(evaluate(rule['condition'], {device}))

    def test_a3_grazing_does_not_activate_mowing_geometry(self):
        requirement = self.req('a3', 'mowing-blocks')
        rules = {r['id'].removeprefix('rule-bb-kulap-2007-a3-mowing-blocks-'): r
                 for r in requirement['structured']['rules']}
        prefix = 'fact-bb-kulap-2007-a3-mowing-blocks-'
        mowing = prefix + 'mowing-operation'
        wide = prefix + 'trigger-width'
        direction = prefix + 'inside-out'
        block_rule = rules['large-parcel']
        direction_rule = rules['direction']

        for grazing_only in (set(), {wide}):
            self.assertFalse(evaluate(block_rule['condition'], grazing_only))
            self.assertFalse(evaluate(direction_rule['condition'], grazing_only))
            self.assertTrue(all(satisfied(r, grazing_only) for r in rules.values()))

        # Narrow mowing still needs its direction, without the wide-field rules.
        self.assertFalse(evaluate(block_rule['condition'], {mowing}))
        self.assertTrue(evaluate(direction_rule['condition'], {mowing}))
        self.assertFalse(satisfied(direction_rule, {mowing}))
        self.assertTrue(satisfied(direction_rule, {mowing, direction}))

        wide_mowing = {mowing, wide, direction}
        self.assertTrue(evaluate(block_rule['condition'], wide_mowing))
        self.assertFalse(satisfied(block_rule, wide_mowing))
        block_conditions = {prefix + suffix for suffix in ('blocks', 'block-width', 'strip-width', 'retain-strip')}
        self.assertTrue(satisfied(block_rule, wide_mowing | block_conditions))
        for missing in block_conditions:
            self.assertFalse(satisfied(block_rule, (wide_mowing | block_conditions) - {missing}))

    def test_a2_flyer_start_is_an_absolute_year_and_not_the_guideline_period(self):
        fact = self.req('a2', 'supp-option-start')['structured']['facts'][0]
        self.assertEqual((fact['kind'], fact['dimension'], fact['unit']),
                         ('date', 'calendar_year', 'calendar_year'))
        self.assertEqual((fact['operator'], fact['value']), ('eq', 2008))
        measure = read('measures/bb-2007-kulap-a2-2007.json')
        self.assertEqual(measure['period_id'], 'p2007')
        self.assertIn('2007', measure['edition'])

    def test_mandatory_animal_contexts_do_not_imply_a_specific_species(self):
        expected = {
            'cla-bb-kulap-2007-60e881f655baadc6': 'measure',
            'cla-bb-kulap-2007-af2a100e92ec5695': 'measure',
            'cla-bb-kulap-2007-3d7d80c79cb00861': 'plot',
            'cla-bb-kulap-2007-dc22274020d94047': 'plot',
        }
        for aid, scope in expected.items():
            assertion = self.assertions[aid]
            self.assertIsNone(assertion['class_id'])
            self.assertEqual(assertion['context']['scope'], scope)
            self.assertFalse(assertion['context']['conditional'])
            self.assertEqual(assertion['context']['applicability'], 'applicable')

    def test_stocking_contexts_cover_the_company_and_preserve_class_boundaries(self):
        for fact_id, count, classes in [
            ('fact-bb-kulap-2007-a1-holding-stocking-range', 4,
             {None, 'jrc:A8', 'eurostat:animals:A0010'}),
            ('fact-bb-kulap-2007-a4-stocking-holding-min', 2,
             {'jrc:A8', 'eurostat:animals:A0010'}),
        ]:
            assertions = [a for a in self.assertions.values() if a.get('fact_id') == fact_id]
            self.assertEqual(len(assertions), count)
            self.assertEqual({a['class_id'] for a in assertions}, classes)
            for assertion in assertions:
                self.assertEqual(assertion['context']['scope'], 'measure')
                self.assertIn('gesamten Unternehmens', assertion['context']['qualification'])
                self.assertIn('Futterfläche', assertion['context']['qualification'])
                if '-a4-' in fact_id:
                    self.assertIn('einschließlich der beantragten Pflegefläche',
                                  assertion['context']['qualification'])

    def test_a2_shortened_flyer_wording_is_context_and_does_not_broaden_the_rule(self):
        context = self.req('a2', 'supp-grazing-wording')
        main = self.req('a2', 'extensive-grazing-manure')
        self.assertEqual(context['role'], 'source_context')
        self.assertFalse(context['structured']['facts'])
        self.assertFalse(context['structured']['rules'])
        self.assertIn('Bei extensiver Wei-', context['text'])
        self.assertIn('besonders extensive Verfahren', main['text'])
        source_pages = {(self.annotations[aid]['doc'], self.annotations[aid]['page'])
                        for aid in context['source_refs']}
        self.assertEqual(source_pages, {('doc-supp-bb-kennarten-2007', 1),
                                       ('doc-bb-kulap-2007-fassung-2007', 7)})
        self.assertEqual(len(main['structured']['rules']), 1)
        self.assertEqual(main['structured']['rules'][0]['kind'], 'if')
        self.assertIn(context['id'], read('measures/bb-2007-kulap-a2-2007.json')['requirement_ids'])


if __name__ == '__main__':
    unittest.main()
