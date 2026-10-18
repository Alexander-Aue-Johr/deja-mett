#!/usr/bin/env python3
"""Apply the individually authored NW PDF audit for release 4.

The named corrections below were read against all 102 pages of doc-05..18.
This is a reproducible review patch, not a general text extraction heuristic.
Original PDFs are read only. New source regions come from actual PDF text lines
and raster ink, with independent annotations for continued physical pages.

Run without arguments to inspect the proposed patch. --apply writes canonical
NW records and a complete before/after audit; run the common anchor/build tools
after all regional patches. Requires PyMuPDF only for authoring this patch.
"""
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import re
import unicodedata
from pathlib import Path

import fitz

from refine_sources import ink_trim

ROOT = Path(__file__).resolve().parents[1]
METHOD = 'pdf_source_audit_v4'
DAY = '2026-10-07'
ORIGIN = 'nw-pdf-audit-v4'


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def sha(value):
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def slug(value):
    value = unicodedata.normalize('NFKD', value.lower().replace('ß', 'ss'))
    return re.sub('[^a-z0-9]+', '_', ''.join(c for c in value if not unicodedata.combining(c))).strip('_')


def unique(values):
    return list(dict.fromkeys(values))


def ref(fact):
    return {'op': 'fact', 'fact_id': fact['id']}


def all_of(*nodes):
    return {'op': 'all', 'args': [n if 'op' in n else ref(n) for n in nodes]}


def any_of(*nodes):
    return {'op': 'any', 'args': [n if 'op' in n else ref(n) for n in nodes]}


def neg(fact):
    return {'op': 'not', 'arg': ref(fact)}


class Audit:
    def __init__(self, root):
        self.root = root
        self.requirements = read(root / 'data/requirements.json')
        self.by_id = {r['id']: r for r in self.requirements}
        self.annotations = read(root / 'data/annotations.json')
        self.ann = {a['id']: a for a in self.annotations}
        self.measures = {p.stem: read(p) for p in sorted((root / 'data/measures').glob('nw-*.json'))}
        self.old_measures = copy.deepcopy(self.measures)
        self.before = {}
        self.changed = {}
        self.documents = {}
        self.lines = {}
        self.pixels = {}
        self.added_annotations = []
        self.before_annotations = {}
        self.current = None

    def edit(self, rid, reason, *, status='reviewed_structured'):
        r = self.by_id[rid]
        assert rid not in self.changed, ('Duplicate authored correction', rid)
        self.before[rid] = copy.deepcopy(r)
        r.setdefault('source_revisions', []).append({
            'version': '4.0.0', 'method': METHOD, 'original_text': r['text'],
            'original_sha256': sha(r['text']), 'original_source_refs': r['source_refs'],
            'source_refs': copy.deepcopy(r['source_refs']),
            'source_segments': copy.deepcopy(r.get('source_segments', [])),
            'original_structured_sha256': sha(r.get('structured', {})),
            'reason': reason,
        })
        r['review'] = {'status': status, 'method': METHOD, 'reviewer': 'ChatGPT',
                      'reviewed_at': DAY, 'reason': reason, 'input_sha256': sha(r['text'])}
        r['structured'] = {'schema_version': '2.0', 'status': 'curated', 'facts': [], 'rules': [],
                           'residual_spans': [], 'coverage_note':
                           'Am Original-PDF einzeln geprüfte Modellierung. Die dokumentierte Prüfbegründung '
                           'nennt Grenzen und Ausnahmen; dies ist keine rechtliche Freigabe.'}
        r['constraints'] = []
        if status != 'reviewed_context':
            r.pop('role', None)
        self.changed[rid] = {'reason': reason, 'status': status}
        self.current = r
        return r

    def evidence(self, quote=None):
        r = self.current
        start = 0 if quote is None else r['text'].index(quote)
        end = len(r['text']) if quote is None else start + len(quote)
        assert end > start
        return {'source_refs': list(r['source_refs']), 'source_span': {'start': start, 'end': end},
                'quote': r['text'][start:end]}

    def fact(self, label, *, kind='action', op='required', value=None, modality=None, quote=None, **extra):
        r = self.current
        modality = modality or {'prohibited': 'prohibition', 'permitted': 'permission'}.get(op, 'obligation')
        f = {'id': 'fact-' + sha(ORIGIN + ':' + r['id'] + ':' + str(len(r['structured']['facts'])) + ':' + label)[:16],
             'kind': kind, 'subject': {'id': slug(label), 'label': label}, 'operator': op,
             'modality': modality, 'context': extra.pop('context', label),
             'evidence': self.evidence(quote), 'extraction': {'method': METHOD, 'confidence': 'high'}, **extra}
        if value is not None:
            f['value'] = value
        r['structured']['facts'].append(f)
        return f

    def a(self, label, op='required', **kw):
        return self.fact(label, op=op, **kw)

    def c(self, label, value=True, **kw):
        return self.fact(label, kind='category', op='eq', value=value, modality=kw.pop('modality', 'condition'), **kw)

    def q(self, label, value, unit, op='eq', **kw):
        kind = kw.pop('kind', 'date' if unit == 'date' else 'duration' if unit in ['day', 'year', 'working_day'] else 'quantity')
        dimension = {'ha': 'area', 'm2': 'area', 'm': 'length', 'cm': 'length', 'percent': 'percentage',
                     'gv': 'livestock_units', 'gv/ha': 'stocking_density', 'rgv/ha': 'stocking_density',
                     'tree/ha': 'tree_density', 'tree': 'count', 'count': 'count', 'kg/ha': 'mass_per_area',
                     'date': 'date', 'EUR': 'payment_threshold'}.get(unit, kind)
        return self.fact(label, kind=kind, op=op, value=value, unit=unit, dimension=dimension, **kw)

    def rule(self, kind='if', **nodes):
        rule = {'id': 'rule-' + sha(ORIGIN + self.current['id'] + str(len(self.current['structured']['rules'])))[:16],
                'kind': kind, 'status': 'curated', 'evidence': self.evidence(), **nodes}
        self.current['structured']['rules'].append(rule)
        return rule

    def pdf_lines(self, doc):
        if doc in self.lines:
            return self.lines[doc]
        d = fitz.open(self.root / f'web/pdf/{doc}.pdf')
        self.documents[doc] = d
        lines = []
        for pi, p in enumerate(d):
            for b in p.get_text('dict', sort=True)['blocks']:
                for line in b.get('lines', []):
                    text = ''.join(s['text'] for s in line['spans']).strip()
                    if not text:
                        continue
                    # Publication footers belong to document metadata, not the numbered provision.
                    if doc in ['doc-10', 'doc-15'] and line['bbox'][1] > 760:
                        continue
                    lines.append({'page': pi + 1, 'text': text, 'box': list(line['bbox'])})
        self.lines[doc] = lines
        return lines

    def section(self, doc, start, end, pages=None):
        lines = self.pdf_lines(doc)
        candidates = [i for i, line in enumerate(lines)
                      if line['text'] == start and (pages is None or line['page'] in pages)]
        assert len(candidates) == 1, (doc, start, candidates)
        lo = candidates[0]
        hi = next(i for i in range(lo + 1, len(lines)) if lines[i]['text'] == end) if end else len(lines)
        chosen = lines[lo + 1:hi]
        assert chosen
        return chosen

    def new_section(self, key, doc, start, end, owners, reason, *, status='reviewed_structured', pages=None):
        chosen = self.section(doc, start, end, pages)
        rid = 'req-' + sha(ORIGIN + ':' + key)[:16]
        assert rid not in self.by_id
        by_page = collections.defaultdict(list)
        for line in chosen:
            by_page[line['page']].append(line)
        source_refs, segments = [], []
        text = ''
        for pn, page_lines in by_page.items():
            piece = ' '.join(x['text'] for x in page_lines)
            # Remove only actual line-end word hyphenation; keep punctuation in the original runs.
            piece = re.sub(r'(?<=\w)- (?=[a-zäöüß])', '', piece)
            if text:
                text += ' '
            start_offset = len(text)
            text += piece
            aid = 'a-' + sha(ORIGIN + ':' + key + ':' + doc + ':' + str(pn))[:16]
            p = self.documents[doc][pn - 1]
            pixelkey = (doc, pn)
            if pixelkey not in self.pixels:
                self.pixels[pixelkey] = p.get_pixmap(matrix=fitz.Matrix(2, 2), colorspace=fitz.csGRAY, alpha=False)
            runs = [{'text': x['text'], 'box': [round(v, 3) for v in ink_trim(x['box'], self.pixels[pixelkey], 2, p.rect)]}
                    for x in page_lines]
            annotation = {'id': aid, 'doc': doc, 'page': pn, 'boxes': [x['box'] for x in runs],
                          'quote': piece, 'text_runs': runs, 'locator_status': 'verified_pdf_lines_v4',
                          'geometry_refinement': {'version': ORIGIN, 'method': ['original_pdf_text_lines', 'original_pdf_raster_ink']},
                          'owners': [{'measure_id': mid, 'field_id': rid, 'kind': 'requirement', 'label': piece[:140]} for mid in owners]}
            self.annotations.append(annotation)
            self.ann[aid] = annotation
            self.added_annotations.append(aid)
            source_refs.append(aid)
            segments.append({'start': start_offset, 'end': len(text), 'source_refs': [aid]})
        r = {'id': rid, 'kind': 'general', 'text': text, 'source_refs': source_refs, 'source_segments': segments,
             'constraints': [], 'review': {'status': status, 'method': METHOD, 'reviewer': 'ChatGPT',
                                         'reviewed_at': DAY, 'reason': reason},
             'structured': {'schema_version': '2.0', 'status': 'curated', 'facts': [], 'rules': [],
                            'residual_spans': [], 'coverage_note': 'Vollständiger zusammenhängender Abschnitt aus dem Original-PDF; '
                            'strukturierte Fakten decken die ausdrücklich benannten Aussagen ab.'}}
        if status in ['reviewed_no_fact', 'reviewed_context']:
            r['structured']['residual_spans'] = [{'start': 0, 'end': len(text), 'reason': reason}]
        if status == 'reviewed_context':
            r['role'] = 'source_context'
        self.requirements.append(r)
        self.by_id[rid] = r
        self.changed[rid] = {'reason': reason, 'status': status, 'new': True, 'source_section': f'{doc} {start}'}
        self.current = r
        for mid in owners:
            self.measures[mid]['requirement_ids'].append(rid)
            self.measures[mid]['source_documents'] = sorted(set(self.measures[mid]['source_documents']) | {doc})
        return r

    def finish(self):
        for rid in self.changed:
            r = self.by_id[rid]
            rules = r['structured']['rules']
            by_fact = collections.defaultdict(list)

            def visit(node, ruleid):
                if not isinstance(node, dict):
                    return
                if node.get('op') == 'fact':
                    by_fact[node['fact_id']].append(ruleid)
                for child in node.get('args', []):
                    visit(child, ruleid)
                if 'arg' in node:
                    visit(node['arg'], ruleid)

            for rule in rules:
                for field in ['condition', 'then', 'body', 'exception']:
                    visit(rule.get(field), rule['id'])
                for node in rule.get('args', []):
                    visit(node, rule['id'])
            for f in r['structured']['facts']:
                if f['kind'] not in ['quantity', 'date', 'duration', 'frequency'] or not f.get('unit'):
                    continue
                if f['operator'] not in ['gte', 'gt', 'lte', 'lt', 'eq', 'between']:
                    continue
                c = {'dimension': f.get('dimension', f['kind']), 'subject': f['subject']['label'],
                     'operator': f['operator'], 'value': f['value'], 'unit': f['unit'], 'context': f['context'],
                     'origin': ORIGIN, 'fact_id': f['id'], 'modality': f['modality'], 'source_refs': f['evidence']['source_refs']}
                for key in ['max_value', 'animal_types', 'animal_labels', 'temporal', 'scope', 'applies_to', 'predicate_role']:
                    if key in f:
                        c[key] = copy.deepcopy(f[key])
                if by_fact[f['id']]:
                    c['condition_rule_ids'] = unique(by_fact[f['id']])
                r['constraints'].append(c)
            if r['review']['status'] == 'reviewed_structured':
                assert r['structured']['facts'], rid
            for aid in r['source_refs']:
                # Labels must follow repaired text while existing ownership is retained.
                for owner in self.ann[aid].get('owners', []):
                    if owner.get('field_id') == rid:
                        owner['label'] = r['text'][:140]
        return self


