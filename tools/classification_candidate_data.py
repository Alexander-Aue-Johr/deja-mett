"""Read-only inputs for classification candidate retrieval.

Search text is deliberately constructed separately from the review packet. In
particular, existing assertions, their rationales, and review notes never enter
the query. Original text, rule trees and evidence remain available to the reader.
"""
from __future__ import annotations

from collections import defaultdict
import hashlib
import json
from pathlib import Path
import re

try:
    from .classification_context import classification_context_index
    from .classification_rules import fact_applies, related_facts, rule_context
    from .extract_candidate_definitions import OUTPUT_PATH as DEFINITION_CACHE_PATH, SOURCE_SHA256 as JRC_SOURCE_SHA256
    from .requirement_review_sources import SourceContextReader
    from .review_requirements import load_snapshot, review_index, review_packet
    from .validate_requirement_lifecycle import is_active
except ImportError:
    if __package__:
        raise
    from classification_context import classification_context_index
    from classification_rules import fact_applies, related_facts, rule_context
    from extract_candidate_definitions import OUTPUT_PATH as DEFINITION_CACHE_PATH, SOURCE_SHA256 as JRC_SOURCE_SHA256
    from requirement_review_sources import SourceContextReader
    from review_requirements import load_snapshot, review_index, review_packet
    from validate_requirement_lifecycle import is_active


TEXT_WINDOW = 700
MAX_FACT_EXCERPT = 900
QUERY_FIELDS = (
    'operator', 'modality', 'value', 'max_value', 'unit', 'context', 'scope',
    'temporal', 'actor', 'recipient', 'action', 'method', 'material_constraints',
    'scope_note', 'conditional', 'predicate_role', 'value_label',
)
REVIEW_QUESTIONS = [
    'Welche vollständige Klassendefinition passt zum konkreten Fakt, welche nur zum Thema? '
    'Keine passende Klasse und unzureichende Belege sind zulässige Ergebnisse.',
    'Welche Modalität und Regelrolle belegt die Quelle: Pflicht, Verbot, Erlaubnis, '
    'Ausnahme oder Bedingung? Wäre die Klasse nur als modalitätsgebundener Detailbezug sinnvoll?',
    'Verlangt die Quelle eine aktive Handlung, erlaubt sie diese oder verlangt sie nur Duldung?',
    'Gilt die Aussage für eine Teilfläche, die ganze Parzelle oder den Betrieb, '
    'und für welche Variante und welchen Zeitraum?',
    'Bezeichnet eine Tiernennung tatsächliche Haltung, die Herkunft eines Betriebsmittels '
    'oder eine freilebende Naturschutzzielart?',
    'Ist ein Naturschutzziel selbst Gegenstand der Aussage oder eine konkrete '
    'Bewirtschaftungsverpflichtung? Welche Kriterien der engeren Klasse sind belegt?',
    'Welche Nachbarklasse oder anders qualifizierte Klasse mit gleichem Code muss '
    'abgegrenzt werden? Keine positive Praxispflicht oder Standardanzeige aus Ähnlichkeit ableiten.',
]


def fingerprint(value):
    """Hash deterministic UTF-8 JSON, without machine paths or timestamps."""
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'))
    return hashlib.sha256(encoded.encode('utf-8')).hexdigest()


def text_segments(text, maximum=TEXT_WINDOW):
    """Return exact, bounded search windows, never a canonical semantic split.

    Prefer a newline or semicolon, then whitespace, near the window end. This
    intentionally makes no claim about sentence or legal-rule boundaries. All
    positions count Unicode code points, as canonical source spans do.
    """
    if maximum < 1:
        raise ValueError('maximum text window must be positive')
    start = 0
    while start < len(text):
        while start < len(text) and text[start].isspace():
            start += 1
        end = min(len(text), start + maximum)
        if end < len(text):
            middle = start + maximum // 2
            preferred = [m.end() for m in re.finditer(r'[;\n]', text[middle:end])]
            whitespace = [m.start() for m in re.finditer(r'\s+', text[middle:end])]
            if preferred:
                end = middle + preferred[-1]
            elif whitespace:
                end = middle + whitespace[-1]
        while end > start and text[end - 1].isspace():
            end -= 1
        if end > start:
            yield {'start': start, 'end': end, 'text': text[start:end]}
        start = max(end, start + 1)


