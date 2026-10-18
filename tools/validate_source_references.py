"""Check all authored PDF references, including nested facts and exceptions."""


def validate_source_references(data):
    annotations = {a['id'] for a in data.get('annotations', [])}
    errors = []

    def references(value, path):
        # Animal-specific evidence is a map of animal ID -> annotation IDs.
        if isinstance(value, dict):
            for key, child in value.items():
                references(child, path + '/' + str(key))
        elif isinstance(value, list):
            for i, ref in enumerate(value):
                if not isinstance(ref, str) or ref not in annotations:
                    errors.append(path + '/' + str(i) + ': unknown PDF annotation ' + str(ref))
        else:
            errors.append(path + ': PDF references must be an array or an evidence map')

    def walk(value, path):
        if isinstance(value, dict):
            for key, child in value.items():
                child_path = path + '/' + str(key)
                if key.endswith('source_refs'):
                    references(child, child_path)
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