def common_fixes(v):
    # doc-10 p4 and doc-18 p3: complying with pesticide law never means applying pesticide.
    v.edit('req-372668683719b9bf', 'doc-10 S. 4 Nr. 5.1: Rechtsanforderungen einhalten, kein Gebot zum Pflanzenschutzmitteleinsatz.')
    v.a('Verbindliche Cross-Compliance-Grundanforderungen einhalten')
    v.a('Einschlägige Kriterien und Mindesttätigkeiten der landwirtschaftlichen Tätigkeit einhalten')
    v.a('Mindestanforderungen für die Anwendung von Düngemitteln und Pflanzenschutzmitteln einhalten')
    v.edit('req-2051905da049b8ac', 'doc-10 S. 5 Nr. 5.3: fünf weitere Jahre Aufbewahrung nach dem Verpflichtungszeitraum; die frühere Auslegung als Verpflichtungsdauer unter fünf Jahren war falsch.')
    v.a('Fördernotwendige Unterlagen aufbewahren')
    v.q('Aufbewahrung nach Ende des Verpflichtungszeitraums', 5, 'year', 'gte', temporal={'relative_to': 'Ende des Verpflichtungszeitraums', 'direction': 'after'})
    v.edit('req-806f81cfd28fd2e8', 'doc-18 S. 3 Nr. 5.1 a–e vollständig geprüft: Bewirtschaftung, Konditionalität, Meldepflicht, Aufbewahrung und Evaluierung. Zwei fehlerhafte Altfakten durch getrennte Vorgaben ersetzt.')
    v.a('Flächen entsprechend den vereinbarten Vorgaben bewirtschaften oder pflegen', temporal={'anchor': 'im Zuwendungsbescheid festgesetzte Dauer'})
    v.a('Konditionalität, einschlägige nationale und unionsrechtliche Anforderungen einhalten')
    v.a('Mindestanforderungen für die Anwendung von Düngemitteln und Pflanzenschutzmitteln einhalten')
    v.a('Landwirtschaftliche Tätigkeit nach § 3 GAP-Direktzahlungen-Verordnung ausüben')
    v.a('Antragsabweichungen und Flächenänderungen elektronisch mitteilen', action={'method': 'Vorgegebenes elektronisches Verfahren', 'recipient': 'Bewilligungsbehörde'}, temporal={'anchor': 'mit dem Auszahlungsantrag; Flächenänderungen zusätzlich mit dem Flächenverzeichnis'})
    v.a('Fördernotwendige Unterlagen aufbewahren')
    v.q('Aufbewahrung nach Ende des Verpflichtungszeitraums', 5, 'year', 'gte', temporal={'relative_to': 'Ende des Verpflichtungszeitraums', 'direction': 'after'})
    v.a('An der Evaluierung mitwirken und erforderliche Auskünfte erteilen')
    # Bagatellgrenzen are payment eligibility thresholds, never a management-area minimum.
    threshold_ids = {
        'req-84086072a0dd76a9':650, 'req-2738f7d31ec09679':600, 'req-2f2e0b5519e939d3':194,
        'req-2c342f133b8f2af5':500, 'req-686a5dd572066472':500, 'req-b6a679a07c26217f':200,
        'req-f7845fde986d3bd0':500, 'req-59dc7ab1299c9431':500, 'req-7ab30b6a87c4691f':500,
        'req-1a746ae30d8d1fb2':500, 'req-953acaad9b5a6c13':100,
    }
    # Remaining 2014 B/C thresholds are located by exact already-reviewed wording.
    for r in v.requirements:
        if r['text'] in ['Bagatellgrenze: 900 Euro pro Jahr.', 'Bagatellgrenze: 220 Euro pro Jahr.']:
            if any(v.ann[a]['doc'] == 'doc-10' for a in r['source_refs']):
                threshold_ids[r['id']] = 900 if '900' in r['text'] else 220
    for rid, amount in threshold_ids.items():
        v.edit(rid, 'Jährliche Bagatellgrenze unmittelbar mit der Prämienregel im Original-PDF abgeglichen; als Förderbetragsvoraussetzung modelliert, nicht als ausgezahlte Prämie.')
        # A section heading accidentally appended to two thresholds is not part of the threshold.
        r = v.current
        if ' III.' in r['text']:
            r['text'] = r['text'].split(' III.')[0]
            r['source_segments'] = [{'start': 0, 'end': len(r['text']), 'source_refs': r['source_refs']}]
        v.q('Jährlicher Mindestbetrag für die Bewilligung', amount, 'EUR', 'gte', modality='condition',
            temporal={'recurrence': 'annual'}, scope={'basis': 'Grundbewilligung' if rid == 'req-953acaad9b5a6c13' else 'je Fördermaßnahme'})


