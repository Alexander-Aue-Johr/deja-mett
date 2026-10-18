#!/usr/bin/env python3
"""Supplement available doc-01 source clauses and explicitly partial ÖR partners.

Separate, idempotent follow-up to audit_v4_by_current.py. Default is dry-run.
All geometry comes from the supplied PDF. Original sources are never modified.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import re
from pathlib import Path

import fitz
from audit_v4_by_current import Author, DAY, METHOD, PDF_SHA, ROOT, digest, unique, write, read, node, anyof
from refine_sources import ink_trim

STAGE = 'by_current_available_sources_followup'
OR_CODES = ['ÖR1a', 'ÖR1b', 'ÖR1c', 'ÖR1d', 'ÖR2', 'ÖR3', 'ÖR4', 'ÖR5', 'ÖR6', 'ÖR7']
TITLES = ['Brache', 'Blühstreifen/-flächen auf Ackerland', 'Blühstreifen/-flächen in Dauerkulturen',
          'Altgrasstreifen/-flächen auf Dauergrünland', 'Anbau vielfältiger Kulturen', 'Agroforst',
          'Extensivierung des Dauergrünlands', 'Ergebnisorientierte extensive Bewirtschaftung / Kennarten',
          'Verzicht auf Pflanzenschutzmittel', 'Landbewirtschaftung in Natura-2000-Gebieten']


def norm(text):
    return ' '.join(text.replace('\u00ad', '').split())


def or_id(code):
    return 'by-2023-oer' + code.replace('ÖR', '').lstrip('0') + '-reference'


def expanded(code):
    """Only expand explicitly printed shared prefixes/numbers, never fuzzy IDs."""
    parts = code.split('/')
    last_num = re.search(r'\d+$', parts[-1]).group()
    prefix = re.match(r'[A-Z]+', parts[0]).group()
    out = []
    for part in parts:
        if part.isalpha():
            out.append(part + last_num)
        elif part.isdigit():
            out.append(prefix + part)
        else:
            out.append(part)
    return out


class Source:
    def __init__(self, root):
        self.pdf = fitz.open(root / 'web/pdf/doc-01.pdf')
        self.pix = {}
        self.cache = {}

    def lines(self, page):
        if page not in self.cache:
            rows = []
            for block in self.pdf[page-1].get_text('dict')['blocks']:
                for line in block.get('lines', []):
                    rows.append({'text': ''.join(s['text'] for s in line['spans']).strip(), 'bbox': list(line['bbox'])})
            self.cache[page] = rows
        return self.cache[page]

    def box(self, page, bbox):
        pg = self.pdf[page-1]
        if page not in self.pix:
            self.pix[page] = pg.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
        return [round(v, 3) for v in ink_trim(bbox, self.pix[page], 2, pg.rect)]

    def segment(self, page, first, last, column):
        mid = self.pdf[page-1].rect.width / 2
        rows = sorted([r for r in self.lines(page) if (r['bbox'][0] < mid) == (column == 'left')],
                      key=lambda r: (round(r['bbox'][1], 1), r['bbox'][0]))
        starts = [i for i,r in enumerate(rows) if first in r['text']]
        ends = [i for i,r in enumerate(rows) if last in r['text']]
        assert len(starts) == len(ends) == 1, (page, first, last, starts, ends)
        out = rows[starts[0]:ends[0]+1]
        assert out
        return [r for r in out if r['text'] not in ['', '•']]

    @staticmethod
    def text(rows):
        text = ''
        for row in rows:
            s = row['text']
            if text.endswith('\u00ad'):
                text = text[:-1] + s
            elif text.endswith('-'):
                text += s
            else:
                text += (' ' if text else '') + s
        return norm(text)


class Followup:
    def __init__(self, root):
        self.root = root
        self.reqs = read(root / 'data/requirements.json')
        self.byreq = {r['id']: r for r in self.reqs}
        self.anns = read(root / 'data/annotations.json')
        self.byann = {a['id']: a for a in self.anns}
        self.rels = read(root / 'data/relations.json')
        self.byrel = {r['id']: r for r in self.rels}
        self.measures = {m['id']: m for p in (root / 'data/measures').glob('*.json') if (m := read(p))}
        self.changed = set()
        self.source = Source(root)
        self.report = {'stage': STAGE, 'release': '4.0.0', 'method': METHOD, 'reviewed_at': DAY,
                       'pdf_sha256': PDF_SHA, 'new_requirements': [], 'new_measures': [], 'new_relations': [],
                       'new_annotations': [], 'changed_measure_before': {}, 'matrix_cells': [],
                       'limits': []}

    def ann(self, key, page, rows, owners=None):
        aid = 'a-v4f-' + digest(key)
        if aid not in self.byann:
            runs = [{'text': r['text'], 'box': self.source.box(page, r['bbox'])} for r in rows if r['text']]
            a = {'id': aid, 'doc': 'doc-01', 'page': page, 'quote': self.source.text(rows),
                 'boxes': [r['box'] for r in runs], 'text_runs': runs, 'owners': [],
                 'origin': METHOD, 'audit_stage': STAGE, 'locator_status': 'verified_original_pdf_lines',
                 'geometry_refinement': {'method': 'original_pdf_text_bounds_then_ink_trim', 'render_scale': 2, 'reviewed_at': DAY}}
            self.anns.append(a);self.byann[aid] = a
            self.report['new_annotations'].append({'id': aid, 'page': page, 'box_count': len(runs)})
        for o in owners or []:
            if o not in self.byann[aid]['owners']:
                self.byann[aid]['owners'].append(o)
        return aid

    def owners(self, refs, mids, field, kind, label):
        for aid in refs:
            for mid in mids:
                o = {'measure_id': mid, 'field_id': field, 'kind': kind, 'label': label}
                if o not in self.byann[aid]['owners']:
                    self.byann[aid]['owners'].append(o)

    def touch(self, mid):
        if mid not in self.changed and mid not in self.report['new_measures']:
            self.report['changed_measure_before'][mid] = copy.deepcopy(self.measures[mid])
        self.changed.add(mid)

    def requirement(self, key, pieces, mids, kind, reason, builder=None, context=False, ambiguous=False, existing_piece_refs=None):
        rid = 'req-v4f-' + digest(key)
        if rid in self.byreq:
            return rid
        text = '';segments = [];refs = []
        for index, (page, rows) in enumerate(pieces):
            aid = existing_piece_refs[index] if existing_piece_refs else self.ann(key + ':source:' + str(index), page, rows)
            chunk = self.source.text(rows)
            if text:
                text += ' '
            start = len(text);text += chunk
            refs.append(aid);segments.append({'start': start, 'end': len(text), 'source_refs': [aid]})
        r = {'id': rid, 'text': text, 'kind': kind, 'source_refs': refs, 'source_segments': segments, 'constraints': []}
        a = Author(r)
        if builder:
            builder(a)
        r['structured'] = {'schema_version': '2.0', 'status': 'partial', 'facts': a.facts, 'rules': a.rules,
                           'residual_spans': [{'start': 0, 'end': len(text), 'reason': reason}], 'coverage_note': reason}
        r['constraints'] = a.constraints()
        status = 'reviewed_context' if context else ('reviewed_ambiguous' if ambiguous else 'reviewed_structured')
        r['review'] = {'status': status, 'method': METHOD, 'reviewer': 'ChatGPT', 'reviewed_at': DAY,
                       'reason': reason, 'input_sha256': hashlib.sha256(text.encode()).hexdigest()}
        if context:
            r['role'] = 'source_context'
        r['source_revisions'] = [{'version': '4.0.0', 'method': METHOD, 'audit_stage': STAGE,
                                  'reason': 'Zuvor unzugeordneten verfügbaren Quellabsatz ergänzt. ' + reason,
                                  'original_text': text, 'original_sha256': hashlib.sha256(text.encode()).hexdigest(),
                                  'source_refs': refs, 'source_segments': copy.deepcopy(segments)}]
        self.reqs.append(r);self.byreq[rid] = r
        self.owners(refs, mids, rid, 'requirement', reason.split(':')[0])
        for mid in mids:
            self.touch(mid)
            self.measures[mid]['requirement_ids'].append(rid)
        self.report['new_requirements'].append({'id': rid, 'pages': sorted(set(p for p,_ in pieces)),
                                               'role': r.get('role'), 'review_status': status,
                                               'fact_count': len(a.facts), 'rule_count': len(a.rules), 'reason': reason})
        return rid

    def word_ann(self, key, page, word):
        return self.ann(key, page, [{'text': word[4], 'bbox': list(word[:4])}])


def add_general(f):
    mids = sorted(mid for mid,m in f.measures.items() if mid.startswith('by-2023-') and
                  m.get('program') in ['KULAP', 'VNP', 'Öko', 'Moorbauernprogramm'] and
                  m.get('status') != 'placeholder' and not (m.get('code') or '').startswith('I') and
                  m.get('record_scope') != 'external_program_reference')
    s = f.source
    privacy = [
        (84, s.segment(84, 'Die mit dem Antrag einschl. Anlagen', 'im Rahmen der Zahlungen weitergeleitet.', 'right')),
        (85, s.segment(85, 'Sie erhalten Informationen zum Datenschutz', 'im Internetauftritt unter „Datenschutz“.', 'left'))]
    f.requirement('data_processing_and_privacy_information', privacy, mids, 'general',
                  'Datenschutzkontext: Vollständige vorhandene Angaben zu Verarbeitung, Weiterleitung und Datenschutzinformationen auf S.84–85 zusammenhängend erhalten. Verwaltungsinformation, keine Bewirtschaftungsauflage und keine Prämien- oder Mengenbedingung.', context=True)
    publication = [
        (85, s.segment(85, 'Die Mitgliedstaaten der Europäischen Union sind gemäß', 'lichkeit ist;', 'left')),
        (85, s.segment(85, 'b) die Gemeinde, in der der Begünstigte wohnt', 'Mitgliedstaaten hinweist.', 'right'))]
    f.requirement('publication_information_and_privacy_rights', publication, mids, 'general',
                  'Veröffentlichungskontext: Vorhandene Veröffentlichungsangaben, Teichmaßnahmen-Schwelle, Anonymisierung, zweijährige Verfügbarkeit und Datenschutzrechte vollständig als Quellenkontext erfasst. Die Vorlage enthält einen unvollständigen Verordnungsplatzhalter „VO (EU) Nr. )“; dieser wird nicht erfunden. Geldgrenzen sind Veröffentlichungsschwellen, keine Förderprämien.', context=True)

    def legal(a):
        fine = a.f('no_final_sgb3_fine', 'Keine rechtskräftige Geldbuße nach §404 Abs.2 Nr.3 SGB III ab der genannten Schwelle im Fünfjahresrückblick', 'category', 'eq', True,
                   modality='condition', scope={'actor': 'Antragsteller oder gesetzlich/satzungsgemäß Vertretungsberechtigter', 'threshold': 'wenigstens 2.500 Euro', 'lookback': 'in den letzten fünf Jahren'})
        conviction = a.f('no_final_schwarzarbeit_conviction', 'Keine rechtskräftige Verurteilung nach §§10,10a oder11 SchwarzArbG über den genannten Strafschwellen', 'category', 'eq', True,
                         modality='condition', scope={'actor': 'Antragsteller oder gesetzlich/satzungsgemäß Vertretungsberechtigter', 'alternatives': ['Freiheitsstrafe über drei Monate', 'Geldstrafe über 90 Tagessätze']})
        a.rule('require', body=anyof(fine, conviction))
        a.f('prior_fine_threshold', 'Schwelle der früheren Geldbuße (keine Förderprämie)', 'quantity', 'gte', 2500, 'EUR',
            quote='wenigstens 2.500 Euro', modality='definition', dimension='legal_penalty_amount', affects_fact_ids=[fine['id']])
        a.f('prior_fine_lookback', 'Rückblick auf rechtskräftige Geldbuße', 'duration', 'eq', 5, 'year',
            quote='in den letzten fünf Jahren', modality='definition', temporal={'direction': 'before', 'relative_to': 'Prüfung der Fördervoraussetzung'}, affects_fact_ids=[fine['id']])
        a.f('imprisonment_threshold', 'Strafschwelle der Freiheitsstrafe', 'duration', 'gt', 3, 'month',
            quote='mehr als 3 Monaten', modality='definition', dimension='legal_penalty_duration', affects_fact_ids=[conviction['id']])
        a.f('daily_penalty_count_threshold', 'Strafschwelle: Anzahl Tagessätze', 'quantity', 'gt', 90, 'count',
            quote='mehr als 90 Tagessätzen', modality='definition', dimension='legal_penalty_count', scope={'entity': 'Tagessätze'}, affects_fact_ids=[conviction['id']])
    pieces = [(85, s.segment(85, 'Fördervoraussetzung bei AUM ist', 'tens 2.500 Euro nach § 404 Absatz 2 Nr. 3 des Dritten Buches', 'right')),
              (86, s.segment(86, 'Sozialgesetzbuch rechtskräftig verhängt wurde', 'Tagessätzen rechtskräftig verurteilt wurde.', 'left'))]
    f.requirement('schwarzarbeit_social_eligibility', pieces, mids, 'eligibility',
                  'Antragsvoraussetzung Schwarzarbeits-/Sozialrecht: Satz über S.85–86 vollständig zusammengeführt. Schwellen und Fünfjahresrückblick sind historische Rechts-/Sanktionsangaben. Die im Original gedruckte ODER-Verknüpfung bleibt ausdrücklich erhalten; ihre rechtliche Reichweite sowie nicht mitgelieferte Normen werden nicht zu einem vollständigen Förderfähigkeitsentscheid ergänzt.',
                  builder=legal, ambiguous=True)


def header_cells(f, page, y0, y1, x0=0):
    rows = [r for r in f.source.lines(page) if y0 < r['bbox'][1] < y1 and r['bbox'][0] > x0]
    words = [w for w in f.source.pdf[page-1].get_text('words') if y0 < w[1] < y1 and re.fullmatch(r'ÖR0?[1-7][a-d]?', w[4])]
    codes = {w[4].replace('ÖR0', 'ÖR'): w for w in words}
    out = {}
    for code,w in codes.items():
        center = (w[0]+w[2])/2
        own = [r for r in rows if min(codes, key=lambda c: abs((codes[c][0]+codes[c][2])/2 - (r['bbox'][0]+r['bbox'][2])/2)) == code]
        own.sort(key=lambda r: (r['bbox'][1], r['bbox'][0]))
        out[code] = {'word': w, 'center': center, 'rows': own}
    return out


def add_references(f):
    heads = header_cells(f, 90, 108, 153, 180)
    assert set(heads) == set(OR_CODES)
    detail_arable = header_cells(f, 95, 110, 150, 480)
    detail_grass = header_cells(f, 95, 198, 234, 480)
    for code, title in zip(OR_CODES, TITLES):
        mid = or_id(code)
        if mid in f.measures:
            continue
        head = heads[code]
        title_a = f.ann('or-title-' + code, 90, head['rows'])
        code_a = f.word_ann('or-code-' + code, 90, head['word'])
        refs = [title_a]
        # Additional descriptions remain qualified table context, not invented
        # standalone statutory eligibility definitions.
        for block_name, block in [('arable', detail_arable), ('grass', detail_grass)]:
            if code in block:
                refs.append(f.ann('or-detail-' + block_name + '-' + code, 95, block[code]['rows']))
        note = ('Bundesweite Ökoregelung der 1. Säule; region BY bezeichnet hier nur den Kontext der bayerischen Quellen und keine ausschließlich bayerische Geltung. '
                'Teilweiser Referenzdatensatz aus den beigefügten Kombinationstabellen ohne eigene vollständige Förderbestimmungen, Laufzeitnachweise oder Prämiensätze. '
                'Tabellen ohne eigenen Datumsstand werden als solche bezeichnet; keine Fortschreibung auf heutige Regeln.')
        m = {'id': mid, 'region': 'BY', 'period_id': 'p2023', 'edition': 'ÖR-Kombinationsbeilage in doc-01; ohne eigenen Datumsstand',
             'program': 'Ökoregelungen', 'code': code, 'title': title, 'family_id': 'federal-eco-scheme-' + code.replace('ÖR', '').lower(),
             'summary': 'Bundesweite Ökoregelung; als Kombinationspartner in den gelieferten BY-Tabellen genannt. Die verfügbaren Kurzbezeichnungen und Relationen sind belegt; vollständige Förderbedingungen und Prämien fehlen.',
             'payments': [], 'requirement_ids': [], 'classifications': [], 'source_documents': ['doc-01'],
             'title_source_refs': refs, 'code_source_refs': [code_a], 'summary_source_refs': refs,
             'status': 'recorded', 'extraction_status': 'partial', 'record_scope': 'external_program_reference',
             'geographic_scope': 'federal', 'quality_notes': [note], 'audit_stage': STAGE}
        f.measures[mid] = m;f.changed.add(mid);f.report['new_measures'].append(mid)
        f.owners(refs, [mid], 'title', 'title', code + ' – ' + title)
        f.owners([code_a], [mid], 'code', 'code', code)
        # Preserve actual header text as context, not an isolated numbered rule.
        pieces = [(90, head['rows'])]
        for block in [detail_arable, detail_grass]:
            if code in block:
                pieces.append((95, block[code]['rows']))
        f.requirement('or-table-context-' + code, pieces, [mid], 'general',
                      code + ': Belegte Tabellenkurzbeschreibung als Quellenkontext. Die genannten Schwellen bzw. Praktiken sind keine vollständige gesetzliche ÖR-Definition; keine Förderprämie aus fremden Daten ergänzt.', context=True, existing_piece_refs=refs)


def add_matrices(f):
    """Capture only explicit cell glyphs. Grey/empty cells stay undecided."""
    settings = {
        90: {'headers': (108,153,180), 'rows': (151,204,180), 'kind': 'organic'},
        91: {'headers': (64,104,250), 'rows': (105,473,265), 'kind': 'current'},
        92: {'headers': (64,104,250), 'rows': (106,128,265), 'kind': 'historical'},
        95: {'headers': None, 'rows': (155,433,490), 'kind': 'current'},
        96: {'headers': None, 'rows': (118,400,510), 'kind': 'historical'},
    }
    for page, cfg in settings.items():
        pg = f.source.pdf[page-1]
        words = pg.get_text('words')
        ymin,ymax,xmin = cfg['rows']
        if page == 90:
            rowwords = [w for w in words if w[0] < 35 and w[4] in ['a)','b)','c)','d)']]
        else:
            rowwords = [w for w in words if ymin < w[1] < ymax and w[0] < 60 and re.fullmatch(r'[A-Z][A-Z/0-9]*\d{2}',w[4])]
        rowwords.sort(key=lambda w:w[1])
        assert len(rowwords) == {90:4,91:34,92:2,95:16,96:16}[page], (page,len(rowwords))
        rows = []
        for index,w in enumerate(rowwords):
            rowtext = [r for r in f.source.lines(page) if abs((r['bbox'][1]+r['bbox'][3])/2-(w[1]+w[3])/2)<3 and r['bbox'][0] < xmin-5]
            rowtext.sort(key=lambda r:r['bbox'][0])
            rows.append({'word':w,'code':w[4], 'center':(w[1]+w[3])/2,'key':w[4]+'-'+str(index),'lines':rowtext})
        if page in [90,91,92]:
            columns = header_cells(f,page,*cfg['headers'])
            groups = [(ymin,ymax,columns)]
        elif page == 95:
            groups = [(155,190,header_cells(f,page,110,150,480)),
                      (235,345,header_cells(f,page,198,234,480)),
                      (399,435,header_cells(f,page,354,398,480))]
        else:
            groups = [(118,173,header_cells(f,page,73,116,510)),
                      (225,312,header_cells(f,page,180,224,510)),
                      (366,400,header_cells(f,page,320,365,510))]
        footnote = None
        if page in [90,91]:
            phrase = 'Kombination möglich weil Brache keine Begünstigung im Ökolandbau' if page == 90 else 'z.B. Kombination von K50 mit NC 591'
            foot = [r for r in f.source.lines(page) if phrase in r['text']]
            assert len(foot) == 1
            footnote = f.ann('or-matrix-footnote-'+str(page),page,foot)
        # Source legend text is retained as part of every cell's provenance.
        legend_headers = [r for r in f.source.lines(page) if norm(r['text']) == 'Legende' and r['bbox'][1] > ymax]
        assert len(legend_headers) == 1, (page, legend_headers)
        legend_y = legend_headers[0]['bbox'][1]
        legend_rows = sorted([r for r in f.source.lines(page) if r['bbox'][1] >= legend_y and r['text']], key=lambda r:(r['bbox'][1],r['bbox'][0]))
        legend = f.ann('or-matrix-legend-'+str(page),page,legend_rows) if legend_rows else None
        symbols = [w for w in words if ymin < w[1] < ymax and w[0] > xmin and re.fullmatch(r'[+\-▬#][12]?',w[4])]
        seen = set()
        for w in symbols:
            row = min(rows,key=lambda r:abs(r['center']-(w[1]+w[3])/2))
            assert abs(row['center']-(w[1]+w[3])/2)<3, (page,w,row)
            group = next((cs for lo,hi,cs in groups if lo < row['word'][1] < hi),None)
            assert group, (page,row)
            code = min(group,key=lambda c:abs(group[c]['center']-(w[0]+w[2])/2))
            assert abs(group[code]['center']-(w[0]+w[2])/2)<27, (page,w,code)
            key = (row['key'],code)
            assert key not in seen,(page,key)
            seen.add(key)
            sym = w[4][0]
            # Footnote digits can be emitted as a separate superscript word.
            nearby = [q for q in words if q[4] in ['1','2'] and 0 <= q[0]-w[2] < 8 and abs(q[1]-w[1])<4]
            foot = bool(len(w[4])>1 or nearby)
            cell = f.ann(f'or-cell-{page}-{row["key"]}-{code}', page,
                         [{'text': w[4], 'bbox': list(w[:4])}] + [{'text': q[4], 'bbox': list(q[:4])} for q in nearby])
            row_a = f.ann(f'or-row-{page}-{row["key"]}',page,row['lines'])
            head_a = f.ann(f'or-column-{page}-{groups.index(next(g for g in groups if g[2] is group))}-{code}',page,group[code]['rows'])
            refs = [cell,row_a,head_a] + ([legend] if legend else []) + ([footnote] if foot and footnote else [])
            partial = or_id(code)
            if cfg['kind'] == 'organic':
                targets = [('by-2023-o10',None)]
            elif cfg['kind'] == 'current':
                targets = [('by-2023-'+c.lower(),None) for c in expanded(row['code'])]
                assert all(mid in f.measures for mid,_ in targets),(page,row['code'],targets)
            else:
                targets = [(None, {'code':row['code'], 'title':f.source.text(row['lines']), 'program':'KULAP' if page==92 else 'VNP',
                                    'region':'BY','source_scope':'Alt-Verpflichtung; genaue Ausgabe in dieser Beilage nicht bezeichnet',
                                    'reason_unresolved':'Historische Codegruppe ist belegt; keine willkürliche Zuordnung zu einem gleichnamigen Datensatz anderer Ausgabe.'})]
            for target, external in targets:
                origin, destination = (target,partial) if target else (partial,None)
                rid = 'rel-v4f-' + digest(f'{page}:{row["key"]}:{code}:{target or "external"}')
                if rid in f.byrel:
                    continue
                note = f'Originaltabelle doc-01, S. {page}, Zeile „{f.source.text(row["lines"])}“, Spalte {code}, Zeichen {w[4]}.'
                caveat = 'Beigefügte ÖR-Kombinationstabelle ohne eigenen Datumsstand; keine Übertragung auf spätere Ausgaben. Vollständige ÖR-Förderbedingungen und ÖR-Prämiensätze fehlen im gelieferten Material.'
                r = {'id':rid,'from':origin,'to':destination,'type':'combinable' if sym in ['+','#'] else 'incompatible',
                     'status':'documented','scope':'same_area','description':note,
                     'edition':f'ÖR-Kombinationsbeilage doc-01, S. {page}; ohne eigenen Datumsstand',
                     'source_refs':refs,'matrix_document':'doc-01','matrix_page':page,'matrix_row':row['code'],
                     'matrix_column':code,'matrix_symbol':w[4], 'matrix_row_context':f.source.text(row['lines']),
                     'quality_notes':[caveat], 'audit':{'method':METHOD,'stage':STAGE,'reviewed_at':DAY}}
                if external:
                    r['target_external'] = external
                    r['group_rule'] = '/' in row['code']
                if sym == '+':
                    r['description'] += ' Laut Tabellenlegende auf der Fläche kombinierbar / voller Prämiensatz; konkrete Varianten und beide Maßnahmensätze müssen belegt sein.'
                    r['combination'] = {'mode':'sum','note':'ÖR-Prämiensatz und gemeinsame Prämienbasis nicht in der Quelle beziffert; daher derzeit keine berechenbare Gesamtprämie. Unterschiedliche Bezugsgrößen, etwa Baum und Fläche, dürfen nicht addiert werden.'}
                elif sym == '#':
                    r['description'] += ' Kombination nur mit Prämienabschlag; Höhe des Abschlags ist nicht beziffert.'
                    r['combination'] = {'mode':'deduction','adjustment':None,'note':'Quellzeichen # bedeutet Prämienabschlag, dessen Höhe die Quelle nicht nennt. Eine gemeinsame Prämienbasis wird aus diesem Zeichen nicht abgeleitet.'}
                    if page == 90:
                        r['description'] += ' Die Legende bezeichnet ausdrücklich einen Abschlag bei der Öko-Prämie.'
                        r['combination']['deduction_applies_to'] = 'by-2023-o10'
                else:
                    r['description'] += ' Auf der bezeichneten Fläche/Nutzung laut Tabellenzeichen nicht kombinierbar.'
                if page == 90 and sym == '▬' and foot:
                    r['type'] = 'combinable'
                    r['description'] += ' Fußnote 2 schränkt das Strichzeichen ein: Kombination möglich, weil die Brache keine Begünstigung im Ökolandbau erhält. Daraus folgt keine Addition einer O10-Prämie auf der Brache.'
                    r['combination'] = {'mode':'not_determined','note':'Brachfläche erhält laut Fußnote keine Öko-Begünstigung; ÖR-Prämie unbekannt. Keine O10-Prämienaddition auf der Brachfläche.'}
                    r['eligibility_conditions'] = [{'payment_exclusion':'O10-Prämie auf Brache','source_refs':[footnote]}]
                elif page == 91 and foot:
                    r['description'] += ' Fußnote 1 ist zusätzlich maßgeblich: beispielsweise K50 mit NC591 und ÖR1a nicht möglich; ansonsten sachlogischer Ausschluss. Die Aussage wird nicht auf beliebige andere Nutzungen oder den gesamten Betrieb erweitert.'
                r['description'] += ' ' + caveat
                if page == 95 and row['code'] in ['G12','G13']:
                    conflict = 'Die Tabellenzeile verwendet die EMZ-Grenze <6.500 bzw. >6.501; das Merkblatt Februar 2023 auf S.75 verwendet ≤6.500 bzw. ≥6.501. Diese Grenzfassungen werden nicht stillschweigend gleichgesetzt.'
                    r['description'] += ' ' + conflict
                    r['quality_notes'].append(conflict)
                if page == 90:
                    r['variant_scope'] = f.source.text(row['lines'])
                if page == 91 and row['code']=='K99':
                    r['variant_scope'] = 'Grünland' if 'Grünland' in f.source.text(row['lines']) else 'Ackerland'
                f.rels.append(r);f.byrel[rid] = r
                f.owners(refs,[origin]+([destination] if destination else []),rid,'relation',code+' / '+row['code'])
                f.report['new_relations'].append({'id':rid,'page':page,'row':row['code'],'column':code,'symbol':w[4],
                                                 'target_scope':'external_legacy_reference' if external else 'existing_current_measure',
                                                 'type':r['type']})
            f.report['matrix_cells'].append({'page':page,'row':row['key'],'column':code,'symbol':w[4],'footnote_marker':foot,'source_annotation':cell})
        f.report['limits'].append({'page':page,'unassigned_cell_policy':'Empty/grey cells are not converted into absolute prohibitions; legend allows possible use-specific cases.','explicit_cells':len(seen)})


def update_coverage(root, supplement):
    """Update only this audit's authored ledger, retaining explicit input limits."""
    ledger_path = root / 'docs/audit_v4/by_current_page_ledger.json'
    report_path = root / 'docs/audit_v4/by_current_pages.json'
    if not ledger_path.exists() or not report_path.exists():
        return
    report = read(report_path)
    ledger = read(ledger_path)
    changes = {
        'BYC-OPEN-03': {
            'kind': 'partial_external_program_definition',
            'description': 'Der Nachtrag erfasst zehn ausdrücklich partielle bundesweite ÖR-Referenzen und alle 308 expliziten Zeichen auf S.90–92 und 95–96 als 370 Beziehungen. Vollständige ÖR-Bedingungen und Prämiensätze fehlen weiterhin; unbezifferte Abschläge bleiben unbekannt. Graue/leere Zellen werden wegen möglicher nutzungsabhängiger Fälle nicht in pauschale Verbote umgedeutet. Historische Zeilen bleiben ohne erfundene Ausgabenzuordnung externe Referenzen.',
            'status': 'available_cells_captured_remaining_input_limits'},
        'BYC-OPEN-08': {
            'kind': 'ambiguous_legal_scope',
            'description': 'Der vollständige Schwarzarbeits-/Sozialrechtsabsatz auf S.85–86 ist im Nachtrag eine zusammenhängende Antragsvoraussetzung mit sechs Fakten und ausdrücklich originalgetreuer ODER-Verknüpfung. review.status=reviewed_ambiguous betrifft die rechtliche Reichweite und nicht mitgelieferte Normen; kein vollautomatischer Rechtsentscheid. Datenschutz-/Veröffentlichungsabsätze sind als Quellenkontext zugeordnet.',
            'status': 'captured_ambiguity_flagged'},
        'BYC-OPEN-09': {
            'pages': list(range(1,22)) + list(range(24,31)) + [59,60,61,62,97,98],
            'description': 'Die allgemeinen Rechts-, Antragsteller-, Flächen-, Vollzugs- und Sanktionsabschnitte sind textlich gelesen, aber nicht jeder Absatz ist als eigenständiger strukturierter Datensatz zugeordnet. Die gezielten Ergänzungen schließen konkrete Lücken; die vollständige mathematische Rekonstruktion sämtlicher Förderfähigkeits- und Vollzugsregeln wird nicht behauptet.'},
        'BYC-OPEN-06': {'pages': [55,75,95],
            'description': 'G12/G13: Merkblatt Februar 2023 verwendet ≤6500 / ≥6501; die Tabelle 2025–2029 und die undatierte ÖR-Tabelle schreiben <6500 / >6501. Die Fassungen bleiben getrennt und die Abweichung ist auch an den neuen ÖR-Beziehungen sichtbar.'},
    }
    for gap in report['open_issues']:
        gap.update(changes.get(gap['id'], {}))
    if not any(g['id'] == 'BYC-OPEN-12' for g in report['open_issues']):
        report['open_issues'].append({'id': 'BYC-OPEN-12', 'pages': [85], 'kind': 'incomplete_source_reference',
            'description': 'Der Veröffentlichungstext enthält im Original den unvollständigen Platzhalter „VO (EU) Nr. )“. Als Quellenkontext unverfälscht erfasst; fehlende Verordnungsnummer nicht ergänzt.',
            'status': 'captured_source_defect'})
    added_scopes = {
        84: 'Nachtrag: Datenschutz-/Verarbeitungsabsatz vollständig mit Fortsetzung S.85 als Quellenkontext zugeordnet.',
        85: 'Nachtrag: sämtliche verfügbaren Datenschutz-/Veröffentlichungsabsätze als Quellenkontext; Beginn des zusammenhängenden Sozialrechtsabsatzes zugeordnet. Originaler Verordnungsplatzhalter und ODER-Reichweite ausdrücklich dokumentiert.',
        86: 'Nachtrag: vollständige Fortsetzung des Sozialrechtsabsatzes mit Quelle S.85 zusammengehalten; sechs Fakten, vier Straf-/Rückblickschwellen und originale ODER-Struktur, reviewed_ambiguous.',
        90: 'Nachtrag: zehn partielle bundesweite ÖR-Referenzen aus realen Spaltenköpfen; 18 explizite Nutzungs-/ÖR-Zellen und 18 Beziehungen; Fußnote 2 schließt eine O10-Prämienaddition auf Brache aus.',
        91: 'Nachtrag: 144 explizite Zeichen, 150 Beziehungen nach K16/K17-Gruppenauflösung; Fußnote 1 und Nutzungsbezug erhalten; leere/ausgegraute Felder offen.',
        92: 'Nachtrag: zehn explizite B59-/ÖR-Zellen als zehn Beziehungen; undatierte historische Zeile als externer Zielbeleg ohne willkürlichen Link auf eine Alt-Ausgabe.',
        95: 'Nachtrag: 67 explizite Zeichen, 123 aktuelle VNP-/ÖR-Beziehungen nach exakt gedruckten G/D/E-Codegruppen; Kurzbeschreibungen und G12/G13-Fassungsabweichung erhalten.',
        96: 'Nachtrag: 69 explizite Zeichen, 69 Alt-VNP-/ÖR-Beziehungen mit unverändertem historischem Codegruppenbeleg; genaue Alt-Ausgabe weiterhin unbekannt.',
    }
    for entry in ledger:
        page = entry['page']
        # Recompute from authored issues instead of retaining obsolete open-gap text.
        page_gaps = [g for g in report['open_issues'] if page in g['pages']]
        entry['open_issue_ids'] = [g['id'] for g in page_gaps]
        entry['coverage_limitations'] = [g['description'] for g in page_gaps] + ['Seitensichtung ist keine vollständige Einzelprüfung oder Fachfreigabe sämtlicher alter strukturierter Fakten.']
        if page in added_scopes:
            entry['check_scope'] = (entry['check_scope'].split(' Nachtrag:')[0] + ' ' if page == 84 else '') + added_scopes[page]
            entry['visual_review'] = True
            entry['review_method'] = unique(entry.get('review_method',[]) + ['rendered_page_visual_review', 'supplemental_source_overlay_review'])
            entry['findings'] = [x for x in entry.get('findings',[]) if x.get('stage') != STAGE]
            entry['findings'].append({'finding': added_scopes[page], 'stage': STAGE,
                                      'applied': bool(supplement.get('applied'))})
            entry['status'] = 'checked_with_qualified_followup'
            entry['supplemental_patch_applied'] = bool(supplement.get('applied'))
    report['pages'] = ledger
    report['visual_page_numbers'] = [e['page'] for e in ledger if e['visual_review']]
    report['counts']['pages_visually_reviewed'] = len(report['visual_page_numbers'])
    report['counts']['followup'] = supplement['summary']
    report['followup'] = {'stage': STAGE, 'applied': bool(supplement.get('applied')),
                          'report': 'by_current_followup_patch.json' if supplement.get('applied') else 'by_current_followup_patch_preview.json',
                          'visual_pages': sorted(added_scopes),
                          'method': 'Original PDF text and ink-trimmed line/cell bounds; all eight supplemental overlays visually inspected. Partial references and qualified relations, no missing rules or rates inferred.'}
    write(ledger_path, ledger)
    write(report_path, report)


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=ROOT)
    ap.add_argument('--apply',action='store_true')
    args=ap.parse_args();root=args.root.resolve()
    assert hashlib.sha256((root/'web/pdf/doc-01.pdf').read_bytes()).hexdigest()==PDF_SHA
    applied=root/'docs/audit_v4/by_current_followup_patch.json'
    if applied.exists() and read(applied).get('applied'):
        old=read(applied)
        reqs={r['id'] for r in read(root/'data/requirements.json')}
        rels={r['id'] for r in read(root/'data/relations.json')}
        anns={r['id'] for r in read(root/'data/annotations.json')}
        assert all(r['id'] in reqs for r in old['new_requirements'])
        assert all(r['id'] in rels for r in old['new_relations'])
        assert all(r['id'] in anns for r in old['new_annotations'])
        assert all((root/'data/measures'/(mid+'.json')).exists() for mid in old['new_measures'])
        print(json.dumps({'already_applied':True,'preserved_report':str(applied),'summary':old['summary']},ensure_ascii=False,indent=2));return
    f=Followup(root)
    add_general(f);add_references(f);add_matrices(f)
    f.report['applied']=args.apply
    f.report['summary']={'new_requirements':len(f.report['new_requirements']),
                         'new_eligibility_requirements':sum(r['role'] is None for r in f.report['new_requirements']),
                         'new_source_contexts':sum(r['role']=='source_context' for r in f.report['new_requirements']),
                         'new_reference_measures':len(f.report['new_measures']),
                         'new_relations':len(f.report['new_relations']),
                         'explicit_source_cells':len(f.report['matrix_cells']),
                         'new_annotations':len(f.report['new_annotations']),
                         'new_boxes':sum(a['box_count'] for a in f.report['new_annotations'])}
    if args.apply:
        write(root/'data/requirements.json',f.reqs);write(root/'data/annotations.json',f.anns);write(root/'data/relations.json',f.rels)
        for mid in f.changed:
            write(root/'data/measures'/(mid+'.json'),f.measures[mid])
    write(applied if args.apply else root/'docs/audit_v4/by_current_followup_patch_preview.json',f.report)
    update_coverage(root, f.report)
    print(json.dumps(f.report['summary'],ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
