"""Data access for the dated Thüringen KULAP regression tests."""
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get('DEJAMETT_TEST_ROOT', Path(__file__).resolve().parents[1]))
DOC = 'doc-th-kulap-2022-erstfassung-2023'
PDF = ROOT / 'sources/pdf' / (DOC + '.pdf')
TH_PDF_SHA256 = '382afb0b241122f5304adc61b61e5ca03017e4843c35488b97f52dab3fbefaf8'
FAMILIES = ('b', 'st', 'r', 'u', 'ra', 'sg', 'e1', 'e2', 'f1', 'f2', 'f3',
            's', 'oel1', 'oel2', 'm', 'w', 'h', 'be', 'g', 'k')


def read(name):
    return json.loads((ROOT / 'data' / name).read_text(encoding='utf-8'))


class GrasslandData:
    @classmethod
    def setUpClass(cls):
        cls.requirements = {r['id']: r for r in read('requirements.json')}
        cls.applicability = read('requirement_applicability.json')
        cls.measures = {family: read(f'measures/th-2023-kulap-{family}-2023.json')
                        for family in ['b', 'st', 'r', 'u', 'ra', 'sg', 'e1', 'e2', 'f1', 'f2', 'f3', 's', 'oel1', 'oel2', 'm', 'w', 'h', 'be', 'g', 'k']}


    def req(self, fam, num):
        return self.requirements[f'req-th-p02-{fam}-{num:02d}-2023']


    def fact(self, fam, num, suffix):
        return next(f for f in self.req(fam, num)['structured']['facts']
                    if f['id'] == f'fact-th-p02-{fam}-{suffix}-2023')



class AuditData:
    @classmethod
    def setUpClass(cls):
        cls.reqs = {row['id']: row for row in read('requirements.json')}
        cls.measures = {
            measure['code']: measure
            for slug in FAMILIES
            for measure in [read(f'measures/th-2023-kulap-{slug}-2023.json')]
        }
        cls.assignments = read('requirement_applicability.json')['assignments']
        cls.rels = {
            row['id']: row for row in read('relations.json')
            if row['id'].startswith('rel-th-kulap-')
        }

    @staticmethod
    def request(slug):
        return 'req-th-audit-' + slug + '-2023'
