#!/usr/bin/env python3
"""Build source-bound classification references without changing V7 requirements.

The original measure classifications remain primary proposals. The separate
assertions index references existing facts (including their modality and logic)
and adds only short, controlled retrieval terms. No threshold or source text is
reconstructed here. --apply is idempotent; --check performs no writes.
"""
import argparse
import collections
import copy
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parents[1]
METHOD = 'source_bound_classification_index_v8'
REQUIREMENTS_V7_SHA256 = '8811dec4e1baa7bc4088cc1ddff9144418f200339979f8ea0d2b8fdc4726470a'
NEW_JRC_IDS = {'jrc:G24', 'jrc:G2X'}
JRC_URL = 'https://publications.jrc.ec.europa.eu/repository/bitstream/JRC133862/JRC133862_01.pdf'
CSP_URL = 'https://datam.jrc.ec.europa.eu/datam/mashup/CSP_DATA/index.html'
CSP_VERSION = 'JRC CSPs Farm practices, GAMS format, Version 3, 2025-09-23'
CSP_CODES = {'ARAB','GRAS','ORCH','VINE','OLIV','OPRM','HORT','DCOW','OCAT','OANI','SHGT','PIGS','HENS','OPOU'}


def load(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def write(path, value):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    content = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
    if path.exists() and path.read_text(encoding='utf-8') == content:
        return
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(content, encoding='utf-8'); os.replace(tmp, path)


def active(item):
    return item.get('lifecycle', {}).get('status') != 'superseded'


def original_measure(measure):
    result = copy.deepcopy(measure)
    result['classifications'] = [c for c in result.get('classifications', []) if c.get('scheme') != 'jrc_csp']
    return result


def original_vocabulary(vocabulary):
    result = copy.deepcopy(vocabulary)
    result.pop('jrc_csp', None); result.pop('jrc_csp_metadata', None)
    result['jrc'] = [v for v in result.get('jrc', []) if v.get('id') not in NEW_JRC_IDS]
    return result


def fact_applies(fact, measure):
    full = str(measure.get('code', ''))
    codes = re.findall(r'[A-Za-z]*\d+[A-Za-z]?', full) or ([full] if full else [])
    model = fact.get('applies_to') or {}
    yes, no = model.get('measure_codes', []), model.get('excluded_measure_codes', [])
    return (not yes or full in yes or any(c in yes for c in codes)) and not (no and (full in no or (codes and all(c in no for c in codes))))


def ast_occurrences(node, negated=False, alternative=False):
    if not isinstance(node, dict):
        return []
    op = node.get('op')
    if op == 'fact':
        return [(node.get('fact_id'), negated, alternative)]
    if op == 'not':
        return ast_occurrences(node.get('arg'), not negated, alternative)
    return [o for child in node.get('args', []) for o in ast_occurrences(child, negated, alternative or op == 'any')]


def rule_context(requirement, fact_id):
    result = []
    for rule in requirement.get('structured', {}).get('rules', []):
        for branch in ('condition', 'then', 'body', 'exception', 'args'):
            node = {'op': rule.get('kind'), 'args': rule.get('args', [])} if branch == 'args' else rule.get(branch)
            for fid, negated, alternative in ast_occurrences(node):
                if fid == fact_id:
                    entry = {'rule_id': rule['id'], 'branch': branch, 'negated': negated, 'alternative': alternative}
                    if entry not in result:
                        result.append(entry)
    return result


def related_facts(requirement, fact_id):
    """Only explicit semantic edges; merely sharing a paragraph is insufficient."""
    facts = requirement.get('structured', {}).get('facts', [])
    by_id = {f['id']: f for f in facts}; result = set()
    current = by_id.get(fact_id, {})
    for fid in current.get('temporal', {}).get('related_action_ids', []) + current.get('affects_fact_ids', []):
        if fid in by_id:
            result.add(fid)
    for fact in facts:
        if fact_id in fact.get('temporal', {}).get('related_action_ids', []) or fact_id in fact.get('affects_fact_ids', []):
            result.add(fact['id'])
    # An explicit date/duration/frequency in an implication premise constrains
    # the action in its conclusion. Keep its original predicate and AST role.
    for rule in requirement.get('structured', {}).get('rules', []):
        body_ids = {v[0] for key in ('then', 'body') for v in ast_occurrences(rule.get(key))}
        if fact_id in body_ids:
            for key in ('condition', 'exception'):
                for fid, _, _ in ast_occurrences(rule.get(key)):
                    if by_id.get(fid, {}).get('kind') in {'date', 'duration', 'frequency'}:
                        result.add(fid)
    return sorted(result - {fact_id})


SPECIES_LABELS = {
    'cattle':'Rinder','dairy_cow':'Milchkühe','suckler_cow':'Mutterkühe','water_buffalo':'Wasserbüffel',
    'sheep':'Schafe','mother_sheep':'Mutterschafe','goat':'Ziegen','mother_goat':'Mutterziegen',
    'horse':'Pferde','donkey':'Esel','camelid':'Kamelartige','fish':'Fische','carp':'Karpfen','tench':'Schleien',
    'pig':'Schweine','laying_hen':'Legehennen','broiler':'Masthühner','turkey':'Puten','goose':'Gänse',
    'duck':'Enten','ostrich':'Strauße',
}
SPECIES_PATTERNS = {
    'dairy_cow':r'milchk(?:uh|ühe)', 'suckler_cow':r'mutterk(?:uh|ühe)',
    'water_buffalo':r'wasserbüffel', 'mother_sheep':r'mutterschaf|mutterschafe',
    'mother_goat':r'mutterziege|mutterschaf.{0,8}(?:/|-).*zieg',
    'sheep':r'\bschaf(?:e|en)?\b|mutterschaf', 'goat':r'\bzieg(?:e|en)\b|mutterzieg|mutterschaf.{0,8}(?:/|-).*zieg',
    'cattle':r'\brind(?:er|ern)?\b|milchk(?:uh|ühe)|mutterk(?:uh|ühe)',
    'horse':r'\bpferd(?:e|en)?\b', 'donkey':r'\besel\b', 'camelid':r'kamelartige',
    'carp':r'\bkarpfen\b', 'tench':r'\bschleie(?:n)?\b',
    'fish':r'\bfisch(?:e|en|besatz)?\b|\bkarpfen\b|\bschleie',
    'pig':r'\bschwein(?:e|en)?\b', 'laying_hen':r'legehenn', 'broiler':r'masth[üu]hn',
    'turkey':r'\bput(?:e|en)\b|truthahn', 'goose':r'\bg(?:ans|änse)\b',
    'duck':r'\bente(?:n)?\b', 'ostrich':r'\bstrauß(?:e|en)?\b',
}


def species_from_text(text):
    # Manure and protected wild animals do not identify livestock holdings.
    if re.search(r'geflügel(?:mist|kot)|rindergülle|schweinegülle|vogelschutz|wildtier|wildgans|wildgäns', text, re.I):
        return []
    return [key for key, pattern in SPECIES_PATTERNS.items() if re.search(pattern, text, re.I)]


def fact_species(fact, requirement):
    values = set(species_from_text(fact.get('subject', {}).get('label', '')))
    scope = fact.get('scope', {})
    for key in ('organism', 'species', 'animal_type'):
        value = scope.get(key)
        if isinstance(value, str):
            values.update(species_from_text(value))
            if value in SPECIES_LABELS:
                values.add(value)
    # Structured animal facets are references to the identical fact, not to a
    # nearby quantity or the overall measure's other animal groups.
    for c in requirement.get('constraints', []):
        if c.get('fact_id') == fact.get('id'):
            for value in c.get('animal_types', []):
                key = {'buffalo':'water_buffalo'}.get(value, value)
                if key in SPECIES_LABELS:
                    values.add(key)
            values.update(species_from_text(' '.join(c.get('animal_labels', []))))
    return sorted(values)


def typed_fact_species(fact, requirement):
    """V9 opt-in: read typed species on this fact, never a sibling's animals.

    The legacy resolver is deliberately retained as the V8 default. Source
    quotes and broad requirement/measure animal lists are not additional
    extraction inputs here: an exception or prohibition elsewhere must not
    lend this fact an animal category.
    """
    values = set(fact_species(fact, requirement))
    aliases = {'buffalo': 'water_buffalo', 'camel': 'camelid'}

    def collect(value):
        if isinstance(value, str):
            value = value.strip()
            canonical = aliases.get(value, value)
            if canonical in SPECIES_LABELS:
                values.add(canonical)
            values.update(species_from_text(value))
        elif isinstance(value, dict):
            for key in ('id', 'label'):
                collect(value.get(key))
        elif isinstance(value, (list, tuple)):
            for item in value:
                collect(item)

    def typed_fields(record):
        for key in ('animal_types', 'animal_labels', 'animals'):
            collect(record.get(key))

    typed_fields(fact)
    for key in ('organism', 'species', 'animal_type'):
        collect((fact.get('scope') or {}).get(key))
    for constraint in requirement.get('constraints', []):
        if fact.get('id') is not None and constraint.get('fact_id') == fact['id']:
            typed_fields(constraint)
    return sorted(values)


def term(kind, id_, label):
    return {'id': kind + ':' + id_, 'label': label}


def literal_term(kind, text):
    return term(kind, 'text_' + hashlib.sha256(text.encode()).hexdigest()[:12], text)


ACTION_LABELS = {
    'resow':'Nachsäen', 'mow':'Mähen', 'graze':'Beweiden', 'roll':'Walzen', 'sow':'Aussäen',
    'mulch':'Mulchen', 'harvest':'Ernten', 'till':'Boden bearbeiten', 'fertilise':'Düngen',
    'apply_pesticides':'Pflanzenschutzmittel einsetzen', 'renew_grassland':'Grünland erneuern',
    'maintain_pasture':'Weidepflege durchführen', 'convert_grassland':'Grünland umwandeln oder umbrechen',
    'convert_arable_to_grassland':'Ackerland in Grünland umwandeln', 'fallow':'Brachlegen',
    'feed_animals':'Tiere füttern', 'stock_fish':'Fische besetzen', 'drain_pond':'Teich ablassen',
    'refill_pond':'Teich bespannen', 'harvest_fish':'Abfischen', 'summer_dry_pond':'Teich sömmern',
    'prune':'Bäume schneiden', 'maintain':'Erhalten und pflegen', 'plant':'Anpflanzen',
    'herd':'Behirten', 'remove_cuttings':'Mähgut abfahren', 'lime':'Kalken',
    'organic_management':'Ökologisch bewirtschaften', 'crop_diversity':'Kulturarten diversifizieren', 'control_problem_plants':'Problempflanzen bekämpfen',
}
ACTION_PATTERNS = [
    ('resow', r'^nachsäen$|^nachsaat$|^nach- oder neu ansäen$'),
    ('prune',r'(?=.*(?:baum|bäume|streuobst))(?=.*(?:schneid|schnitt))|(?:erziehungs|erhaltungs|verjüngungs)schnitt'),
    ('control_problem_plants',r'(?:problempflanz|problematisch.*art|neophyten).*(?:bekämpf|beseitig)|(?:unkraut|beikraut).*(?:bekämpf|beseitig)'),
    ('mulch',r'\bmulchen\b'),
    ('maintain_pasture',r'weidepflege'), ('herd',r'behirt'),
    ('summer_dry_pond',r'sömmer'), ('harvest_fish',r'abfisch'),
    ('refill_pond',r'bespann|einstau|wieder.*bespannen'), ('drain_pond',r'teich ablassen'),
    ('stock_fish',r'fische besetzen|fischbesatz|besatzobergrenze (?:karpfen|schleie)'),
    ('remove_cuttings',r'mähgut.*(?:abfahr|abfuhr)|abfuhr des mähgut'),
    ('mow',r'mahd|mäh|(?<!durch)(?<!ab)schnitt(?!stelle)'), ('graze',r'beweid|weidezeit|weidegang'),
    ('roll',r'^walzen$'), ('renew_grassland',r'pflegeumbruch|grünlanderneuer'),
    ('convert_arable_to_grassland',r'acker.*(?:grünland|umwandeln)|umwandlung von acker'),
    ('convert_grassland',r'(?:dauer)?grünland.*(?:umwand|umbrech)'),
    ('fallow',r'brachleg|ackerbrache|brachejahr|brachezeit'),
    ('prune',r'(?:baum|bäume|streuobst).*(?:schneid|schnitt)|(?:erziehungs|erhaltungs|verjüngungs)schnitt'),
    ('organic_management',r'^ökologisch bewirtschaften$'),
]


def fact_terms(fact, requirement, vocabulary, *, species_resolver=fact_species):
    label = fact.get('subject', {}).get('label', '')
    profile = fact.get('subject', {}).get('normalized', {})
    result = {}
    action = profile.get('action')
    if action not in ACTION_LABELS:
        action = None
    # A broad typed action is refined only when the *subject*, rather than a
    # compound whole paragraph, names one of these concrete practices.
    for key, pattern in ACTION_PATTERNS:
        if re.search(pattern, label, re.I):
            action = key; break
    if action:
        result['action'] = [term('action', action, ACTION_LABELS[action])]
    objects = {row['id']: row['label'] for row in vocabulary.get('subject_model', {}).get('objects', [])}
    if profile.get('object') in objects:
        result['object'] = [term('object', profile['object'], objects[profile['object']])]
    species = species_resolver(fact, requirement)
    if species:
        result['species'] = [term('species', key, SPECIES_LABELS[key]) for key in species]
    methods = []
    explicit = fact.get('action', {}).get('method') or fact.get('method')
    if isinstance(explicit, str) and explicit and not re.fullmatch(r'(?:Artenliste (?:der )?)?Anlage \d+[A-Za-z]?',explicit,re.I):
        methods.append(literal_term('method', explicit))
    # Procedure names describe the subject itself; no broad source-text scan.
    for key, title, pattern in [
        ('non_mechanical','Nicht mechanisch',r'nicht.?mechanisch'), ('mechanical','Mechanisch',r'(?<!nicht)(?<!nicht )mechanisch'), ('thermal','Thermisch',r'thermisch'),
        ('chemical','Chemisch',r'chemisch'), ('mulch_sowing','Mulchsaat',r'mulchsaat'),
        ('direct_sowing','Direktsaat',r'direktsaat'),
        ('manual','Handarbeit',r'handarbeit|von hand'),
        ('bar_mower','Balkenmähwerk',r'balkenmä|messerbalken'),
        ('double_knife_mower','Doppelmessermähwerk',r'doppelmesser'),
        ('inversion_tillage','Wendende Bodenbearbeitung',r'wendende'),
        ('loosening_tillage','Lockernde Bodenbearbeitung',r'lockernde'),
    ]:
        if re.search(pattern, label, re.I):
            methods.append(term('method', key, title))
    if methods:
        result['method'] = list({v['id']: v for v in methods}.values())
    exceptions = []
    actions = {row['id']:row['label'] for row in vocabulary.get('subject_model', {}).get('actions', [])}
    for ex in profile.get('exceptions', []):
        if ex.get('action') in actions:
            exceptions.append(term('exception', ex['action'], actions[ex['action']]))
    # Exception facts remain separate from the affected fact and keep their AST.
    for other in requirement.get('structured', {}).get('facts', []):
        if other.get('modality') == 'exception' and fact['id'] in other.get('affects_fact_ids', []):
            exceptions.append(literal_term('exception', other['subject']['label']))
    for rule in requirement.get('structured', {}).get('rules', []):
        if rule.get('kind')=='unless' and any(fid==fact['id'] for key in ('body','then') for fid,_,_ in ast_occurrences(rule.get(key))):
            exceptions.append(term('exception','explicit_rule','Ausdrückliche Ausnahme in der verknüpften Regel'))
    if exceptions:
        result['exception'] = list({v['id']:v for v in exceptions}.values())
    return result


GENERAL_MANAGEMENT_TOPICS = {'fertilisation','plant_protection','soil_management','water_management','organic_farming','management_timing','harvest_management','spatial_distances','area_geometry','quantitative_details','temporal_details','commitment'}
LAND_TOPICS = {
    'ARAB': {'crop_management','sowing','fallow_management','harvest_management','habitat_conservation'},
    'GRAS': {'mowing','grazing','grassland_management','habitat_conservation','machinery'},
    'ORCH': {'tree_management','hedge_management','habitat_conservation'},
    'PERM': {'tree_management','hedge_management','crop_management','sowing','habitat_conservation'},
    'OPRM': {'crop_management','tree_management','sowing'},
    'VINE': {'crop_management','tree_management','sowing','landscape_features'},
    'HORT': {'crop_management','sowing'},
    'AGRI': {'crop_management','sowing','fallow_management','mowing','grazing','grassland_management','tree_management','livestock_husbandry'},
    'INLW': {'pond_management'},
}
CSP_SPECIES = {'SHGT': {'sheep','mother_sheep','goat','mother_goat'}, 'DCOW': {'dairy_cow'},
               'OCAT': {'water_buffalo','suckler_cow'}, 'OANI': {'horse','donkey','camelid','fish','carp','tench'},
               'PIGS': {'pig'},'HENS': {'laying_hen'},'OPOU': {'broiler','turkey','goose','duck','ostrich'}}
CAPRI_SPECIES = {'CATT':{'cattle','dairy_cow','suckler_cow'},'SHEP':{'sheep','mother_sheep'},'GOAT':{'goat','mother_goat'},'BUFF':{'water_buffalo'},'EUQI':{'horse','donkey'},'ANIT':set(SPECIES_LABELS)}


def category_fact_matches(code, fact, requirement, scheme, *, species_resolver=fact_species):
    label = fact['subject']['label'].lower(); profile = fact['subject'].get('normalized', {})
    topic = profile.get('topic'); species = set(species_resolver(fact, requirement))
    if re.search(r'förderfolge|rückforder|sanktion|prämien|zuwendung|zahlungs|auszahl|antrags|antragsteller', label):
        return False
    allowed_species = (CSP_SPECIES if scheme == 'jrc_csp' else CAPRI_SPECIES).get(code)
    if allowed_species is not None:
        if species:
            return bool(species & allowed_species)
        return topic in {'grazing','livestock_husbandry'} and code not in {'OPOU','HENS','PIGS','DCOW','OCAT'} and not re.search('futter.*frucht|ackerfutter|hauptfrucht',label)
    normalized_code = {'CERE':'ARAB','HOPS':'OPRM'}.get(code,code)
    if profile.get('object')=='orchard_tree' or (re.search(r'baum|bäume|streuobst',label) and re.search(r'schnitt|schneid',label)):
        if normalized_code in {'ORCH','PERM'}:topic='tree_management'
        elif normalized_code=='GRAS':return False
    if normalized_code not in LAND_TOPICS:
        return False
    if topic not in (LAND_TOPICS[normalized_code] | GENERAL_MANAGEMENT_TOPICS):
        return False
    if normalized_code == 'GRAS' and re.search(r'acker|zwischenfrucht|winterbegrün|getreide|blühfläch|dauerkultur|teich',label):
        # Conversion to grassland is explicitly about both source and target.
        if not re.search(r'acker.*grünland|umwandlung.*grünland',label):
            return False
    if normalized_code in {'ARAB','HORT','VINE','OPRM'} and re.search(r'dauergrünland|weidefläche|teich|fischbesatz',label):
        return False
    if normalized_code == 'INLW' and topic != 'pond_management' and not re.search(r'teich|fisch|karpfen|schleie',label):
        return False
    # Generic area/deadline facts are too weak to attach to a land category.
    if topic in {'area_geometry','quantitative_details','temporal_details','commitment'}:
        expected = {'GRAS':r'grünland|wiese|weide|altgras|mahd|schnitt', 'ARAB':r'acker|streifen|brache|saat|frucht',
                    'ORCH':r'baum|bäume|obst', 'PERM':r'dauerkultur|obst|baum|bäume', 'OPRM':r'hopfen|dauerkultur',
                    'HORT':r'gemüse|garten', 'VINE':r'wein|reb', 'INLW':r'teich|fisch', 'AGRI':r'landwirtschaft|betrieb'}[normalized_code]
        return bool(re.search(expected,label))
    return True


JRC_SUBJECT_PATTERNS = {
    'O1X': r'ökolog|öko.vorgaben',
    'P11': r'trichogramma|nützling|biologisch.*schädl|biologisch.*bekämpf',
    'P211': r'herbizid', 'P212': r'fungizid|bakterizid', 'P213':r'insektizid|akarizid',
    'P216':r'pflanzenschutz|wachstumsreg', 'P21X':r'pflanzenschutz|psm', 'P23':r'pflanzenschutz|herbizid|insektizid|fungizid|beikraut|unkraut|chemisch',
    'F11X':r'düng|\bdung(?:mittel|anfall)?\b|kalk(?:en|ung)|kalkdüng', 'F112':r'mineral.*düng|mineraldüng', 'F113':r'wirtschaftsdüng|organisch.*düng|festmist|gülle|jauche',
    'F116':r'gülle|jauche|flüssig.*düng', 'F21X':r'düng|gülle|schlepp|injekt|ausbring|ammoniak',
    'S1X':r'bodenbearbeit|boden bearbeiten|saatverfahren|mulchsaat|direktsaat|wendende|lockernde|pflüg|pflug',
    'S11':r'bodenbearbeit|boden bearbeiten|mulchsaat|direktsaat|wendende|lockernde|pflüg|pflug|saatverfahren',
    'S13':r'bodenbearbeit|boden bearbeiten|bearbeitung|umbruch|umgebroch',
    'S22':r'stoppel|ernterest|aufwuchs|stroh|ernten|ernte',
    'S23X':r'zwischenfrucht|winterbegrün|untersaat|begrünung|aussaat|aussäen|saatgut|saatmisch',
    'S232':r'zwischenfrucht|winterbegrün|untersaat|begrünung|aussaat|aussäen|saatgut|saatmisch',
    'R11':r'fruchtfolge|fruchtwechsel|nachfolg.*kultur|nachfolgende winterung|hauptfrucht',
    'R12X':r'kultur|anbauen|anbau|frucht|getreide|leguminos|luzerne|klee|mais',
    'R121':r'leguminos|klee|luzerne|eiweiß|stickstoffbind', 'R122':r'blüh.*kultur|wildpflanzen|kultur.*misch|klee|luzerne',
    'R13X':r'brache|brachleg|stillleg|pflege|mäh|mahd|mulch',
    'R14':r'hauptfrucht|fruchtfolge|kulturart|getreideanteil|leguminosenanteil|kultur.*anteil',
    'R18':r'anbauen|anbau|kultur|getreide|leguminos|klee|mais|weizen|kartoffel|zuckerrübe',
    'L1X':r'landschaftselement|hecke|baum|bäume|mauer|teich|gehölz|gehölze|streifen',
    'L112':r'hecke|gehölz|gehölze|sträuch', 'L125':r'gewässer|uferrand|grünstreifen|streifenbreite|breite.*streif',
    'L132':r'teich|fisch|karpfen|schleie|bespann|einstau|verland|sömmer|abfisch',
    'L172':r'mauer|stein', 'L21X':r'blüh|streifen|saat|ansäen|aussäen|brache|pflege|pflanzenmisch',
    'L211':r'blüh|streifen|saat|ansäen|aussäen|pflege|pflanzenmisch',
    'L222':r'erosion|grünstreifen|streifenbreite|breite.*streif',
    'L3X':r'agroforst|gehölzstreifen|baumstreifen', 'L41':r'streuobst|baum|bäume|obst|stamm|krone',
    'L42':r'wein|reb|terrass|mauer', 'L61':r'feldstück|schlaggröße|kleinstruktur|fläche.*teil',
    'G11':r'beweid|weidezeit|weidegang|hauptnutzung', 'G12':r'beweid|vorweide|weideverbot',
    'G132':r'besatz|beweidungsdichte|weidefläche', 'G141':r'behirt|hüte',
    'G21':r'mäh|mahd|(?<!durch)(?<!ab)schnitt|mähgut', 'G221':r'mäh|mahd|(?<!durch)(?<!ab)schnitt|hauptnutzung',
    'G223':r'mäh|mahd|(?<!durch)(?<!ab)schnitt|altgras|balken|messer', 'G23':r'brache|brachleg|nutzungsverzicht',
    'G27':r'acker.*grünland|grünland.*acker|acker.*umwand|umwandlung.*grünland|grünlanderneuer',
    'A8':r'viehbesatz|tierbesatz|besatzdichte|raufutterfresserbesatz|hauptfutterflächenanteil|tierbestand|tiere halten',
    'A11':r'silage|futter|fütter', 'Z14':r'ernte|ernten|aufwuchs|stoppel',
    'Z16':r'zeit|termin|mahd|mäh|schnitt|bewirtschaftungsruhe|bearbeitung',
    'Z18':r'wildtier|lerchen|wiesenbrüter|insekten|lebensraum|wildpflanzen|deckung',
    'Z21':r'alte.*kultur|selten.*kultur|kultur.*sorte|getreide.*sorte',
    'Z23':r'kennart|grünlandart|artenreich|grünland.*arten', 'W11':r'pflanzenschutz|psm|herbizid',
}


def jrc_fact_matches(code, fact, requirement):
    label = fact.get('subject', {}).get('label','').lower()
    topic = fact.get('subject', {}).get('normalized', {}).get('topic')
    if topic in {'legal_sanctions','funding_reductions','payments','funding_combinations','documentation','applications','eligibility','controls','legal_framework'}:
        return False
    if re.search(r'sanktion|rückforder|prämien|auszahl|zuwendung|zahlungs|vorlegen|beleg|melden|nachweis|kontroll',label):
        return False
    if code == 'G24':
        return label in {'nachsäen', 'nachsaat'}
    if code == 'G2X':
        return bool(re.search(r'weidepflege|grünlanderneuer|pflegeumbruch|grünland.*(?:umwand|umbrech)|^walzen$',label))
    pattern = JRC_SUBJECT_PATTERNS.get(code)
    if not pattern or not re.search(pattern,label):
        return False
    if code in {'P211','P212','P213','P216','P21X','W11','F11X','F112','F113','F116','R18'}:
        # A named no-input subclass is not supported by a positive permission to
        # apply it. The modality still concerns the original action and is kept.
        return fact.get('modality') in {'prohibition','condition','exception'} or fact.get('predicate_role') == 'prohibited_window'
    if code in {'G21','G221'} and re.search(r'problempflanz|problematisch.*art|neophyten|\bmulchen\b|(?:erziehungs|erhaltungs|verjüngungs)schnitt',label):
        return False
    if code == 'G21':
        return fact.get('modality') in {'obligation','condition','permission'}
    if code == 'G11':
        return fact.get('modality') in {'obligation','condition','permission'}
    return True


# These exact permission clauses were individually checked while creating V8.
REVIEWED_PATTERN_ACTIONS = {'fact-cec42bd6e48faaf7', 'fact-c33d63f58f9268fc'}
EXCLUDED_FACTS = {
    'fact-1ab87783f381613c': 'Der Beleg erlaubt das Schließen von Schlitzen nach der Injektion, nicht pauschal die Wirtschaftsdüngerausbringung.',
    'fact-e581647f7d494dd6': 'Ein schon bestehendes Ausbringungsverbot ist Voraussetzung einer FNN-Kennzeichnung; der Beleg setzt kein neues Ausbringungsverbot.',
}


def fact_indexable(fact, requirement, *, reviewed_fact_ids=frozenset()):
    if fact.get('id') in EXCLUDED_FACTS:
        return False, EXCLUDED_FACTS[fact['id']]
    reviewed=requirement.get('review',{}).get('status') in {'reviewed_structured','reviewed_ambiguous'}
    if fact.get('kind')=='action' and fact.get('extraction',{}).get('method')=='pattern' and not reviewed and fact.get('id') not in REVIEWED_PATTERN_ACTIONS and fact.get('id') not in reviewed_fact_ids:
        return False, 'Ungeprüfter älterer Pattern-Aktionsfakt: keine neue Modalitätsbehauptung ohne konkrete Einzelprüfung des Tätigkeitsbezugs.'
    return True, ''


def classification_evidence(measure, scheme, class_id):
    for item in measure.get('classifications', []):
        if item.get('scheme') == scheme and class_id in item.get('class_ids', []):
            for entry in item.get('evidence_by_class', []):
                if entry.get('class_id') == class_id:
                    return entry.get('source_refs', [])
            return item.get('source_refs', [])
    return []


def csp_classification(measure, reqs, scopes, annotations, *, species_resolver=fact_species,
                       reviewed_fact_ids=frozenset(), csp_additions=None):
    """Conservative category crosswalk; source-list aliases are not rules."""
    by_code = collections.defaultdict(set); species_by_code = collections.defaultdict(set)
    reasons = collections.defaultdict(set)
    existing = [c for c in measure.get('classifications', []) if c.get('scheme') == 'capri']
    capri_codes = {cid.rsplit(':',1)[-1]: cid for c in existing for cid in c.get('class_ids', [])}
    def add(code, refs, reason, species=()):
        refs = [a for a in refs if a in annotations and not annotations[a].get('historical_only')]
        if refs:
            by_code[code].update(refs); reasons[code].add(reason); species_by_code[code].update(species)
    for old, code in {'ARAB':'ARAB','CERE':'ARAB','GRAS':'GRAS','VINE':'VINE','HOPS':'OPRM','SHEP':'SHGT','GOAT':'SHGT','BUFF':'OCAT','EUQI':'OANI'}.items():
        if old in capri_codes:
            species = {'SHEP':['sheep'],'GOAT':['goat'],'BUFF':['water_buffalo'],'EUQI':[]} .get(old,[])
            if old=='EUQI':
                species=[v for v in species_from_text(measure.get('title','')) if v in {'horse','donkey'}]
            add(code, classification_evidence(measure,'capri',capri_codes[old]),
                'Belegter Anwendungsbereich der vorhandenen CAPRI-Zuordnung, in die JRC-CSP-Kategorie übertragen.',species)
    title = measure.get('title','')
    title_refs = measure.get('title_source_refs',[])
    if re.search(r'streuobst|obstbestände|obstplantage',title,re.I):
        add('ORCH',title_refs,'Der Maßnahmentitel benennt ausdrücklich Streuobst oder Obstbestände.')
    # Animal source fields are evidence pointers, but not every mention is a
    # positive animal category (for example, an angling prohibition or bees).
    for rid in measure.get('requirement_ids', []):
        req = reqs[rid]
        if not active(req) or scopes.get((measure['id'],rid)) not in {'direct','parent'}:
            continue
        for fact in req.get('structured',{}).get('facts',[]):
            if not fact_applies(fact,measure) or not fact_indexable(fact,req,reviewed_fact_ids=reviewed_fact_ids)[0] or fact.get('modality') not in {'obligation','permission','definition'}:
                continue
            topic = fact.get('subject',{}).get('normalized',{}).get('topic')
            if topic not in {'livestock_husbandry','grazing','pond_management'}:
                continue
            species = set(species_resolver(fact,req))
            for code, allowed in CSP_SPECIES.items():
                found = species & allowed
                if found:
                    add(code, fact.get('evidence',{}).get('source_refs',[]) or req.get('source_refs',[]),
                        'Konkrete Tierart in einer maßnahmenbezogenen Haltungs-, Besatz- oder Nutzungsvorgabe.',found)
    # Explicit payment variants identify land use without importing broad
    # applicant eligibility lists into every measure in a programme.
    for payment in measure.get('payments',[]):
        label = payment.get('label','')
        for code, pattern in [('ARAB',r'acker'),('GRAS',r'grünland'),('HORT',r'gemüse|gärtner|gartenbau'),('VINE',r'wein|reb'),('ORCH',r'obst')]:
            if re.search(pattern,label,re.I):
                add(code,payment.get('source_refs',[]),'Die Fördervariante benennt diese konkrete Flächennutzung.')
    # Optional, individually reviewed category evidence supplied by a later
    # migration. These are applicability assignments, not activity obligations.
    for entry in (csp_additions or {}).get(measure['id'], []):
        code = entry['code']
        if code not in CSP_CODES:
            raise ValueError('Unknown reviewed JRC-CSP addition: '+str(code))
        species = [{'buffalo':'water_buffalo','camel':'camelid'}.get(v,v)
                   for v in entry.get('species', [])]
        if any(v not in SPECIES_LABELS for v in species):
            raise ValueError('Unknown species in reviewed JRC-CSP addition: '+str(code))
        if species and any(v not in CSP_SPECIES.get(code, set()) for v in species):
            raise ValueError('Species outside reviewed JRC-CSP category: '+str(code))
        add(code, entry.get('source_refs', []), entry['reason'], species)
    class_ids = ['jrc-csp:'+c for c in sorted(by_code)]
    unresolved = []
    if 'CATT' in capri_codes and not ({'DCOW','OCAT'} & set(by_code)):
        unresolved.append('Rinder sind belegt; eine Unterscheidung zwischen Milchkühen und anderen Rindern ist nicht belegt.')
    if 'PERM' in capri_codes and not ({'ORCH','VINE','OLIV','OPRM'} & set(by_code)):
        unresolved.append('Dauerkulturen sind belegt, ihre konkrete JRC-CSP-Untergruppe ist nicht eindeutig benannt.')
    if 'INLW' in capri_codes and 'OANI' not in by_code:
        unresolved.append('Eine Teichfläche allein begründet keine positive Zuordnung zu einer Tierkategorie.')
    if 'ANIT' in capri_codes and not (set(CSP_SPECIES)&set(by_code)):
        unresolved.append('Die Tiergruppe ist nicht hinreichend konkret belegt.')
    rationale = ('Vorschlag aus ausdrücklich belegten Flächen- oder Tierkategorien. ' if class_ids else 'Noch keine hinreichend konkrete Kategorie aus den vorhandenen Belegen ableitbar. ')
    rationale += 'Breite Suchaliasnamen der importierten Liste, GV/RGV und allgemeine Antragsteller- oder Sanktionslisten werden nicht als Zuordnungsregeln verwendet.'
    if unresolved:
        rationale += ' ' + ' '.join(unresolved)
    classification = {
        'scheme':'jrc_csp','class_ids':class_ids,'status':'proposed' if class_ids else 'unresolved',
        'rationale':rationale,
        'source_refs':sorted({r for refs in by_code.values() for r in refs}) if class_ids else list(title_refs),
        'evidence_by_class':[{'class_id':'jrc-csp:'+code,'source_refs':sorted(by_code[code]),'evidence_selection':'explicit_category_source','rationale':' '.join(sorted(reasons[code]))} for code in sorted(by_code)],
        'taxonomy_url':CSP_URL,'taxonomy_version':CSP_VERSION,'method':METHOD,
        'scope':'Belegte Flächen- und Tierkategorien; keine Behauptung eines tatsächlichen Tierbestands oder einer verpflichtenden Tätigkeit.',
    }
    if unresolved:
        classification['unresolved_details'] = unresolved
    return classification, species_by_code


def build_extensions(root=ROOT, source_path=None, *, expected_requirements_sha256=REQUIREMENTS_V7_SHA256,
                     species_resolver=fact_species, reviewed_fact_ids=frozenset(), csp_additions=None,
                     fact_terms_builder=fact_terms, jrc_matcher=jrc_fact_matches,
                     facet_fact_resolver=related_facts, category_matcher=category_fact_matches):
    root = Path(root); base=root/'data'
    req_bytes=(base/'requirements.json').read_bytes()
    requirements_sha256=hashlib.sha256(req_bytes).hexdigest()
    if requirements_sha256 != expected_requirements_sha256:
        if expected_requirements_sha256 == REQUIREMENTS_V7_SHA256:
            raise ValueError('V7 requirements changed: refusing to regenerate a source-frozen classification migration')
        raise ValueError('Requirements differ from the explicitly reviewed SHA256: refusing classification generation')
    reviewed_fact_ids=frozenset(reviewed_fact_ids)
    req_list=load(base/'requirements.json'); reqs={r['id']:r for r in req_list}
    vocabulary=original_vocabulary(load(base/'vocabularies.json'))
    measures=[original_measure(load(p)) for p in sorted((base/'measures').glob('*.json'))]
    anns={a['id']:a for a in load(base/'annotations.json')}
    scopes={(mid,a['requirement_id']):a['scope'] for a in load(base/'requirement_applicability.json')['assignments'] if active(a) for mid in a.get('measure_ids',[])}
    source_path=Path(source_path) if source_path else root/'docs/sources/jrc_csp.json'
    source=load(source_path)
    source_bytes=source_path.read_bytes()
    rows=[]
    for group, codes in source['capri_codes'].items():
        for code, entry in codes.items():
            rows.append({'id':'jrc-csp:'+code,'code':code,'label':entry['dt'],'original_label':entry['en'],
                         'group':group,'url':CSP_URL,'taxonomy_version':CSP_VERSION,
                         'source_key':group+'.'+code,'aliases':entry.get('dt_alias',[]),'source_actions':entry.get('dt_handlung',[])})
    if {r['code'] for r in rows} != CSP_CODES or len(rows)!=14:
        raise ValueError('Unexpected JRC-CSP source list')
    vocabulary['jrc_csp']=rows
    vocabulary['jrc_csp_metadata']={**source['_metadata'],'source_file':'docs/sources/jrc_csp.json','source_sha256':hashlib.sha256(source_bytes).hexdigest(),
                                  'alias_policy':'Originale Suchaliasnamen; keine automatischen fachlichen Zuordnungsregeln.'}
    for code,label,original,page in [('G2X','Grünlandbewirtschaftung','Grassland management',46),('G24','Grünlandnachsaat','Reseeding',48)]:
        vocabulary['jrc'].append({'id':'jrc:'+code,'code':code,'label':label,'original_label':original,'url':JRC_URL,
                                  'taxonomy_version':'JRC133862, 2024 — A classification scheme based on farming practices','definition_pdf_page':page})
    assertions={}
    skipped_facts={}
    def add(scheme,class_id,measure,requirement=None,fact=None,terms=None,refs=None,rationale=None):
        rid=requirement['id'] if requirement else None; fid=fact['id'] if fact else None
        facets=facet_fact_resolver(requirement,fid) if fact else []
        facets=[id_ for id_ in facets if fact_applies(next(f for f in requirement['structured']['facts'] if f['id']==id_),measure)]
        # Roles stay on source facts. Terms add retrieval concepts, never claims.
        terms=terms if terms is not None else fact_terms_builder(fact,requirement,vocabulary,species_resolver=species_resolver) if fact else {}
        allowed_species=(CSP_SPECIES if scheme=='jrc_csp' else CAPRI_SPECIES if scheme=='capri' else {}).get(class_id.rsplit(':',1)[-1])
        if allowed_species is not None and terms.get('species'):
            terms=copy.deepcopy(terms)
            terms['species']=[t for t in terms['species'] if t['id'].split(':',1)[-1] in allowed_species]
            if not terms['species']:terms.pop('species')
        context=rule_context(requirement,fid) if fact else []
        key=digest([scheme,class_id,rid,fid,facets,terms,context])
        if key not in assertions:
            item={'id':'cla-'+key[:16],'scheme':scheme,'class_id':class_id,
                  'relation':'practice_reference' if scheme=='jrc' else 'category_assignment',
                  'measure_ids':[],'facet_fact_ids':facets,'status':'proposed','source_refs':[],
                  'rule_context':context}
            if rid:item['requirement_id']=rid
            if fid:item['fact_id']=fid
            if terms:item['facet_terms']=terms
            if rationale:item['rationale']=rationale
            assertions[key]=item
        item=assertions[key]
        item['measure_ids'].append(measure['id'])
        evidence=[] if fact else list(refs or [])
        if fact:
            evidence += fact.get('evidence',{}).get('source_refs',[]) or requirement.get('source_refs',[])
            for linked in requirement.get('structured',{}).get('facts',[]):
                if linked['id'] in facets:
                    evidence += linked.get('evidence',{}).get('source_refs',[])
        item['source_refs'] += [a for a in evidence if a in anns and not anns[a].get('historical_only')]
    for measure in measures:
        csp,species=csp_classification(measure,reqs,scopes,anns,species_resolver=species_resolver,
                                       reviewed_fact_ids=reviewed_fact_ids,csp_additions=csp_additions)
        measure['classifications'].append(csp)
        for code, values in species.items():
            if values:
                class_id='jrc-csp:'+code
                add('jrc_csp',class_id,measure,terms={'species':[term('species',v,SPECIES_LABELS[v]) for v in sorted(values)]},
                    refs=classification_evidence(measure,'jrc_csp',class_id),
                    rationale='Tierart als Anwendungsbereich; ohne Mengen- oder Tätigkeitspflicht aus einer bloßen Nennung abzuleiten.')
        classes=[(c['scheme'],cid) for c in measure['classifications'] for cid in c.get('class_ids',[])]
        has_grass=any(cid in {'capri:landuse_aggregate:GRAS','jrc-csp:GRAS'} for _,cid in classes)
        for rid in measure.get('requirement_ids',[]):
            req=reqs[rid]
            if not active(req) or scopes.get((measure['id'],rid)) not in {'direct','parent'}:
                continue
            for fact in req.get('structured',{}).get('facts',[]):
                if not fact_applies(fact,measure):
                    continue
                indexable,reason=fact_indexable(fact,req,reviewed_fact_ids=reviewed_fact_ids)
                if not indexable:
                    skipped_facts[fact['id']]={'requirement_id':rid,'fact_id':fact['id'],'reason':reason,'source_refs':fact.get('evidence',{}).get('source_refs',[])}
                    continue
                for scheme,cid in classes:
                    code=cid.rsplit(':',1)[-1]
                    matches=jrc_matcher(code,fact,req) if scheme=='jrc' else category_matcher(code,fact,req,scheme,species_resolver=species_resolver)
                    if matches:
                        add(scheme,cid,measure,req,fact,refs=classification_evidence(measure,scheme,cid),
                            rationale='Fachlich passender Einzelfakt im ausdrücklich direkten oder unmittelbaren Eltern-Kontext der Maßnahme; die ursprüngliche Modalität bleibt erhalten.')
                if has_grass:
                    for code in ('G24','G2X'):
                        if jrc_matcher(code,fact,req):
                            add('jrc','jrc:'+code,measure,req,fact,refs=classification_evidence(measure,'jrc_csp','jrc-csp:GRAS'),
                                rationale='Bezug auf die offizielle JRC-Grünlandpraxis; auch ein Verbot oder eine Erlaubnis ist ein Praxisbezug und keine positive Hauptklassifikation.')
    items=sorted(assertions.values(),key=lambda a:(a['scheme'],a['class_id'],a.get('requirement_id',''),a.get('fact_id',''),a['id']))
    for item in items:
        item['measure_ids']=sorted(set(item['measure_ids']));item['source_refs']=sorted(set(item['source_refs']))
        if not item['source_refs']:
            raise ValueError('Assertion has no active source evidence: '+item['id'])
    model={'schema_version':'1.0.0','method':METHOD,
           'scope_note':'Quellengebundene Auflagenbezüge ergänzen die Hauptklassifikationen. Die Codes und ursprünglichen Fakten werden nicht umgedeutet; Modalität und Logik ergeben sich aus dem referenzierten Fakt und Regelkontext.',
           'assertions':items}
    report={'method':METHOD,'requirements_sha256':requirements_sha256,'source_list_sha256':hashlib.sha256(source_bytes).hexdigest(),
            'requirements_unchanged':True,'existing_classifications_unchanged':True,'original_capri_jrc_vocabulary_unchanged':True,
            'source_list_codes':len(rows),'assertions':len(items),'by_scheme':dict(collections.Counter(x['scheme'] for x in items)),
            'fact_bound_assertions':sum('fact_id' in x for x in items),
            'measure_assertion_links':sum(len(x['measure_ids']) for x in items),
            'csp_assigned_measures':sum(bool(m['classifications'][-1]['class_ids']) for m in measures),
            'csp_unresolved_measures':sum(not m['classifications'][-1]['class_ids'] for m in measures),
            'csp_measure_counts':dict(collections.Counter(cid.rsplit(':',1)[-1] for m in measures for cid in m['classifications'][-1]['class_ids'])),
            'jrc_new_code_counts':{code:{'assertions':sum(x['class_id']=='jrc:'+code for x in items),'measures':len({mid for x in items if x['class_id']=='jrc:'+code for mid in x['measure_ids']})} for code in ('G24','G2X')},
            'facet_term_counts':{k:len({t['id'] for x in items for t in x.get('facet_terms',{}).get(k,[])}) for k in ('action','method','species','object','exception')},
            'skipped_action_fact_count':len(skipped_facts),'skipped_action_facts':list(sorted(skipped_facts.values(),key=lambda v:v['fact_id'])),
            'limitations':['Keine Neuprüfung oder Veränderung von Auflagentexten, Mengen, Zeitgrenzen, Original-PDFs oder historischen Revisionen.',
                           'Ungeprüfte ältere Pattern-Aktionsfakten erhalten ohne konkrete Einzelprüfung keine neue facettierte Klassifikationsaussage.',
                           'Gemeinsame Antragsteller-, Sanktions- und Baseline-Texte werden nicht als maßnahmenspezifische Praxis verwendet.',
                           'Die vorliegenden Walzen-Fakten betreffen Acker-Zwischenfrüchte oder Leguminosen und werden nicht als Grünland-Walzen eingeordnet.',
                           'Keine belegte Geflügelhaltung im Bestand; Geflügelmist und GV/RGV begründen keine Geflügelklasse.',
                           'Generische Rinder werden nicht ohne weitere Belege auf Milchkühe oder sonstige Rinder aufgeteilt.']}
    return vocabulary,measures,model,report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True);group.add_argument('--apply',action='store_true');group.add_argument('--check',action='store_true')
    parser.add_argument('--source',type=Path,help='Original attached jrc_csp.json; retained unchanged under docs/sources')
    parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args();root=args.root.resolve()
    vocabulary,measures,model,report=build_extensions(root,args.source)
    baseline_path=root/'docs/audit_v8/classification_baseline_v7.json'
    baseline={'requirements_sha256':REQUIREMENTS_V7_SHA256,
              'measure_core':{m['id']:digest(original_measure(m)) for m in measures},
              'vocabulary_core':digest(original_vocabulary(vocabulary)),
              'unchanged_file_sha256':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in ['data/requirements.json','data/annotations.json','data/requirement_applicability.json','data/relations.json','data/documents.json']}}
    if baseline_path.exists() and load(baseline_path)!=baseline:
        raise ValueError('Frozen V7 baseline differs; refusing to overwrite classification provenance')
    if args.check:
        if load(root/'data/classification_assertions.json')!=model:
            raise ValueError('Classification assertion index differs from deterministic generation')
        if load(root/'data/vocabularies.json')!=vocabulary:
            raise ValueError('Classification vocabulary differs from deterministic generation')
        for m in measures:
            if load(root/'data/measures'/f"{m['id']}.json")!=m:
                raise ValueError('JRC-CSP measure classification differs: '+m['id'])
        if not baseline_path.exists():
            raise ValueError('V7 baseline manifest missing')
    else:
        write(baseline_path,baseline)
        if args.source:
            target=root/'docs/sources/jrc_csp.json';target.parent.mkdir(parents=True,exist_ok=True)
            if args.source.resolve()!=target.resolve():
                shutil.copyfile(args.source,target)
        write(root/'data/vocabularies.json',vocabulary)
        for m in measures:write(root/'data/measures'/f"{m['id']}.json",m)
        write(root/'data/classification_assertions.json',model)
        write(root/'docs/audit_v8/classification_enrichment.json',report)
    print(json.dumps({'mode':'check' if args.check else 'apply',**report},ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
