"""Shared classification applicability, rule context and typed retrieval terms."""




import hashlib




import re

try:
    from .subject_vocabulary import ACTIONS as ACTION_LABELS
except ImportError:
    from subject_vocabulary import ACTIONS as ACTION_LABELS


def fact_applies(fact, measure):
    full = str(measure.get('code', ''))
    codes = re.findall(r'[A-Za-z]*\d+[A-Za-z]?', full) or ([full] if full else [])
    model = fact.get('applies_to') or {}
    include, exclude = model.get('measure_ids', []), model.get('excluded_measure_ids', [])
    if (include and measure.get('id') not in include) or measure.get('id') in exclude:
        return False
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
    subject_vocabulary = vocabulary.get('subject_model', {})
    actions = {row['id']: row['label'] for row in subject_vocabulary.get('actions', [])} or ACTION_LABELS
    action = profile.get('action')
    if action not in actions:
        action = None
    # Legacy inputs may lack the common roles. V2's authored decomposition is
    # authoritative: a regex must not turn an intentionally partial statement
    # into another independently maintained meaning.
    if profile.get('version') != '2':
        for key, pattern in ACTION_PATTERNS:
            if re.search(pattern, label, re.I):
                action = key; break
    if action:
        result['action'] = [term('action', action, actions.get(action, ACTION_LABELS.get(action, action)))]
    objects = {row['id']: row['label'] for row in vocabulary.get('subject_model', {}).get('objects', [])}
    if profile.get('object') in objects:
        result['object'] = [term('object', profile['object'], objects[profile['object']])]
    species = species_resolver(fact, requirement)
    if species:
        result['species'] = [term('species', key, SPECIES_LABELS[key]) for key in species]
    methods = []
    for role, group in (('material', 'materials'), ('method', 'methods')):
        labels = {row['id']: row['label'] for row in subject_vocabulary.get(group, [])}
        if profile.get(role) in labels:
            result[role] = [term(role, profile[role], labels[profile[role]])]
    explicit = fact.get('action', {}).get('method') or fact.get('method')
    if profile.get('version') != '2' and isinstance(explicit, str) and explicit and not re.fullmatch(r'(?:Artenliste (?:der )?)?Anlage \d+[A-Za-z]?',explicit,re.I):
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
        if profile.get('version') != '2' and re.search(pattern, label, re.I):
            methods.append(term('method', key, title))
    if methods:
        result['method'] = list({v['id']: v for v in methods}.values())
    exceptions = []
    for ex in fact.get('exceptions', []):
        concept = ex.get('concept', {})
        role, concept_id = concept.get('role'), concept.get('id')
        if role in ('action', 'material', 'method') and concept_id:
            group = {'action': 'actions', 'material': 'materials', 'method': 'methods'}[role]
            labels = {row['id']: row['label'] for row in subject_vocabulary.get(group, [])}
            key = concept_id if role == 'action' else role + ':' + concept_id
            exceptions.append(term('exception', key, labels.get(concept_id, ex['label'])))
    if profile.get('version') != '2':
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
               'OCAT': {'suckler_cow'},
               'PIGS': {'pig'},'HENS': {'laying_hen'},'OPOU': {'broiler','turkey','goose','duck','ostrich'}}
# OANI is an original rest category, not an inferred synonym of each species
# outside this table. Its source boundary has to be reviewed separately. A
# water buffalo is likewise not evidence of the non-dairy use of OCAT.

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
        # A grazing/stocking topic has no implicit animal species. Only the
        # explicitly broad CAPRI total can remain broad; never turn RGV or
        # "Raufutterfresser" into sheep, goats, cattle or a CSP species group.
        return scheme == 'capri' and code == 'ANIT' and topic in {'grazing','livestock_husbandry'} and not re.search('futter.*frucht|ackerfutter|hauptfrucht',label)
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
