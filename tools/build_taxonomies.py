"""Build the offline taxonomy registry from versioned, licensed source transcriptions.

No network and no changes to measure classifications. Rerunnable/idempotent.
JRC edges use table tiers; CAPRI 2D parents are source organisation, while the
separate evidence graph records typed semantic relationships for the atlas.
"""
from __future__ import annotations
import hashlib, json, re
from pathlib import Path
try:
    from .taxonomy_sources.capri_annex_data import get_tables, MEMBERS, SOURCE as CAPRI_URL
    from .taxonomy_sources.capri_graph import build_capri_graph, validate_capri_graph, publish_capri_evidence, EVIDENCE_DIR
    from .taxonomy_sources.eurostat_animals_data import build_eurostat_animals, validate_eurostat_animals, SCHEME as EUROSTAT_ANIMALS_SCHEME
except ImportError:
    from taxonomy_sources.capri_annex_data import get_tables, MEMBERS, SOURCE as CAPRI_URL
    from taxonomy_sources.capri_graph import build_capri_graph, validate_capri_graph, publish_capri_evidence, EVIDENCE_DIR
    from taxonomy_sources.eurostat_animals_data import build_eurostat_animals, validate_eurostat_animals, SCHEME as EUROSTAT_ANIMALS_SCHEME
ROOT=Path(__file__).resolve().parents[1]
JRC_URL='https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf'
LABELS={'capri':'CAPRI – Modellkategorien','jrc':'JRC – Landwirtschaftliche Praktiken','jrc_csp':'JRC-CSP – Flächen- und Tierkategorien'}
LANGUAGES=('de','en')
LABEL_CATALOG='tools/taxonomy_sources/labels_de_en.json'
SECTIONS={'PX':'Pflanzenschutz','FX':'Düngung und Bodenverbesserung','MX':'Wirtschaftsdüngermanagement','SX':'Bodenbewirtschaftung','RX':'Fruchtfolge und Anbaudiversifizierung','LX':'Landschaft','YX':'Forstwirtschaft','GX':'Grünland und Beweidung','AX':'Tiere','ZX':'Weitere Arten','WX':'Wasser','BX':'Bioökonomie und Energie','DX':'Diagnose und Bewirtschaftungspläne','EX':'Präzisionslandwirtschaft','CX':'Zertifizierungssysteme','section-organic':'Ökologischer Landbau','section-low-input':'Extensive Systeme','TX':'Schulung'}