def aum_fixes(v):
    for rid in ['req-3d66ff4f2c40ebd1', 'req-3677e066f1293774']:
        v.edit(rid, 'doc-10 S. 6 / doc-15 S. 6: Mehr als fünf Kulturen und unterschrittener 10-%-Anteil sind Voraussetzungen einer Zusammenfassung; sie sind keine zusätzlichen Anbaupflichten.')
        a = v.q('Angebaute Hauptfruchtarten', 5, 'count', 'gt', modality='condition')
        b = v.q('Anteil mindestens einer Hauptfruchtart', 10, 'percent', 'lt', modality='condition')
        c = v.a('Hauptfruchtarten für den Mindestanteil zusammenfassen', 'permitted')
        v.rule(condition=all_of(a,b), then=ref(c))
    v.edit('req-748cad9007033a20', 'doc-10 S. 22 Nr. 13.1: Antragsfrist und Übergangsvorschriften getrennt, 1 oder 2 Jahre als erlaubte Verkürzung; A nur Folgeantrag, E keine Neuanträge ab 2020.')
    v.q('Grundantrag vor Verpflichtungsbeginn einreichen', '06-30', 'date', 'lte', temporal={'relative_to':'Verpflichtungsbeginn','direction':'before'})
    v.c('Zuständige Kreisstelle', 'Betriebssitz; bei Betriebssitz außerhalb NW überwiegender Teil der beantragten NW-Flächen', modality='definition')
    cond = v.c('Antragstellung ab dem Jahr 2020')
    duration = v.q('Verkürzte Verpflichtungsdauer', 1, 'year', 'between', max_value=2, modality='permission')
    v.rule(condition=ref(cond), then=ref(duration))
    v.c('Ab 2020 zulässige Antragstellung für Maßnahme A', 'Nur einjährige Folgeanträge', modality='definition', applies_to={'measure_codes':['A']})
    v.a('Ab 2020 neue Anträge für Maßnahme E stellen', 'prohibited', applies_to={'measure_codes':['E']})
    v.edit('req-cb44749207782b2e', 'doc-10 S. 22 Nr. 13.3: Kalenderjahr für A–D und abweichendes Juli–Juni-Jahr für E getrennt mit Maßnahmenbezug.')
    v.q('Beginn des Verpflichtungsjahres A bis D', '01-01','date', applies_to={'measure_codes':['A','B','C','D']}, temporal={'recurrence':'annual'})
    v.q('Beginn des Verpflichtungsjahres E', '07-01','date', applies_to={'measure_codes':['E']}, temporal={'recurrence':'annual'})
    v.q('Ende des Verpflichtungsjahres E', '06-30','date', applies_to={'measure_codes':['E']}, temporal={'year_offset':1})
    v.edit('req-9fccb6318d85052a', 'doc-15 S. 7 Nr. 8.2.1: „keiner ... größer als fünf Hektar“ bedeutet höchstens 5 ha; widersprüchlicher >5-ha-Fakt entfernt, Nachbarschaftsregel mit erfasst.')
    v.q('Größe jedes Ackerschlags',5,'ha','lte', scope={'area':'Ackerfläche des Betriebes in Nordrhein-Westfalen'}, temporal={'start_event':'Aussaat der Hauptfrucht','end_event':'Ernte der Hauptfrucht'})
    a=v.c('Ackerschläge liegen unmittelbar nebeneinander im selben Feldblock')
    b=v.c('Ackerschläge desselben Betriebes werden mit derselben Hauptfruchtart landwirtschaftlich genutzt')
    c=v.a('Benachbarte Ackerschläge bei der Prüfung der 5-ha-Grenze zusammenfassen')
    v.rule(condition=all_of(a,b),then=ref(c))
    # Strip maintenance: restore location, restore deadline and final-year retention are distinct events.
    for rid, label, minimum, maximum in [
        ('req-3deec4370b835e07','Uferrandstreifen',10,30),
        ('req-cc5013e1381d288b','Erosionsschutzstreifen',5,50),
        ('req-0078eaca4ff0dfef','Buntbrachen',None,None),
        ('req-efefb9d74dff99b5','Wildpflanzenflächen',None,None),
    ]:
        v.edit(rid, 'doc-15 Nr. 9.3.1/10.3.1/11.2.3/12.2.2: Breite, Lageerhalt, bedingte Wiederherstellung und Aussaat-/Erhaltungsfristen getrennt. Ein Wiederherstellungstermin ist kein Verpflichtungsbeginn; „bis ... beibehalten“ kein spätestes Bestandsende.')
        if minimum is not None:
            v.q(label+'breite',minimum,'m','between',max_value=maximum)
            v.a(label+' mit mehrjährigen Grasarten oder gräserbetonter Mischung anlegen')
        v.a('Umfang und Lage der erstmalig angelegten '+label+' beibehalten',temporal={'anchor':'commitment_period'})
        a=v.q('Festgestellte Abweichung von Umfang oder Lage',2,'percent','gte',modality='condition')
        b=v.a('Umfang und Lage der '+label+' wiederherstellen')
        c=v.q('Wiederherstellung abschließen','05-15','date','lte',temporal={'year_offset':1})
        v.rule(condition=ref(a),then=all_of(b,c))
        if minimum is not None:
            sow=v.q('Einsaat im ersten Verpflichtungsjahr','05-15','date','lt',temporal={'anchor':'erstes Verpflichtungsjahr'})
            approval=v.c('Bewilligungsbehörde genehmigt eine abweichende Einsaatfrist')
            alternative=v.a('Einsaat mit genehmigter abweichender Frist vornehmen','permitted')
            v.rule('unless',body=ref(sow),exception=ref(approval))
            v.rule(condition=ref(approval),then=ref(alternative))
            existing=v.c('Bereits bestehende Begrünung erfüllt die Anforderungen an Saatmischung und Breite')
            permitted=v.a('Bestehende Begrünung beibehalten','permitted')
            v.rule(condition=ref(existing),then=ref(permitted))
            v.q('Frühestes Ende der Beibehaltung im letzten Verpflichtungsjahr','08-15','date','gte',temporal={'anchor':'letztes Verpflichtungsjahr'})
    for rid,label,last in [
        ('req-2d89f4e744df6455','Blüh- und Schonstreifen/-flächen','07-31'),
        ('req-13ad67d37436e6e3','Buntbrachen','08-15'),
        ('req-9069c920149183d7','Mehrjährige Wildpflanzenmischungen',None),
    ]:
        v.edit(rid, 'doc-10 S. 13–14 / doc-15 S. 12/15: Erlaubt wird die Herbsteinsaat nach Ernte der Hauptkultur, kein eigenständiger Erntevorgang. Die erforderliche Beibehaltung wird als frühestes Ende modelliert.')
        v.q('Einsaat der '+label,'05-15','date','lte',temporal={'anchor':'erstes Verpflichtungsjahr' if rid!='req-2d89f4e744df6455' else 'betreffendes Einsaatjahr'})
        v.a('Herbsteinsaat nach Ernte der Hauptkultur im Vorjahr vornehmen','permitted',temporal={'year_offset':-1,'relative_to':'Ernte der Hauptkultur','direction':'after'})
        v.a(label+' an Ort und Stelle beibehalten',temporal={'anchor':'commitment_period'})
        if last:
            v.q('Frühestes Ende der Beibehaltung',last,'date','gte',temporal={'anchor':'letztes Verpflichtungsjahr; bei Blüh- und Schonstreifen auch vor Verlegung'})
        if rid=='req-2d89f4e744df6455':
            v.a('Bestand bis zur Ernte der Hauptfrucht und wenigstens bis 31. Juli erhalten',temporal={'anchor':'letztes Verpflichtungsjahr oder vor Verlegung'})
        elif last is None:
            v.c('Ende des Verpflichtungszeitraums','Abschluss der Ernte im letzten Verpflichtungsjahr',modality='definition')
    v.edit('req-0b6bec6adf2f37a4','doc-15 S. 17 Nr. 13.4.1: Stoppelbrache ist Zusatzoption nach Getreide mit weiter Reihe; Erhaltung bis Februar, jährlicher Antrag und maximal gleiche Bezugsfläche erfasst.')
    c=v.c('Zuvor auf derselben Fläche Getreide mit weiter Reihe angebaut und geerntet')
    a=v.a('Stoppelbrache nach der Getreideernte anlegen','permitted')
    v.rule(condition=ref(c),then=ref(a))
    v.q('Frühestes Ende des Stoppelerhalts','02-01','date','gte',temporal={'year_offset':1})
    v.a('Umfang der Stoppelbrache jährlich im Auszahlungsantrag beantragen',temporal={'recurrence':'annual'})
    v.q('Stoppelbrache im Verhältnis zur tatsächlich mit weiter Reihe angebauten Getreidefläche',100,'percent','lte',scope={'numerator':'Stoppelbrache','denominator':'Tatsächlich mit weiter Reihe angebautes Getreide'})
    v.edit('req-d2cfb882d07f590b','doc-15 S. 17 Nr. 13.4.2: Beide Verbote erfasst; die mechanische Stoppelbearbeitung fehlte bisher als Fakt.')
    v.a('Stoppeln mechanisch bearbeiten','prohibited')
    v.a('Pflanzenschutzmittel auf der Stoppelbrache einsetzen','prohibited')
    v.edit('req-57e19f8c1abdc999','doc-15 S. 17 Nr. 13.3.4: Behandlungen, Saatgutbeizung, Insektizid-/Fungizidverbot und Zeitpunkt mechanischer Beikrautregulierung getrennt geprüft.')
    v.a('Gebeiztes Saatgut einsetzen','permitted')
    v.q('Behandlungen mit Herbiziden oder Wachstumsreglern zusätzlich zur Saatgutbeizung',2,'count','lte',kind='frequency',modality='permission',temporal={'anchor':'je geförderte Getreidekultur'})
    v.a('Insektizide im Bestand einsetzen','prohibited')
    v.a('Fungizide im Bestand einsetzen','prohibited')
    v.q('Mechanische Beikrautregulierung','04-01','date','lt',modality='permission')
    for rid in ['req-7755120837703e85','req-ec7682a1e769d58e']:
        v.edit(rid,'doc-15 Nr. 9.3.5/10.3.5: Nur über notwendige Nachsaat hinausgehende Bodenbearbeitung ist verboten; der unqualifizierte Bodenbearbeitungsverzicht war zu weitgehend.')
        v.a('Boden über eine gegebenenfalls notwendige Nachsaat hinaus bearbeiten','prohibited')
        v.a('Begrünung durch mechanische Bearbeitung wesentlich beeinträchtigen','prohibited')
    v.edit('req-6b1870602434b93b','doc-10 S. 16 Nr. 11.3.4: Verlängerte Aussaatfrist bis 1. Oktober nur für späträumende Kulturen und behördlich zugelassene spätsaatgeeignete Zwischenfrüchte.')
    normal=v.q('Reguläre Einsaat der Zwischenfrucht','09-05','date','lte',temporal={'relative_to':'Ernte der Hauptkultur','direction':'after'})
    c1=v.c('Später räumende Hauptkultur')
    c2=v.c('Spätsaatgeeignete Zwischenfrucht und behördliche Zulassung auf Empfehlung der Gewässerschutzberatung')
    later=v.q('Genehmigte spätere Einsaat','10-01','date','lte',modality='permission')
    v.rule('unless',body=ref(normal),exception=all_of(c1,c2))
    v.rule(condition=all_of(c1,c2),then=ref(later))
    v.edit('req-ee30eadcb466906e','doc-10 S. 16 Nr. 11.3.6: Mindestbeibehaltung bis 15. Februar; den widersprüchlichen „Begrünung höchstens bis“-Fakt entfernt.')
    v.q('Frühestes Ende der Beibehaltung von Zwischenfrucht und Untersaat','02-15','date','gte',temporal={'year_offset':1})
    v.a('Zwischenfrucht vor Ablauf der Beibehaltungsfrist umbrechen oder einarbeiten','prohibited')
    v.edit('req-bfcea67f6164bc69','doc-10 S. 16 Nr. 11.3.7: Frühere Mahd ist nur bei sicherem Wiederaustrieb erlaubt; vor 16. Februar besteht ein Beweidungsverbot mit Ausnahme der Wanderschäferei.')
    regrow=v.c('Zwischenfrucht treibt sicher wieder aus')
    mow=v.a('Zwischenfrucht vor 16. Februar mähen und Mähgut abfahren','permitted')
    v.rule(condition=ref(regrow),then=ref(mow))
    ban=v.a('Zwischenfrucht vor 16. Februar beweiden','prohibited')
    exception=v.c('Beweidung erfolgt im Rahmen der Wanderschäferei')
    v.rule('unless',body=ref(ban),exception=ref(exception))
    v.q('Frühester Beweidungsbeginn außerhalb der Wanderschäferei','02-16','date','gte',temporal={'year_offset':1})


