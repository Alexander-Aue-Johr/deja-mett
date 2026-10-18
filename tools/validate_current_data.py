"""Keep editorial snapshots in Git while preserving historical funding editions.

This checks named storage fields, not dates, source-document editions, review
metadata or words such as "historical" in an agricultural requirement.
"""


def validate_current_data(data):
    errors = []

    def reject(record, keys, path):
        if not isinstance(record, dict):
            return
        for key in keys:
            if key in record:
                errors.append(path + '/' + key + ': editorial snapshots belong in Git')

    for index, annotation in enumerate(data.get('annotations', [])):
        reject(annotation, {'historical_only', 'historical_owners', 'original_boxes',
                            'geometry_refinement', 'superseded_in', 'retirement_reason'},
               'annotations/' + str(index))
    for index, requirement in enumerate(data.get('requirements', [])):
        path = 'requirements/' + str(index)
        reject(requirement, {'source_revisions', 'source_fragments', 'merged_requirement_ids',
                             'derived_from_requirement_id', 'superseded_in'}, path)
        reject(requirement.get('structured'), {'fact_history', 'reconciled_prior_facts'}, path + '/structured')
        if requirement.get('lifecycle', {}).get('status') == 'superseded':
            errors.append(path + ': superseded editorial record belongs in Git')
    for name in ('groups', 'assignments'):
        for index, record in enumerate(data.get('requirement_applicability', {}).get(name, [])):
            path = 'requirement_applicability/' + name + '/' + str(index)
            reject(record, {'source_revisions'}, path)
            if record.get('lifecycle', {}).get('status') == 'superseded':
                errors.append(path + ': superseded editorial record belongs in Git')
    for index, measure in enumerate(data.get('measures', [])):
        reject(measure, {'payment_revisions'}, 'measures/' + str(index))
    for index, document in enumerate(data.get('documents', [])):
        reject(document, {'audit_history'}, 'documents/' + str(index))
    return errors
