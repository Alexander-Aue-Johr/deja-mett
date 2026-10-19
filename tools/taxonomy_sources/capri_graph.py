"""Evidence-backed CAPRI relationships, independent of any spatial projection.

Definitions live in the existing registry; this module references their IDs. It
never merges equal codes, changes assignments or creates inferred taxonomy
parents. The official, frozen Annex HTML supplies complete crosswalk rows.
"""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from itertools import combinations
import json
from pathlib import Path
import shutil

from .capri_annex_data import MEMBERS

EVIDENCE_DIR = Path(__file__).with_name('capri_evidence')
ANNEX = 'https://www.capri-model.org/dokuwiki_help/doku.php?id=annex_code_lists'
DATABASE = 'https://www.capri-model.org/dokuwiki_help/doku.php?id=the_capri_data_base'
ACTIVITIES = 'https://www.capri-model.org/doku.php?id=capri:concept:activities'
TYPES = {'member_of', 'component_of', 'subclass_of', 'mapped_to', 'produces', 'uses', 'same_code', 'equivalent_to'}


class Tables(HTMLParser):
    """Keep original table columns, including empty cells and their order."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables = []; self.table = None; self.row = None; self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == 'table': self.table = []
        elif tag == 'tr' and self.table is not None: self.row = []
        elif tag in {'td', 'th'} and self.row is not None: self.cell = []
        elif tag == 'br' and self.cell is not None: self.cell.append(' ')

    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in {'td', 'th'} and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split())); self.cell = None
        elif tag == 'tr' and self.row is not None:
            if self.row: self.table.append(self.row)
            self.row = None
        elif tag == 'table' and self.table is not None:
            self.tables.append(self.table); self.table = None


class Paragraphs(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.items = []; self.current = None

    def handle_starttag(self, tag, attrs):
        if tag == 'p': self.current = []

    def handle_data(self, data):
        if self.current is not None: self.current.append(data)

    def handle_endtag(self, tag):
        if tag == 'p' and self.current is not None:
            self.items.append(' '.join(''.join(self.current).split())); self.current = None


def source_tables(source_dir=EVIDENCE_DIR):
    parser = Tables()
    parser.feed((Path(source_dir) / 'annex_code_lists.html.txt').read_text(encoding='utf-8'))
    return parser.tables


def crosswalk_rows(source_dir=EVIDENCE_DIR):
    tables = [t for t in source_tables(source_dir) if t and t[0][0] == 'SPEL-code']
    if len(tables) != 1: raise ValueError('CAPRI Annex: expected one SPEL/REGIO mapping table')
    result = []
    for row in tables[0][1:]:
        if len(row) != 6: raise ValueError('CAPRI mapping row has lost column context: ' + repr(row))
        result.append({'spel_code': row[0], 'regio_columns': row[1:5], 'description': row[5]})
    return result


def evidence_sources(source_dir=EVIDENCE_DIR):
    manifest = json.loads((Path(source_dir) / 'manifest.json').read_text(encoding='utf-8'))['sources']
    sources = {}
    def add(ident, file, title, locator, url=None):
        src = manifest[file]
        sources[ident] = {
            'title': title, 'url': url or src['url'], 'locator': locator,
            'retrieved': src['retrieved'], 'source_last_modified': src.get('source_last_modified'),
            'license': src['license'], 'snapshot': 'tools/taxonomy_sources/capri_evidence/' + file,
            'sha256': src['sha256'],
            'local_path': 'assets/taxonomy-sources/capri-evidence.html#' + ident,
            'local_url': 'assets/taxonomy-sources/capri-evidence.html#' + ident,
        }
    for number in range(1, 10):
        add('annex-table' + str(number), 'annex_code_lists.html.txt',
            'CAPRI Annex · Table ' + str(number), 'Annex: Code lists, Table ' + str(number))
    add('annex-figure48', 'figure_48.png', 'CAPRI · Figure 48',
        'Mapping primary agricultural activities to groups and land use in coco', ANNEX)
    add('database-production', 'the_capri_data_base.html.txt', 'CAPRI · Production Activities as the core',
        'Production Activities as the core, first two paragraphs', DATABASE + '#production_activities_as_the_core')
    add('database-landuse', 'the_capri_data_base.html.txt', 'CAPRI · COCO1 land use',
        'COCO1: Overlay from various sources → coco1_landuse.gms; final paragraph about OLIVGR', DATABASE + '#coco1overlay_from_various_sources')
    add('database-grass', 'the_capri_data_base.html.txt', 'CAPRI · Grassland in COCO1',
        'COCO1: Overlay → coco1_crops.gms (GRAS = PMEA + PPAS), coco1_gras.gms and coco1_landuse.gms', DATABASE + '#coco1overlay_from_various_sources')
    add('database-cattle', 'the_capri_data_base.html.txt', 'CAPRI · Herd flow model',
        'Input allocation for young animals and the herd flow model; Table 7 (Denmark 1999–2001)', DATABASE + '#input_allocation_for_young_animals_and_the_herd_flow_model')
    add('database-figure5', 'figure_5.png', 'CAPRI · Figure 5: The cattle chain',
        'Figure 5: The cattle chain; blue = activity, orange = product', DATABASE + '#input_allocation_for_young_animals_and_the_herd_flow_model')
    add('activities-list', 'activities.html.txt', 'CAPRI · List of activities',
        'Cattle group; activity/code columns for HEIF and HEIR', ACTIVITIES)
    # Actual, licensed source paragraphs travel with the evidence reference,
    # so definition evidence also remains readable without network access.
    paragraphs = Paragraphs()
    paragraphs.feed((Path(source_dir) / 'the_capri_data_base.html.txt').read_text(encoding='utf-8'))
    needles = {
        'database-production': ['The economic activities in the agricultural sector', 'The second part characterising'],
        'database-landuse': ['These sources each provide information'],
        'database-grass': ['Inappropriate aggregation (ignoring gaps'],
        'database-cattle': ['Figure below shows the different cattle activities', 'Accordingly, each raising and fattening process'],
    }
    for ident, starts in needles.items():
        chosen = [paragraph for paragraph in paragraphs.items if any(paragraph.startswith(start) for start in starts)]
        if len(chosen) != len(starts): raise ValueError('CAPRI evidence paragraph missing: ' + ident)
        sources[ident]['excerpt'] = '\n\n'.join(chosen)
        sources[ident]['excerpt_language'] = 'en'
    return sources


def build_capri_graph(tree, source_dir=EVIDENCE_DIR):
    """Deterministic graph; no inference from code prefixes or row adjacency."""
    nodes = {n['id']: n for n in tree['nodes']}
    sources = evidence_sources(source_dir)
    relations = []; mappings = []; unresolved = []; notes = []

    def edge(kind, source, target, context, refs, locator, **extra):
        if source not in nodes or target not in nodes:
            raise ValueError('CAPRI relation endpoint is not a definition: ' + source + ' / ' + target)
        ident = 'capri:relation:' + kind + ':' + sha256((source + '|' + target + '|' + context).encode()).hexdigest()[:16]
        rel = {'id': ident, 'type': kind, 'from': source, 'to': target,
               'direction': 'none' if kind in {'same_code', 'equivalent_to'} else 'forward',
               'context': context, 'source_refs': refs, 'source_locator': locator,
               'evidence_status': 'literal_code_match' if kind == 'same_code' else 'documented', **extra}
        relations.append(rel)
        return rel

    def annotate(ident, message):
        node = nodes[ident]
        if message not in node.get('source_note', ''):
            node['source_note'] = (node.get('source_note', '') + ' ' + message).strip()

    # Only source-named groups in Tables 4 and 5; table containers themselves
    # are not semantic classes. Their legacy parent_id remains organisation.
    for node in tree['nodes']:
        parent = nodes.get(node.get('parent_id'))
        if node['kind'] == 'class' and node.get('namespace') in {'supply_activity', 'database_item'} and parent and parent['id'].count(':') == 3:
            number = node['table']
            edge('member_of', node['id'], parent['id'],
                 'supply_activity_groups' if number == 4 else 'database_item_groups',
                 ['annex-table' + str(number)],
                 f"Table {number}: {parent['original_label']} / {node['code']} / {node['original_label']}",
                 note='Ausdrücklich benannte Quellengruppe; keine vollständige fachliche Definition und keine Unterklassenbehauptung.')

    # The named Table 6 sets have a specific estimation purpose. Resolve codes
    # only in that activity role. Mixed historical/product codes stay unresolved.
    for group, members in MEMBERS.items():
        group_id = 'capri:activity_group:' + group
        if group_id not in nodes: continue
        for code in members.split():
            ident = 'capri:supply_activity:' + code
            if ident not in nodes:
                unresolved.append({'id': f'capri:unresolved:table6:{group}:{code}',
                    'type': 'member_of', 'context': 'input_coefficient_replacement_groups',
                    'group_id': group_id, 'source_code': code, 'source_refs': ['annex-table6'],
                    'source_locator': f'Table 6: {group}={{' + MEMBERS[group] + '}',
                    'reason': 'Kein eindeutiger Code im Namensraum supply_activity. Historische Aktivität oder Erzeugnis nicht durch Namensgleichheit ersetzt.'})
                continue
            extra = {}
            if group == 'OILS' and code == 'PARI':
                extra = {'evidence_status': 'source_anomaly',
                    'note': 'PARI (Paddy rice) steht im Quellentext ausdrücklich in OILS. Dies ist eine Eingangskoeffizienten-Gruppe, keine Behauptung, dass Reis eine Ölsaat sei. Auffällige Mitgliedschaft unverändert bewahrt.'}
            if group == 'SETT' and code == 'GRAS':
                extra['note'] = 'GRAS steht hier in SETT zur Ersetzung von Eingangskoeffizienten; daraus folgt keine fachliche Gleichsetzung mit Stilllegung.'
            edge('member_of', ident, group_id, 'input_coefficient_replacement_groups', ['annex-table6'],
                 f'Table 6: {group}={{' + MEMBERS[group] + '}', **extra)

    # Figure 48 visibly nests these named land-use areas. Do not transfer
    # activity-group codes CERE/OILS from this figure into Table 6 namespaces.
    aggregates = [
        ('landuse:ARAO', 'landuse_aggregate:ARAC'),
        ('landuse:FALL', 'landuse_aggregate:ARAC'),
        ('landuse:PARI', 'landuse_aggregate:ARAC'),
        ('landuse:OLIVGR', 'landuse_aggregate:FRUN'),
        ('landuse:VINY', 'landuse_aggregate:FRUN'),
        ('landuse_aggregate:ARAC', 'landuse_aggregate:CROP'),
        ('landuse_aggregate:FRUN', 'landuse_aggregate:CROP'),
        ('landuse_aggregate:CROP', 'landuse_aggregate:UAAR'),
        ('landuse_aggregate:GRAS', 'landuse_aggregate:UAAR'),
    ]
    for part, whole in aggregates:
        edge('component_of', 'capri:' + part, 'capri:' + whole, 'coco_landuse_figure48', ['annex-figure48'],
             'Figure 48: nested areas ' + part.split(':')[-1] + ' → ' + whole.split(':')[-1],
             note='Flächenzusammensetzung in der Originalabbildung; die Verbindung behauptet keine Unterklassenbeziehung zwischen Aktivität und Fläche.')

    for part in ['OLND', 'ARTIF', 'FORE', 'UAAR', 'INLW']:
        edge('component_of', 'capri:landuse_arto:' + part, 'capri:landuse_aggregate:ARTO',
             'LandUseARTO_partition', ['annex-table9'], 'Table 9: mutually exclusive subset adding up to ARTO / ' + part,
             partition_id='capri:partition:LandUseARTO', exhaustive=True, mutually_exclusive=True)
    for part, whole in [('landuse:INLW', 'WATER'), ('landuse:MARW', 'WATER'), ('landuse_aggregate:FORE', 'TWL'), ('landuse_aggregate:OWL', 'TWL')]:
        edge('component_of', 'capri:' + part, 'capri:landuse_aggregate:' + whole,
             'LandUseAgg_definition', ['annex-table8', 'annex-table7'], 'Table 8: ' + whole + ' definition; Table 7: component codes')

    # Cross-dimensional coverage stated in prose, with the figure as evidence.
    for code in ['OLIV', 'TABO']:
        edge('mapped_to', 'capri:supply_activity:' + code, 'capri:landuse:OLIVGR',
             'coco_activity_to_landuse', ['database-landuse', 'annex-figure48'],
             'coco1_landuse.gms: OLIVGR covers TABO and OLIV; Figure 48, OLIVGR band',
             note='Die Aktivität wird der Flächennutzung Olivenhaine zugeordnet. Eine Aktivität und ihre Flächenklasse sind unterschiedliche fachliche Rollen.')
    for code in ['TWIN', 'TAGR']:
        edge('mapped_to', 'capri:supply_activity:' + code, 'capri:landuse:VINY',
             'coco_activity_to_landuse', ['annex-figure48'], 'Figure 48: ' + code + ' aligned with VINY')
    for code in ['PARI', 'FALL']:
        edge('mapped_to', 'capri:supply_activity:' + code, 'capri:landuse:' + code,
             'coco_activity_to_landuse', ['annex-figure48', 'annex-table7'], 'Figure 48: ' + code + ' activity and land-use band')

    # Keep four REGIO columns and blank positions. Each original row is ONE
    # contextual mapping record, never a chain of apparent parent edges.
    for row in crosswalk_rows(source_dir):
        participants = [{'definition_id': 'capri:spel_activity:' + row['spel_code'], 'role': 'source_activity', 'column': 0}]
        missing = []
        for column, code in enumerate(row['regio_columns'], 1):
            if not code: continue
            ident = 'capri:regio_row:' + code
            if ident in nodes:
                participants.append({'definition_id': ident, 'role': 'target_statistic', 'column': column})
            else: missing.append({'code': code, 'column': column, 'namespace': 'regio_row'})
        mappings.append({'id': 'capri:mapping:annex3:' + row['spel_code'], 'type': 'mapping',
            'context': 'CAPRI_REGIO_areas_production_herds', 'participants': participants,
            'source_refs': ['annex-table3', 'annex-table1'],
            'source_locator': 'Table 3: SPEL row ' + row['spel_code'] + ', all four REGIO columns',
            'row': row, 'direction': 'source_activity_to_target_statistic',
            'evidence_status': 'source_anomaly' if missing else 'documented',
            'unresolved_participants': missing,
            'note': 'Zusammengehörige Quellzeile. Die REGIO-Spalten sind gemeinsame Zuordnungskontexte, keine dokumentierte Unterklassenkette.' +
                (' Nicht in Tabelle 1 definierte Kürzel bleiben ungeklärt; keine stillschweigende Korrektur.' if missing else '')})

    # Documented input/output examples. No all-to-all animal/feed connections.
    for output in ['SWHE', 'STRA']:
        edge('produces', 'capri:supply_activity:SWHE', 'capri:database_item:' + output,
             'production_activity_output', ['database-production', 'annex-table4', 'annex-table5'], 'Production Activities as the core: soft wheat produces soft wheat and straw')
    for item in ['NITF', 'PHOF', 'POTF', 'PLAP']:
        edge('uses', 'capri:supply_activity:SWHE', 'capri:database_item:' + item,
             'production_activity_input', ['database-production', 'annex-table5'], 'Production Activities as the core: soft wheat uses NPK fertiliser and plant protection inputs')
    for output in ['PORK', 'MANN', 'MANP', 'MANK']:
        edge('produces', 'capri:supply_activity:PIGF', 'capri:database_item:' + output,
             'production_activity_output', ['database-production', 'annex-table4', 'annex-table5'], 'Production Activities as the core: pigs for fattening produce pig meat and manure NPK')
    for activity in ['DCOW', 'SCOW']:
        for output in ['YCAM', 'YCAF']:
            edge('produces', 'capri:supply_activity:' + activity, 'capri:database_item:' + output,
                 'cattle_herd_flow', ['database-cattle', 'database-figure5'], 'Table 7: ' + activity + output + ' (calves per cow), Denmark 1999–2001')
        edge('uses', 'capri:supply_activity:' + activity, 'capri:database_item:ICOW',
             'cattle_herd_flow', ['database-cattle', 'database-figure5'], 'Table 7: ' + activity + 'ICOW (replacement young cows)')
    for activity, output, input_code in [('CAMR', 'YBUL', 'ICAM'), ('CAFR', 'YHEI', 'ICAF')]:
        edge('produces', 'capri:supply_activity:' + activity, 'capri:database_item:' + output,
             'cattle_herd_flow', ['database-cattle', 'database-figure5'], 'Herd flow model: ' + activity + ' produces ' + output)
        edge('uses', 'capri:supply_activity:' + activity, 'capri:database_item:' + input_code,
             'cattle_herd_flow', ['database-cattle', 'database-figure5', 'annex-table5'], 'Herd flow model and Figure 5: ' + activity + ' takes a young calf as input; Table 5 input code ' + input_code)
    edge('uses', 'capri:supply_activity:BULF', 'capri:database_item:IBUL',
         'cattle_herd_flow', ['database-cattle', 'database-figure5'], 'Table 7: BULFLEVL = GROFIBUL (young bulls used for fattening)')

    # Literal homonyms: separate definitions; a notice, never equivalence.
    codes = defaultdict(list)
    for node in tree['nodes']:
        if node['kind'] == 'class' and node.get('code'): codes[node['code']].append(node)
    for code, definitions in sorted(codes.items()):
        for a, b in combinations(sorted(definitions, key=lambda n: n['id']), 2):
            edge('same_code', a['id'], b['id'], 'literal_code_across_namespaces',
                 list(dict.fromkeys(['annex-table' + str(a['table']), 'annex-table' + str(b['table'])])),
                 f"Code {code}: Table {a['table']} ({a['namespace']}) and Table {b['table']} ({b['namespace']})",
                 note='Verwendet dasselbe Kürzel; Bedeutung separat prüfen. Keine Gleichwertigkeit, kein Mapping und keine Übertragung einer Maßnahmenzuordnung.')

    grass = ['capri:regio_row:GRAS', 'capri:spel_activity:GRAS', 'capri:supply_activity:GRAS', 'capri:database_item:GRAS', 'capri:landuse_aggregate:GRAS']
    notes.append({'id': 'capri:note:GRAS-contexts', 'definition_ids': grass,
        'source_refs': ['annex-table1', 'annex-table3', 'annex-table4', 'annex-table5', 'annex-table6', 'annex-table8', 'annex-figure48', 'database-grass'],
        'text': 'GRAS bezeichnet je nach Namensraum Dauergrünland in REGIO, Grünfutter in der historischen SPEL-Zuordnung, Gras und Beweidung als Angebotsaktivität, Gras als Erzeugnis oder ein Landnutzungsaggregat. Die konkrete SPEL→REGIO-Zuordnung steht in Tabelle 3. Die neue COCO-Beschreibung und Abbildung 48 setzen GRAS aus PMEA und PPAS zusammen; diese nicht im bisherigen Definitionsbestand enthaltenen Teilcodes werden nicht stillschweigend zur Angebotsaktivität GRAS umbenannt.'})
    heifers = 'Quellenabweichung: Annex Tabelle 4 nennt HEIR „Heifers fattening“ und HEIF „Heifers raising“. Die Seite „List of activities“ (2023-06-02) und das Datenbankkapitel (2026-03-31) verwenden HEIF für Mast und HEIR für Aufzucht. Die bestehenden qualifizierten Definitionen und Labels bleiben an den Annex gebunden; widersprechende Rollen werden nicht zusammengeführt.'
    for code in ['HEIF', 'HEIR']: annotate('capri:supply_activity:' + code, heifers)
    notes.append({'id': 'capri:note:HEIF-HEIR', 'definition_ids': ['capri:supply_activity:HEIF', 'capri:supply_activity:HEIR'],
        'source_refs': ['annex-table4', 'activities-list', 'database-cattle'], 'text': heifers})
    notes.append({'id': 'capri:note:group-semantics', 'definition_ids': ['capri:activity_group:OILS', 'capri:activity_group:SETT', 'capri:activity_group:DENNY'],
        'source_refs': ['annex-table6'],
        'text': 'Die Gruppen dienen der Ersetzung fehlender oder negativer Eingangskoeffizienten. OILS enthält ausdrücklich PARI, SETT enthält GRAS und SOWS kommt sowohl in PIG als auch in DENNY vor. Nicht im supply_activity-Namensraum definierte Mitglieder (YBUL, YCOW, PORK, OWIN) bleiben als ungeklärte Quelltokens erhalten.'})
    return {'version': '1.0', 'definition_identity': 'qualified_registry_node_id',
            'sources': sources, 'relations': sorted(relations, key=lambda r: r['id']),
            'mappings': mappings, 'notes': notes, 'unresolved': unresolved,
            'interpretation': 'Perspektiven, Vorkommen, Layouts und Kameras sind reine Ansichtsmodelle. Sie sind keine zusätzlichen CAPRI-Klassen. parent_id bleibt die ursprüngliche 2D-Quellenorganisation.'}


def validate_capri_graph(tree):
    graph = tree.get('graph')
    if not graph: return []
    errors = []; ids = {n['id'] for n in tree['nodes']}; sources = graph.get('sources', {})
    seen = set(); parents = defaultdict(list)
    def check_evidence(item, ident):
        refs = item.get('source_refs')
        if not isinstance(refs, list) or not refs or any(not isinstance(s, str) or s not in sources for s in refs):
            errors.append(ident + ': missing/unknown source evidence')
    for item in graph.get('relations', []) + graph.get('mappings', []):
        ident = item.get('id', '<missing>')
        if ident in seen: errors.append(ident + ': duplicate graph relation')
        seen.add(ident)
        if not item.get('context'): errors.append(ident + ': missing relation context')
        check_evidence(item, ident)
        if not item.get('source_locator'): errors.append(ident + ': missing concrete source locator')
        if item.get('type') == 'mapping':
            parts = item.get('participants', [])
            if not parts or parts[0].get('role') != 'source_activity': errors.append(ident + ': missing source participant')
            if any(p.get('definition_id') not in ids for p in parts): errors.append(ident + ': unknown mapping endpoint')
            row = item.get('row', {})
            if len(row.get('regio_columns', [])) != 4: errors.append(ident + ': source columns were lost')
            for p in parts[1:]:
                column = p.get('column')
                if column not in {1, 2, 3, 4} or len(row.get('regio_columns', [])) < column or p['definition_id'].split(':')[-1] != row['regio_columns'][column - 1]:
                    errors.append(ident + ': mapping column mismatch')
        else:
            if item.get('type') not in TYPES: errors.append(ident + ': unknown relation type')
            if item.get('from') not in ids or item.get('to') not in ids: errors.append(ident + ': unknown relation endpoint')
            if item.get('from') == item.get('to'): errors.append(ident + ': self relation')
            if item.get('type') == 'same_code' and item.get('direction') != 'none': errors.append(ident + ': homonym has a semantic direction')
            if item.get('type') in {'member_of', 'component_of', 'subclass_of'}: parents[item['from']].append(item['to'])
    for collection in ['notes', 'unresolved']:
        for item in graph.get(collection, []):
            ident = item.get('id', '<missing>')
            if ident in seen: errors.append(ident + ': duplicate graph evidence record')
            seen.add(ident); check_evidence(item, ident)
            if collection == 'notes':
                definitions = item.get('definition_ids')
                if not isinstance(definitions, list) or not definitions or any(d not in ids for d in definitions):
                    errors.append(ident + ': missing/unknown note definition')
                if not item.get('text'): errors.append(ident + ': missing note explanation')
            else:
                if item.get('group_id') not in ids: errors.append(ident + ': unknown unresolved-membership group')
                for field in ['source_code', 'context', 'reason', 'source_locator']:
                    if not item.get(field): errors.append(ident + ': missing unresolved-membership ' + field)
    visiting = set(); visited = set()
    def visit(ident):
        if ident in visiting: errors.append(ident + ': structural graph cycle'); return
        if ident in visited: return
        visiting.add(ident)
        for parent in parents[ident]: visit(parent)
        visiting.remove(ident); visited.add(ident)
    for ident in list(parents): visit(ident)
    return errors


def publish_capri_evidence(root, graph, source_dir=EVIDENCE_DIR):
    """Publish a small, inert, offline source reader from frozen CC0 sources."""
    target = Path(root) / 'web/assets/taxonomy-sources'; target.mkdir(parents=True, exist_ok=True)
    for name in ['figure_48.png', 'figure_5.png']:
        shutil.copyfile(Path(source_dir) / name, target / ('capri-' + name))
    tables = source_tables(source_dir)
    table_html = []
    # The source tables retain original cell order. Captions are fixed source
    # identifiers, not generated semantic classifications.
    for number, rows in enumerate(tables, 1):
        if number > 9: break
        columns = max(map(len, rows))
        def cells(row):
            if len(row) == 1 and columns > 1:
                return '<td colspan="' + str(columns) + '">' + escape(row[0]) + '</td>'
            return ''.join('<td>' + escape(cell) + '</td>' for cell in ([''] * (columns - len(row)) + row))
        sets = '<h3>Explicit sets in Table 6</h3><pre>' + escape('\n'.join(k + '={' + v + '}' for k, v in MEMBERS.items())) + '</pre>' if number == 6 else ''
        table_html.append('<section id="annex-table' + str(number) + '"><h2>Annex · Table ' + str(number) + '</h2><div class="scroll"><table>' +
            ''.join('<tr>' + cells(row) + '</tr>' for row in rows) + '</table></div>' + sets + '</section>')
    # Table 6 includes explanatory sets outside its HTML tables; include the
    # exact set transcription as a separate, clearly cited appendix.
    summaries = [
        ('database-production', 'Production Activities as the core', 'Das Datenbankkapitel beschreibt physische Input- und Outputkoeffizienten von Produktionsaktivitäten. Das konkrete Beispiel verbindet Weizenanbau mit Weizen und Stroh sowie NPK-Dünger und Pflanzenschutz. Schweinemast erzeugt Schweinefleisch und NPK im Wirtschaftsdünger.'),
        ('database-landuse', 'COCO1 · Activity and land use', 'Der Absatz zu coco1_landuse.gms nennt OLIVGR ausdrücklich als Flächennutzung, die TABO und OLIV abdeckt. Eine solche Zuordnung verbindet Dimensionen und bedeutet keine fachliche Gleichwertigkeit ihrer Codes.'),
        ('database-grass', 'GRAS · documented contexts', graph['notes'][0]['text']),
        ('database-cattle', 'Cattle herd flow model', 'Tabelle 7 enthält die tatsächlich codierten Input-/Outputbeziehungen DCOWYCAM, DCOWYCAF, SCOWYCAM, SCOWYCAF und DCOWICOW/SCOWICOW. CAMR erzeugt YBUL, CAFR erzeugt YHEI. BULF nutzt IBUL. Die Originalabbildung 5 unterscheidet Aktivitäten (blau) und Erzeugnisse (orange).'),
        ('activities-list', 'HEIF / HEIR · source disagreement', graph['notes'][1]['text']),
    ]
    for ident, title, body in summaries:
        original = graph['sources'][ident].get('excerpt')
        evidence = '<h3>Originaltext · Englisch · CC0 1.0</h3><blockquote lang="en">' + escape(original).replace('\n\n', '<br><br>') + '</blockquote>' if original else ''
        if ident == 'database-cattle':
            parser = Tables(); parser.feed((Path(source_dir) / 'the_capri_data_base.html.txt').read_text(encoding='utf-8'))
            candidates = [rows for rows in parser.tables if any(row and row[0] == 'DCOWYCAM' for row in rows)]
            if len(candidates) != 1: raise ValueError('CAPRI original cattle-chain Table 7 missing')
            evidence += '<h3>Original Table 7 · Denmark, 1999–2001</h3><div class="scroll"><table>' + ''.join('<tr>' + ''.join('<td>' + escape(cell) + '</td>' for cell in row) + '</tr>' for row in candidates[0]) + '</table></div>'
        table_html.append('<section id="' + ident + '"><h2>' + escape(title) + '</h2><p>' + escape(body) + '</p><p>Redaktionelle Zusammenfassung; die genaue Quellenstelle steht in der Graphbeziehung.</p>' + evidence + '<p><a href="' + escape(graph['sources'][ident]['url'], quote=True) + '">Offizielle Quelle</a></p></section>')
    for ident, filename, title in [('annex-figure48', 'figure_48.png', 'Figure 48 · Mapping activities to land use'), ('database-figure5', 'figure_5.png', 'Figure 5 · The cattle chain')]:
        table_html.append('<section id="' + ident + '"><h2>' + title + '</h2><p>Unveränderte Originalabbildung · CAPRI Online Manual · CC0 1.0.</p><img src="capri-' + filename + '" alt="' + title + '"></section>')
    html = '<!doctype html><html lang="de"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>CAPRI · Quellen des räumlichen Atlas</title><style>body{font:16px/1.65 system-ui,sans-serif;background:#f7f6f2;color:#183242;max-width:1100px;margin:32px auto;padding:0 24px}h1,h2{line-height:1.25}section{padding:25px 0;border-top:1px solid #bcc8ce;scroll-margin:20px}table{border-collapse:collapse;min-width:650px;background:white}td{border:1px solid #d5dce0;padding:6px 10px;vertical-align:top}tr:first-child{font-weight:bold}img{background:#fff;max-width:100%;height:auto}pre,.scroll{overflow:auto}a{color:#156185}small{color:#526974}</style><h1>CAPRI · Quellen des räumlichen Atlas</h1><p>Offline-Quellenbelege, abgerufen am 19.10.2026. Die Tabellen und Originalabbildungen stammen aus dem offiziellen CAPRI Online Manual (CC0 1.0). Deutsche Erläuterungen sind redaktionell. Zuordnungen zu Maßnahmen werden hier nicht verändert.</p><p><a href="' + ANNEX + '">Annex: Code lists</a> · <a href="' + DATABASE + '">The CAPRI Data Base</a></p>' + ''.join(table_html) + '</html>'
    (target / 'capri-evidence.html').write_text(html, encoding='utf-8')