def additional_aum_fixes(v):
    v.edit('req-c28d8b4605fae160','doc-10 S. 10–11 visuell geprüft: Die hochgestellten Wörter Wasser1/Wasser2 gehören zu Nr. 9.2.3, nicht zwischen „min-“ und „destens“ in 9.3.1. Fremde Textfragmente und Bounding-Box-Zuordnung entfernt; ganze Auflage über den Seitenumbruch erhalten.')
    r=v.current
    assert 'min- Wasser1 Wasser2 destens' in r['text']
    r['text']=r['text'].replace('min- Wasser1 Wasser2 destens','mindestens')
    r['source_segments']=[{'start':0,'end':len(r['text']),'source_refs':r['source_refs']}]
    aid='a-d4799758806113ba';a=v.ann[aid]
    v.before_annotations[aid]=copy.deepcopy(a)
    a['text_runs']=[run for run in a['text_runs'] if run['text'] not in ['Wasser1','Wasser2']]
    a['boxes']=[run['box']for run in a['text_runs']]
    a['quote']=' '.join(run['text']for run in a['text_runs'])
    a['geometry_refinement']={'version':ORIGIN,'method':['verified_source_ownership'],'note':'Fremde hochgestellte Erosionsklassen aus der Breitenauflage entfernt; unveränderte originale PDF-Zeilenbox behalten.'}
    v.q('Streifenbreite auf Ackerland',5,'m','between',max_value=30)
    v.a('Streifen mit mehrjährigen Grasarten oder gräserbetonten Mischungen anlegen')
    v.a('Angelegte Streifen während der Verpflichtung beibehalten')
    sow=v.q('Reguläre Einsaat im ersten Verpflichtungsjahr','04-01','date','lt',temporal={'anchor':'erstes Verpflichtungsjahr'})
    approval=v.c('Bewilligungsbehörde genehmigt Ausnahme von Einsaatfrist')
    v.rule('unless',body=ref(sow),exception=ref(approval))
    compliant=v.c('Bestehende Begrünung auf Acker erfüllt Saatmischungs- und Breitenanforderungen')
    keep=v.a('Bestehende Begrünung auf Acker beibehalten','permitted')
    v.rule(condition=ref(compliant),then=ref(keep))
    previous=v.c('Streifen stammt aus vorangegangener Verpflichtung')
    retain=v.a('Streifen aus vorangegangener Verpflichtung beibehalten')
    no_new=v.a('Streifen aus vorangegangener Verpflichtung neu einsäen','prohibited')
    v.rule(condition=ref(previous),then=all_of(retain,no_new))
    exception=v.c('Bewilligungsbehörde lässt wegen Problemverunkrautung im Einzelfall Neueinsaat zu')
    v.rule('unless',body=ref(no_new),exception=ref(exception))
    v.edit('req-a505baeb787b0894','doc-10 S. 11 Nr. 9.3.5: Mindestens jährliches Mulchen/Häckseln ODER Mahd mit Abfuhr. Der 1. April bis 30. Juni ist ein Verbotszeitraum; die alte Modellierung verlangte fälschlich Mahd im Verbotsfenster und beide Pflegealternativen.')
    v.q('Durchführung einer zulässigen Streifenpflege',1,'count','gte',kind='frequency',temporal={'recurrence':'annual'})
    mulch=v.a('Aufwuchs zerkleinern und ganzflächig verteilen')
    mow=v.a('Aufwuchs mähen')
    remove=v.a('Mähgut von der Fläche abfahren')
    v.rule('any',args=[ref(mulch),all_of(mow,remove)])
    window=v.q('Jährlicher Sperrzeitraum für die Streifenpflege','04-01','date','between',max_value='06-30',modality='condition',temporal={'recurrence':'annual'})
    ban=v.a('Streifenpflege im Sperrzeitraum durchführen','prohibited')
    v.rule(condition=ref(window),then=ref(ban))
    exception=v.c('Bewilligungsbehörde lässt im Einzelfall eine Ausnahme zur Eindämmung von Problemverunkrautung zu')
    v.rule('unless',body=ref(ban),exception=ref(exception))
    v.edit('req-465fe09bdc98cf7a','doc-10 S. 11–12 Nr. 9.3.6: Notwendige Nachsaat ist vom Verbot weitergehender Bodenbearbeitung ausgenommen; keine wesentliche Beeinträchtigung der Begrünung.')
    v.a('Boden über notwendige Nachsaat hinaus bearbeiten','prohibited')
    v.a('Begrünung durch mechanische Bearbeitung wesentlich beeinträchtigen','prohibited')
    v.edit('req-760d6417918a2317','doc-10 S. 8 Nr. 8.2.3.1: Nur mineralische Dünger mit wesentlichem N-Gehalt sind verboten; genehmigter PSM-Einsatz im Ausnahmefall führt im betreffenden Jahr zum Prämienausfall auf der betroffenen Fläche.')
    v.a('Mineralische Düngemittel mit wesentlichem Stickstoffgehalt einsetzen','prohibited')
    ban=v.a('Pflanzenschutzmittel auf dem Dauergrünland einsetzen','prohibited')
    approval=v.c('Bewilligungsbehörde genehmigt Pflanzenschutzmitteleinsatz im Ausnahmefall für das jeweilige Jahr')
    permit=v.a('Genehmigte Pflanzenschutzbehandlung durchführen','permitted')
    effect=v.c('Zuwendung für behandelte Fläche im Behandlungsjahr',0,modality='consequence')
    v.rule('unless',body=ref(ban),exception=ref(approval))
    v.rule(condition=ref(approval),then=all_of(permit,effect))
    v.edit('req-a0c9b24c2d6ef33f','doc-10 S. 7–8 Nr. 8.2.2: Umwandlungs- und Pflegeumbruchverbot mit behördlichen Ausnahmen und 0,25-ha-Ausnahme unterschieden. 0,25 ha ist keine allgemeine zulässige Maßnahmenflächengröße.')
    convert=v.a('Dauergrünland in Ackerland oder Dauerkulturen umwandeln','prohibited')
    plough=v.a('Wendende oder lockernde Bodenbearbeitung für Neueinsaat als Pflegeumbruch vornehmen','prohibited')
    legal=v.c('Genehmigung nach § 16 Absatz 3 Direktzahlungen-Durchführungsgesetz liegt vor oder ist nicht erforderlich; andere Rechtsvorschriften stehen nicht entgegen')
    authority=v.c('Bewilligungsbehörde genehmigt Umwandlung im öffentlichen Interesse oder zur Vermeidung unzumutbarer Härte')
    ruined=v.c('Grasnarbe ist durch höhere Gewalt oder besondere Umstände zerstört und muss erneuert werden')
    approval=v.c('Bewilligungsbehörde genehmigt erforderlichen Pflegeumbruch')
    small=v.q('Von Umwandlung oder Pflegeumbruch betroffene Fläche',0.25,'ha','lte',modality='condition')
    v.rule('unless',body=ref(convert),exception=all_of(legal,any_of(authority,small)))
    v.rule('unless',body=ref(plough),exception=all_of(legal,any_of(all_of(ruined,approval),small)))
    v.edit('req-d13c2bf9eb3f90b2','doc-10 S. 8 Nr. 8.2.3.3: 1,40 GVE/ha beschreibt den Dunganfall als Obergrenze der Wirtschaftsdüngermenge, nicht eine zusätzliche Tierbesatzpflicht.')
    f=v.q('Bezugsbesatz für die zulässige Wirtschaftsdüngermenge',1.4,'gv/ha','lte',modality='definition',temporal={'recurrence':'annual'},scope={'basis':'Dunganfall eines Gesamtviehbesatzes; keine tatsächliche Tierbesatzobergrenze'})
    f['dimension']='manure_reference_stocking'
    v.a('Eingesetzte Wirtschaftsdüngermenge auf den genannten Dunganfall begrenzen')
    v.edit('req-d3900ffcbdd302f2','doc-10 S. 9 Nr. 8.2.3.4: Beregnung und Melioration sind getrennte Verbote; Melioration fehlte im Faktenmodell.')
    v.a('Dauergrünland beregnen','prohibited')
    v.a('Meliorationsmaßnahmen auf Dauergrünland durchführen','prohibited')
    v.edit('req-ee6ed41ccfff2051','doc-10 S. 10 Nr. 9.2.4: Flächenzustand, Selbstbewirtschaftung, übernommene Flächen und Erzeugungsausschluss ergänzen den früheren unspezifischen Antragsfakt.')
    a=v.c('Fläche wird bei Grundantrag selbst bewirtschaftet und im Sammelantrag als Acker- oder Dauerkulturfläche deklariert sowie entsprechend genutzt')
    b=v.c('Bis Verpflichtungsbeginn übernommene Fläche steht im Verzeichnis des Übergebers und ist im Grundantrag prüffähig ausgewiesen')
    v.rule('any',args=[ref(a),ref(b)])
    v.c('Fläche erfüllt auch die übrigen Fördervorgaben')
    v.c('Fläche wurde aus landwirtschaftlicher Erzeugung genommen',False)
    for rid,date in [('req-764b1196ea68b1f7','07-31'),('req-91ae3354a13d26a6','08-15')]:
        v.edit(rid,'doc-10 S. 14 Nr. 10.2.8 / doc-15 S. 13 Nr. 11.2.9: Pflege durch Zerkleinern und Verteilen mindestens einmal in zwei Jahren. Der Termin bezieht sich auf Mulchen/Häckseln, nicht auf Bodenbearbeitung.')
        v.q('Zerkleinern und ganzflächiges Verteilen des Aufwuchses',1,'count','gte',kind='frequency',temporal={'within':{'value':2,'unit':'year'}})
        v.q('Termin des Mulchens oder Häckselns',date,'date','gt')
        v.a('Zerkleinerten Aufwuchs ganzflächig verteilen')
    v.edit('req-3e32d3cc95de3512','doc-15 S. 13 Nr. 11.2.6: Pflanzenschutzverbot mit genehmigter Einzelpflanzenbehandlung zur Gefahrenabwehr und erlaubter kleinräumiger mechanischer Beseitigung ergänzt.')
    ban=v.a('Pflanzenschutzmittel auf Buntbrachen ausbringen','prohibited')
    threat=v.c('Behandlung dient Gefahrenabwehr oder Bekämpfung potentiell gefährlicher Arten für Menschen oder Nutztiere')
    approval=v.c('Bewilligungsbehörde genehmigt Einzelpflanzenbehandlung')
    permit=v.a('Einzelpflanzen mit Pflanzenschutzmitteln behandeln','permitted')
    v.rule('unless',body=ref(ban),exception=all_of(threat,approval))
    v.rule(condition=all_of(threat,approval),then=ref(permit))
    manual=v.a('Entsprechende Arten auf Teilflächen mit Handarbeit, Freischneider, Sense oder ähnlichem Werkzeug beseitigen','permitted',action={'method':'mechanisch'},scope={'coverage':'partial'})
    v.rule(condition=ref(threat),then=ref(manual))
    v.c('Weitere Behördeninformation für diese mechanische Teilflächenbeseitigung erforderlich',False,modality='definition')
    v.edit('req-8c39b8a9173a2224','doc-15 S. 13 Nr. 11.2.7: Pflege-/Nachsaatverbot April bis August, zulässige Problemartenpflege Juli bis August, ganzjährige Handarbeit und genehmigter Umbruch außerhalb der Sperrfrist als getrennte Regeln. Keine Aussaatpflicht im Sperrfenster.')
    v.a('Andere Bearbeitungen als Pflege und notwendige Nachsaat durchführen','prohibited')
    window=v.q('Sperrzeitraum für Pflege und Nachsaat','04-01','date','between',max_value='08-15',modality='condition')
    ban=v.a('Pflege oder Nachsaat im Sperrzeitraum durchführen','prohibited')
    v.rule(condition=ref(window),then=ref(ban))
    problem=v.c('Landwirtschaftlich problematische Arten vorhanden')
    window2=v.q('Ausnahmezeitraum für mechanische Problemartenbeseitigung','07-01','date','between',max_value='08-15',modality='condition')
    mech=v.a('Problematische Arten mechanisch beseitigen','permitted')
    v.rule(condition=all_of(problem,window2),then=ref(mech))
    approval=v.c('Bewilligungsbehörde genehmigt im Einzelfall ganzflächigen Schröpfschnitt')
    full=v.a('Aufwuchs durch ganzflächigen Schröpfschnitt beseitigen','permitted')
    v.rule(condition=all_of(problem,window2,approval),then=ref(full))
    manual=v.a('Problematische Arten auf Teilflächen in Handarbeit, mit Freischneider, Sense oder ähnlichem Werkzeug beseitigen','permitted',temporal={'anchor':'ganzjährig'},scope={'coverage':'partial'})
    v.rule(condition=ref(problem),then=ref(manual))
    permitted=v.c('Bewilligungsbehörde genehmigt begründeten Umbruchantrag mit unverzüglich folgender Neuansaat')
    renewal=v.a('Außerhalb des Sperrzeitraums umbrechen und unverzüglich neu ansäen','permitted')
    v.rule(condition=all_of(permitted,neg(window)),then=ref(renewal))
    v.edit('req-7dedee8bb36a9b9a','doc-15 S. 15 Nr. 12.2.5: Einmaliger Herbizideinsatz nur im Einsaatjahr zur Etablierung; ansonsten PSM-Verbot mit genehmigten Ausnahmen zur Zielerreichung.')
    year=v.c('Einsaatjahr und Behandlung dient der Etablierung')
    establishment=v.c('Behandlung ist der einmalige Herbizideinsatz zur Etablierung im Einsaatjahr')
    herb=v.q('Herbizidanwendung zur Etablierung',1,'count','lte',kind='frequency',modality='permission',temporal={'anchor':'Einsaatjahr'})
    v.rule(condition=ref(year),then=ref(herb))
    ban=v.a('Pflanzenschutzmittel auf Wildpflanzenflächen einsetzen','prohibited')
    approval=v.c('Bewilligungsbehörde genehmigt notwendige Ausnahme zur Sicherung der Zielerreichung')
    permitted=v.a('Genehmigte Pflanzenschutzbehandlung durchführen','permitted')
    v.rule('unless',body=ref(ban),exception=any_of(establishment,approval))
    v.rule(condition=ref(approval),then=ref(permitted))
    v.edit('req-9073051249ee5131','doc-15 S. 15 Nr. 12.2.7: Ernte/Nachsaat nach 15. Juli; bis 10 % nicht geerntete Fläche sind eine Erlaubnis und keine Mindestanforderung.')
    v.q('Ernte und gegebenenfalls notwendige Nachsaat','07-15','date','gt')
    v.q('Zulässiger ungeernteter Anteil des Wildpflanzenschlags',10,'percent','lte',modality='permission',scope={'numerator':'Ungeerntete Wildpflanzenfläche','denominator':'Wildpflanzenschlag'})
    for rid,maximum in [('req-79ab97ee13cc7dfd',20),('req-a3e2ec89c9036cf6',35),('req-3c60f3a5c18068ee',35)]:
        v.edit(rid,'doc-06 / doc-11: Saatmischungstabelle visuell geprüft; Saatstärke in kg/ha neben der schon vorhandenen Mindestartenzahl ergänzt.')
        v.q('Saatstärke der bezeichneten Mischung',10,'kg/ha','between',max_value=maximum)
        v.q('Artenzahl der bezeichneten Mischung',12,'count','gte')
        if rid!='req-3c60f3a5c18068ee':
            v.c('Saatzeit der bezeichneten Mischung',['April','Mai'],modality='definition')
        else:
            v.c('Einheit der Mischungsanteile','Gewichtsprozent',modality='definition')


