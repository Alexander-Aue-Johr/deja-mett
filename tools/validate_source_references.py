"""Check all authored PDF references, including nested facts and exceptions."""


def reachable_annotations(data):
    """Reach current evidence and its parent chains, ignoring reverse caches."""
    annotations = {a['id']: a for a in data.get('annotations', [])}
    identifiers = set(annotations)

    def find(value):
        if isinstance(value, dict):
            found = set()
            for key, child in value.items():
                if key.endswith('source_refs'):
                    bundles = child.values() if key == 'animal_source_refs' and isinstance(child, dict) else [child]
                    for refs in bundles:
                        if isinstance(refs, list):
                            found.update(ref for ref in refs if isinstance(ref, str) and ref in identifiers)
                elif key in {'source_annotation_id', 'original_annotation_id'}:
                    if isinstance(child, str) and child in identifiers:
                        found.add(child)
                elif key != 'owners':
                    found.update(find(child))
            return found
        if isinstance(value, list):
            return set().union(*(find(child) for child in value))
        return set()

    reached = find({key: value for key, value in data.items() if key != 'annotations'})
    pending = list(reached)
    while pending:
        identifier = pending.pop()
        for parent in find(annotations[identifier]) - reached:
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
                child_path = path + '/' + str(key)
                if key.endswith('source_refs'):
                    references(child, child_path, allow_map=key == 'animal_source_refs')
                elif key in {'source_annotation_id', 'original_annotation_id'}:
                    if not isinstance(child, str) or child not in annotations:
                        errors.append(child_path + ': unknown PDF annotation ' + str(child))
                else:
                    walk(child, child_path)
        elif isinstance(value, list):
            for i, child in enumerate(value):
                walk(child, path + '/' + str(i))

    walk(data, 'catalogue')
    return errors