def _parent_context(node, by_id):
    parents, seen = [], {node['id']}
    current = node
    while current.get('parent_id'):
        identifier = current['parent_id']
        if identifier in seen:
            raise ValueError('Taxonomy cycle at ' + identifier)
        seen.add(identifier)
        parent = by_id.get(identifier)
        if parent is None:
            raise ValueError('Unknown taxonomy parent ' + identifier)
        parents.append({
            'id': identifier, 'code': parent.get('code'), 'label': parent.get('label'),
            'original_label': parent.get('original_label'), 'kind': parent.get('kind'),
            'definition': parent.get('description'), 'edge_kind': current.get('edge_kind'),
        })
        current = parent
    return parents


def _class_record(scheme, model, node, vocabulary, sources, by_id):
    parents = _parent_context(node, by_id)
    source_id = node.get('source') or model.get('source')
    source = dict(sources.get(source_id, {}))
    source.update({'id': source_id, 'pages': node.get('pages', []), 'table': node.get('table')})
    if node.get('retrieval_source'):
        source['retrieval_definition'] = node['retrieval_source']
    definition = node.get('description') or vocabulary.get('description') or None
    boundary_fields = (
        'source_note', 'definition_note', 'required_evidence', 'mapping_rule',
        'definition_dimensions', 'members', 'regio_crosswalk',
    )
    boundaries = {key: node[key] for key in boundary_fields if key in node}
    for key in ('scope_note', 'original_description', 'mapping_policy'):
        if key in model:
            boundaries['scheme_' + key] = model[key]
    boundaries['same_code_other_classes'] = [
        {'class_id': other['id'], 'namespace': other.get('namespace'), 'label': other['label']}
        for other in sorted(by_id.values(), key=lambda item: item['id'])
        if other.get('kind') == 'class' and other.get('code') == node.get('code')
        and other['id'] != node['id']
    ]
    relations = [
        relation for relation in model.get('graph', {}).get('relations', [])
        if node['id'] in (relation.get('from'), relation.get('to'))
    ]
    search_parts = [node.get('original_label', ''), node.get('label', ''), definition or '']
    for parent in parents:
        if parent['kind'] != 'root':
            # An ancestor's broad definition can swamp the leaf's actual topic.
            # Keep complete ancestor definitions in the review record only.
            search_parts.append(parent.get('original_label') or parent['label'])
    # The animal codelist's scope is a real definitional restriction, not a
    # reason to suppress candidate retrieval for a manure/wildlife mention.
    if model.get('original_description'):
        search_parts.append(model['original_description'])
    for key in ('source_note', 'definition_note', 'required_evidence', 'mapping_rule'):
        if node.get(key):
            search_parts.append(str(node[key]))
    return {
        'scheme': scheme, 'class_id': node['id'], 'code': node.get('code'),
        'label': node.get('label'), 'original_label': node.get('original_label'),
        'labels': node.get('labels', {}), 'label_origin': node.get('label_origin'),
        'namespace': node.get('namespace'), 'definition': definition,
        'definition_status': node.get('description_kind') or (
            'stored_definition' if definition else 'missing_definition'),
        'definition_note': (
            'Erkannte Zellfolge des Primär-PDFs einschließlich Seitenfortsetzungen und ausgewiesener '
            'Bildtranskriptionen. Nicht jede Zelle ist visuell gegengeprüft; Quellgeometrie und '
            'Extraktionsgrenzen bleiben sichtbar, keine menschliche Freigabe.'
            if node.get('description_kind') == 'primary_pdf_table_text' else
            'Vollständiger gespeicherter Definitionsinhalt; ein source_excerpt ist '
            'kein Nachweis der Vollständigkeit gegenüber der Primärquelle.'
            if definition else 'Keine eigenständige Definition im Export; Quellenlabel und Kontext bleiben sichtbar.'
        ),
        'parents': parents, 'source': source,
        'version': vocabulary.get('taxonomy_version') or node.get('taxonomy_version')
                   or model.get('taxonomy_version') or source.get('source_last_modified') or source.get('year'),
        'boundaries': boundaries, 'relations': relations,
        'hierarchy_note': 'organisation/section-Kanten sind keine behauptete fachliche Unterklasse.',
        'search_text': '\n'.join(dict.fromkeys(part for part in search_parts if part)),
    }