def attach_title(v, rid, mid):
    """Give a source continuation its real title context, without losing either PDF region."""
    r=v.by_id[rid]
    m=v.measures[mid]
    prefix=m['title']+'. '
    r['text']=prefix+r['text']
    title_refs=m['title_source_refs']
    old_refs=list(r['source_refs'])
    r['source_refs']=unique(title_refs+old_refs)
    r['source_segments']=[{'start':0,'end':len(prefix)-1,'source_refs':title_refs},
                          {'start':len(prefix),'end':len(r['text']),'source_refs':old_refs}]
    for aid in title_refs:
        if not any(o.get('measure_id')==mid and o.get('field_id')==rid for o in v.ann[aid]['owners']):
            v.ann[aid]['owners'].append({'measure_id':mid,'field_id':rid,'kind':'requirement','label':r['text'][:140]})


def vns_fixes(v):
    v.edit('req-d5f84c612e5bd5cc','doc-16 S. 1 / doc-18 S. 13: Rotation ist bedingt und bei 5010/5033/5036/5037 ausgeschlossen. Drei Jahre aus fünf gelten nur für getreidebezogene Verpflichtungen; die zwei falschen allgemeinen Verpflichtungsdauern entfernt.')
    size=v.c('Bewilligte Extensivierungsfläche bleibt gleich groß')
    purpose=v.c('Schutzzweck empfiehlt oder erlaubt Rotation auf geeigneten Betriebsflächen')
    rot=v.a('Maßnahme auf andere geeignete Betriebsflächen verlegen','permitted',applies_to={'excluded_measure_codes':['5010','5033','5036','5037']})
    v.rule(condition=all_of(size,purpose),then=ref(rot))
    v.a('Auf andere Betriebsflächen rotieren','prohibited',applies_to={'measure_codes':['5010','5033','5036','5037']})
    general=v.q('Jährlich eingehaltene Acker-Verpflichtungen',1,'count','gte',temporal={'recurrence':'annual'})
    grain=v.c('Verpflichtung bezieht sich auf Getreidekulturen')
    specific=v.q('Jahre mit Einhaltung der getreidebezogenen Verpflichtung',3,'year','gte',temporal={'within':{'value':5,'unit':'year'}})
    v.rule('unless',body=ref(general),exception=ref(grain))
    v.rule(condition=ref(grain),then=ref(specific))
    justified=v.c('Paketwechsel innerhalb Maßnahmengruppe 1 ist anhand ursprünglicher Ziele hinreichend begründet')
    change=v.a('Förderpaket mit gleichzeitiger Prämienanpassung wechseln','permitted',scope={'basis':'Maßnahmengruppe 1'})
    v.rule(condition=ref(justified),then=ref(change))
    for rid in ['req-0b77637ad95b546d','req-1196c478b543103e','req-473dde70f40c8b1e']:
        v.edit(rid,'doc-16 S. 1/2 / doc-18 S. 13/14: Fungizide Saatgutbeizen sind ausdrücklich vom Pflanzenschutzmittelverzicht ausgenommen.')
        if 'Düngung' in v.current['text']:
            v.a('Düngemittel ausbringen','prohibited')
        v.a('Pflanzenschutzmittel außer fungiziden Saatgutbeizen einsetzen','prohibited')
        v.a('Fungizide Saatgutbeizen einsetzen','permitted')
    v.edit('req-9caa87aa561d7d4d','doc-16 S. 1 / doc-18 S. 13: Verbot gilt für flüssige organische und ätzende Dünger sowie Klärschlamm; kein vollständiges Düngungsverbot.')
    v.a('Flüssige organische Düngemittel ausbringen','prohibited')
    v.a('Ätzende Düngemittel ausbringen','prohibited')
    v.a('Klärschlamm ausbringen','prohibited')
    for rid,mid,action in [
        ('req-b70b483d9fdb19bd','nw-2023-vns-5021','Untersaat oder Einsaat erhalten'),
        ('req-5619ddba9b918c21','nw-2023-vns-5024f','Stoppeln in geeigneten Kulturen stehen lassen'),
        ('req-8303d5e65edbb63d','nw-2023-vns-5025f','Auf Ernte von Getreide und Körnerleguminosen verzichten'),
    ]:
        v.edit(rid,'doc-16 S. 3/4 / doc-18 S. 15/16: Erhaltungsende bis 15. Oktober, Ausnahmetermin 20. September nur bei nachfolgender Wintergerste oder Winterhafer. Kein Aussaatdatum und keine unbedingte Pflicht zu beiden Terminen.')
        if v.current['text'].startswith('bis '):
            attach_title(v,rid,mid)
        normal=v.q('Frühestes Ende: '+action,'10-15','date','gte')
        cond=v.c('Nachfolgende Kultur ist Wintergerste oder Winterhafer')
        exception=v.q('Frühestes Ende bei Wintergerste oder Winterhafer','09-20','date','gte',modality='exception')
        v.rule('unless',body=ref(normal),exception=ref(cond))
        v.rule(condition=ref(cond),then=ref(exception))
    v.edit('req-d32c1424bedb1511','doc-16 S. 2 / doc-18 S. 14: Paket 5033 verbietet Insektizide und Rodentizide. Der Kombinationsausschluss mit weitergehendem PSM-Verzicht war fälschlich selbst als vollständiges PSM-Verbot gespeichert.')
    attach_title(v,'req-d32c1424bedb1511','nw-2023-vns-5033')
    v.a('Insektizide einsetzen','prohibited')
    v.a('Rodentizide einsetzen','prohibited')
    v.a('Mit Paketen kombinieren, die bereits einen Pflanzenschutzmittelverzicht enthalten','prohibited')
    v.edit('req-00d536a21349af13','doc-16 S. 4 / doc-18 S. 16: Rodentizidverzicht aus der Paketüberschrift und notwendige Verbindung mit anderen Feldhamstermaßnahmen gemeinsam belegt.')
    attach_title(v,'req-00d536a21349af13','nw-2023-vns-5036')
    v.a('Rodentizide einsetzen','prohibited')
    v.c('Erforderliche Begleitmaßnahme','Weitere den Feldhamster fördernde Maßnahme')
    v.edit('req-4cfa609451a4718f','doc-16 S. 4 / doc-18 S. 16: Fruchtfolgemuster als Alternativen modelliert; längerer Luzerne/Klee/Kleegras-Anbau ersetzt Getreide/Körnerleguminosen und wird nicht gleichzeitig verlangt.')
    a=v.q('Getreide oder Körnerleguminosen in der regulären Fruchtfolge',2,'year')
    b=v.q('Luzerne, Klee oder Kleegras in der regulären Fruchtfolge',2,'year')
    c=v.q('Luzerne, Klee oder Kleegras anstelle von Getreide/Körnerleguminosen',2,'year','gt',modality='permission')
    v.rule('any',args=[all_of(a,b),ref(c)])
    v.edit('req-73059b7e71ea2cd7','doc-16 S. 6 / doc-18 S. 18: Nachsaat und Pflegeumbruch sind zwei eigene Verbote; eine allgemeine Grünlandumwandlung wird aus dieser Zeile nicht erfunden.')
    v.a('Nachsäen','prohibited')
    v.a('Pflegeumbruch durchführen','prohibited')
    for rid in ['req-63e05cb1340486eb','req-f11b7c067deadd15']:
        v.edit(rid,'doc-16 Tabellen 1/2 (S. 7/8) / doc-18 S. 19/20: Extensivierungsstufe 1 verbietet ausgewählte Dünger, nicht jegliche Düngung; Pflegeumbruch nicht als allgemeine Grünlandumwandlung wiedergegeben.')
        for label in ['Flüssige organische Düngemittel einsetzen','Geflügelmist einsetzen','Gärreste einsetzen','Mineralische Stickstoffdünger einsetzen','Pflanzenschutzmittel einsetzen','Pflegeumbruch durchführen']:
            v.a(label,'prohibited',temporal={'anchor':'ganzjährig'})
    for rid in ['req-6528d7b9e3b3d06a','req-ccbcd867b2759a02']:
        v.edit(rid,'doc-16 Tabellen 1/2 (S. 7/8) / doc-18 S. 19/20: Extensivierungsstufe 2 umfasst alle vier ausdrücklich aufgeführten Verbote, einschließlich Stickstoffdüngung und Nachsaat.')
        for label in ['Jegliche Stickstoffdünger einsetzen','Pflanzenschutzmittel einsetzen','Nachsäen','Pflegeumbruch durchführen']:
            v.a(label,'prohibited',temporal={'anchor':'ganzjährig'})
    v.edit('req-c6fc39bf1f6381d5','doc-16 S. 6 verweist auf den jeweiligen Tabellenwert 2 bzw. 4 GVE. Ein pauschaler Grenzwert 4 GVE für alle Pakete ist nicht belegt; Zahlen stehen bei den einzelnen Tabellenvarianten.')
    v.c('Besatzgrenze und Beschränkungszeitraum','Jeweiliger Wert der Tabelle 1 nach Paket und Höhenlage',modality='definition')
    v.edit('req-451d4356151b54a8','doc-16 S. 6 / doc-18 S. 18: 2 bzw. 4 GVE pro Kleinstfläche sind zulassungsfähige Ausnahmen abhängig von der Flächengröße, keine parallel einzuhaltenden Bestände.')
    a=v.q('Größe der Kleinstfläche',0.5,'ha','lt',modality='condition')
    b=v.q('Zulassungsfähiger Besatz auf einer Fläche unter 0,5 ha',2,'gv','lte',modality='permission',scope={'basis':'pro Fläche'})
    c=v.q('Größe der Kleinstfläche',0.5,'ha','between',max_value=1,modality='condition')
    d=v.q('Zulassungsfähiger Besatz auf einer Fläche von 0,5 bis 1 ha',4,'gv','lte',modality='permission',scope={'basis':'pro Fläche'})
    v.rule(condition=ref(a),then=ref(b))
    v.rule(condition=ref(c),then=ref(d))
    # All 12 cells of table 1 were checked in the PDF render, including header/row context.
    grazing = {
        '5131':('req-6909b176ec2ca601',2,'lte',200,None,'03-15','06-15'),
        '5132':('req-4a76936758c0c3af',2,'lte',200,None,'03-15','06-15'),
        '5133':('req-756c1dfd034a7c58',2,'between',200,400,'04-01','07-01'),
        '5134':('req-5f1135ab1ebe3b7c',2,'between',200,400,'04-01','07-01'),
        '5135':('req-0466338b1962cc17',2,'gt',400,None,'04-01','07-15'),
        '5136':('req-b8ff8752ec52f325',2,'gt',400,None,'04-01','07-15'),
        '5141':('req-fb6a33955f3198df',4,'lte',200,None,'03-15','06-15'),
        '5142':('req-51916b98db8b5869',4,'lte',200,None,'03-15','06-15'),
        '5143':('req-2b9465297f71e5c3',4,'between',200,400,'04-01','07-01'),
        '5144':('req-ed1eee1512536203',4,'between',200,400,'04-01','07-01'),
        '5145':('req-1cdcc77107b4d49a',4,'gt',400,None,'04-01','07-15'),
        '5146':('req-6543b9d669b19c5b',4,'gt',400,None,'04-01','07-15'),
    }
    basis_note='Tabelle 1 nennt die Besatzdichte in GVE, ohne die Bezugsfläche ausdrücklich mit /ha zu bezeichnen. Der Flächenbezug bleibt als Quellenunsicherheit offen; keine Umrechnung in Tiere oder GVE/ha.'
    for code,(rid,gv,op,alt,altmax,start,end) in grazing.items():
        v.edit(rid,'doc-16 S. 7 / doc-18 S. 19: Tabellenzeile, Paket und Spaltenwert visuell abgeglichen. '+basis_note,status='reviewed_ambiguous')
        kw={'max_value':altmax}if altmax is not None else{}
        v.q('Höhenlage über NN',alt,'m',op,modality='condition',**kw)
        date=v.q('Zeitraum der eingeschränkten Besatzdichte',start,'date','between',max_value=end,modality='condition',temporal={'recurrence':'annual'})
        stock=v.q('Besatzobergrenze laut Tabelle 1',gv,'gv','lte',scope={'basis':'Flächenbezug in der Tabelle nicht ausdrücklich bezeichnet'},context=basis_note)
        v.rule(condition=ref(date),then=ref(stock))
        v.q('Abschluss zulässiger Pflege- und Düngemaßnahmen',start,'date','lt',scope={'basis':'Regelfrist; genehmigte witterungsbedingte Ausnahme nach gemeinsamer Auflage möglich'})
        v.measures['nw-2023-vns-'+code]['quality_notes']=unique(v.measures['nw-2023-vns-'+code].get('quality_notes',[])+[basis_note])
    for rid in ['req-dff6d066265f2bbe','req-a5106fda367391be']:
        v.edit(rid,'doc-16 S. 7 Fußnote 11 / doc-18 S. 19: Artenschutzbedingte Terminverschiebung ist bedingt; 14 Tage sind eine Berechnungseinheit des Zuschlags, keine fixe Verpflichtungsdauer.')
        species=v.c('Gefährdete bodenbrütende Vögel oder andere gefährdete Tier-/Pflanzenarten kommen vor')
        delay=v.a('Mahd bis Ende der Brutzeit oder bis zum artentscheidenden Zeitpunkt verschieben')
        v.rule(condition=ref(species),then=ref(delay))
        beyond=v.c('Mahd muss über den spätesten Tabellen-Termin der jeweiligen Höhenlage hinaus verschoben werden')
        increment=v.q('Berechnungseinheit des Mahdverschiebungszuschlags',14,'day',modality='definition')
        rate=v.q('Zusätzlicher Ausgleich je Berechnungseinheit und Hektar',60,'EUR',modality='consequence',temporal={'recurrence':'annual'},scope={'basis':'je 14 Tage Mahdverschiebung und ha'})
        cap=v.q('Maximaler Mahdverschiebungszuschlag je Hektar und Jahr',180,'EUR','lte',modality='consequence',scope={'basis':'je Hektar und Jahr'})
        v.rule(condition=ref(beyond),then=all_of(increment,rate,cap))
    v.edit('req-5ee47cf116771433','doc-16 S. 11 / doc-18 S. 23: 0,15 ha ist Mindestfläche; die Zusatzangabe von zehn Bäumen ist auf den in Klammern genannten Fall der Mindestfläche bezogen.')
    v.q('Mindestfläche des Streuobstbestands',0.15,'ha','gte',modality='condition')
    case=v.q('Förderfläche entspricht der genannten Mindestfläche',0.15,'ha','eq',modality='condition')
    trees=v.q('Baumbestand auf dieser Mindestfläche',10,'tree','gte')
    v.rule(condition=ref(case),then=ref(trees))
    v.edit('req-a82e345323cd5e22','doc-16 S. 11 / doc-18 S. 23: Die Grenze von 76 Bäumen/ha begrenzt die vergütbare Anzahl, nicht den vorhandenen Baumbestand.')
    v.q('Maximal vergütbare Obstbäume je Hektar',76,'tree/ha','lte',modality='consequence',scope={'basis':'Förderfähige Bäume, keine Obergrenze des tatsächlichen Baumbestands'})
    v.edit('req-502f0b0ec1c95b94','doc-16 S. 11 / doc-18 S. 23: Beide Verbote sind auf chemisch-synthetische Mittel bezogen. Die Fußnotenziffer 24 bezeichnet die Prämienanrechnung und kein Wortbestandteil.')
    v.current['text']=v.current['text'].replace('Pflanzenschutz24-','Pflanzenschutz-')
    v.current['source_segments']=[{'start':0,'end':len(v.current['text']),'source_refs':v.current['source_refs']}]
    v.a('Chemisch-synthetische Pflanzenschutzmittel einsetzen','prohibited')
    v.a('Chemisch-synthetische Düngemittel einsetzen','prohibited')
    v.edit('req-f04ac51375ea6a72','doc-16 S. 11 / doc-18 S. 23: Saumstreifenmahd und Mähgutabfuhr sind nur bei vorhandenem Saumstreifen erforderlich, einmal innerhalb der Bewilligungsperiode.')
    exists=v.c('Saumstreifen an der Hecke vorhanden')
    n=v.q('Mahd des vorhandenen Saumstreifens',1,'count','gte',kind='frequency',temporal={'anchor':'Bewilligungsperiode'})
    clear=v.a('Mähgut des Saumstreifens abräumen')
    v.rule(condition=ref(exists),then=all_of(n,clear))


