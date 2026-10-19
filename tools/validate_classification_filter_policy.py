"""Fail closed for a missing or inconsistent V10 classification filter policy."""


def validate_classification_filter_policy(data):
    policy = data.get('classification_filter_policy')
    major = str(data.get('release_version', '0')).split('.')[0]
    required = major.isdigit() and int(major) >= 10
    if policy is None:
        return ['classification_filter_policy: V10 requires the reviewed category policy'] if required else []
    if not isinstance(policy, dict):
        return ['classification_filter_policy must be an object']
    errors = []
    def require(ok, message):
        if not ok: errors.append('classification_filter_policy: ' + message)
    require(policy.get('schema_version') == '1.0.0', 'unsupported version')
    require(type(policy.get('minimum_category_results')) is int and policy['minimum_category_results'] >= 1, 'positive result threshold required')
    known = {(scheme, row['id']) for scheme in ('capri', 'jrc', 'jrc_csp') for row in data.get('vocabularies', {}).get(scheme, [])}
    rows = policy.get('categories', [])
    if not isinstance(rows, list):return errors+['classification_filter_policy: categories must be an array']
    keys = [(row.get('scheme'), row.get('class_id')) for row in rows if isinstance(row, dict)]
    require(len(keys) == len(rows) and len(set(keys)) == len(keys) and set(keys) == known, 'each actual category needs one explicit relevance decision')
    allowed = {'modality','action','method','species','object','temporal','quantity','frequency','exception','logic','material','practice'}
    for row in rows:
        if not isinstance(row, dict):continue
        status=row.get('review_status')
        require(bool(row.get('reason')) and status in ['reviewed_category_relevance','no_facets_unreviewed_taxonomy'], 'documented relevance review missing')
        if status=='no_facets_unreviewed_taxonomy':
            require(not row.get('facets'), 'unreviewed taxonomy entry must not create unreviewed facets')
        facets = row.get('facets', [])
        require(isinstance(facets, list), str(row.get('class_id')) + ': facets must be a list')
        used = set()
        for facet in facets if isinstance(facets,list) else []:
            if not isinstance(facet, dict):require(False, 'invalid facet specification');continue
            key = facet.get('key')
            require(key in allowed and key not in used and bool(facet.get('reason')), 'unknown, duplicate or unexplained facet');used.add(key)
            if 'allow_values' in facet:
                require(isinstance(facet['allow_values'],list) and all(isinstance(value,str) for value in facet['allow_values']), 'allow_values must be an explicit string list')
    hierarchy = policy.get('hierarchy', {}).get('jrc', {})
    require(hierarchy.get('default_mode') == 'descendants', 'JRC descendants must be included by default')
    nodes = hierarchy.get('nodes', [])
    if not isinstance(nodes, list):return errors+['classification_filter_policy: hierarchy nodes must be an array']
    by_id = {node.get('id'): node for node in nodes if isinstance(node,dict)}
    require(len(by_id)==len(nodes) and None not in by_id, 'hierarchy IDs must be unique')
    for identifier, node in by_id.items():
        require(bool(node.get('source_pages')), str(identifier)+': official table page required')
        parent = node.get('parent')
        require(parent is None or parent in by_id, str(identifier)+': parent missing')
        if parent in by_id:
            require(by_id[parent].get('tier',0) < node.get('tier',0), str(identifier)+': invalid tier direction')
        seen = {identifier};current = parent
        while current in by_id:
            if current in seen:
                require(False, str(identifier)+': cyclic hierarchy');break
            seen.add(current);current = by_id[current].get('parent')
        require(node.get('selectable') == (('jrc',identifier) in known), str(identifier)+': hierarchy may not create new selectable codes')
    require({identifier for scheme,identifier in known if scheme=='jrc'} <= set(by_id), 'JRC vocabulary node missing')
    animal = policy.get('animal')
    if data.get('vocabularies', {}).get('eurostat_animals'):
        require(isinstance(animal, dict), 'animal search policy missing')
    if isinstance(animal, dict):
        require(animal.get('model_version') == '1.0.0', 'animal search policy version unsupported')
        require(animal.get('descendants_relation_types') == ['subclass_of'], 'animal hierarchy must not convert aggregates into subclasses')
        require(animal.get('counts') == 'unique_measure_ids', 'animal counts must count unique measures')
        require(animal.get('show_only_discriminating_facets') is True, 'animal facets need distinct source values')
        require(animal.get('unmapped_search_token') == '@unmapped', 'unmapped search token differs from UI contract')
        require(animal.get('views', {}).get('other', {}).get('complement_of') == 'husbandry', 'other animal references must be derived')
        require(animal.get('views', {}).get('all', {}).get('include_all_roles') is True, 'all animal mentions must include every role')
        require(set(animal.get('views', {}).get('husbandry', {}).get('roles', [])) ==
                {'husbandry','management','stocking_requirement','payment_variant'}, 'animal practice role policy differs')
    return errors