def write(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def label_errors(item,identity):
    """Reject silent single-language fallbacks in published taxonomy data."""
    labels=item.get('labels')
    if not isinstance(labels,dict):return [identity+': missing bilingual labels']
    errors=[]
    for language in LANGUAGES:
        value=labels.get(language)
        if not isinstance(value,str) or not value.strip():
            errors.append(identity+': missing or empty '+language+' label')
    if isinstance(labels.get('de'),str) and item.get('label')!=labels['de']:
        errors.append(identity+': legacy label differs from German label')
    return errors

def apply_bilingual_labels(registry,vocab,catalog):
    """Use the versioned catalog only; never infer translations from codes.

    Every source node, including structural nodes, must have an explicit entry.
    Keeping IDs as catalog keys preserves CAPRI namespace distinctions. A new
    source class without translations fails before any generated file is saved.
    """
    expected={node['id'] for tree in registry['schemes'].values() for node in tree['nodes']}
    entries=catalog.get('entries',{})
    missing=expected-set(entries);stale=set(entries)-expected
    errors=[]
    if missing:errors.append('Missing translation entries: '+', '.join(sorted(missing)))
    if stale:errors.append('Unknown translation entries: '+', '.join(sorted(stale)))
    if errors:raise ValueError('\n'.join(errors))
    for scheme,tree in registry['schemes'].items():
        labels=catalog.get('schemes',{}).get(scheme,{})
        tree.update(labels=dict(labels),label=labels.get('de'))
        errors.extend(label_errors(tree,scheme))
        byid={node['id']:node for node in tree['nodes']}
        for node in tree['nodes']:
            labels=entries[node['id']]
            node.update(labels=dict(labels),label=labels.get('de'),label_origin='local_bilingual_catalog')
            if node['id'] in catalog.get('notes',{}):
                node['label_note']=catalog['notes'][node['id']]
            errors.extend(label_errors(node,node['id']))
        for definition in vocab.get(scheme,[]):
            node=byid.get(definition['id'])
            if node is None:
                errors.append(definition['id']+': absent from taxonomy')
                continue
            # Keep existing original labels, URLs, definitions and institutional
            # aliases. The display fields alone are synchronized with the tree.
            definition.update(labels=dict(node['labels']),label=node['label'],label_origin='local_bilingual_catalog')
            if node.get('label_note'):definition['label_note']=node['label_note']
    if errors:raise ValueError('\n'.join(errors))

def validate_taxonomies(data):
    registry=data.get('taxonomies')
    if not registry:return [] # Compatibility with earlier projects/fixtures.
    errors=[]
    for scheme,tree in registry['schemes'].items():
        if scheme=='capri':errors.extend(validate_capri_graph(tree))
        if scheme==EUROSTAT_ANIMALS_SCHEME:errors.extend(validate_eurostat_animals(tree,registry.get('sources',{})))
        errors.extend(label_errors(tree,scheme))
        nodes=tree['nodes']; ids={n['id'] for n in nodes}; byid={n['id']:n for n in nodes}
        if len(ids)!=len(nodes):errors.append(scheme+': duplicate taxonomy node')
        if tree['root'] not in ids:errors.append(scheme+': missing root')
        for node in nodes:
            if not node.get('label'):errors.append(node['id']+': no label')
            errors.extend(label_errors(node,node['id']))
            if node.get('parent_id') and node['parent_id'] not in ids:errors.append(node['id']+': unknown parent')
            seen=set();cur=node
            while cur:
                if cur['id'] in seen:errors.append(node['id']+': taxonomy cycle');break
                seen.add(cur['id']);cur=byid.get(cur.get('parent_id'))
        for definition in data['vocabularies'].get(scheme,[]):
            if definition['id'] not in ids:errors.append(definition['id']+': absent from taxonomy')
            errors.extend(label_errors(definition,definition['id']+' vocabulary'))
            node=byid.get(definition['id'])
            if node and definition.get('labels')!=node.get('labels'):
                errors.append(definition['id']+': vocabulary/taxonomy labels differ')
    return errors

def build(root=ROOT):
    root=Path(root);vocab=json.loads((root/'data/vocabularies.json').read_text(encoding='utf-8'))
    label_path=root/LABEL_CATALOG
    label_catalog=json.loads(label_path.read_text(encoding='utf-8'))
    # Source fixture is shipped separately; institutional aliases must not become inferred assignments.
    source=root/'docs/sources/jrc_csp_institut_v10_4.json'
    if not source.exists():source=root/'docs/sources/jrc_csp.json'
    csp=json.loads(source.read_text(encoding='utf-8-sig'))
    sources={
      'jrc2024':{'title':'A classification scheme based on farming practices','authors':['Vincenzo Angileri','Irene Guerrero','Franz Weiss'],'year':2024,'report_id':'JRC133862','doi':'10.2760/33560','url':JRC_URL,'license':'CC BY 4.0','attribution':'© European Union, 2024. Angileri, V., Guerrero, I., Weiss, F.','retrieved':'2026-10-15','changes':'Tabellen in JSON überführt; Zeilenumbrüche normalisiert. Englische Definitionsauszüge, bestehende deutsche Projektlabels gesondert erhalten. Keine amtliche deutsche Übersetzung.'},
      'capri_annex':{'title':'CAPRI Online Manual – Annex: Code lists, Tables 1–9','url':CAPRI_URL,'license':'CC0 1.0 Universal','source_last_modified':'2022-11-07','retrieved':'2026-10-19','changes':'Tabellen/ausdrückliche Gruppen als getrennte Namensräume. Der zusätzliche Atlasgraph belegt Beziehungen einzeln anhand Tabellen, Originalabbildungen und Datenbankkapitel. Originale Zuordnungszeilen bleiben mehrstellig; Gruppen, Aggregationen, Mappings und bloße Kürzelgleichheit bleiben getrennt. Definitionen und Maßnahmenzuordnungen werden nicht zusammengeführt.'},
      'csp_institute':{'title':csp['_metadata']['title'],'url':csp['_metadata']['sources']['code_list']['download_page'],'origin':'Vom Nutzer/Institut bereitgestellte Codeliste und Aliase','file':str(source.relative_to(root)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'metadata':csp['_metadata'],'changes':'Keine zusätzlichen Beschreibungen und keine automatische Klassifikation aus Aliasen.'}}
    result={'schema_version':'1.0','sources':sources,'schemes':{},'label_catalog':{'file':LABEL_CATALOG,'sha256':hashlib.sha256(label_path.read_bytes()).hexdigest(),'languages':list(LANGUAGES),'origin':'local_editorial_translations','official_translation':False,'note':label_catalog['note']}}
    for scheme in LABELS:
        result['schemes'][scheme]={'label':LABELS[scheme],'root':scheme+':root','nodes':[{'id':scheme+':root','code':'','label':LABELS[scheme],'kind':'root','parent_id':None,'order':0}]}
    # JRC: literal tier parents, including published non-prefix parent A65X.
    existing={n['id']:n for n in vocab['jrc']}
    rows=[line.split('|',4) for line in (root/'tools/taxonomy_sources/jrc_2024.tsv').read_text(encoding='utf-8').splitlines() if line and not line.startswith('#')]
    sections={r[0] for r in rows if not r[1]}
    tree=result['schemes']['jrc'];tree['source']='jrc2024'
    tree['note']='Originale Tabellenhierarchie (Abschnitte und Tier 1–3). Vollständige deutsche und englische Anzeigelabels aus dem lokalen Übersetzungskatalog; deutsche Labels sind keine amtliche Übersetzung. Originalbezeichnungen und englische Definitionsauszüge bleiben erhalten. Quellenauffälligkeiten sind am Knoten vermerkt.'
    for order,(code,parent,pages,label,description) in enumerate(rows,1):
        id='jrc:'+code; issection=code in sections
        node={'id':id,'code':code if not code.startswith('section-') else ('LX' if code=='section-low-input' else ''), 'label':existing.get(id,{}).get('label') or SECTIONS.get(code) or label,'original_label':label,'label_origin':'existing_project' if id in existing else ('editorial_translation' if issection else 'official_english'), 'description':description or None,'description_kind':'source_excerpt' if description else None,'description_language':'en' if description else None,'kind':'section' if issection else 'class','parent_id':'jrc:'+parent if parent else tree['root'],'edge_kind':'section' if issection or parent in sections else 'subclass','source':'jrc2024','pages':[int(p) for p in pages.split(',')],'order':order}
        if code=='A65X':node['source_note']='Die Publikation druckt A65X (Group housing) innerhalb A5X, mit A561/A562. Die ungewöhnliche Nummerierung wurde nicht in A56X umbenannt.'
        if code=='012':node['source_note']='Der abrufbare Publikationstext druckt 012 (erste Stelle Ziffer Null). Keine stille Umbenennung in O12. Kennung vor produktiver Neuzuordnung am Original prüfen.'
        if code=='section-low-input':node['source_note']='Abschnittscode LX wird in der Quelle auch für Landscape benutzt. Die technische Abschnitts-ID ist deshalb eindeutig, LX bleibt als gedrucktes Kürzel sichtbar.'
        if code=='W14X':
            node.update(kind='unverified_group',label='Bewässerung · Zwischengruppe',original_label=None,description=None,description_kind=None,code='W14X?',edge_kind='editorial_group',source_note='Die übergeordnete Zelle von W141–W144 war im abrufbaren PDF-Text nicht enthalten; der Seitenbildabruf scheiterte. W14X ist daher nur eine gekennzeichnete technische Zwischengruppe, keine bestätigte/neue Klassifikation. Kindertexte stammen aus PDF-S. 55.')
        tree['nodes'].append(node)
    # Preserve source definitions and classification IDs; extend absent classes.
    # Display labels are synchronized after every source node has been built.
    for node in tree['nodes']:
        if node['kind']=='class' and node['id'] not in existing:
            vocab['jrc'].append({'id':node['id'],'code':node['code'],'label':node['label'],'original_label':node['original_label'],'url':JRC_URL,'taxonomy_version':'JRC133862 (2024)','taxonomy_source':'jrc2024'})
    # CAPRI table-/namespace-specific categories; source labels, not invented prose.
    tree=result['schemes']['capri'];tree['source']='capri_annex'
    tree['note']='CAPRI ist hier kein einzelner Taxonomiebaum. Durchgezogene Querverbindungen im Original werden nicht als Unterklassen interpretiert. Die gestrichelten Kanten organisieren Tabellen, Namensräume und ausdrücklich benannte Gruppen; gleiche Kurzcodes bleiben getrennt.'
    existing={n['id']:n for n in vocab['capri']};seen=set();tables,crosswalk=get_tables()
    for table in sorted(tables,key=lambda t:t['table']):
        ns=table['namespace'];gid='capri:table:'+ns
        if gid not in seen:
            tree['nodes'].append({'id':gid,'code':'Tabelle '+str(table['table']),'label':table['title'],'original_label':table['title'],'kind':'group','parent_id':tree['root'],'edge_kind':'organisation','namespace':ns,'source':'capri_annex','table':table['table'],'order':len(tree['nodes'])});seen.add(gid)
        parent=gid
        if table.get('group'):
            parent=gid+':'+re.sub(r'[^a-z0-9]+','_',table['group'].lower()).strip('_')
            if parent not in seen:
                tree['nodes'].append({'id':parent,'code':'','label':table['group'],'original_label':table['group'],'kind':'group','parent_id':gid,'edge_kind':'organisation','source':'capri_annex','order':len(tree['nodes'])});seen.add(parent)
        for code,label in table['entries']:
            id='capri:'+ns+':'+code
            if id in seen:raise ValueError('Duplicate source node '+id)
            seen.add(id)
            node={'id':id,'code':code,'label':existing.get(id,{}).get('label') or label,'original_label':label,'label_origin':'existing_project' if id in existing else 'official_english','description':None,'kind':'class','parent_id':parent,'edge_kind':'organisation','source':'capri_annex','table':table['table'],'namespace':ns,'order':len(tree['nodes'])}
            if ns=='spel_activity':node['regio_crosswalk']=crosswalk.get(code,[])
            if ns in ['activity_group','region_group']:
                node['members']=MEMBERS.get(code,'').split()
                if not node['members']:node['source_note']='Gruppenname im offiziellen Set genannt; an dieser Stelle sind keine Mitglieder dokumentiert.'
            if ns=='spel_activity' and code=='MUTM':node['source_note']='HEP ist in Tabelle 3 so gedruckt; nicht stillschweigend zu SHEP geändert.'
            if code=='EUQI':node['source_note']='EUQI ist die Schreibweise der offiziellen REGIO-Codeliste.'
            tree['nodes'].append(node)
            if id not in existing:vocab['capri'].append({'id':id,'code':code,'label':node['label'],'original_label':label,'namespace':ns,'table':table['table'],'url':CAPRI_URL,'taxonomy_version':'CAPRI Online Manual – Annex (2022-11-07)'})
    # CSP: supplied two groups, no inferred class subsumption, no prose descriptions.
    tree=result['schemes']['jrc_csp'];tree['source']='csp_institute'
    tree['note']='14 Kategorien aus der gelieferten Institutsdatei. „Flächen“ und „Tiere“ sind deren Ordnungsgruppen, keine zusätzlichen CSP-Codes. Aliase und Tätigkeitswörter sind lokale Suchhilfen, keine amtlichen Definitionen oder Belege.'
    existing={n['id']:n for n in vocab['jrc_csp']}
    for group,label in [('landuse','Flächenkategorien'),('animals','Tierkategorien')]:
        parent='jrc-csp:group:'+group
        tree['nodes'].append({'id':parent,'code':'','label':label,'kind':'group','parent_id':tree['root'],'edge_kind':'organisation','source':'csp_institute','order':len(tree['nodes'])})
        for code,item in csp['capri_codes'][group].items():
            id='jrc-csp:'+code
            tree['nodes'].append({'id':id,'code':code,'label':item['dt'],'original_label':item['en'],'label_origin':'institution','description':None,'aliases':item.get('dt_alias',[]),'action_aliases':item.get('dt_handlung',[]),'kind':'class','parent_id':parent,'edge_kind':'organisation','source':'csp_institute','order':len(tree['nodes'])})
    apply_bilingual_labels(result,vocab,label_catalog)
    # Relation definitions use only qualified IDs already present above. Keep
    # the layout/camera/occurrence model out of the published scientific graph.
    # Like capri_annex_data.py, bundled evidence remains usable when build(root)
    # is called on an isolated test/output tree with no copied tool modules.
    evidence_dir=root/'tools/taxonomy_sources/capri_evidence'
    if not evidence_dir.exists():evidence_dir=EVIDENCE_DIR
    result['schemes']['capri']['graph']=build_capri_graph(result['schemes']['capri'],evidence_dir)
    result['schemes']['capri']['note']='CAPRI besitzt mehrere fachliche Dimensionen. Die 2D-Eltern organisieren die unveränderten Quellentabellen. Der räumliche Atlas benutzt einen getrennten, quellenbelegten Graphen: Gruppenmitgliedschaft, Flächenbestandteil, gerichtete Zuordnung, Input/Output und bloße Kürzelgleichheit bleiben unterschiedliche Beziehungen. Die Perspektiven sind Ansichten und keine zusätzlichen CAPRI-Klassen. Gleichnamige qualifizierte Definitionen werden nicht zusammengeführt.'
    # ANIMALS has its own official multilingual source and independent local
    # semantic model. Append after the legacy label pass so existing labels,
    # namespace definitions and prior classification decisions stay unchanged.
    animal_tree,animal_vocab,animal_source=build_eurostat_animals(root)
    result['schemes'][EUROSTAT_ANIMALS_SCHEME]=animal_tree
    result['sources'].update(animal_source.pop('supporting_sources'))
    result['sources']['eurostat_animals_7']=animal_source
    vocab[EUROSTAT_ANIMALS_SCHEME]=animal_vocab
    errors=validate_taxonomies({'taxonomies':result,'vocabularies':vocab})
    if errors:raise ValueError('\n'.join(errors))
    # Older V10 allowed only its 85 populated definitions. Expand the filter
    # inventory explicitly; do not pretend unpopulated classes had a fact review.
    policy_path=root/'data/classification_filter_policy.json'
    if policy_path.exists():
        policy=json.loads(policy_path.read_text(encoding='utf-8'));known={(c['scheme'],c['class_id']) for c in policy['categories']}
        # Eurostat uses one statement-facet policy, not repeated empty
        # category decisions. The existing three scheme policies are retained.
        for scheme in ('capri','jrc','jrc_csp'):
            for item in vocab[scheme]:
                if (scheme,item['id']) not in known:
                    policy['categories'].append({'scheme':scheme,'class_id':item['id'],'review_status':'no_facets_unreviewed_taxonomy','reason':'Mit vollständiger Taxonomie ergänzt. Keine fachliche Facettenprüfung und keine Maßnahmen-Neuzuordnung; daher keine neuen Unterfilter.','facets':[]})
        nodes=result['schemes']['jrc']['nodes'];lookup={n['id']:n for n in nodes}
        def tier(n):
            return 0 if n['kind']=='section' else 1+tier(lookup[n['parent_id']])
        policy['hierarchy']['jrc']['nodes']=[{'id':n['id'],'label':n['label'],'labels':dict(n['labels']),'parent':n['parent_id'] if n['parent_id']!='jrc:root' else None,'tier':tier(n),'selectable':n['kind']=='class','source_pages':n['pages'],'source_status':'unverified_group' if n['kind']=='unverified_group' else 'source_table'} for n in nodes if n['kind']!='root']
        policy['hierarchy']['jrc']['source_note']='Vollständige Tabellenhierarchie ergänzt. Technische Zwischen-/Abschnittsknoten sind keine wählbaren Klassen.'
        write(policy_path,policy)
    write(root/'data/taxonomies.json',result);write(root/'data/vocabularies.json',vocab)
    publish_capri_evidence(root,result['schemes']['capri']['graph'],evidence_dir)
    print(json.dumps({s:{'nodes':len(t['nodes']),'classes':sum(n['kind']=='class' for n in t['nodes'])}for s,t in result['schemes'].items()},indent=2))
    return result
if __name__=='__main__':build()
