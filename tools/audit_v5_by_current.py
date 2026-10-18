#!/usr/bin/env python3
"""Source-assignment audit of supplied doc-01, including scoped common clauses.

Default: author a staged, guarded delta and audit reports. --apply applies that
delta to canonical JSON; no other audit's records are overwritten. PDF files are
read only. Text rectangles are fitted to the original glyphs and raster ink.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import re
from pathlib import Path

import fitz

from refine_sources import ink_trim

ROOT = Path(__file__).resolve().parents[1]
DAY = '2026-10-08'
METHOD = 'pdf_assignment_audit_v5'
PDF_SHA = '43836954fb254c0ab40324a41b4143424375b273fe6aef415e760eaf326c1c8d'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def objsha(v):
    return sha(json.dumps(v, sort_keys=True, ensure_ascii=False, separators=(',', ':')))


def unique(xs):
    return list(dict.fromkeys(xs))


def norm(s):
    return ' '.join(s.replace('\u00ad', '').split())


def ref(f):
    return {'op': 'fact', 'fact_id': f['id']}


def allof(*facts):
    return {'op': 'all', 'args': [ref(f) if 'id' in f else f for f in facts]}


def anyof(*facts):
    return {'op': 'any', 'args': [ref(f) if 'id' in f else f for f in facts]}


class Source:
    def __init__(self, root):
        path = root / 'web/pdf/doc-01.pdf'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == PDF_SHA
        self.pdf = fitz.open(path)
        self.pages = {}
        self.pix = {}
        self.picked = collections.defaultdict(set)

    def rows(self, pn):
        if pn not in self.pages:
            rows = []
            for bi, b in enumerate(self.pdf[pn - 1].get_text('dict')['blocks']):
                for li, line in enumerate(b.get('lines', [])):
                    t = ''.join(s['text'] for s in line['spans']).strip()
                    if t:
                        rows.append({'text': t, 'bbox': list(line['bbox']), 'page': pn,
                                     'id': f'p{pn}-b{bi}-l{li}',
                                     'font_size': max(s['size'] for s in line['spans'])})
            self.pages[pn] = rows
        return self.pages[pn]

    @staticmethod
    def join(rows):
        text = ''
        offsets = []
        for row in rows:
            if text.endswith('\u00ad'):
                text = text[:-1]
            elif text.endswith('-'):
                following = norm(row['text'])
                if following and following[0].islower() and not re.match(r'^(und|oder|bzw\.?|sowie)\b', following):
                    text = text[:-1]
                elif re.match(r'^(und|oder|bzw\.?|sowie)\b', following):
                    text += ' '
            elif text:
                text += ' '
            start = len(text)
            text += norm(row['text']) if not row['text'].endswith('\u00ad') else norm(row['text'][:-1]) + '\u00ad'
            offsets.append((start, len(text)))
        return text.replace('\u00ad', ''), offsets

    def selection(self, pages, start=None, end=None, *, column=None, footnotes=True):
        rows = []
        for pn in pages:
            for r in self.rows(pn):
                t = r['text']
                if re.search(r'Seite \d+ von 52', t) or t.startswith('www.stmelf.') or t.startswith('Stand: Februar 2023'):
                    continue
                if re.fullmatch(r'-\s*\d+\s*-', t):
                    continue
                if not footnotes and pn <= 52 and r['font_size'] < 11:
                    continue
                if column and (r['bbox'][0] < self.pdf[pn - 1].rect.width / 2) != (column == 'left'):
                    continue
                rows.append(r)
        # Boundary phrases locate actual PDF rows. Selection never fabricates a
        # broad source rectangle or includes the opposite column by proximity.
        def locate(phrase, after=0):
            target = norm(phrase)
            if re.fullmatch(r'(?:\d+(?:\.\d+)*|[IVX]+\.)', target):
                found=[i for i in range(after,len(rows)) if norm(rows[i]['text'])==target]
                assert found, (pages,phrase,'numbered heading missing')
                return found[0]
            full, _ = self.join(rows[after:])
            pos = full.find(target)
            assert pos >= 0, (pages, phrase, full[:160])
            # Handle line-end hyphenation by incrementally joining, which keeps
            # boundary selection independent of text offset normalization.
            acc = ''
            for i in range(after, len(rows)):
                acc, _ = self.join(rows[after:i+1])
                if target in acc:
                    tail_start = acc.index(target)
                    for j in range(after, i+1):
                        prefix, _ = self.join(rows[after:j])
                        if len(prefix) >= tail_start:
                            return max(after, j - 1)
                    return i
            raise AssertionError(phrase)
        first = locate(start) if start else 0
        if start:
            # Prefer a row whose normalized beginning is the supplied beginning.
            found = [i for i,r in enumerate(rows) if norm(r['text']).startswith(norm(start))]
            if len(found) == 1:
                first = found[0]
        last = locate(end, first + 1) if end else len(rows)
        if end:
            found = [i for i,r in enumerate(rows[first+1:], first+1) if norm(r['text']).startswith(norm(end))]
            if len(found) == 1:
                last = found[0]
        selected = [r for r in rows[first:last] if r['text'] not in ['•', '---', '---\u00ad']]
        assert selected, (pages, start, end)
        # A stand-alone following section number is not part of the preceding
        # clause. Headings without content are never authored as requirements.
        while selected and (re.fullmatch(r'(?:\d+(?:\.\d+)*|[IVX]+\.(?:\d+)?)', selected[-1]['text']) or selected[-1]['text']=='Veröffentlichung'):
            selected.pop()
        for r in selected:
            self.picked[r['page']].add(r['id'])
        return selected

    def fit(self, row):
        pn = row['page']
        page = self.pdf[pn-1]
        if pn not in self.pix:
            self.pix[pn] = page.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
        return [round(x, 3) for x in ink_trim(row['bbox'], self.pix[pn], 2, page.rect)]


class Facts:
    def __init__(self, req):
        self.req = req
        self.facts = []
        self.rules = []

    def evidence(self, quote=None):
        text = self.req['text']
        quote = quote or text
        assert quote in text, (self.req['id'], quote, text[:150])
        start = text.index(quote)
        end = start + len(quote)
        sources = unique(x for s in self.req['source_segments'] if s['start'] < end and s['end'] > start for x in s['source_refs'])
        return {'quote': quote, 'source_span': {'start': start, 'end': end}, 'source_refs': sources}

    def f(self, sid, label, kind='action', operator='required', value=None, unit=None, quote=None, **kw):
        modality = kw.pop('modality', 'prohibition' if operator == 'prohibited' else 'permission' if operator == 'permitted' else 'obligation')
        f = {'id': 'fact-v5-byc-' + sha(self.req['id'] + sid + str(len(self.facts)))[:16],
             'kind': kind, 'subject': {'id': sid, 'label': label}, 'operator': operator,
             'modality': modality, 'evidence': self.evidence(quote),
             'extraction': {'method': METHOD, 'confidence': 'high'}, **kw}
        if value is not None:
            f['value'] = value
        if unit is not None:
            f['unit'] = unit
        if kind in ['quantity', 'date', 'duration', 'frequency']:
            f.setdefault('dimension', kind)
        self.facts.append(f)
        return f

    def rule(self, kind, **kw):
        r = {'id': 'rule-v5-byc-' + sha(self.req['id'] + str(len(self.rules)))[:16],
             'kind': kind, 'status': 'curated', 'evidence': self.evidence(kw.pop('quote', None)), **kw}
        self.rules.append(r)
        return r

    def constraints(self):
        out = []
        for f in self.facts:
            if f['kind'] not in ['quantity', 'date', 'duration', 'frequency'] or f['operator'] not in ['gte', 'gt', 'lte', 'lt', 'eq', 'between']:
                continue
            c = {'dimension': f.get('dimension', f['kind']), 'subject': f['subject']['label'],
                 'operator': f['operator'], 'value': f['value'], 'unit': f['unit'],
                 'context': f['subject']['label'], 'origin': METHOD, 'fact_id': f['id'],
                 'modality': f['modality'], 'source_refs': f['evidence']['source_refs']}
            for key in ['max_value', 'animal_types', 'animal_labels', 'scope', 'temporal', 'applies_to']:
                if key in f:
                    c[key] = copy.deepcopy(f[key])
            linked = [r['id'] for r in self.rules if f['id'] in json.dumps(r)]
            if linked:
                c['condition_rule_ids'] = linked
            out.append(c)
        return out


class Audit:
    def __init__(self, root):
        self.root = root
        self.source = Source(root)
        self.reqs = read(root/'data/requirements.json')
        self.anns = read(root/'data/annotations.json')
        self.rels = read(root/'data/relations.json')
        self.measures = {m['id']: m for p in (root/'data/measures').glob('*.json') if (m := read(p))}
        self.byreq = {r['id']: r for r in self.reqs}
        self.byann = {a['id']: a for a in self.anns}
        self.owners = collections.defaultdict(list)
        for mid, m in self.measures.items():
            for rid in m.get('requirement_ids', []):
                self.owners[rid].append(mid)
        self.active = sorted(m['id'] for m in self.measures.values() if m['region']=='BY' and m['period_id']=='p2023' and m.get('record_scope')!='external_program_reference' and m.get('status')=='recorded')
        self.groups = {}
        self.assignments = []
        self.patch = {'release': '5.0.0', 'method': METHOD, 'reviewed_at': DAY, 'document':'doc-01', 'pdf_sha256':PDF_SHA,
                      'requirements_add': [], 'requirements_update': [], 'annotations_add': [],
                      'annotations_update': [], 'measure_links': {}, 'measure_fields_add': {}, 'relations_update': []}
        self.changes = []
        self.extras = []

    def mids(self, codes):
        return sorted(m['id'] for m in self.measures.values() if m['region']=='BY' and m['period_id']=='p2023' and m.get('code') in codes)

    def program(self, *programs):
        return [mid for mid in self.active if self.measures[mid]['program'] in programs]

    def group(self, key, label, kind, mids, pages, reason):
        gid = 'byc-v5-' + key
        if gid not in self.groups:
            self.groups[gid] = {'id':gid, 'label':label, 'type':kind, 'measure_ids':sorted(mids),
                                'source_refs': [], 'document_id':'doc-01', 'pages':pages,
                                'reason':reason, 'method':METHOD}
        return gid

    def assign(self, rid, mids, scope, gid, refs, reason):
        self.assignments.append({'requirement_id':rid, 'measure_ids':sorted(mids), 'scope':scope,
                                 'group_id':gid, 'label':self.groups[gid]['label'], 'source_refs':refs,
                                 'reason':reason, 'method':METHOD})
        self.groups[gid]['source_refs'] = unique(self.groups[gid]['source_refs'] + refs)
        self.groups[gid]['measure_ids'] = sorted(set(self.groups[gid]['measure_ids']) | set(mids))

    def annotation(self, key, rows, owners):
        pn = rows[0]['page']
        assert all(r['page']==pn for r in rows)
        aid = 'a-v5-byc-' + sha(key)[:16]
        text, _ = self.source.join(rows)
        runs = [{'text': r['text'], 'box': self.source.fit(r)} for r in rows]
        a = {'id':aid, 'doc':'doc-01', 'page':pn, 'quote':text, 'boxes':[r['box'] for r in runs],
             'text_runs':runs, 'owners':owners, 'origin':METHOD, 'locator_status':'verified_original_pdf_lines',
             'geometry_refinement': {'method':'original_pdf_text_bounds_then_ink_trim', 'render_scale':2, 'reviewed_at':DAY}}
        self.patch['annotations_add'].append(a)
        return aid

    def clause(self, key, rows, mids, gid, scope='common', *, kind='general', builder=None,
               context=False, reason='', rid=None, ambiguous=False):
        rid = rid or 'req-v5-byc-' + sha(key)[:16]
        r = {'id':rid, 'kind':kind, 'text':'', 'source_refs':[], 'source_segments':[], 'constraints':[]}
        chunks = []
        for pn, group in __import__('itertools').groupby(rows, key=lambda x:x['page']):
            chunk = list(group)
            text, _ = self.source.join(chunk)
            if r['text']:
                r['text'] += ' '
            start = len(r['text'])
            r['text'] += text
            owners = [{'measure_id':mid, 'field_id':rid, 'kind':'requirement', 'label':reason[:160] or self.groups[gid]['label']} for mid in mids]
            aid = self.annotation(key+':'+str(len(chunks)), chunk, owners)
            chunks.append(aid)
            r['source_refs'].append(aid)
            r['source_segments'].append({'start':start, 'end':len(r['text']), 'source_refs':[aid]})
        a = Facts(r)
        if builder:
            builder(a)
        r['structured'] = {'schema_version':'2.0', 'status':'partial', 'facts':a.facts, 'rules':a.rules,
                           'residual_spans':[{'start':0, 'end':len(r['text']), 'reason':reason or 'Vollständige Quellenzuordnung; nur ausdrücklich aufgeführte Teilfakten formalisiert.'}],
                           'coverage_note':'Quellenzuordnung vollständig für diesen zusammenhängenden Absatz. Die Formalisierung umfasst die benannten Fakten und Regeln; externe Rechtsverweise bleiben maßgeblich.'}
        r['constraints'] = a.constraints()
        status = 'reviewed_ambiguous' if ambiguous else 'reviewed_structured' if a.facts else 'reviewed_context' if context else 'reviewed_no_fact'
        r['review'] = {'status':status, 'method':METHOD, 'reviewer':'ChatGPT', 'reviewed_at':DAY,
                       'input_sha256':sha(r['text']), 'reason':reason or 'Quellabschnitt einzeln gelesen und zugeordnet; keine hinreichend bestimmte eigenständige Mengen-/Zeitfacette.'}
        if context:
            r['role'] = 'source_context'
        before = self.byreq.get(rid)
        rev = {'version':'5.0.0', 'method':METHOD, 'reviewed_at':DAY, 'reason':reason,
               'original_text':before['text'] if before else r['text'],
               'original_sha256':sha(before['text'] if before else r['text']),
               'source_refs':copy.deepcopy(before['source_refs'] if before else r['source_refs']),
               'source_segments':copy.deepcopy(before.get('source_segments',[]) if before else r['source_segments'])}
        if before:
            rev.update({'previous_review':copy.deepcopy(before.get('review')), 'previous_structured':copy.deepcopy(before.get('structured')),
                        'previous_constraints':copy.deepcopy(before.get('constraints')), 'original_source_refs':copy.deepcopy(before['source_refs'])})
            r['source_revisions'] = copy.deepcopy(before.get('source_revisions',[])) + [rev]
            self.patch['requirements_update'].append({'id':rid, 'before_sha256':objsha(before), 'before':before, 'after':r})
        else:
            r['source_revisions'] = [rev]
            self.patch['requirements_add'].append(r)
        for mid in mids:
            if rid not in self.measures[mid].get('requirement_ids',[]):
                self.patch['measure_links'].setdefault(mid, {'add':[], 'remove':[]})['add'].append(rid)
        self.assign(rid, mids, scope, gid, r['source_refs'], reason)
        self.changes.append({'requirement_id':rid, 'key':key, 'pages':sorted({x['page'] for x in rows}),
                             'scope':scope, 'group_id':gid, 'measure_count':len(mids),
                             'role':r.get('role'), 'fact_count':len(a.facts), 'rule_count':len(a.rules),
                             'review_status':status, 'reason':reason, 'replaces_existing':bool(before)})
        return r


def authored(a):
    s = a.source
    allm = a.active
    land = [mid for mid in allm if not re.match(r'by-2023-(?:i\d+|t10)', mid)]
    kulap = a.program('KULAP','Öko')
    kulap_land = [mid for mid in kulap if not a.measures[mid]['code'].startswith('I')]
    vnp = a.program('VNP')
    moor = a.mids(['M10','M12','M14','M16','M18'])
    pond = a.mids(['K76','K77','G41','G42','G43','G44','G45','Q20','Q21','Q29','R04','R05','R06'])
    gr = a.group('rl-common','AUKM · Gemeinsame Bestimmungen der Richtlinie (12.09.2023)','cross_program',allm,list(range(8,22)), 'Teil I nennt ausdrücklich gemeinsame Bestimmungen; spezifische Teile konkretisieren sie durch Ergänzungen oder Beschränkungen.')
    gm = a.group('leaflet-common','AUKM · Gemeinsame Bestimmungen des Merkblatts (Februar 2023)','cross_program',land,list(range(59,64)), 'Abschnitt A des Merkblatts vor den einzelnen Programmen und Maßnahmen.')
    gk = a.group('rl-kulap','KULAP und Ökolandbau · Gemeinsame Programmbestimmungen','program',kulap,[22,23], 'Richtlinie Teil II, kein unmittelbarer Elterncode einer Einzelmaßnahme.')
    gv = a.group('rl-vnp','VNP einschließlich EA · Gemeinsame Programmbestimmungen','program',vnp,[24,25,26,74], 'Richtlinie Teil III und Merkblatt Abschnitt D für das gesamte VNP.')
    gmo = a.group('rl-moor','Moorbauernprogramm · Abschnitt M10–M18','source_parent',moor,[27,28], 'Richtlinie Teil IV ist der unmittelbar gemeinsame Quellabschnitt für die fünf benannten Moorbausteine; kein erfundener Maßnahmen-Elterncode.')
    gp = a.group('rl-pond','Extensive Teichwirtschaft und VNP-Teiche · gemeinsamer Quellabschnitt','source_parent',pond,[29,30], 'Richtlinie Teil V enthält die spezifischen gemeinsamen Regeln für die ausdrücklich benannten Teichmaßnahmen.')

    def add(key, pages, start, end, mids=allm, gid=gr, scope='common', **kw):
        rows = s.selection(pages,start,end,footnotes=kw.pop('footnotes',True),column=kw.pop('column',None))
        return a.clause(key,rows,mids,gid,scope,**kw)

    def base_elig(f):
        agr = f.f('applicant_type','Landwirtschaftlicher Betrieb mit Hofstelle und landwirtschaftlicher Tätigkeit','category','eq','farm_with_homestead',modality='condition')
        area = f.f('self_managed_area','Selbst bewirtschaftete förderfähige Fläche','quantity','gte',3,'ha',quote='mindestens 3 ha',dimension='area',modality='condition')
        spec = f.f('horticulture_special_crops','Gartenbau- oder Sonderkulturbetrieb auch unter 3 ha','category','eq',True,modality='condition')
        wine = f.f('registered_wine_farm','Weinbaubetrieb in der Weinbaukartei','category','eq',True,modality='condition')
        coop = f.f('alpine_grazing_cooperative','Alm- oder Weidegenossenschaft','category','eq',True,modality='condition')
        f.rule('require',body=anyof(allof(agr,area),spec,wine,coop))
        f.f('public_territorial_entity','Öffentlich-rechtliche Gebietskörperschaften und Teilnehmergemeinschaften','category','not_in',['Landkreis','Gemeinde','Teilnehmergemeinschaft'],modality='prohibition')
    add('i1-eligibility',[8],'Zuwendungsempfänger sind','2',builder=base_elig,kind='eligibility',footnotes=False,
        reason='Gemeinsamer Empfängerkreis einschließlich ausdrücklich genannter Alternativen; die besonderen Teile der Richtlinie gehen bei abweichenden Empfängervoraussetzungen vor.')

    def period(f):
        f.f('commitment_start','Verpflichtungsbeginn','date','eq','01-01','month_day',quote='1. Januar',temporal={'relative_to':'erstes Verpflichtungsjahr'})
        f.f('commitment_end','Grundsätzliches Verpflichtungsende','date','eq','12-31','month_day',quote='31. Dezember',temporal={'relative_to':'letztes Verpflichtungsjahr'})
        cond=f.f('application_after_january_first','Antragstellung nach dem 1. Januar','category','eq',True,modality='condition')
        then=f.f('approval_start_late_application','Bewilligungsbeginn am Tag der Antragstellung',temporal={'relative_to':'Antragstellung'},modality='consequence')
        f.rule('if',condition=ref(cond),then=ref(then))
    add('i2-start-end',[8],'Der Bewilligungs- und Verpflichtungszeitraum beginnt','3',builder=period,footnotes=False,
        reason='Gemeinsamer Zeitrahmen: Verpflichtungsbeginn und Bewilligungsbeginn bei späterer Antragstellung sind ausdrücklich getrennt.')
    add('i31-region',[8],'Bei flächenbezogenen Agrarumwelt','Weitere Fördervoraussetzungen',mids=land,
        builder=lambda f:f.f('eligible_region','Lage der Förderfläche','category','eq','BY',modality='condition'),kind='eligibility',
        reason='Gemeinsame Lagevoraussetzung Bayern für flächenbezogene AUKM.')
    add('i33-commitment',[9],'Der Antragsteller verpflichtet sich','4',
        builder=lambda f:f.f('commitment_to_leaflet','Fördervoraussetzungen, Förderverpflichtungen und sonstige Auflagen des Merkblatts während des Verpflichtungszeitraums einhalten'),
        reason='Die unterschriebene/elektronische Antragstellung bindet an die vollständigen maßgeblichen Merkblattauflagen; keine neue Einzelmaßnahme.')
    add('i41-payment-form',[9],'Die Zuwendung wird bei flächen','4.2',context=True,
        builder=lambda f:(f.f('annual_payments','Jährliche Zahlung bei Flächen- und Tiermaßnahmen','frequency','eq',1,'event',temporal={'recurrence':'annual'},modality='definition'), f.f('investment_project_grant','Investitionen als Projektförderung durch Festbetrags- oder Anteilfinanzierung','category','in',['Festbetragsfinanzierung','Anteilfinanzierung'],modality='definition')),
        reason='Förderform und Zahlungsrhythmus als gemeinsamer Quellenkontext; kein unabhängig garantierter Auszahlungsbetrag.')
    add('i52-other-support',[10],'Neben Zuwendungen nach dieser Richtlinie','5.3',builder=lambda f:f.f('other_direct_support','Ausgleichszulage und Direktzahlungen zusätzlich zulässig, wenn deren Voraussetzungen erfüllt sind','action','permitted'),
        reason='Allgemeine Zulässigkeit weiterer Zahlungen mit fortgeltenden Zugangsvoraussetzungen.')
    add('i53-full-overlap',[10,11,12],'AUKM honorieren freiwillige aktive Leistungen','5.4',
        rid='req-fd0cb2592bd4fb1e',ambiguous=True,
        reason='Bisherige Kurzfassung durch den vollständigen zusammenhängenden Abschnitt I.5.3 ersetzt: Natura-2000-Ausnahme, öffentlich geförderter Ankauf/Pacht und private Beschränkungen bleiben erhalten. Externe Rechts- und Vertragsprüfung nötig; kein pauschaler Filter entscheidet Förderunschädlichkeit.')
    add('i54-program-combination',[12],'Die Förderung von Flächen kann','5.5',
        builder=lambda f:f.f('kulap_vnp_same_area','KULAP einschließlich Moorbauernprogramm/Ökolandbau oder VNP auf derselben Fläche; Ausnahmen gemäß Kombinationstabellen','category','in',['KULAP','VNP'],scope={'area_basis':'same_area'},modality='condition'),
        reason='Programmübergreifender Ausschluss mit ausdrücklich in den Kombinationstabellen geregelten Ausnahmen; nicht als universelles Paarverbot exportiert.')
    add('i55-no-double-funding',[12],'Soweit Flächen nach dieser Richtlinie','5.6',
        builder=lambda f:f.f('same_obligation_public_double_funding','Andere öffentliche Mittel für dieselbe prämienrelevante Verpflichtung auf derselben Fläche','action','prohibited',scope={'area_basis':'same_area','basis':'same_premium_relevant_commitment'}),
        reason='Doppelförderungsverbot an Fläche UND prämienrelevante Verpflichtung gebunden.')
    add('i56-conservation-combination',[12],'Kombinationen von AUK-Maßnahmen','6',ambiguous=True,
        reason='Zusätzliche Naturschutz-/Kompensationsmaßnahmen zulässig, sofern keine teilweise identische prämienrelevante Verpflichtung vorliegt; konkrete Gleichheit ist einzelfallabhängig.')
    add('i62-followup-use',[13],'Die in Agrarumwelt','6.3',
        builder=lambda f:(f.f('original_use_after_commitment','Nach Verpflichtungsende ursprüngliche Nutzung bei entgegenstehendem Recht ausgeschlossen bzw. sonst zulässig','action','permitted',scope={'exclusions':['M10','G18']}),f.f('permanent_grassland_no_arable_return','Bei M10 und G18 Rückkehr zur Ackernutzung nach Verpflichtungsende','action','prohibited',scope={'measure_codes':['M10','G18']},temporal={'relative_to':'Verpflichtungsende','direction':'after'})),
        reason='Folgebewirtschaftung vollständig mit expliziter Dauerausnahme für M10 und G18; gemeinsamer Regelabschnitt.')
    add('i63-switch',[13],'Der Zuwendungsempfänger kann auf Antrag','6.4',
        builder=lambda f:(f.f('new_commitment_when_switching','Bei Höherextensivierung neuen Verpflichtungszeitraum eingehen'),f.f('kulap_vnp_switch_during_commitment','Wechsel zwischen KULAP-Einzelflächenmaßnahmen und VNP während der laufenden Verpflichtung','action','prohibited')),
        reason='Wechselregel und Pflicht zu neuer Verpflichtung; kein Schluss von Kombinierbarkeit auf Vererbung.')
    add('i64-added-area',[13],'Bei einzelflächenbezogenen Maßnahmen',None,footnotes=True,
        builder=lambda f:(f.f('additional_area_new_base_application','Zusätzliche Flächen einzelflächenbezogener Maßnahmen über neuen Grundantrag beantragen',scope={'exceptions':['K14','K40','K42','K46','K48']}),f.f('include_added_whole_farm_area','Zusätzliche Flächen in gesamtbetriebliche/betriebszweigbezogene Maßnahmen für Restlaufzeit einbeziehen',scope={'measure_codes':['O10','O12','K10','K12','K30','K31','K32','K33','K34','K54','K99']})),
        reason='Zusammenhängender Abschnitt einschließlich beider Fußnoten: Ausnahmen und genaue Maßnahmenliste sind als Scope erhalten.')
    add('i65-transfer',[14],'Gehen während des Verpflichtungszeitraums','6.6',
        builder=lambda f:f.f('transfer_notice','Betriebs-/Flächenübergang spätestens mit folgendem Mehrfachantrag dem AELF mitteilen',temporal={'deadline_event':'folgender Mehrfachantrag'},recipient={'id':'aelf','label':'AELF'}),
        reason='Mitteilung und Rückforderungsfolgen bei Übergabe vollständig zusammengehalten; innerbetriebliche Umnutzung bleibt ausdrücklich ausgenommen.')
    add('i66-reallocation',[14],'Wurde der Betrieb oder ein Teil','6.7',ambiguous=True,
        reason='Bodenordnungsverfahren: Übertragung möglich, andernfalls Ende ohne Rückzahlung. Die Förderfähigkeit der Ersatzgrundstücke bleibt eine zu prüfende Bedingung.')
    add('i671-discrepancies',[14],'Bei Abweichung zwischen',None,context=True,
        builder=lambda f:f.f('tree_area_equivalent_for_sanctions','Für Flächenabweichungen angesetzte Fläche je beantragtem Baum','quantity','eq',0.01,'ha',quote='0,01 ha',dimension='area',scope={'measure_codes':['K78','G28','Q07'],'basis':'one_tree','purpose':'sanction_comparison'},modality='definition'),
        reason='Verwaltungskontext: 0,01 ha je Baum ist hier nur die Vergleichsgröße für Abweichungen, keine neue Baumprämie oder Mindestfläche.')
    add('i672-sanction-decision',[15,16],'(1) Die beantragte Förderung','6.7.3',context=True,
        reason='Vollständige fünfteilige Sanktionsregel als gemeinsamer Rechts-/Verfahrenskontext zugeordnet. Einzelentscheidungen benötigen Bewertung von Schwere, Ausmaß, Dauer und Häufigkeit; keine schematische automatische Rechtsentscheidung.')
    add('i673-force-majeure',[16],'In Fällen höherer Gewalt','6.8',ambiguous=True,
        reason='Höhere Gewalt: unterschiedliche Folgen für prämienrelevante Verpflichtungen sowie Voraussetzungen/sonstige Auflagen bleiben verbunden; kein pauschaler Kürzungssatz belegbar.')
    add('i68-no-payment-claim',[16],'Für den jährlichen Zahlungsantrag','6.9',
        builder=lambda f:f.f('annual_payment_claim_required','Jährlichen Zahlungsantrag samt FNN/Viehverzeichnis rechtzeitig einreichen',temporal={'recurrence':'annual'}),
        reason='Fehlender/zu später Zahlungsantrag: keine Zahlung und grundsätzlich Rückforderung, vorbehaltlich Anhörung. Terminverweis bleibt im vollständigen Quelltext.')
    sync_rows=s.selection([16,17],'Bestehen für die gleiche','6.10',footnotes=False)
    sync_rows+=s.selection([16],'8)',None)
    a.clause('i69-synchronisation',sync_rows,land,gr,
        builder=lambda f:f.f('new_commitment_when_synchronizing','Bei Synchronisation gesamte ursprüngliche Fläche in eine neue mindestens ebenso strikte Verpflichtung einbeziehen',scope={'exceptions':['K88','M10','G18']}),
        reason='Über Seitenumbruch fortlaufende Synchronisationsregel; die ausgeschlossenen Maßnahmen aus Fußnote 8 sind separat belegt und bleiben in demselben Quelltext.')
    add('i610-revision',[17],'Um sicherzustellen',None,
        builder=lambda f:f.f('revision_refusal_no_repayment','Bei nicht akzeptierter Normenanpassung Verpflichtung ohne Sanktion/Rückzahlung für bereits erbrachte Jahre beenden','action','permitted',scope={'condition':'Anpassung nach Revisionsklausel nicht akzeptiert'}),
        reason='Revisionsklausel mit Ausstieg ohne Rückzahlung und möglicher neuer AUKM; T10 hat eine ausdrücklich gesonderte Einjahresregel.')
    add('i71-authority',[18],'Antrags- und Bewilligungsbehörde','7.2',context=True,
        builder=lambda f:f.f('grant_authority','Zuständige Antrags- und Bewilligungsbehörde','category','eq','AELF, das die Betriebsnummer führt',scope={'exceptions':['I86: LWG','I88: ALE']},modality='definition'),
        reason='Zuständigkeit als gemeinsamer Quellenkontext mit ausdrücklichen Ausnahmen I86/I88; Behördenkommunikation ist keine Bewirtschaftungsauflage.')
    add('i721-online-application',[18],'Die Antragstellung für die flächenbezogenen','Die Antragstellung für die nicht-flächenbezogenen',
        builder=lambda f:f.f('application_channel','Grundantrag und zulässige Änderungen im festgelegten Antragszeitraum elektronisch über iBALIS einreichen',communication={'form':'iBALIS'}),
        reason='Gemeinsamer Antragsweg der Flächenmaßnahmen/Tierwohl; die spezifischen investiven Antragswege bleiben eigenständig.')
    add('i721-pond-enclosures',[18,19],'Bei den Maßnahmen G41 und G43','7.2.2',mids=a.mids(['G41','G43']),gid=gp,scope='parent',
        builder=lambda f:f.f('pond_application_enclosures','Bewertungsblatt mit Besatzvorgaben, KMU-Erklärung und Nachweise über Bewirtschaftungsbeschränkungen innerhalb Antragsfrist beim AELF einreichen',scope={'measure_codes':['G41','G43']}),
        reason='Spezifische Antragsunterlagen G41/G43; vollständiger Satz über den Seitenwechsel hinweg.')
    add('i722-annual-claim',[19],'Der Antragsteller ist verpflichtet','Die Regelungen zum Zahlungsantrag',mids=land,
        builder=lambda f:(f.f('annual_payment_application','Ergänzenden Zahlungsantrag mit aktuellen InVeKoS-Daten','frequency','eq',1,'event',temporal={'recurrence':'annual'}),f.f('report_all_land_animals','Alle landwirtschaftlich genutzten/beantragten nutzbaren Flächen, Maßnahmencodes und Tiere im FNN/Viehverzeichnis angeben')),
        reason='Jährliche Erklärungspflicht vollständig erfasst, einschließlich aller Tiere und Flächen sowie ANBest-P-Abgrenzung.')
    add('i731-authority-processing',[19],'Die zuständige Bewilligungsbehörde prüft','7.3.2',context=True,
        reason='Prüfung/Bescheid-Nebenbestimmungen: Verwaltungsaufgabe der Behörde, kein zusätzlicher landwirtschaftlicher Arbeitsgang.')
    add('i732-administration',[19,20],'Die für die Berechnung und Auszahlung','7.4',context=True,
        builder=lambda f:f.f('livestock_reference_period','Maßgeblicher Viehbesatz aus durchschnittlichem Bestand des jeweiligen Verpflichtungsjahres','category','eq','Jahresdurchschnitt des Verpflichtungsjahres',modality='definition'),
        reason='Datenverarbeitung und zentrale Auszahlung sind Behördenkontext; die fachlich relevante Durchschnittsbildung ist gesondert strukturiert.')
    add('i74-controls',[20],'Während des Verpflichtungszeitraums','7.5',context=True,
        reason='Kontrollbefugnisse und Zuständigkeiten inklusive Probenahme aus Boden, Pflanzen und Erzeugnissen. Der Adressat ist die Kontrollverwaltung, nicht eine neue Pflegeauflage.')
    add('i75-recovery-legal-basis',[20,21],'Die Aufhebung (Rücknahme',None,context=True,
        reason='Rechtsgrundlagen für Rücknahme, Rückforderung, Verzinsung und Kosten vollständig als Rechtskontext zugeordnet.')

    add('ii-area-corridors',[22],'Folgende Maßnahmen sind auf','Zu Nr. 4.2',mids=kulap_land,gid=gk,ambiguous=True,
        reason='Programmbestimmung benennt spezielle Förderkulissen einzelner Codes und Abstimmung mit uNB; Details stehen in den jeweiligen Maßnahmequellen.')
    add('ii-set-aside',[23],'Bei folgenden Maßnahmen','Zu Nr. 5',mids=a.mids(['K50','K51','K56','K60']),gid=gk,
        builder=lambda f:f.f('production_withdrawal_allowed','Förderung auch bei aus der Produktion genommenen Flächen','action','permitted',scope={'measure_codes':['K50','K51','K56','K60']}),
        reason='Ausdrücklich genannte gemeinsame Ausnahme für vier Ackermaßnahmen, keine Vermischung mit einem Elterncode.')
    add('ii-o10-reductions',[23],'Um Doppelförderungen zuverlässig','Um auch bei bestimmten',mids=a.mids(['O10']),gid=gk,
        builder=lambda f:f.f('o10_ecoscheme_reduction','Prämienabsenkung bei Teilnahme an ÖR4 oder ÖR6 auf betroffenen Flächen',scope={'measure_codes':['O10'],'combination_partners':['ÖR4','ÖR6'],'area_basis':'same_area'}),
        reason='O10-spezifischer Hinweis aus allgemeinem Programmabschnitt; keine nicht bezifferte Kürzung erfunden.')
    add('iii-additional-beneficiaries',[24],'Darüber hinaus sind Zuwendungsempfänger','Zu Nr. 2',mids=vnp,gid=gv,kind='eligibility',
        builder=lambda f:(f.f('vnp_minimum_managed_area','VNP: selbst bewirtschaftete landwirtschaftlich nutzbare Mindestfläche','quantity','gte',0.1,'ha',quote='mindestens jedoch 0,1 ha',dimension='area',modality='condition'),f.f('vnp_sme_other_land_managers','Sonstige Landbewirtschafter nach zweitem Spiegelstrich müssen KMU sein','category','eq','KMU',scope={'applicant_group':'sonstige Landbewirtschafter'},modality='condition')),
        reason='Vollständiger VNP-Empfängerkreis einschließlich KMU-Beschränkung und Unternehmensausschlüssen. 0,1 ha ist die im gelieferten aktuellen Quellabschnitt tatsächlich gedruckte Grenze.')
    add('iii-minimum-parcel',[25],'Die Maßnahmen sind auf','Zu Nr. 4.2',mids=vnp,gid=gv,kind='eligibility',
        builder=lambda f:f.f('vnp_requested_parcel_area','Mindestgröße eines beantragten Feldstücks','quantity','gte',0.05,'ha',quote='mindestens 0,05 ha',dimension='area',scope={'basis':'beantragtes Feldstück'},modality='condition'),
        reason='Richtlinie: 0,05 ha je beantragtem Feldstück. Merkblatt S74 nennt dagegen die Flächensumme einer Grundleistung; verschiedene Bezugsobjekte bleiben kenntlich.')
    add('iii-set-aside',[25],'Bei den folgenden Maßnahmen','Folgende Maßgaben',mids=vnp,gid=gv,
        builder=lambda f:f.f('vnp_nonproductive_land_allowed','Förderung benannter VNP-Leistungen auch bei aus der Produktion genommenen Flächen oder Teilen','action','permitted',scope={'measure_codes':['G11','G12','G13','G19','G21','G22','G23','G24','G25','D19','D21','D22','D23','E19','E22','E23','E24','E25','G29']}),
        reason='Ausnahme für die ausdrücklich aufgezählten VNP-Leistungen im gemeinsamen Programmabschnitt.')
    add('iii-application-information',[25],'Folgende Maßgaben','III.1',mids=vnp,gid=gv,
        builder=lambda f:f.f('vnp_other_land_manager_application_data','Bei beihilferelevanten Zuwendungen an sonstige Landbewirtschafter KMU-Daten, Vorhaben mit Anfang/Ende, Standort und benötigten Beihilfebetrag angeben',scope={'applicant_group':'sonstige Landbewirtschafter'}),
        reason='Eingeschränkter Adressatenkreis steht im Quelltext und im strukturierten Scope; keine allgemeine KMU-Erklärung für jeden Antragsteller abgeleitet.')
    add('iii-publication-records',[25,26],'Auf einer eigenen Internetseite',None,mids=vnp,gid=gv,context=True,
        builder=authority_records('grant_date'),
        reason='Behördenpflichten VNP: Veröffentlichung einzelner Beihilfen über 10.000 EUR und zehnjährige Aufbewahrung ab Gewährung; als Quellenkontext, nicht Bewirtschaftungsauflage.')
    add('iv-beneficiary',[27],'Nicht zuwendungsfähig sind ferner','Zu Nr. 3',mids=moor,gid=gmo,scope='parent',kind='eligibility',
        reason='Spezifischer gemeinsamer Empfängerausschluss für Unternehmen in Schwierigkeiten bzw. offene EU-Rückforderung; externe Definitionen bleiben verlinkter Quellenkontext.')
    add('iv-land-rights',[27],'Zuwendungen werden nur für Flächen','Zu Nr. 7.2.1',mids=moor,gid=gmo,scope='parent',kind='eligibility',builder=moor_rights,
        reason='Moorbodenkulisse UND Eigentum oder schriftliche Berechtigung: ausdrückliche UND/ODER-Struktur des gemeinsamen Moor-Abschnitts.')
    add('iv-application',[27],'Der Antrag enthält folgende Angaben',None,mids=moor,gid=gmo,scope='parent',
        builder=lambda f:f.f('moor_application_information','Name/KMU-Größe, Vorhaben mit Anfang/Ende, Standort und benötigten Beihilfebetrag im Antrag angeben'),
        reason='Vollständiger Antragsdatenblock des Moorbauernprogramms, kein isolierter Einleitungssatz.')
    add('iv-publication-records',[28],'Auf einer eigenen Internetseite',None,mids=moor,gid=gmo,scope='parent',context=True,builder=authority_records('grant_date'),
        reason='Behördenpflichten des Moorbauernprogramms; Aufbewahrung zehn Jahre ab Gewährung, Veröffentlichungsschwelle über 10.000 EUR.')
    add('v-recipients',[29],'Zuwendungsempfänger sind','Zu Nr. 2',mids=pond,gid=gp,scope='parent',kind='eligibility',
        builder=lambda f:f.f('pond_sme_applicant','Kleine und mittlere Unternehmen als Empfängerkreis','category','eq','KMU',modality='condition'),
        reason='Vollständiger gemeinsamer Teich-Empfängerkreis einschließlich unabhängig von der Flächengröße und beihilferechtlicher Ausschlüsse.')
    add('v-period',[29],'Der Bewilligungs- und Verpflichtungszeitraum umfasst','Zu Nr. 3',mids=pond,gid=gp,scope='parent',
        builder=lambda f:f.f('pond_commitment_duration','Bewilligungs-/Verpflichtungszeitraum','duration','eq',5,'year',quote='fünf Kalenderjahre'),
        reason='Die gemeinsame Fünfjahresdauer ist unmittelbar im Teich-Kapitel belegt.')
    add('v-application-data',[30],'Der Antrag enthält folgende Angaben','V.1',mids=pond,gid=gp,scope='parent',
        builder=lambda f:f.f('pond_application_data','KMU-Daten, Vorhaben mit Beginn/Ende, Standort, Zuschussart und benötigten Beihilfebetrag im Antrag angeben'),
        reason='Antragsunterlagen der Teichmaßnahmen vollständig zusammengefasst.')
    add('v-publication-records',[30],'Auf einer eigenen Internetseite',None,mids=pond,gid=gp,scope='parent',context=True,builder=authority_records('guideline_expiry'),
        reason='Teich-Verwaltung: zehn Jahre nach Außerkraftsetzung der Richtlinie aufbewahren; nicht mit zehn Jahren ab Gewährung gleichgesetzt.')

    authored_investment_context(a)
    authored_leaflet(a,gm,gv,gr,land)


def authority_records(start):
    def build(f):
        actor={'id':'grant_authority','label':'Bewilligungsstelle'}
        if '10.000' in f.req['text']:
            f.f('individual_aid_publication_threshold','Veröffentlichungsschwelle einer Einzelbeihilfe','quantity','gt',10000,'EUR',quote='10.000 Euro',dimension='grant_amount',modality='condition',actor=actor)
        f.f('authority_record_retention','Aufbewahrung durch die Bewilligungsstelle','duration','eq',10,'year',quote='zehn Jahre',actor=actor,
            temporal={'relative_to':'Gewährung der Beihilfe' if start=='grant_date' else 'Außerkraftsetzung der Richtlinie','direction':'after'})
    return build


def moor_rights(f):
    region=f.f('moor_soil_region','Fläche innerhalb der Moorbodenkulisse','category','eq',True,modality='condition')
    own=f.f('applicant_owns_land','Antragsteller ist Eigentümer','category','eq',True,modality='condition')
    right=f.f('written_implementation_right','Schriftliche Berechtigung zur Durchführung','category','eq',True,modality='condition')
    f.rule('require',body=allof(region,anyof(own,right)))


def authored_investment_context(a):
    s=a.source
    for code, pages, processing, pub_pages, start in [
        ('I80',[33], 'Bezüglich Nr. 6 ANBest-P',[33,34],'guideline_expiry'),
        ('I82',[37], 'Bezüglich Nr. 6 ANBest-P',[37,38],'guideline_expiry'),
        ('I84',[41], 'Ergänzend werden auch die Regelungen',[41,42],'guideline_expiry'),
        ('I86',[45], 'Bezüglich Nr. 6 ANBest-P',[45],'guideline_expiry'),
        ('I88',[49], 'Ergänzend werden auch die Regelungen',[49],'grant_date'),
    ]:
        mids=a.mids([code]);gid=a.group('admin-'+code.lower(),code+' · Antragsabwicklung und Verwaltung','shared_source',mids,pages+pub_pages,'Direkter spezifischer Abschnitt dieser Investitionsmaßnahme; Behördenkontext wird separat als solcher markiert.')
        rows=s.selection(pages,processing,'Auf einer eigenen Internetseite')
        def controls(f):
            f.f('application_after_implementation','Auszahlung erst nach Durchführung des Vorhabens beantragen',temporal={'relative_to':'Vorhabendurchführung','direction':'after'})
            if 'mindestens fünf Prozent' in f.req['text']:
                f.f('annual_expenditure_control_share','Jährlicher Vor-Ort-Kontrollanteil an den Ausgaben','quantity','gte',5,'percent',quote='mindestens fünf Prozent',dimension='control_share',actor={'id':'grant_authority','label':'Kontrollbehörde'},temporal={'recurrence':'annual'})
            if 'mindestens ein Prozent' in f.req['text']:
                f.f('ex_post_control_share','Jährlicher nachgelagerter Kontrollanteil','quantity','gte',1,'percent',quote='mindestens ein Prozent',dimension='control_share',actor={'id':'grant_authority','label':'Kontrollbehörde'},scope={'basis':'Förderfälle' if code=='I82' else 'Ausgaben'},temporal={'recurrence':'annual'})
        a.clause(code.lower()+'-administrative-controls',rows,mids,gid,'direct',context=True,builder=controls,
            reason='Spezifische Antragsabwicklung und Kontrollbefugnisse '+code+'. Prozentwerte betreffen den Kontrollumfang der Behörde, nicht den betrieblichen Flächenanteil.')
        rows=s.selection(pub_pages,'Auf einer eigenen Internetseite',None)
        a.clause(code.lower()+'-publication-retention',rows,mids,gid,'direct',context=True,builder=authority_records(start),
            reason=code+': Veröffentlichung und Aufbewahrung sind Pflichten der Bewilligungsstelle; Beginn der Zehnjahresfrist aus genau diesem Absatz erhalten.')
    mids=a.mids(['T10']);gid=a.group('t10-admin','T10 · Antragsabwicklung und Verwaltung','shared_source',mids,[51],'T10-spezifischer Richtlinienabschnitt.')
    a.clause('t10-no-revision',s.selection([51],'Aufgrund der Einjährigkeit','Zu Nr. 7.2.1'),mids,gid,'direct',context=True,
        builder=lambda f:f.f('t10_revision_clause','Bei einjähriger T10-Maßnahme wird keine Revisionsklausel aufgenommen','category','eq',False,modality='definition'),
        reason='Ausdrückliche Ausnahme vom gemeinsamen Abschnitt I.6.10; T10 hat keine mehrjährige Revisionsklausel.')
    a.clause('t10-publication-records',s.selection([51],'Auf einer eigenen Internetseite',None),mids,gid,'direct',context=True,builder=authority_records('grant_date'),
        reason='T10: Veröffentlichung und zehnjährige Aufbewahrung ab Beihilfegewährung durch die Behörde.')


def authored_leaflet(a,gm,gv,gr,land):
    # Further individually selected source clauses are defined in the companion
    # authoring module to keep this guarded delta helper reviewable.
    from audit_v5_by_current_leaflet import supplement
    supplement(a,gm,gv,gr,land)


def apply_delta(root, delta):
    for fname,addkey,updatekey in [('requirements','requirements_add','requirements_update'),('annotations','annotations_add','annotations_update'),('relations',None,'relations_update')]:
        path=root/'data'/f'{fname}.json';records=read(path);byid={r['id']:r for r in records}
        for item in delta.get(updatekey,[]):
            old=byid[item['id']]
            if old==item['after']:
                continue
            assert objsha(old)==item['before_sha256'], (fname,item['id'],'changed since source audit')
            old.clear();old.update(copy.deepcopy(item['after']))
        for item in delta.get(addkey,[]) if addkey else []:
            if item['id'] in byid:
                assert byid[item['id']]==item, (fname,item['id'],'existing collision')
            else:
                records.append(copy.deepcopy(item));byid[item['id']]=item
        write(path,records)
    for mid,links in delta['measure_links'].items():
        path=root/'data/measures'/f'{mid}.json';m=read(path)
        m['requirement_ids']=unique([x for x in m['requirement_ids'] if x not in links.get('remove',[])]+links.get('add',[]))
        write(path,m)
    for mid,fields in delta.get('measure_fields_add',{}).items():
        path=root/'data/measures'/f'{mid}.json';m=read(path)
        for key,values in fields.items():
            m[key]=unique(m.get(key,[])+values)
        write(path,m)
    for mid,entries in delta.get('payment_refs_add',{}).items():
        path=root/'data/measures'/f'{mid}.json';m=read(path)
        for payment in m.get('payments',[]):
            if payment['id'] in entries:
                payment['source_refs']=unique(payment.get('source_refs',[])+entries[payment['id']])
        write(path,m)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=ROOT)
    p.add_argument('--apply',action='store_true')
    args=p.parse_args();root=args.root.resolve()
    delta_path=root/'docs/audit_v5/by_current_patch.json'
    if args.apply:
        apply_delta(root,read(delta_path))
        print(json.dumps({'applied':True,'delta':str(delta_path)}));return
    a=Audit(root);authored(a)
    from audit_v5_by_current_coverage import finalize
    finalize(a)
    write(delta_path,a.patch)
    write(root/'docs/audit_v5/by_current_scope.json',{'groups':list(a.groups.values()),'assignments':a.assignments})
    write(root/'docs/audit_v5/by_current_changes.json',a.changes)
    print(json.dumps({'requirements_add':len(a.patch['requirements_add']),'requirements_update':len(a.patch['requirements_update']),
                      'annotations_add':len(a.patch['annotations_add']), 'groups':len(a.groups),'assignments':len(a.assignments)}))


if __name__=='__main__':
    main()