def additional_sources(v):
    aum14=[mid for mid in v.measures if mid.startswith('nw-2014-aum-')]
    aum23=[mid for mid in v.measures if mid.startswith('nw-2023-aum-')]
    vns=[mid for mid in v.measures if mid.startswith('nw-2023-vns-')]
    arable=[mid for mid in vns if v.measures[mid].get('package_group')=='arable']
    grass=[mid for mid in vns if v.measures[mid].get('package_group')=='grassland']
    # Some package groups use a different internal name: scope is explicitly checked by code.
    grass=[mid for mid in vns if 5121 <= int(re.sub(r'[^0-9]','',v.measures[mid]['code'])) <= 5210 or int(re.sub(r'[^0-9]','',v.measures[mid]['code']))>=5500]
    orchard=['nw-2023-vns-5301','nw-2023-vns-5302']
    v.new_section('vns-region-statewide','doc-18','2.2.1','2.2.2',arable+['nw-2023-vns-5100']+orchard,
                  'doc-18 S. 2 Nr. 2.2.1: Die bisher fehlende landesweite Förderkulisse für Acker, Ackerumwandlung und Streuobst nach 2.1 a/c ergänzt.')
    v.c('Räumliche Förderkulisse','Landesweit in Nordrhein-Westfalen',modality='definition',scope={'basis':'Maßnahmen nach 2.1 a und c'})
    v.new_section('vns-region-designated','doc-18','2.2.2','3',grass+['nw-2023-vns-5400'],
                  'doc-18 S. 2 Nr. 2.2.2: Naturschutzkulissen und Heckenpflegekonzepte ergänzen den bloßen Landesbezug; kein pauschales Förderrecht auf beliebigen NW-Flächen.')
    v.c('Förderkulisse für Grünland, Offenlandbiotope und Hecken','Von unteren Naturschutzbehörden im Kulturlandschaftsprogramm festgelegte Kulisse',modality='condition')
    v.c('Mindestens in der Kulisse enthaltene Bereiche',['Natura-2000-Gebiete','Nationalparke','Naturschutzgebiete','Festsetzungen nach § 13 LNatSchG NRW','Gesetzlich geschützte Landschaftsbestandteile nach § 39 LNatSchG NRW','Gesetzlich geschützte Biotope nach § 30 BNatSchG und § 42 LNatSchG NRW'],modality='definition')
    approval=v.c('Oberste Naturschutzbehörde genehmigt die Erweiterung der Förderkulisse')
    expansion=v.a('Weitere Bereiche insbesondere des Biotopverbundes oder aus Landschaftsplänen einbeziehen','permitted')
    v.rule(condition=ref(approval),then=ref(expansion))
    v.a('Hecken außerhalb dieser Gebiete auf Grundlage eines Heckenpflegekonzepts fördern','permitted',applies_to={'measure_codes':['5400']})
    v.c('Genehmigung eines Heckenpflegekonzepts erforderlich',False,modality='definition',applies_to={'measure_codes':['5400']})
    v.new_section('vns-transform','doc-18','7.2.1','7.2.2',vns,'doc-18 S. 4: Voraussetzungen einer Umwandlung der Verpflichtung bislang nicht als eigene Quelle erfasst; die allgemeine Regel erlaubt keine erfundenen konkreten Paketbeziehungen.')
    a=v.c('Umwandlung bringt erhebliche Vorteile für Umwelt oder Tierschutz')
    b=v.c('Bereits eingegangene Verpflichtung wird wesentlich erweitert')
    c=v.c('Betreffende Verpflichtungen sind im GAP-Strategieplan enthalten')
    change=v.a('Verpflichtung umwandeln','permitted')
    v.rule(condition=all_of(a,b,c),then=ref(change))
    v.c('Dauer der neuen Verpflichtung','Vollständiger Zeitraum der neuen Maßnahme unabhängig von bisheriger Laufzeit',modality='definition')
    v.c('Rückzahlung wegen dieser Umwandlung erforderlich',False,modality='consequence')
    v.new_section('vns-package-switch','doc-18','7.2.2','7.2.3',vns,'doc-18 S. 5: Allgemeine Paketwechselregel einschließlich 1.-Dezember-Antrag und regulärem 1.-Januar-Wechsel ergänzt; konkrete Paketbeziehungen werden daraus nicht automatisch abgeleitet.')
    why=v.c('Anpassung ist anhand der Ziele der ursprünglichen Verpflichtung hinreichend begründet')
    change=v.a('Förderpaket innerhalb des Verpflichtungszeitraums wechseln','permitted')
    v.rule(condition=ref(why),then=ref(change))
    v.q('Antrag auf Paketwechsel spätestens','12-01','date','lte',temporal={'anchor':'laufendes Verpflichtungsjahr'})
    v.q('Regulärer Termin des Paketwechsels','01-01','date',temporal={'year_offset':1})
    v.a('Angepasste Verpflichtung für die restliche ursprüngliche Laufzeit erfüllen')
    v.new_section('vns-extension','doc-18','7.2.3','7.2.4',vns,'doc-18 S. 5: Voraussetzungen einer Flächenausdehnung und Wahl zwischen Restlaufzeit und neuer Verpflichtung ergänzt.')
    a=v.c('Betriebsfläche oder intern einbezogene Maßnahmenfläche wird vergrößert')
    b=v.c('Ausdehnung dient den Umweltzielen der Verpflichtung')
    c=v.c('Art der Verpflichtung, Restlaufzeit und Zusatzflächengröße rechtfertigen Ausdehnung')
    d=v.c('Wirksame Überprüfung der Fördervoraussetzungen bleibt möglich')
    x=v.a('Zusatzflächen für die Restlaufzeit einbeziehen oder durch neue Gesamtverpflichtung ersetzen','permitted')
    v.rule(condition=all_of(a,b,c,d),then=ref(x))
    v.c('Laufzeit bei ersetzender neuer Verpflichtung','Gesamter in der Maßnahme genannter Zeitraum',modality='definition')
    v.new_section('vns-area-variation','doc-18','7.2.4','7.2.5',vns,'doc-18 S. 5: Jährlich wechselnder Flächenumfang ist nur bei nicht festen Teilschlägen und gewahrtem Verpflichtungsziel möglich.')
    a=v.c('Verpflichtung bezieht sich nicht auf feste Teilschläge')
    b=v.c('Verpflichtungsziel wird durch variierenden Flächenumfang nicht gefährdet')
    c=v.a('Anzahl der verpflichteten Hektar von Jahr zu Jahr ändern','permitted')
    v.rule(condition=all_of(a,b),then=ref(c))
    v.new_section('vns-transfer','doc-18','7.2.5','7.2.6',vns,'doc-18 S. 5: Bei Übertragung kann der Nachfolger übernehmen; ohne Übernahme endet die Verpflichtung ohne Rückforderung für die tatsächliche Laufzeit.')
    a=v.c('Verpflichtete Fläche oder gesamter Betrieb wird an andere Person übertragen')
    b=v.a('Verpflichtung für übernommene Fläche für Restlaufzeit übernehmen','permitted')
    v.rule(condition=ref(a),then=ref(b))
    v.c('Folge bei ausbleibender Übernahme','Entsprechende Verpflichtung endet ohne Rückzahlung der für die tatsächliche Laufzeit erhaltenen Förderung',modality='consequence')
    v.new_section('vns-area-reduction','doc-18','7.2.6','7.2.7',vns,'doc-18 S. 5: Mehr als 10 % Flächenrückgang außerhalb einer Übertragung löst eine Rückzahlung aus; die Grenze ist keine zulässige Anbauflächenvorgabe.')
    a=v.c('Flächenverringerung erfolgt aus anderen Gründen als Übertragung an andere Personen')
    b=v.q('Verringerung der Verpflichtungsfläche über die gesamte Laufzeit',10,'percent','gt',modality='condition')
    c=v.a('Für die weggefallenen Flächen erhaltene Zuwendung zurückzahlen',modality='consequence')
    v.rule(condition=all_of(a,b),then=ref(c))
    v.c('Rahmenbewilligung','Maximaler Auszahlungsrahmen; vollständige Ausschöpfung ist nicht vorgeschrieben',modality='definition')
    v.new_section('vns-force-majeure','doc-18','7.2.7','7.3',vns,'doc-18 S. 6: Höhere Gewalt und außergewöhnliche Umstände einschließlich der dort aufgelisteten Fallgruppen ergänzt; Einzelfallbewertung wird nicht automatisch entschieden.',status='reviewed_no_fact')
    v.new_section('vns-legal-adaptation','doc-18','7.3.1','7.3.3',vns,'doc-18 S. 6: Anpassung an den Rechtsrahmen der nächsten Periode bzw. geänderte Standards und Vermeidung von Doppelförderung ergänzt.',status='reviewed_no_fact')
    # Full sanction passages remain source context. Their percentages are not management constraints.
    v.new_section('vns-sanctions-general','doc-18','8','8.9',vns,'doc-18 S. 7–8: Allgemeine Sanktionsregeln als zusammenhängenden Quellenabschnitt ergänzt. Sanktionstatbestände und Ermessen sind keine Bewirtschaftungsgebote und werden nicht als solche gefiltert.',status='reviewed_no_fact')
    v.new_section('vns-sanctions-arable','doc-18','8.9','8.10',arable,'doc-18 S. 8–9: Acker-Sanktionsregeln vollständig dem Ackerbereich zugeordnet; keine Umdeutung der Sanktionsschwellen in Förderauflagen.',status='reviewed_no_fact')
    v.new_section('vns-sanctions-grass','doc-18','8.10','8.11',grass+['nw-2023-vns-5100'],'doc-18 S. 9–10: Grünland-Sanktionsregeln einschließlich Zusatzpaketen zugeordnet. Noch kein ausführbares Sanktionsberechnungsmodell.',status='reviewed_no_fact')
    v.new_section('vns-sanctions-orchard','doc-18','8.11','8.12',orchard+['nw-2023-vns-5400'],'doc-18 S. 10: Streuobst- und Hecken-Sanktionsregeln zugeordnet; Sanktionen bleiben von normalen Prämien getrennt.',status='reviewed_no_fact')
    v.new_section('vns-sanctions-exceptions','doc-18','8.12','9',vns,'doc-18 S. 10: Zusätzliche Kürzungen, höhere Gewalt und Heilungsmöglichkeiten ergänzt; behördliches Ermessen bleibt im zusammenhängenden Quellenbeleg.',status='reviewed_no_fact')
    # Previously omitted 2014 area-change and force-majeure clauses affect real eligibility.
    v.new_section('aum14-additional-area-payment','doc-10','12.1.2','12.1.4',['nw-2014-aum-a','nw-2014-aum-b','nw-2014-aum-e'],'doc-10 S. 18: Förderfähigkeit zusätzlicher selbst bewirtschafteter Flächen (A/B) bzw. Zwischenfruchtflächen (E) unter Haushaltsvorbehalt ergänzt; C/D fallen nicht unter diese Teilregel.',status='reviewed_no_fact',pages=[18])
    v.new_section('aum14-replacement','doc-10','12.1.4','12.1.5',aum14,'doc-10 S. 19: Neue fünfjährige Ersatzbewilligung bei Flächenerweiterung ist eine Antragsoption, keine automatische Verlängerung.')
    v.a('Ersatzbewilligung für bisherige und zusätzliche Flächen beantragen','permitted')
    v.q('Dauer der neuen Ersatzbewilligung',5,'year',modality='definition')
    v.c('Bewilligungsmöglichkeit','Jährliche Entscheidung',modality='definition')
    v.new_section('aum14-transfer','doc-10','12.1.5','12.1.6',aum14,'doc-10 S. 19: Flächen-/Betriebsübertragung, Übernahmemöglichkeit und fehlende Rückzahlung ohne Übernahme ergänzt.',status='reviewed_no_fact')
    v.new_section('aum14-reduction','doc-10','12.1.6','12.1.7',['nw-2014-aum-c'],'doc-10 S. 19: Spezifische Rückzahlung bei über 10 % Flächenrückgang im Streifenprogramm ergänzt.')
    a=v.c('Rückgang der Streifenfläche beruht nicht auf Übergang an andere Personen')
    b=v.q('Verringerung der Verpflichtungsfläche während der gesamten Laufzeit',10,'percent','gt',modality='condition')
    c=v.a('Für diese Flächen erhaltene Zuwendung zurückzahlen',modality='consequence')
    v.rule(condition=all_of(a,b),then=ref(c))
    v.new_section('aum14-force-majeure','doc-10','12.2','12.3',aum14,'doc-10 S. 19–20: Höhere Gewalt, außergewöhnliche Umstände und die bislang fehlende 15-Arbeitstage-Meldefrist ergänzt.')
    a=v.c('Fall höherer Gewalt oder außergewöhnlicher Umstände liegt vor')
    b=v.a('Höhere Gewalt schriftlich und mit Nachweisen melden',action={'recipient':'Bewilligungsbehörde','method':'written'})
    c=v.q('Meldung höherer Gewalt nach wiedererlangter Mitteilungsfähigkeit',15,'working_day','lte',temporal={'relative_to':'Zeitpunkt, ab dem Begünstigte, Rechtsnachfolger oder Vertretung hierzu in der Lage sind','direction':'after'})
    v.rule(condition=ref(a),then=all_of(b,c))
    v.c('Mögliche Ausnahmen','Bewilligungsbehörde kann Ausnahmen von eingegangenen Verpflichtungen zulassen',modality='definition')
    v.new_section('aum14-legal-adaptation','doc-10','12.3.1','12.3.2',aum14,'doc-10 S. 20: Anpassung an geänderte Anforderungen, Greening oder Folgeperiode und Aufhebungsoption ohne Rückforderung ergänzt.',status='reviewed_no_fact')
    v.new_section('aum23-additional-area-payment','doc-15','14.1.3','14.1.4',['nw-2023-aum-a','nw-2023-aum-b','nw-2023-aum-g','nw-2023-aum-g-stoppel'],'doc-15 S. 18: Zahlung für selbst bewirtschaftete Zusatzflächen nach 14.1.1/2 im Rahmen verfügbarer Mittel ergänzt.',status='reviewed_no_fact')
    v.new_section('aum23-replacement','doc-15','14.1.4','14.2',aum23,'doc-15 S. 19: Ersatzbewilligung zur Flächenerweiterung ergänzt; diese Fassung nennt keine pauschale fünfjährige neue Laufzeit.')
    v.a('Ersatzbewilligung für bisherige und zusätzliche Flächen beantragen','permitted')
    v.c('Bewilligungsmöglichkeit','Jährliche Entscheidung',modality='definition')
    v.new_section('aum23-serious-breaches','doc-15','14.2','14.4',aum23,'doc-15 S. 19: Ablehnung, Rücknahme, Kürzung und Ausschluss einschließlich behördlicher Ausnahmen ergänzen die Anlage 3; keine Förderpraxis-Fakten daraus abgeleitet.',status='reviewed_no_fact')
    for mid in aum23:
        note=('Quellenstand: Die bereitgestellte konsolidierte Richtlinienfassung doc-15 ist auf Seite 1 mit '
              '„Gültig bis: 03.03.2026“ bezeichnet. Die Prüfung vom 07.10.2026 bestätigt die Erfassung dieser '
              'PDF-Fassung; sie bestätigt keine Fortgeltung der einzelnen Regeln nach dem 03.03.2026. '
              'Das in der Richtlinie genannte Außerkrafttreten am 31.12.2027 ist davon zu unterscheiden.')
        v.measures[mid]['quality_notes']=unique(v.measures[mid].get('quality_notes',[])+[note])


