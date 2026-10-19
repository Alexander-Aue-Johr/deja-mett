"""Check all authored PDF references, including nested facts and exceptions."""


def _taxonomy_definition_evidence(path, key):
    """Taxonomy definition graphs have their own sources, not measure evidence.

    Scope this exception to the exact authored schema path. A measure or fact
    with a nested field named ``graph``/``taxonomies`` must still be validated.
    The graph validator checks these four collections' source refs and IDs.
    Explicit PDF-annotation fields elsewhere in the graph remain PDF refs.
    """
    return (key == 'source_refs' and len(path) == 6
            and path[:2] == ('taxonomies', 'schemes')
            and path[2] in {'capri', 'eurostat_animals'} and path[3] == 'graph'
            and path[4] in {'relations', 'mappings', 'notes', 'unresolved'}
            and isinstance(path[5], int))


def reachable_annotations(data):
    """Reach current evidence and its parent chains, ignoring reverse caches."""
    annotations = {a['id']: a for a in data.get('annotations', [])}
    identifiers = set(annotations)

    def find(value, path=()):
        if isinstance(value, dict):
            found = set()
            for key, child in value.items():
                if _taxonomy_definition_evidence(path, key):
                    continue
                if key.endswith('source_refs'):
                    bundles = child.values() if key == 'animal_source_refs' and isinstance(child, dict) else [child]
                    for refs in bundles:
                        if isinstance(refs, list):
                            found.update(ref for ref in refs if isinstance(ref, str) and ref in identifiers)
                elif key in {'source_annotation_id', 'original_annotation_id'}:
                    if isinstance(child, str) and child in identifiers:
                        found.add(child)
                elif key != 'owners':
                    found.update(find(child, path + (key,)))
            return found
        if isinstance(value, list):
            return set().union(*(find(child, path + (i,)) for i, child in enumerate(value)))
        return set()

    reached = find({key: value for key, value in data.items() if key != 'annotations'})
    pending = list(reached)
    while pending:
        identifier = pending.pop()
        for parent in find(annotations[identifier], ('annotations', identifier)) - reached:
            reached.add(parent)
            pending.append(parent)
    return reached


def validate_annotation_reachability(data):
    reachable = reachable_annotations(data)
    return [a['id'] + ': annotation has no current source reference'
            for a in data.get('annotations', []) if a['id'] not in reachable]


def validate_source_references(data):
    annotations = {a['id'] for a in data.get('annotations', [])}
    errors = []

    def references(value, path, allow_map=False):
        # Animal-specific evidence is a map of animal ID -> annotation IDs.
        if allow_map and isinstance(value, dict):
            for key, child in value.items():
                references(child, path + '/' + str(key))
        elif isinstance(value, list):
            for i, ref in enumerate(value):
                if not isinstance(ref, str) or ref not in annotations:
                    errors.append(path + '/' + str(i) + ': unknown PDF annotation ' + str(ref))
        else:
            errors.append(path + ': PDF references must be an array' + (' or an animal evidence map' if allow_map else ''))

    def walk(value, path):
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = path + (key,)
                label = 'catalogue/' + '/'.join(map(str, child_path))
                if _taxonomy_definition_evidence(path, key):
                    continue
                if key.endswith('source_refs'):
                    references(child, label, allow_map=key == 'animal_source_refs')
                elif key in {'source_annotation_id', 'original_annotation_id'}:
                    if not isinstance(child, str) or child not in annotations:
                        errors.append(label + ': unknown PDF annotation ' + str(child))
                else:
                    walk(child, child_path)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                walk(child, path + (i,))

    walk(data, ())
    return errors
