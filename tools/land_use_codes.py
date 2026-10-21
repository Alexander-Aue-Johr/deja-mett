"""Exact, statement-bound NC values, including separated table columns.

The authored category already identifies the NC column; this module only
verifies its typed value against the unchanged bound quotation. It does not
classify arbitrary numbers, expand ranges or infer eligibility.
"""
import re

CODE_TOKEN = r'\d{3,4}[A-Za-z]?(?:\s*[–—-]\s*\d{3,4}[A-Za-z]?)?'
_TOKEN = re.compile(r'(?<![\w–—-])' + CODE_TOKEN + r'(?![\w–—-])')
_HEADER = re.compile(r'\b(?:NC|Nutzcodes?|Nutzungscodes?)\b', re.I)
# Some official culture tables use the literal two-column heading
# "Kulturart / Nutzung*  Code". The qualifier is required: an arbitrary
# "Code" column could denote a payment, programme or breed instead.
_CULTURE_HEADER = re.compile(r'\bKulturart\s*/\s*Nutzung\s*\*?\s+Code\b', re.I)


def normalize_land_use_code(value):
    return re.sub(r'\s*[–—-]\s*', '–', value.strip())


def structured_land_use_codes(fact, requirement):
    """Return (codes, errors); unrelated subject IDs return empty lists."""
    subject = fact.get('subject') or {}
    if subject.get('id') != 'land_use_code':
        return [], []
    errors = []
    if fact.get('kind') != 'category' or (subject.get('normalized') or {}).get('topic') != 'land_use':
        errors.append('structured NC requires a land_use category')
    value = fact.get('value')
    values = value if isinstance(value, list) else [value]
    operator = fact.get('operator')
    if operator not in {'eq', 'in', 'not_in'} or (operator == 'eq' and isinstance(value, list)):
        errors.append('structured NC requires eq with a string, or in/not_in with code values')
    if not values or not all(isinstance(v, str) and re.fullmatch(CODE_TOKEN, v.strip()) for v in values):
        errors.append('structured NC values must be exact strings, preserving leading zeros and ranges')
    evidence = fact.get('evidence') or {}
    text = requirement.get('text', '')
    span = evidence.get('source_span') or {}
    start, end = span.get('start'), span.get('end')
    exact = (type(start) is int and type(end) is int and 0 <= start < end <= len(text)
             and evidence.get('quote') == text[start:end])
    if not exact:
        errors.append('structured NC requires an exact bound source span and quotation')
    quote = text[start:end] if exact else ''
    if not (_HEADER.search(quote) or _CULTURE_HEADER.search(quote)):
        errors.append('structured NC requires its NC/Nutzcode column heading in the bound quotation')
    if errors:
        return [], errors
    codes = [normalize_land_use_code(v) for v in values]
    source_codes = {normalize_land_use_code(m.group()) for m in _TOKEN.finditer(quote)}
    missing = [v for v in codes if v not in source_codes]
    if missing:
        return [], ['structured NC value absent as a complete source token: ' + ', '.join(missing)]
    return list(dict.fromkeys(codes)), []