def reconcile_payments(v):
    """Independent transcription of the rates read in doc-10/15/16, not an extraction rule."""
    expected={}
    for code,items in {
        'a':[('base',90),('variant',65),('variant',125),('variant',90),('deduction',20)],
        'b':[('base',150)],'c':[('variant',1100),('variant',480),('deduction',380)],
        'd':[('base',1200),('deduction',380)],'e':[('base',97),('variant',58),('deduction',75)],
    }.items():expected['nw-2014-aum-'+code]=[(k,a,'ha')for k,a in items]
    for code,items in {
        'a':[('base',55),('variant',25)],'b':[('base',35)],'c':[('base',960),('deduction',None)],
        'd':[('base',960),('deduction',None)],'e':[('base',1620)],'f':[('base',460)],
        'g':[('base',540)],'g-stoppel':[('addon',70)],
    }.items():expected['nw-2023-aum-'+code]=[(k,a,'ha')for k,a in items]
    arable={'5010':1145,'5021':140,'5022':30,'5022f':30,'5024':250,'5024f':185,
            '5025':2240,'5025f':2240,'5026':1100,'5027':1455,'5032':280,'5033':295,
            '5035':135,'5036':55,'5037':785,'5041':1600}
    for code,rate in arable.items():
        expected['nw-2023-vns-'+code]=[('addon'if code=='5036'else'base',rate,'ha'),('cap',2280,'ha')]
    expected['nw-2023-vns-5042']=[('variant',a,'ha')for a in [1750,1970,1530,2000,2280,1530]]+[('cap',2280,'ha')]
    expected['nw-2023-vns-5042f']=[('variant',1970,'ha'),('variant',1530,'ha'),('cap',2280,'ha')]
    expected['nw-2023-vns-5100']=[('variant',a,'ha')for a in [615,440,2040,440]]
    for code,rate in zip(range(5121,5125),[470,415,345,355]):
        expected['nw-2023-vns-'+str(code)]=[('base',rate,'ha'),('deduction',35,'ha'),('deduction',30,'ha')]
    for start,rates in [(5131,[675,710,410,490,410,490]),(5141,[550,625,370,445,370,445]),
                        (5151,[550,610,580,650,610,700,390,450,410,480,440,520,390,450,410,480,440,520])]:
        for code,rate in zip(range(start,start+len(rates)),rates):
            items=[('base',rate,'ha')]
            if code>=5151:items+=[('deduction',235,'ha')]
            items+=[('deduction',35,'ha'),('deduction',45,'ha')]
            if code%2==0:items+=[('deduction',30,'ha')]
            expected['nw-2023-vns-'+str(code)]=items
    for code,items in {
        '5169':[('addon',60,'ha'),('cap',180,'ha')],
        '5170':[('base',560,'ha'),('deduction',35,'ha')],
        '5200':[('base',620,'ha'),('deduction',35,'ha')],
        '5210':[('base',595,'ha'),('deduction',35,'ha')],
        '5301':[('base',20,'tree'),('cap',1520,'ha')],
        '5302':[('addon',260,'ha'),('deduction',35,'ha')],
        '5400':[('variant',.6,'m2'),('variant',.9,'m2')],
        '5500':[('addon',70,'ha')],'5510':[('addon',1290,'ha')],'5520':[('addon',130,'ha')],
        '5530':[('addon',900,'ha')],'5550':[('addon',250,'ha')],
        '5560':[('addon',None,'ha'),('cap',300,'ha')],
    }.items():expected['nw-2023-vns-'+code]=items
    assert set(expected)==set(v.measures),('Payment review coverage differs',set(expected)^set(v.measures))
    rows=[]
    for mid,wanted in sorted(expected.items()):
        m=v.measures[mid]
        actual=[(p['kind'],p['amount'],p['unit'])for p in m['payments']]
        assert actual==wanted,(mid,'PDF rate transcription mismatch',wanted,actual)
        assert all(p['currency']=='EUR'and p['period']=='year'for p in m['payments']),mid
        for p in m['payments']:
            if p['kind']=='deduction'and p['amount']==235:
                assert 'vegetationskundlich' in p['conditions'].lower(),(mid,'235-EUR condition scope')
        rows.append({'measure_id':mid,'title':m['title'],'code':m.get('code'),
                     'status':'matched_supplied_pdf_edition','method':METHOD,
                     'checked_scope':['Maßnahmencode und Titel','Betrag','Einheit und Jahresbezug','Basis/Variante/Zuschlag/Abzug/Höchstbetrag','Variantenbedingungen am Quellenabschnitt'],
                     'expected_rates':[{'kind':k,'amount':a,'currency':'EUR','unit':u,'period':'year'}for k,a,u in wanted],
                     'source_pages':sorted(set((v.ann[a]['doc'],v.ann[a]['page'])for p in m['payments']for a in p['source_refs'])),
                     'payment_ids':[p['id']for p in m['payments']]})
    return {'reviewed_at':DAY,'method':METHOD,'measures':len(rows),'payment_records':sum(len(m['payments'])for m in v.measures.values()),
            'numeric_discrepancies':0,'rows':rows,
            'limitations':['Die Editionen werden getrennt gehalten; keine Aktualisierung auf späteres Förderrecht.',
                           'ÖR-6-Abzüge ohne bezifferten Satz und die Einzelfallprämie 5560 bleiben null; keine erfundene Geldsumme.',
                           'Kombinierbarkeit allein beweist keine additive Gesamtprämie; Abzüge und Kappungen sind weiterhin gesondert zu beachten.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--apply',action='store_true')
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args()
    v=Audit(args.root)
    marker=args.root/'docs/audit_v4/nw_applied.json'
    if marker.exists():
        print(json.dumps({'status':'already_applied','report':'docs/audit_v4/nw_applied.json'}));return
    common_fixes(v)
    aum_fixes(v)
    additional_aum_fixes(v)
    vns_fixes(v)
    additional_sources(v)
    v.finish()
    payment_review=reconcile_payments(v)
    write(args.root/'docs/audit_v4/nw_payment_review.json',payment_review)
    report={'release':'4.0.0','method':METHOD,'reviewed_at':DAY,'region':'NW',
            'requirements_changed':len(v.before),'requirements_added':sum(bool(x.get('new'))for x in v.changed.values()),
            'annotations_added':len(v.added_annotations),'annotations_geometry_corrected':len(v.before_annotations),
            'measures_changed':sum(m!=v.old_measures[mid] for mid,m in v.measures.items()),
            'facts_before':sum(len(r.get('structured',{}).get('facts',[]))for r in v.before.values()),
            'facts_after':sum(len(v.by_id[rid]['structured']['facts'])for rid in v.changed),
            'rules_after':sum(len(v.by_id[rid]['structured']['rules'])for rid in v.changed),
            'entries':[{'requirement_id':rid,**change,'source_pages':sorted(set((v.ann[a]['doc'],v.ann[a]['page'])for a in v.by_id[rid]['source_refs']))}for rid,change in v.changed.items()]}
    write(args.root/'docs/audit_v4/nw_proposed.json',report)
    if args.apply:
        write(args.root/'docs/audit_v4/nw_before.json',v.before)
        write(args.root/'docs/audit_v4/nw_annotations_before.json',v.before_annotations)
        write(args.root/'docs/audit_v4/nw_measures_before.json',{mid:v.old_measures[mid] for mid,m in v.measures.items() if m!=v.old_measures[mid]})
        write(args.root/'data/requirements.json',v.requirements)
        write(args.root/'data/annotations.json',v.annotations)
        for mid,m in v.measures.items():
            if m != v.old_measures[mid]:write(args.root/f'data/measures/{mid}.json',m)
        write(marker,report)
    print(json.dumps({k:value for k,value in report.items()if k!='entries'},ensure_ascii=False,indent=2))


if __name__=='__main__':
    main()