class CandidateData:
    """Load canonical files once and expose retrieval records without writing."""

    def __init__(self, root, pdf=False):
        self.root = Path(root)
        self.data, self.snapshot = load_snapshot(self.root)
        self.index = review_index(self.data)
        self.reader = SourceContextReader(
            self.root, self.index['annotations'], self.index['documents'], pdf=pdf,
        )
        self.fact_locations = defaultdict(list)
        for requirement in self.data['requirements']:
            local_ids = set()
            for position, fact in enumerate(requirement.get('structured', {}).get('facts', [])):
                if not fact.get('id') or fact['id'] in local_ids:
                    raise ValueError(requirement['id'] + ': missing or duplicate fact ID')
                local_ids.add(fact['id'])
                self.fact_locations[fact['id']].append((requirement['id'], position))
        self._packets = {}
        self._projection = None

    def _jrc_definitions(self, nodes):
        """Enrich retrieval only; reject a stale or mismatched primary resource."""
        relative = DEFINITION_CACHE_PATH
        path = self.root / relative
        if not path.is_file():
            self.snapshot.setdefault('definition_preparation', {})['jrc'] = {
                'status': 'not_prepared_using_registry_excerpts',
                'command': 'python -B -m tools.extract_candidate_definitions --output ' + relative,
                'note': 'JRC registry excerpts omit source distinctions; prepare primary table text before assessing retrieval quality.',
            }
            return nodes
        content = path.read_bytes()
        resource = json.loads(content.decode('utf-8'))
        if resource.get('schema_version') != '1':
            raise ValueError(relative + ': unsupported definition resource version')
        records = {record['class_id']: record for record in resource.get('classes', [])}
        expected = {node['id'] for node in nodes if node.get('kind') == 'class'}
        if len(records) != len(resource.get('classes', [])) or set(records) != expected:
            raise ValueError(relative + ': stale/ambiguous class identities; regenerate the derived definitions')
        source = resource['source']
        if source.get('sha256') != JRC_SOURCE_SHA256:
            raise ValueError(relative + ': source does not identify the pinned JRC original')
        pdf_path = (self.root / source['path']).resolve()
        if not pdf_path.is_relative_to(self.root.resolve()):
            raise ValueError(relative + ': source path escapes the project')
        if pdf_path.is_file() and hashlib.sha256(pdf_path.read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(relative + ': primary PDF fingerprint differs; review and regenerate definitions')
        extraction = resource.get('extraction', {})
        if not extraction.get('generator') or not extraction.get('generator_sha256'):
            raise ValueError(relative + ': missing extraction fingerprint; regenerate definitions')
        generator = (self.root / extraction['generator']).resolve()
        if not generator.is_relative_to(self.root.resolve()):
            raise ValueError(relative + ': generator path escapes the project')
        if not generator.is_file() or hashlib.sha256(generator.read_bytes()).hexdigest() != extraction['generator_sha256']:
            raise ValueError(relative + ': extraction code fingerprint differs; regenerate definitions')
        transcripts = extraction.get('image_transcripts')
        if transcripts:
            transcript_path = (self.root / transcripts['resource']).resolve()
            if not transcript_path.is_relative_to(self.root.resolve()):
                raise ValueError(relative + ': transcription path escapes the project')
            if not transcript_path.is_file() or hashlib.sha256(transcript_path.read_bytes()).hexdigest() != transcripts['sha256']:
                raise ValueError(relative + ': image transcription fingerprint differs; regenerate definitions')
        digest = hashlib.sha256(content).hexdigest()
        self.snapshot.setdefault('retrieval_definition_inputs', {})[relative] = digest
        self.snapshot.setdefault('definition_preparation', {})['jrc'] = {
            'status': 'prepared_primary_table_text', 'resource': relative, 'sha256': digest,
        }
        result = []
        for node in nodes:
            record = records.get(node['id'])
            if record is None:
                result.append(node)
                continue
            if record.get('code') != node.get('code') or not record.get('definition'):
                raise ValueError(node['id'] + ': stale code or empty primary definition')
            result.append({
                **node, 'description': record['definition'],
                'description_kind': record['status'], 'pages': record['physical_pages'],
                'retrieval_source': {
                    **source, 'resource': relative, 'resource_sha256': digest,
                    'source_cells': record['source_cells'],
                    'extraction': resource.get('extraction', {}),
                    'local_pdf_status': 'fingerprint_verified' if pdf_path.is_file() else 'missing_local_pdf',
                    'registry_excerpt': node.get('description'),
                },
            })
        return result

    def classes(self, systems=None):
        """Return only existing class nodes, keeping each scheme independent."""
        registry = self.data.get('taxonomies', {})
        schemes = registry.get('schemes', {})
        requested = sorted(set(systems or schemes))
        unknown = set(requested) - set(schemes)
        if unknown:
            raise ValueError('Unknown classification system(s): ' + ', '.join(sorted(unknown)))
        result = []
        for scheme in requested:
            model = schemes[scheme]
            nodes = model.get('nodes', [])
            if scheme == 'jrc':
                nodes = self._jrc_definitions(nodes)
            by_id = {node['id']: node for node in nodes}
            if len(by_id) != len(model.get('nodes', [])):
                raise ValueError(scheme + ': duplicate taxonomy identity')
            vocabulary = {
                entry['id']: entry for entry in self.data.get('vocabularies', {}).get(scheme, [])
            }
            for node in sorted(by_id.values(), key=lambda item: item['id']):
                if node.get('kind') == 'class':
                    result.append(_class_record(
                        scheme, model, node, vocabulary.get(node['id'], {}),
                        registry.get('sources', {}), by_id,
                    ))
        if not result:
            raise ValueError('No classification definitions found in data/taxonomies.json')
        return result

    def _packet(self, requirement_id):
        if requirement_id not in self._packets:
            packet = review_packet({'requirement_id': requirement_id}, self.index, self.reader)
            # Existing assignments are deliberately outside the main context so
            # callers cannot accidentally index the review packet wholesale.
            packet.pop('review_question', None)
            classifications = packet.pop('classification_context')
            if self._projection is None:
                self._projection = classification_context_index(self.data)['by_measure']
            for item in classifications:
                aid = item['assertion']['id']
                item['projected_context_by_measure'] = {
                    mid: records[aid] for mid, records in sorted(self._projection.items()) if aid in records
                }
                item['origin'] = 'additional_existing_context_not_retrieval'
                item['counts_as_retrieval_success'] = False
            self._packets[requirement_id] = (packet, classifications)
        return self._packets[requirement_id]

    def queries(self, identifier):
        """Resolve a requirement, a unique fact, or ``requirement_id/fact_id``.

        A requirement with facts yields one query per fact. Residual unstructured
        spans are not silently treated as additional authored facts; use the
        unchanged text through :meth:`text_queries` for a separate text search.
        """
        if identifier in self.index['requirements']:
            requirement = self.index['requirements'][identifier]
            if not is_active(requirement):
                raise ValueError(identifier + ': superseded requirement; use its explicit successor')
            facts = requirement.get('structured', {}).get('facts', [])
            if facts:
                return [self._fact_query(requirement, position) for position in range(len(facts))]
            return self._requirement_text_queries(requirement)
        if '/' in identifier:
            rid, fid = identifier.split('/', 1)
            locations = [item for item in self.fact_locations.get(fid, []) if item[0] == rid]
        else:
            fid = identifier
            locations = self.fact_locations.get(fid, [])
        if not locations:
            raise ValueError('Unknown requirement/fact ID: ' + identifier)
        if len(locations) > 1:
            options = ', '.join(rid + '/' + fid for rid, _ in locations)
            raise ValueError('Ambiguous fact ID ' + fid + '; use one of: ' + options)
        rid, position = locations[0]
        requirement = self.index['requirements'][rid]
        if not is_active(requirement):
            raise ValueError(rid + ': superseded requirement; use its explicit successor')
        return [self._fact_query(requirement, position)]

    def _fact_query(self, requirement, position):
        rid = requirement['id']
        fact = requirement['structured']['facts'][position]
        packet, classifications = self._packet(rid)
        evidence = fact.get('evidence', {})
        span = evidence.get('source_span', {})
        start, end = span.get('start'), span.get('end')
        text = requirement['text']
        segments, omitted = [], []
        valid = type(start) is int and type(end) is int and 0 <= start < end <= len(text)
        excerpt = text[start:end] if valid else evidence.get('quote', '')
        shared_by = [
            other['id'] for other in requirement['structured']['facts']
            if other['id'] != fact['id'] and (
                (valid and other.get('evidence', {}).get('source_span') == span)
                or (excerpt and other.get('evidence', {}).get('quote') == excerpt)
            )
        ]
        if excerpt and shared_by:
            omitted.append({
                'field': 'evidence.quote/source_span', 'characters': len(excerpt),
                'reason': 'Evidence shared by several facts; retained in full context, not as one multi-topic query.',
                'also_used_by_fact_ids': shared_by,
            })
        elif excerpt and len(excerpt) <= MAX_FACT_EXCERPT:
            segments.append({'start': start if valid else None, 'end': end if valid else None,
                             'text': excerpt, 'kind': 'requirement_span' if valid else 'stored_evidence_quote'})
        elif excerpt:
            omitted.append({'field': 'evidence.quote/source_span', 'characters': len(excerpt),
                            'reason': 'Long evidence retained in context; query uses the individual fact fields.'})
        subject = fact.get('subject', {})
        parts = ['Fakt: ' + str(subject.get('label', ''))]
        labels = [item.get('label') for item in subject.get('items', []) if item.get('label')]
        if labels:
            parts.append('Gegenstände: ' + '; '.join(labels))
        for key in QUERY_FIELDS:
            if key in fact:
                value = fact[key]
                rendered = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
                parts.append(key + ': ' + rendered)
        for exception in fact.get('exceptions', []):
            parts.append('Ausnahme: ' + ' '.join(str(exception.get(key, '')) for key in ('label', 'qualifier')))
        positions = rule_context(requirement, fact['id'])
        if positions:
            parts.append('Regelrollen: ' + ', '.join(sorted({row['branch'] for row in positions})))
        related = set(related_facts(requirement, fact['id']))
        for linked in requirement['structured']['facts']:
            if linked['id'] in related:
                parts.append('Explizit verknüpfter Fakt: ' + json.dumps({
                    'subject': linked.get('subject', {}).get('label'),
                    **{key: linked[key] for key in ('modality', 'operator', 'value', 'unit') if key in linked},
                }, ensure_ascii=False, sort_keys=True))
        parts.extend('Beleg: ' + segment['text'] for segment in segments)
        existing = []
        for item in classifications:
            assertion = item['assertion']
            role = ('primary_fact' if assertion.get('fact_id') == fact['id'] else
                    'facet_fact' if fact['id'] in assertion.get('facet_fact_ids', []) else
                    'other_fact_in_requirement' if assertion.get('fact_id') else 'requirement_context')
            existing.append({**item, 'relation_to_query': role})
        return {
            'query_id': rid + '/' + fact['id'], 'requirement_id': rid, 'fact_id': fact['id'],
            'search_text': '\n'.join(parts),
            'origin': {
                'kind': 'canonical_structured_fact', 'file': 'data/requirements.json',
                'json_pointer': '/' + str(self.index['positions'][rid]) + '/structured/facts/' + str(position),
                'requirement_text_sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
                'segments': segments, 'search_omissions': omitted,
                'assertions_in_search_text': False,
            },
            'context': {
                **packet, 'selected_fact': fact, 'rule_positions': positions,
                'related_facts': [row for row in requirement['structured']['facts'] if row['id'] in related],
                'fact_applies_to_measures': [
                    measure['id'] for measure in self.index['owners'][rid] if fact_applies(fact, measure)
                ],
            },
            'existing_assignments': existing, 'review_questions': list(REVIEW_QUESTIONS),
        }

    def _requirement_text_queries(self, requirement):
        packet, classifications = self._packet(requirement['id'])
        result = self.text_queries(requirement['text'], origin='data/requirements.json')
        for query in result:
            segment = query['origin']['segments'][0]
            query.update({
                'query_id': requirement['id'] + '/text:' + str(segment['start']) + ':' + str(segment['end']),
                'requirement_id': requirement['id'], 'context': packet,
                'existing_assignments': [{**item, 'relation_to_query': 'requirement_context'} for item in classifications],
            })
            query['origin'].update({
                'kind': 'canonical_requirement_text_window',
                'json_pointer': '/' + str(self.index['positions'][requirement['id']]) + '/text',
            })
        return result

    @staticmethod
    def text_queries(text, origin='user_text'):
        """Search an unstructured UTF-8 input, preserving its entire original."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError('Search text must not be empty')
        digest = hashlib.sha256(text.encode('utf-8')).hexdigest()
        return [{
            'query_id': 'text:' + digest[:16] + ':' + str(segment['start']) + ':' + str(segment['end']),
            'requirement_id': None, 'fact_id': None, 'search_text': segment['text'],
            'origin': {
                'kind': 'unstructured_text_window', 'file': str(origin),
                'text_sha256': digest, 'segments': [segment], 'assertions_in_search_text': False,
                'segmentation_note': 'Nur Suchfenster; keine fachliche Aufteilung oder behauptete Modalität.',
            },
            'context': {'original_text': text, 'modality': 'unstructured_not_inferred'},
            'existing_assignments': [], 'review_questions': list(REVIEW_QUESTIONS),
        } for segment in text_segments(text)]
