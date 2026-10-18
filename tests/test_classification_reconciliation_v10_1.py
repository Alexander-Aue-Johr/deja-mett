"""Guard the two source-specific date bindings lost by duplicate label removal."""
import copy
import json
from pathlib import Path
import unittest

from tools.enrich_classifications_v10_1 import (jrc_match_v10_1, category_match_v10_1,
    REVIEWED_MOWING_WINDOWS, REVIEWED_CROP_SHARES, REVIEWED_GRAZING_DENSITY,
    REVIEWED_ARABLE_SEED_MIXTURES)

ROOT = Path(__file__).resolve().parents[1]


class ReconciledClassificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in json.loads((ROOT/'data/requirements.json').read_text(encoding='utf-8'))}

    def test_both_source_bound_prohibited_windows_keep_g221(self):
        for fid, (rid, _) in REVIEWED_MOWING_WINDOWS.items():
            req = self.requirements[rid]
            fact = next(f for f in req['structured']['facts'] if f['id'] == fid)
            self.assertTrue(jrc_match_v10_1('G221', fact, req))
            self.assertEqual(fact['modality'], 'prohibition')
            self.assertEqual(fact['subject']['id'], 'usage_date')

    def test_unrelated_usage_or_mulching_ban_is_not_new_mowing_evidence(self):
        rid = next(iter(REVIEWED_MOWING_WINDOWS.values()))[0]
        req = self.requirements[rid]
        fact = copy.deepcopy(req['structured']['facts'][0])
        fact['id'] = 'fact-unrelated-example'
        self.assertFalse(jrc_match_v10_1('G221', fact, req))

    def test_binding_cannot_move_to_other_requirement_or_positive_obligation(self):
        fid, (rid, _) = next(iter(REVIEWED_MOWING_WINDOWS.items()))
        req = self.requirements[rid]
        fact = copy.deepcopy(next(f for f in req['structured']['facts'] if f['id'] == fid))
        self.assertFalse(jrc_match_v10_1('G221', fact, {**req, 'id': 'other-requirement'}))
        fact['modality'] = 'obligation'
        self.assertFalse(jrc_match_v10_1('G221', fact, req))

    def test_crop_shares_keep_r14_including_premium_condition(self):
        for fid, rid in REVIEWED_CROP_SHARES.items():
            req = self.requirements[rid]
            fact = next(f for f in req['structured']['facts'] if f['id'] == fid)
            self.assertTrue(jrc_match_v10_1('R14', fact, req))
            self.assertFalse(jrc_match_v10_1('R14', fact, {**req, 'id': 'other-requirement'}))
        conditional = self.requirements['req-ee59a2b1d1e4851f']['structured']['facts']
        self.assertEqual(next(f for f in conditional if f['id'] == 'fact-1d84ee6b5da62fd0')['modality'], 'condition')

    def test_grazing_density_keeps_explicit_grassland_basis(self):
        for fid, rid in REVIEWED_GRAZING_DENSITY.items():
            req = self.requirements[rid]
            fact = next(f for f in req['structured']['facts'] if f['id'] == fid)
            for scheme in ('capri', 'jrc_csp'):
                self.assertTrue(category_match_v10_1('GRAS', fact, req, scheme, species_resolver=lambda *_: []))
                self.assertFalse(category_match_v10_1('GRAS', {**fact, 'scope': {}}, req, scheme, species_resolver=lambda *_: []))

    def test_greening_seed_mixture_is_arable_and_not_perennial_crop_evidence(self):
        for fid, rid in REVIEWED_ARABLE_SEED_MIXTURES.items():
            req = self.requirements[rid]
            fact = next(f for f in req['structured']['facts'] if f['id'] == fid)
            self.assertFalse(category_match_v10_1('PERM', fact, req, 'capri', species_resolver=lambda *_: []))
            self.assertTrue(category_match_v10_1('ARAB', fact, req, 'capri', species_resolver=lambda *_: []))


if __name__ == '__main__':
    unittest.main()
