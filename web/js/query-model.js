/**
 * Question-first SQL, compiled against the disposable relational projection.
 * A card is one statement-bound condition. Multiple cards describe independent
 * statements of the same measure; neither implies a legal eligibility check.
 */
export const QUERY_STATE_VERSION = 1;
const ROLES = ['topic', 'action', 'object', 'property', 'reference', 'material', 'method'];
const TERM_ROLES = ['event', 'basis'];
const ALL_ROLES = [...ROLES, ...TERM_ROLES];
const STRINGS = ['action', 'modality', 'topic', 'material', 'method', 'object', 'property', 'reference',
  'basis', 'event', 'exceptionRole', 'exceptionId', 'exceptionMode', 'rulePosition', 'mappingStatus',
  'quantityDimension', 'quantityUnit', 'quantityOperator', 'quantityMin', 'quantityMax', 'dateFrom', 'dateTo',
  'code', 'matchMode', 'scheme', 'classId', 'origin', 'role', 'meaning', 'min', 'max', 'unit', 'paymentPeriod', 'paymentKind',
  'laterPeriod', 'matchBy', 'documentId', 'type', 'status', 'direction'];
const MODALITIES = [
  ['prohibition', 'Verboten'], ['obligation', 'Vorgeschrieben'], ['permission', 'Ausdrücklich erlaubt'],
  ['condition', 'Voraussetzung'], ['exception', 'Als Ausnahme geregelt'],
  ['definition', 'Definiert / beschrieben'], ['consequence', 'Folge / Sanktion'],
];
const POSITIONS = [
  ['statement', 'Einzelaussage'], ['condition', 'Bedingung einer Regel'], ['consequent', 'Folge einer Bedingung'],
  ['body', 'Teil einer Regel'], ['exception', 'Ausnahme'], ['alternative', 'ODER-Alternative'], ['negated', 'Negation'],
];
const MAPPINGS = [['mapped', 'Begrifflich zugeordnet'], ['partial', 'Teilweise zugeordnet'], ['unresolved', 'Begrifflich offen']];
export const QUERY_BLOCK_KINDS = [
  {id: 'fact', label: 'Was ist geregelt?', description: 'Tätigkeit, Bedeutung, Stoff oder eine gebundene Ausnahme.'},
  {id: 'usecode', label: 'Welcher Nutzcode?', description: 'Ein konkreter, fassungsspezifisch belegter Nutzcode.'},
  {id: 'classification', label: 'Welche Klassifikation?', description: 'Klasse und Kontext müssen zur selben Aussage passen.'},
  {id: 'payment', label: 'Welche Prämie?', description: 'Erfasste Beträge mit gleicher Einheit und Zahlungsperiode.'},
  {id: 'source', label: 'Aus welcher Quelle?', description: 'Maßnahmen mit einem belegten Bezug zum gewählten Dokument.'},
  {id: 'successor', label: 'Welche Fortsetzung?', description: 'Ausdrücklich gespeicherte Nachfolge- oder Identitätsbeziehungen.'},
  {id: 'later_absence', label: 'Im Zeitvergleich fehlen?', description: 'Keine spätere Fassung im Katalog; kein Nachweis einer Abschaffung.'},
];
const KINDS = new Set(QUERY_BLOCK_KINDS.map(v => v.id));
const ROLE_LABELS = {topic: 'Thema', action: 'Tätigkeit', object: 'Gegenstand', property: 'Eigenschaft',
  reference: 'Bezugspunkt', material: 'Material', method: 'Verfahren', event: 'Ereignis', basis: 'Bezugsgröße'};
const clean = value => value == null ? '' : String(value).trim();
const populated = value => value !== '' && value != null;
const pairs = values => values.map(([id, label]) => ({id, value: id, label}));
const normalizeOption = value => typeof value === 'string' ? {id: value, value, label: value} :
  {...value, id: String(value.id ?? value.value ?? ''), value: String(value.id ?? value.value ?? ''), label: String(value.label ?? value.name ?? value.id ?? value.value ?? '')};

export class QueryValidationError extends Error {
  constructor(errors) { super(errors.join(' ')); this.name = 'QueryValidationError'; this.errors = errors; }
}

export function createQueryBlock(kind = 'fact') {
  if (!KINDS.has(kind)) throw new QueryValidationError(['Unbekannter Abfragebaustein: ' + kind]);
  return {kind, ...(kind === 'usecode' ? {matchMode: 'reference'} : {}),
    ...(kind === 'payment' ? {paymentKind: 'base_variant', paymentPeriod: 'year'} : {}),
    ...(kind === 'later_absence' ? {matchBy: 'family'} : {}),
    ...(kind === 'successor' ? {type: 'successor', direction: 'outgoing'} : {})};
}

export function createQueryState(seed = {}) {
  return normalizeQueryState({version: QUERY_STATE_VERSION, combine: 'all', region: '', period: '', program: '', groups: [], ...seed});
}

export function normalizeQueryState(input, facets) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw new QueryValidationError(['Die Abfrage muss ein Objekt sein.']);
  if (input.version != null && input.version !== QUERY_STATE_VERSION) throw new QueryValidationError(['Diese gespeicherte Abfrageversion wird nicht unterstützt.']);
  if (input.combine != null && !['all', 'any'].includes(input.combine)) throw new QueryValidationError(['Bedingungen benötigen UND oder ODER.']);
  if (input.groups != null && !Array.isArray(input.groups)) throw new QueryValidationError(['Die Abfragebausteine müssen eine Liste sein.']);
  if ((input.groups || []).length > 20) throw new QueryValidationError(['Eine Abfrage darf höchstens 20 Bausteine enthalten.']);
  const state = {version: QUERY_STATE_VERSION, combine: input.combine || 'all',
    region: clean(input.region), period: clean(input.period), program: clean(input.program), groups: []};
  for (const raw of input.groups || []) {
    if (!raw || typeof raw !== 'object' || !KINDS.has(raw.kind)) throw new QueryValidationError(['Ein Abfragebaustein ist unbekannt.']);
    const block = createQueryBlock(raw.kind);
    // An explicitly cleared control is different from a missing new-block
    // default (for example "Jeder Zeitraum" must not silently restore year).
    for (const key of STRINGS) if (Object.hasOwn(raw, key)) block[key] = clean(raw[key]);
    for (const key of ['min', 'max', 'quantityMin', 'quantityMax']) if (block[key]?.includes(',') && !block[key].includes('.')) block[key] = block[key].replace(',', '.');
    for (const value of Object.values(block)) if (typeof value === 'string' && value.length > 500) throw new QueryValidationError(['Ein Auswahlwert ist zu lang.']);
    state.groups.push(block);
  }
  if (facets) validateState(state, facets);
  return state;
}

/** Values are vocabulary IDs. Aliases only help find a selectable ID. */
export function queryOptions(field, facets = {}, context = {}) {
  if (ALL_ROLES.includes(field)) return (facets.concepts || []).filter(v => v.role === field).map(normalizeOption);
  if (field === 'exceptionId') return (facets.concepts || []).filter(v => ['action', 'material', 'method'].includes(v.role))
    .filter(v => !context.exceptionRole || v.role === context.exceptionRole)
    .map(v => ({...normalizeOption(v), id: v.role + ':' + v.id, value: v.role + ':' + v.id, label: v.label + ' · ' + ROLE_LABELS[v.role]}));
  if (field === 'exceptionRole') return pairs([['action', 'Tätigkeit'], ['material', 'Material'], ['method', 'Verfahren']]);
  if (field === 'modality') return (facets.modalities?.length ? facets.modalities.map(normalizeOption) : pairs(MODALITIES));
  if (field === 'rulePosition') return pairs(POSITIONS);
  if (field === 'mappingStatus') return pairs(MAPPINGS);
  if (field === 'paymentKind') return [...pairs([['base_variant', 'Grundprämien und Varianten'], ['all', 'Alle Prämienarten']]),
    ...(facets.paymentKinds?.length ? facets.paymentKinds.map(normalizeOption) : pairs([['base', 'Grundprämie'], ['variant', 'Prämienvariante'], ['addon', 'Zusatzprämie'], ['cap', 'Höchstbetrag'], ['deduction', 'Kürzung / Abzug'], ['reference', 'Referenzbetrag']]))];
  if (field === 'paymentPeriod') return facets.paymentPeriods?.length ? facets.paymentPeriods.map(normalizeOption) : pairs([['year', 'Jährlich'], ['once', 'Einmalig'], ['unspecified', 'Zeitraum nicht angegeben']]);
  if (field === 'quantityOperator') return pairs([['eq', 'Genau'], ['gte', 'Mindestens (≥)'], ['gt', 'Mehr als (>)'],
    ['lte', 'Höchstens (≤)'], ['lt', 'Weniger als (<)'], ['between', 'Bereich']]);
  if (field === 'scheme') return pairs([['capri', 'CAPRI'], ['jrc', 'JRC – Praktiken'], ['jrc_csp', 'JRC-CSP'], ['eurostat_animals', 'Eurostat – Tierkategorien']]);
  if (field === 'classId') return (facets.classifications || []).filter(v => !context.scheme || v.scheme === context.scheme)
    .map(v => ({...normalizeOption(v), label: (v.code ? v.code + ' · ' : '') + v.label}));
  const names = {region: 'regions', period: 'periods', program: 'programs', quantityDimension: 'dimensions',
    quantityUnit: 'units', usecode: 'landUseCodes', code: 'landUseCodes', origin: 'origins', role: 'roles', meaning: 'meanings',
    paymentUnit: 'paymentUnits', paymentBasis: 'paymentBases', paymentPeriod: 'paymentPeriods',
    document: 'documents', documentId: 'documents', relationType: 'relationTypes', relationStatus: 'relationStatuses'};
  return (facets[names[field] || field] || []).map(normalizeOption);
}

function optionLabel(field, value, facets, context = {}) {
  return queryOptions(field, facets, context).find(v => v.id === value)?.label || value;
}
function finiteNumber(value, label, errors) {
  if (!populated(value)) return;
  if (!/^-?(?:\d+(?:\.\d*)?|\.\d+)$/.test(String(value)) || !Number.isFinite(Number(value))) errors.push(label + ' benötigt eine Zahl mit Dezimalpunkt.');
}
function calendarDate(value) {
  if (!/^(?:\d{4}-)?\d{2}-\d{2}$/.test(value)) return false;
  const parts = value.split('-').map(Number), [year, month, day] = parts.length === 2 ? [2000, ...parts] : parts;
  if (year < 1 || month < 1 || month > 12 || day < 1) return false;
  const leap = year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0);
  return day <= [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1];
}
function validateSelection(field, value, facets, errors, context) {
  if (!value || !facets) return;
  const options = queryOptions(field, facets, context);
  if (!options.some(option => option.id === value)) errors.push('Die Auswahl „' + value + '“ ist für ' + field + ' im aktuellen Datenstand nicht vorhanden.');
}
function validateState(state, facets) {
  const errors = [];
  for (const key of ['region', 'period', 'program']) validateSelection(key, state[key], facets, errors);
  for (const g of state.groups) {
    if (g.kind === 'fact') {
      for (const key of [...ALL_ROLES, 'modality', 'origin', 'rulePosition', 'mappingStatus', 'quantityDimension', 'quantityUnit', 'quantityOperator']) validateSelection(key, g[key], facets, errors);
      validateSelection('document', g.documentId, facets, errors);
      if (g.exceptionRole && !['action', 'material', 'method'].includes(g.exceptionRole)) errors.push('Ausnahmen benötigen die Rolle Tätigkeit, Material oder Verfahren.');
      if (g.exceptionId) {
        if (!g.exceptionRole) errors.push('Die Ausnahmerolle fehlt.');
        else validateSelection(g.exceptionRole, g.exceptionId, facets, errors);
      }
      if (g.exceptionMode && !['has', 'reviewed_none'].includes(g.exceptionMode)) errors.push('Unbekannte Ausnahmeauswahl.');
      if (g.exceptionMode === 'reviewed_none' && g.exceptionId) errors.push('Eine dokumentierte Ausnahme und „geprüft keine Ausnahme“ können nicht gleichzeitig ausgewählt sein.');
      finiteNumber(g.quantityMin, 'Zahlenwert ab', errors); finiteNumber(g.quantityMax, 'Zahlenwert bis', errors);
      if (populated(g.quantityMin) || populated(g.quantityMax)) {
        if (!g.quantityDimension || !g.quantityUnit) errors.push('Für einen Zahlenvergleich bitte Merkmal und Einheit wählen.');
        if (populated(g.quantityMin) && populated(g.quantityMax) && Number(g.quantityMin) > Number(g.quantityMax)) errors.push('Der kleinste Zahlenwert ist größer als der größte.');
      }
      const dates = [g.dateFrom, g.dateTo].filter(populated);
      for (const value of dates) if (!calendarDate(value)) errors.push('Einen gültigen Kalendertermin als MM-TT oder JJJJ-MM-TT angeben.');
      if (dates.length === 2 && dates[0].length !== dates[1].length) errors.push('Jährliche Termine und vollständige Datumsangaben getrennt vergleichen.');
      if (dates.length === 2 && dates[0] > dates[1]) errors.push('Der erste Termin liegt nach dem letzten. Jahresübergreifende Fenster benötigen zwei ODER-Bausteine.');
    } else if (g.kind === 'usecode') {
      if (!g.code) errors.push('Bitte einen konkreten Nutzcode wählen.');
      validateSelection('usecode', g.code, facets, errors);
      if (!['reference', 'eligible'].includes(g.matchMode)) errors.push('Unbekannte Nutzcode-Bezugsart.');
    } else if (g.kind === 'classification') {
      if (!g.scheme) errors.push('Bitte ein Klassifikationssystem wählen.');
      validateSelection('scheme', g.scheme, facets, errors);
      for (const key of ['classId', 'origin', 'role', 'meaning']) validateSelection(key, g[key], facets, errors, {scheme: g.scheme});
    } else if (g.kind === 'payment') {
      validateSelection('paymentUnit', g.unit, facets, errors); validateSelection('paymentBasis', g.basis, facets, errors);
      validateSelection('paymentKind', g.paymentKind, facets, errors);
      finiteNumber(g.min, 'Prämie ab', errors); finiteNumber(g.max, 'Prämie bis', errors);
      if ((populated(g.min) || populated(g.max)) && !g.unit) errors.push('Für einen Prämienvergleich bitte die Einheit wählen.');
      if (populated(g.min) && populated(g.max) && Number(g.min) > Number(g.max)) errors.push('Die untere Prämiengrenze ist größer als die obere.');
      if (g.paymentPeriod && !queryOptions('paymentPeriod', facets).some(v => v.id === g.paymentPeriod)) errors.push('Unbekannter Zahlungszeitraum.');
    } else if (g.kind === 'source') {
      if (!g.documentId) errors.push('Bitte ein Dokument wählen.');
      validateSelection('document', g.documentId, facets, errors);
    } else if (g.kind === 'later_absence') {
      if (!g.laterPeriod) errors.push('Bitte eine spätere Förderperiode für den Vergleich wählen.');
      validateSelection('period', g.laterPeriod, facets, errors);
      if (!['family', 'code'].includes(g.matchBy)) errors.push('Unbekannte Identität im Periodenvergleich.');
      const periods = queryOptions('period', facets || {}), earlier = periods.find(p => p.id === state.period), later = periods.find(p => p.id === g.laterPeriod);
      if (earlier && later && Number(later.start_year) <= Number(earlier.start_year)) errors.push('Die Vergleichsperiode muss später beginnen als die ausgewählte Ausgangsperiode.');
    } else if (g.kind === 'successor') {
      validateSelection('relationType', g.type, facets, errors); validateSelection('relationStatus', g.status, facets, errors);
      if (!['outgoing', 'incoming'].includes(g.direction)) errors.push('Unbekannte Beziehungsrichtung.');
      validateSelection('period', g.laterPeriod, facets, errors);
    }
  }
  if (errors.length) throw new QueryValidationError(errors);
}

function binder() {
  const params = {}; let counter = 0;
  return {params, add(value) { const key = ':p' + ++counter; params[key] = value; return key; }};
}
const active = alias => `${alias}.applicability IN ('applicable', 'conditional')`;
const factKey = (a, b) => `${a}.requirement_id = ${b}.requirement_id AND ${a}.fact_id = ${b}.id`;
function timedActivity(g) { return !!g.action && !!(g.dateFrom || g.dateTo || ['date', 'duration', 'frequency'].includes(g.quantityDimension)); }
function factFrom(g) {
  const direct = 'fs.fact_id = f.id';
  const linked = `f.kind IN ('date', 'duration', 'frequency') AND EXISTS (
      SELECT 1 FROM fact_links fl
      JOIN facts timed ON timed.requirement_id = fl.requirement_id AND timed.id = fl.target_fact_id
      JOIN measure_facts tmf ON tmf.requirement_id = timed.requirement_id AND tmf.fact_id = timed.id
      WHERE fl.requirement_id = f.requirement_id AND fl.source_fact_id = f.id AND fl.target_fact_id = fs.fact_id
        AND fl.relation = 'time_constrains_action' AND timed.kind = 'action' AND timed.indexable = 1
        AND tmf.measure_id = mf.measure_id AND ${active('tmf')})`;
  return `measure_facts mf\n    JOIN facts f ON f.requirement_id = mf.requirement_id AND f.id = mf.fact_id\n    JOIN fact_subjects fs ON fs.requirement_id = f.requirement_id AND ${timedActivity(g) ? '(' + direct + ' OR (' + linked + '))' : direct}`;
}

function exceptionWhere(g, bind) {
  const parts = ['e.requirement_id = f.requirement_id', 'e.fact_id = fs.fact_id',
    'es.subject_id = fs.subject_id',
    `(e.exception_fact_id IS NULL OR EXISTS (SELECT 1 FROM facts ef JOIN measure_facts emf ON emf.requirement_id = ef.requirement_id AND emf.fact_id = ef.id WHERE ef.requirement_id = f.requirement_id AND ef.id = e.exception_fact_id AND ef.indexable = 1 AND emf.measure_id = mf.measure_id AND ${active('emf')}))`];
  if (g.exceptionRole) parts.push('e.concept_role = ' + bind.add(g.exceptionRole));
  if (g.exceptionId) parts.push('e.concept_id = ' + bind.add(g.exceptionId));
  return parts.join(' AND ');
}
const EXCEPTION_FROM = 'exceptions e JOIN exception_subjects es ON es.requirement_id = e.requirement_id AND es.fact_id = e.fact_id AND es.exception_id = e.id';
function matchingFactSourceSQL(g, bind) {
  let sourceSQL = 'SELECT DISTINCT source_id FROM fact_sources WHERE requirement_id = f.requirement_id AND fact_id IN (f.id, fs.fact_id)';
  if (g.exceptionId || g.exceptionMode === 'has') sourceSQL += ` UNION SELECT exs.source_id FROM exception_sources exs JOIN exceptions e ON e.requirement_id = exs.requirement_id AND e.fact_id = exs.fact_id AND e.id = exs.exception_id JOIN exception_subjects es ON es.requirement_id = e.requirement_id AND es.fact_id = e.fact_id AND es.exception_id = e.id WHERE ${exceptionWhere(g, bind)}`;
  return sourceSQL;
}

function factWhere(g, bind, measure = 'm.id') {
  const parts = [`mf.measure_id = ${measure}`, active('mf'), 'f.indexable = 1'];
  if (g.origin) parts.push('mf.origin = ' + bind.add(g.origin));
  for (const role of ROLES) if (g[role]) parts.push(`fs.${role} = ${bind.add(g[role])}`);
  for (const role of TERM_ROLES) if (g[role]) parts.push(`EXISTS (SELECT 1 FROM fact_terms ft WHERE ${factKey('ft', 'f')} AND ft.role = '${role}' AND ft.concept_id = ${bind.add(g[role])})`);
  if (g.modality) parts.push('f.modality = ' + bind.add(g.modality));
  if (g.mappingStatus) parts.push('fs.mapping_status = ' + bind.add(g.mappingStatus));
  if (g.quantityDimension) parts.push('f.dimension = ' + bind.add(g.quantityDimension));
  if (g.quantityUnit) parts.push('f.unit = ' + bind.add(g.quantityUnit));
  if (g.quantityOperator) parts.push('f.operator = ' + bind.add(g.quantityOperator));
  if (populated(g.quantityMin)) parts.push('f.value_number >= ' + bind.add(Number(g.quantityMin)));
  if (populated(g.quantityMax)) parts.push('f.value_number <= ' + bind.add(Number(g.quantityMax)));
  if (g.dateFrom || g.dateTo) {
    parts.push("f.dimension = 'date'", 'length(f.value_text) = ' + bind.add((g.dateFrom || g.dateTo).length));
    if (g.dateFrom) parts.push('f.value_text >= ' + bind.add(g.dateFrom));
    if (g.dateTo) parts.push('f.value_text <= ' + bind.add(g.dateTo));
  }
  if (g.exceptionMode === 'reviewed_none') parts.push("EXISTS (SELECT 1 FROM facts reviewed_exception WHERE reviewed_exception.requirement_id = f.requirement_id AND reviewed_exception.id = fs.fact_id AND reviewed_exception.exception_status = 'reviewed_none')");
  else if (g.exceptionId || g.exceptionMode === 'has') parts.push(`EXISTS (SELECT 1 FROM ${EXCEPTION_FROM} WHERE ${exceptionWhere(g, bind)})`);
  if (g.documentId) parts.push(`EXISTS (SELECT 1 FROM (${matchingFactSourceSQL(g, bind)}) chosen_source JOIN sources src ON src.id = chosen_source.source_id WHERE src.document_id = ${bind.add(g.documentId)})`);
  if (g.rulePosition) {
    const base = `SELECT 1 FROM fact_positions fp WHERE ${factKey('fp', 'f')}`;
    const p = {condition: "fp.branch = 'condition'", consequent: "fp.branch = 'then'", body: "fp.branch IN ('body', 'args')",
      exception: "fp.branch = 'exception'", alternative: 'fp.alternative = 1', negated: 'fp.negated = 1'}[g.rulePosition];
    if (g.rulePosition === 'statement') parts.push(`NOT EXISTS (${base})`, "COALESCE(f.modality, '') <> 'exception'");
    else if (g.rulePosition === 'alternative') parts.push('EXISTS (SELECT 1 FROM fact_positions fp WHERE fp.requirement_id = f.requirement_id AND fp.fact_id IN (f.id, fs.fact_id) AND fp.alternative = 1)');
    else if (g.rulePosition === 'exception') parts.push(`(f.modality = 'exception' OR EXISTS (${base} AND ${p}))`);
    else if (p) parts.push(`EXISTS (${base} AND ${p})`);
  }
  return parts.join('\n      AND ');
}

function classWhere(g, bind, measure = 'm.id') {
  const parts = [`mc.measure_id = ${measure}`, active('mc')];
  if (g.scheme) parts.push('a.scheme = ' + bind.add(g.scheme));
  if (g.classId) parts.push('a.class_id = ' + bind.add(g.classId));
  for (const key of ['origin', 'role', 'meaning']) if (g[key]) parts.push(`mc.${key} = ${bind.add(g[key])}`);
  return parts.join(' AND ');
}
function usecodeWhere(g, bind, measure = 'm.id') {
  const parts = [`lc.measure_id = ${measure}`, active('lc'), 'lc.code = ' + bind.add(g.code)];
  if (g.matchMode === 'eligible') parts.push("lc.role = 'eligible_land_use'", "lc.meaning = 'eligibility'");
  return parts.join(' AND ');
}
function paymentWhere(g, bind, measure = 'm.id') {
  const parts = [`pay.measure_id = ${measure}`];
  if (g.unit) parts.push('pay.unit = ' + bind.add(g.unit));
  if (g.basis) parts.push('pay.basis = ' + bind.add(g.basis));
  if (g.paymentPeriod) parts.push('pay.period = ' + bind.add(g.paymentPeriod));
  if (g.paymentKind === 'base_variant') parts.push("pay.kind IN ('base', 'variant')");
  else if (g.paymentKind && g.paymentKind !== 'all') parts.push('pay.kind = ' + bind.add(g.paymentKind));
  // Compare the actually recorded primary amount, never a fabricated total.
  if (populated(g.min)) parts.push('pay.amount >= ' + bind.add(Number(g.min)));
  if (populated(g.max)) parts.push('pay.amount <= ' + bind.add(Number(g.max)));
  return parts.join(' AND ');
}
function relationWhere(g, bind, measure = 'm.id') {
  const end = g.direction === 'incoming' ? 'to_measure_id' : 'from_measure_id';
  const other = end === 'from_measure_id' ? 'to_measure_id' : 'from_measure_id';
  const parts = [`rel.${end} = ${measure}`];
  if (g.type) parts.push('rel.type = ' + bind.add(g.type));
  if (g.status) parts.push('rel.status = ' + bind.add(g.status));
  if (g.laterPeriod) parts.push(`EXISTS (SELECT 1 FROM measures next WHERE next.id = rel.${other} AND next.period_id = ${bind.add(g.laterPeriod)})`);
  return parts.join(' AND ');
}
const SOURCE_BINDINGS = `SELECT ms.measure_id, '' AS requirement_id, '' AS fact_id, ms.field AS field_id, '' AS assertion_id, ms.source_id, 'Maßnahmenangabe' AS label FROM measure_sources ms
UNION SELECT mr.measure_id, mr.requirement_id, '', mr.requirement_id, '', rs.source_id, 'Auflagenbeleg' FROM measure_requirements mr JOIN requirement_sources rs ON rs.requirement_id = mr.requirement_id WHERE ${active('mr')}
UNION SELECT mf.measure_id, mf.requirement_id, mf.fact_id, mf.fact_id, '', fs.source_id, 'Faktbeleg' FROM measure_facts mf JOIN fact_sources fs ON fs.requirement_id = mf.requirement_id AND fs.fact_id = mf.fact_id WHERE ${active('mf')}
UNION SELECT mf.measure_id, mf.requirement_id, mf.fact_id, mf.fact_id, '', es.source_id, 'Ausnahmebeleg' FROM measure_facts mf JOIN exception_sources es ON es.requirement_id = mf.requirement_id AND es.fact_id = mf.fact_id WHERE ${active('mf')}
UNION SELECT mr.measure_id, mr.requirement_id, '', rs.rule_id, '', rs.source_id, 'Regelbeleg' FROM measure_requirements mr JOIN rule_sources rs ON rs.requirement_id = mr.requirement_id WHERE ${active('mr')}
UNION SELECT mc.measure_id, a.requirement_id, a.fact_id, 'classification-assertion:' || a.id, a.id, ass.source_id, 'Klassifikationsbeleg' FROM measure_classes mc JOIN assertions a ON a.id = mc.assertion_id JOIN assertion_sources ass ON ass.assertion_id = a.id WHERE ${active('mc')}
UNION SELECT pay.measure_id, '', '', pay.id, '', ps.source_id, 'Prämienbeleg' FROM payments pay JOIN payment_sources ps ON ps.payment_id = pay.id AND ps.measure_id = pay.measure_id
UNION SELECT rel.from_measure_id, '', '', rel.id, '', rs.source_id, 'Beziehungsbeleg' FROM relations rel JOIN relation_sources rs ON rs.relation_id = rel.id
UNION SELECT rel.to_measure_id, '', '', rel.id, '', rs.source_id, 'Beziehungsbeleg' FROM relations rel JOIN relation_sources rs ON rs.relation_id = rel.id`;

// The primary country is always in the validated membership set. The direct
// check also keeps legacy SQL fixtures without membership rows readable.
function regionWhere(alias, parameter) {
  return `(${alias}.region = ${parameter} OR EXISTS (SELECT 1 FROM measure_regions region_scope WHERE region_scope.measure_id = ${alias}.id AND region_scope.region = ${parameter}))`;
}

function blockWhere(g, bind, selectedRegion = '') {
  if (g.kind === 'fact') return `EXISTS (\n    SELECT 1 FROM ${factFrom(g)}\n    WHERE ${factWhere(g, bind)}\n  )`;
  if (g.kind === 'classification') return `EXISTS (SELECT 1 FROM measure_classes mc JOIN assertions a ON a.id = mc.assertion_id WHERE ${classWhere(g, bind)})`;
  if (g.kind === 'usecode') return `EXISTS (SELECT 1 FROM land_use_codes lc WHERE ${usecodeWhere(g, bind)})`;
  if (g.kind === 'payment') return `EXISTS (SELECT 1 FROM payments pay WHERE ${paymentWhere(g, bind)})`;
  if (g.kind === 'source') { const doc = bind.add(g.documentId); return `(EXISTS (SELECT 1 FROM measure_documents md WHERE md.measure_id = m.id AND md.document_id = ${doc}) OR EXISTS (SELECT 1 FROM (${SOURCE_BINDINGS}) sb JOIN sources src ON src.id = sb.source_id WHERE sb.measure_id = m.id AND src.document_id = ${doc}))`; }
  if (g.kind === 'successor') return `EXISTS (SELECT 1 FROM relations rel WHERE ${relationWhere(g, bind)})`;
  if (g.kind === 'later_absence') {
    const target = bind.add(g.laterPeriod), identity = g.matchBy === 'code' ? 'later.code = m.code AND later.program = m.program' : 'later.family_id = m.family_id';
    const present = g.matchBy === 'code' ? "m.code <> ''" : "m.family_id IS NOT NULL AND m.family_id <> ''";
    const sameScope = selectedRegion ? regionWhere('later', bind.add(selectedRegion)) : `(later.region = m.region OR EXISTS (SELECT 1 FROM measure_regions old_scope JOIN measure_regions later_scope ON later_scope.region = old_scope.region WHERE old_scope.measure_id = m.id AND later_scope.measure_id = later.id))`;
    return `(${present}\n    AND p.start_year < (SELECT start_year FROM periods WHERE id = ${target})\n    AND NOT EXISTS (SELECT 1 FROM measures later WHERE ${sameScope} AND ${identity}\n      AND later.period_id = ${target} AND COALESCE(later.status, '') NOT IN ('placeholder', 'external'))) `;
  }
  throw new QueryValidationError(['Unbekannter Baustein.']);
}

function describeBlock(g, facets) {
  if (g.kind === 'fact') {
    const bits = [];
    if (g.action) bits.push(optionLabel('action', g.action, facets));
    if (g.modality) bits.push(optionLabel('modality', g.modality, facets).toLocaleLowerCase('de'));
    for (const field of ['topic', 'material', 'method', 'object', 'property', 'reference', 'event', 'basis']) if (g[field]) bits.push(ROLE_LABELS[field] + ': ' + optionLabel(field, g[field], facets));
    if (g.exceptionMode === 'reviewed_none') bits.push('ausdrücklich geprüft ohne erfasste Ausnahme');
    else if (g.exceptionId) bits.push('mit Ausnahme „' + optionLabel(g.exceptionRole, g.exceptionId, facets) + '“');
    else if (g.exceptionMode === 'has') bits.push('mit einer gebundenen Ausnahme');
    if (g.rulePosition) bits.push(optionLabel('rulePosition', g.rulePosition, facets));
    if (g.mappingStatus) bits.push(optionLabel('mappingStatus', g.mappingStatus, facets));
    if (g.origin) bits.push('Herkunft: ' + optionLabel('origin', g.origin, facets));
    if (g.documentId) bits.push('Faktbeleg: ' + optionLabel('document', g.documentId, facets));
    if (g.quantityDimension) bits.push(optionLabel('quantityDimension', g.quantityDimension, facets));
    if (populated(g.quantityMin) || populated(g.quantityMax)) bits.push('erfasster Zahlenwert ' + (populated(g.quantityMin) ? 'ab ' + g.quantityMin : '') + (populated(g.quantityMax) ? ' bis ' + g.quantityMax : '') + ' ' + (g.quantityUnit || ''));
    if (g.dateFrom || g.dateTo) bits.push('erfasster Termin ' + [g.dateFrom && 'ab ' + g.dateFrom, g.dateTo && 'bis ' + g.dateTo].filter(Boolean).join(' '));
    return bits.join(' · ') || 'eine indexierbare Aussage';
  }
  if (g.kind === 'usecode') return (g.matchMode === 'eligible' ? 'Nutzcode ausdrücklich förderfähig: ' : 'Belegter Nutzcode-Bezug: ') + (g.code || 'noch auswählen');
  if (g.kind === 'classification') return [optionLabel('scheme', g.scheme, facets), g.classId && optionLabel('classId', g.classId, facets, g), g.origin && optionLabel('origin', g.origin, facets), g.role && optionLabel('role', g.role, facets), g.meaning && optionLabel('meaning', g.meaning, facets)].filter(Boolean).join(' · ') || 'eine Klassifikationsaussage';
  if (g.kind === 'payment') return optionLabel('paymentKind', g.paymentKind || 'all', facets) + ': ' + [populated(g.min) && 'ab ' + g.min, populated(g.max) && 'bis ' + g.max, g.unit && 'Euro/' + g.unit, g.paymentPeriod && optionLabel('paymentPeriod', g.paymentPeriod, facets)].filter(Boolean).join(' ');
  if (g.kind === 'source') return 'Quelle: ' + optionLabel('document', g.documentId || 'noch auswählen', facets);
  if (g.kind === 'successor') return 'Gespeicherte Beziehung: ' + optionLabel('relationType', g.type || 'alle Beziehungstypen', facets) +
    (g.type === 'successor' ? (g.direction === 'incoming' ? ' · ältere Fassung mit gespeichertem Nachfolger' : ' · neuere Fassung mit gespeichertem Vorgänger') :
      g.direction === 'incoming' ? ' · eingehend' : ' · ausgehend') +
    ' · ' + (g.status ? optionLabel('relationStatus', g.status, facets) : 'alle Prüfstände');
  return 'In ' + optionLabel('period', g.laterPeriod || 'späterer Periode', facets) + ' keine ' + (g.matchBy === 'code' ? 'Fassung mit gleichem Code im selben Programm' : 'Fassung derselben Maßnahmenfamilie') + ' im Katalog';
}

export function describeQuery(input, facets = {}) {
  const state = normalizeQueryState(input);
  const where = [state.region && optionLabel('region', state.region, facets), state.period && optionLabel('period', state.period, facets), state.program].filter(Boolean);
  const head = 'Maßnahmen' + (where.length ? ' in ' + where.join(' · ') : '');
  return head + (state.groups.length ? ', für die ' + (state.combine === 'any' ? 'mindestens eine' : 'jede') + ' dieser Aussagen belegt ist: ' + state.groups.map(g => describeBlock(g, facets)).join(state.combine === 'any' ? ' ODER ' : ' UND ') : '.');
}

export function compileQuery(input, facets) {
  // Accept the options wrapper as well, for callers that also carry metadata.
  facets = facets?.facets || facets;
  const state = normalizeQueryState(input, facets), bind = binder();
  if (!facets) validateState(state);
  // Match the catalogue's live scope: only explicit excluded statuses disappear.
  const where = ["COALESCE(m.status, '') NOT IN ('placeholder', 'external')"];
  if (state.region) where.push(regionWhere('m', bind.add(state.region)));
  if (state.period) where.push('m.period_id = ' + bind.add(state.period));
  if (state.program) where.push('m.program = ' + bind.add(state.program));
  if (state.groups.length) where.push('(\n  ' + state.groups.map(g => blockWhere(g, bind, state.region)).join(state.combine === 'any' ? '\n  OR ' : '\n  AND ') + '\n)');
  const sql = `SELECT m.id AS measure_id, m.code, m.title,\n       COALESCE((SELECT group_concat(name, ', ') FROM (SELECT rr.name FROM measure_regions mr JOIN regions rr ON rr.id = mr.region WHERE mr.measure_id = m.id ORDER BY rr.name)), r.name) AS region,\n       p.label AS period, m.edition, m.geographic_scope\nFROM measures m\nJOIN regions r ON r.id = m.region\nJOIN periods p ON p.id = m.period_id\nWHERE ${where.join('\n  AND ')}\nORDER BY r.name, p.start_year, m.code, m.edition, m.id`;
  const warnings = [];
  if (state.groups.some(g => ['fact', 'classification', 'usecode'].includes(g.kind))) warnings.push('Bedingt anwendbare und gemeinsame Vorschriften bleiben erkennbar. Ein Treffer behauptet keine tatsächliche Betroffenheit eines Betriebs.');
  if (state.groups.some(g => g.kind === 'fact' && (g.quantityMin || g.quantityMax || g.dateFrom || g.dateTo))) warnings.push('Verglichen wird der erfasste Zahlenwert bzw. Termin. Operator, Bedingungen und Ausnahmen im Beleg entscheiden über die fachliche Bedeutung; dies ist keine Förderfähigkeitsprüfung.');
  if (state.groups.some(timedActivity)) warnings.push('Tätigkeit und Zeitvorgabe werden nur über denselben Fakt oder eine ausdrücklich gespeicherte Zeitbindung verbunden. Beide Fakten müssen für die Maßnahmenfassung anwendbar sein.');
  if (state.groups.some(g => g.kind === 'payment')) warnings.push('Verglichen wird der gespeicherte Einzelbetrag, bei Spannen deren Ausgangsbetrag. Zusatzprämien, Kürzungen und Höchstbeträge sind keine garantierte Gesamtzahlung.');
  if (state.groups.some(g => g.kind === 'usecode')) warnings.push('Nutzcodes bleiben an Bundesland, Dokumentfassung und Aussage gebunden. Ein bloßer Nutzcode-Bezug belegt noch keine Förderfähigkeit.');
  if (state.groups.some(g => g.kind === 'later_absence')) warnings.push('Nicht im Katalog erfasst bedeutet nicht abgeschafft. Die Abfrage vergleicht dokumentierte Fassungen; neue Codes, unvollständige Erfassung und ungeklärte Nachfolge bleiben mögliche Ursachen.');
  if (state.groups.some(g => g.kind === 'successor')) warnings.push('Gespeicherte Beziehungen können abgeleitet oder vorläufig sein. Der jeweilige Prüfstand steht im Trefferbeleg.');
  if (state.groups.some(g => g.kind === 'fact' && g.exceptionMode === 'reviewed_none')) warnings.push('„Keine Ausnahme“ trifft ausschließlich ausdrücklich so geprüfte Fakten. Eine leere Ausnahmeliste oder eine unvollständige Quellenprüfung genügt nicht.');
  const question = describeQuery(state, facets || {});
  return {sql, params: bind.params, displaySQL: renderSQL(sql, bind.params), question, summary: question, warnings, state};
}

const refs = subquery => `(SELECT json_group_array(source_id) FROM (${subquery}))`;

/** Matching evidence is compiled with the very same card predicates as results. */
export function compileEvidenceQuery(input, measureId, facets) {
  const state = normalizeQueryState(input, facets?.facets || facets), bind = binder(), mid = bind.add(clean(measureId));
  if (!facets) validateState(state);
  if (!measureId) throw new QueryValidationError(['Die Maßnahmenfassung fehlt.']);
  const selects = [];
  for (const g of state.groups) {
    if (g.kind === 'fact') {
      const where = factWhere(g, bind, mid);
      let sourceQuery = matchingFactSourceSQL(g, bind);
      if (g.documentId) sourceQuery = `SELECT chosen.source_id FROM (${sourceQuery}) chosen JOIN sources src ON src.id = chosen.source_id WHERE src.document_id = ${bind.add(g.documentId)}`;
      const sourceSQL = refs(sourceQuery);
      const conditional = ['mf.conditional = 1'];
      if (timedActivity(g)) conditional.push(`EXISTS (SELECT 1 FROM measure_facts target_scope WHERE target_scope.measure_id = mf.measure_id AND target_scope.requirement_id = f.requirement_id AND target_scope.fact_id = fs.fact_id AND target_scope.conditional = 1)`);
      if (g.exceptionId || g.exceptionMode === 'has') conditional.push(`EXISTS (SELECT 1 FROM ${EXCEPTION_FROM} WHERE ${exceptionWhere(g, bind)} AND e.conditional = 1)`);
      selects.push(`SELECT DISTINCT mf.measure_id, f.requirement_id, f.id AS fact_id, f.id AS field_id, '' AS assertion_id, fs.label AS label, f.quote, ${bind.add(describeBlock(g, facets || {}))} AS reason, mf.origin, CASE WHEN ${conditional.join(' OR ')} THEN 1 ELSE 0 END AS conditional, ${sourceSQL} AS source_refs_json, fs.fact_id AS subject_fact_id FROM ${factFrom(g)} WHERE ${where}`);
    } else if (g.kind === 'classification') {
      const where = classWhere(g, bind, mid);
      selects.push(`SELECT DISTINCT mc.measure_id, a.requirement_id, a.fact_id, 'classification-assertion:' || a.id AS field_id, a.id AS assertion_id, c.label, a.rationale AS quote, 'Passende Klassifikationsaussage' AS reason, mc.origin, mc.conditional, ${refs('SELECT source_id FROM assertion_sources WHERE assertion_id = a.id')} AS source_refs_json, '' AS subject_fact_id FROM measure_classes mc JOIN assertions a ON a.id = mc.assertion_id LEFT JOIN classes c ON c.scheme = a.scheme AND c.id = a.class_id WHERE ${where}`);
    } else if (g.kind === 'usecode') {
      const where = usecodeWhere(g, bind, mid);
      selects.push(`SELECT DISTINCT lc.measure_id, lc.requirement_id, lc.fact_id, CASE WHEN lc.assertion_id IS NOT NULL AND lc.assertion_id <> '' THEN 'classification-assertion:' || lc.assertion_id ELSE COALESCE(NULLIF(lc.fact_id, ''), lc.requirement_id) END AS field_id, lc.assertion_id, 'Nutzcode ' || lc.code AS label, COALESCE(f.quote, req.text, '') AS quote, lc.role || ' · ' || lc.meaning AS reason, lc.origin, CASE WHEN lc.applicability = 'conditional' THEN 1 ELSE 0 END AS conditional, ${refs("SELECT source_id FROM assertion_sources WHERE assertion_id = lc.assertion_id UNION SELECT source_id FROM fact_sources WHERE requirement_id = lc.requirement_id AND fact_id = lc.fact_id UNION SELECT source_id FROM requirement_sources WHERE requirement_id = lc.requirement_id AND (lc.fact_id IS NULL OR lc.fact_id = '') AND (lc.assertion_id IS NULL OR lc.assertion_id = '')")} AS source_refs_json, '' AS subject_fact_id FROM land_use_codes lc LEFT JOIN facts f ON f.requirement_id = lc.requirement_id AND f.id = lc.fact_id LEFT JOIN requirements req ON req.id = lc.requirement_id WHERE ${where}`);
    } else if (g.kind === 'source') {
      const doc = bind.add(g.documentId);
      selects.push(`SELECT DISTINCT sb.measure_id, sb.requirement_id, sb.fact_id, sb.field_id, sb.assertion_id, sb.label, src.quote, 'Fundstelle im ausgewählten Dokument' AS reason, '' AS origin, 0 AS conditional, json_array(src.id) AS source_refs_json, '' AS subject_fact_id FROM (${SOURCE_BINDINGS}) sb JOIN sources src ON src.id = sb.source_id WHERE sb.measure_id = ${mid} AND src.document_id = ${doc}`);
    } else if (g.kind === 'successor') {
      const where = relationWhere(g, bind, mid);
      selects.push(`SELECT ${mid} AS measure_id, '' AS requirement_id, '' AS fact_id, rel.id AS field_id, '' AS assertion_id, rel.type AS label, rel.description AS quote, 'Gespeicherte Beziehung · Status: ' || COALESCE(rel.status, 'nicht angegeben') AS reason, '' AS origin, 0 AS conditional, ${refs('SELECT source_id FROM relation_sources WHERE relation_id = rel.id')} AS source_refs_json, '' AS subject_fact_id FROM relations rel WHERE ${where}`);
    } else if (g.kind === 'payment') {
      const where = paymentWhere(g, bind, mid);
      selects.push(`SELECT pay.measure_id, '' AS requirement_id, '' AS fact_id, pay.id AS field_id, '' AS assertion_id, pay.label, pay.conditions AS quote, 'Erfasster Einzelbetrag; Bedingungen beachten' AS reason, '' AS origin, 0 AS conditional, ${refs('SELECT source_id FROM payment_sources WHERE payment_id = pay.id AND measure_id = pay.measure_id')} AS source_refs_json, '' AS subject_fact_id FROM payments pay WHERE ${where}`);
    }
  }
  // Temporal absence cannot have a source proving nonexistence. Show only the
  // starting measure's documented sources, never fabricate an abolition proof.
  if (!selects.length) selects.push(`SELECT DISTINCT ms.measure_id, '' AS requirement_id, '' AS fact_id, ms.field AS field_id, '' AS assertion_id, 'Quelle der Maßnahmenfassung' AS label, src.quote, ${bind.add(state.groups.some(g => g.kind === 'later_absence') ? 'Belegt die Fassung; kein Nachweis einer späteren Abschaffung' : 'Allgemeiner Quellenbeleg der Maßnahmenfassung')} AS reason, '' AS origin, 0 AS conditional, json_array(src.id) AS source_refs_json, '' AS subject_fact_id FROM measure_sources ms JOIN sources src ON src.id = ms.source_id WHERE ms.measure_id = ${mid}`);
  const sql = `SELECT evidence.*,
  EXISTS (SELECT 1 FROM fact_positions fp WHERE fp.requirement_id = evidence.requirement_id AND fp.fact_id IN (evidence.fact_id, evidence.subject_fact_id) AND fp.alternative = 1) AS alternative,
  EXISTS (SELECT 1 FROM fact_positions fp WHERE fp.requirement_id = evidence.requirement_id AND fp.fact_id = evidence.fact_id AND fp.negated = 1) AS negated,
  (SELECT rel.status FROM relations rel WHERE rel.id = evidence.field_id) AS relation_status
FROM (\n${selects.join('\nUNION\n')}\n) evidence\nORDER BY requirement_id, fact_id, label`;
  return {sql, params: bind.params, displaySQL: renderSQL(sql, bind.params)};
}

export const QUERY_PRESETS = [
  {id: 'fertilisation-ban', label: 'Düngung verboten?', description: 'Finde Maßnahmen mit einer belegten Verbotsaussage zur Tätigkeit Düngen.',
    state: createQueryState({groups: [{kind: 'fact', action: 'fertilise', modality: 'prohibition'}]})},
  {id: 'liming-exception', label: 'Verbot – außer Kalkung?', description: 'Dieselbe Verbotsaussage muss die ausdrücklich gebundene Ausnahme Kalken besitzen.',
    state: createQueryState({groups: [{kind: 'fact', action: 'fertilise', modality: 'prohibition', exceptionRole: 'action', exceptionId: 'lime', exceptionMode: 'has'}]})},
  {id: 'mowing-calendar', label: 'Wann ist der erste Schnitt?', description: 'Erfasste Terminregelungen zum ersten Schnitt; Originaloperator und Beleg bleiben sichtbar.',
    state: createQueryState({groups: [{kind: 'fact', event: 'first_mowing', quantityDimension: 'date'}]})},
  {id: 'use-code', label: 'Ein bestimmter Nutzcode?', description: 'Einzelne Codes über ihre belegte Dokumentfassung finden.',
    state: createQueryState({groups: [{kind: 'usecode', matchMode: 'reference', code: ''}]})},
  {id: 'alternatives', label: 'Bewirtschaftung mit Wahlmöglichkeit?', description: 'Ausdrücklich modellierte ODER-Alternativen finden, ohne alle Zweige als Pflicht auszugeben.',
    state: createQueryState({groups: [{kind: 'fact', rulePosition: 'alternative'}]})},
  {id: 'area-payment', label: 'Flächenprämien vergleichen?', description: 'Jährliche Einzelbeträge je Hektar vergleichen; Spannen und Zusatzbedingungen prüfen.',
    state: createQueryState({groups: [{kind: 'payment', unit: 'ha', basis: 'area', paymentPeriod: 'year', min: '300'}]})},
  {id: 'successors', label: 'Welche Fassungen haben Nachfolger?', description: 'Gespeicherte, gegebenenfalls nur abgeleitete Nachfolgebeziehungen erkunden.',
    state: createQueryState({groups: [{kind: 'successor', type: 'successor', direction: 'incoming'}]})},
  {id: 'later-absence', label: 'Was fehlt im späteren Katalog?', description: 'Maßnahmenfamilien ohne erfasste spätere Fassung finden. Eine Abschaffung wird damit nicht behauptet.',
    state: createQueryState({region: 'BY', groups: [{kind: 'later_absence', laterPeriod: 'p2023', matchBy: 'family'}]})},
  {id: 'mapping-gaps', label: 'Wo bleiben Begriffe offen?', description: 'Indexierbare Fakten mit offener Begriffszuordnung für gezielte Nacharbeit finden.',
    state: createQueryState({groups: [{kind: 'fact', mappingStatus: 'unresolved'}]})},
  {id: 'input-restrictions', label: 'Düngung oder Pflanzenschutz verboten?', description: 'Ein ODER-Beispiel: Mindestens eine der beiden belegten Verbotsaussagen genügt.',
    state: createQueryState({combine: 'any', groups: [{kind: 'fact', action: 'fertilise', modality: 'prohibition'}, {kind: 'fact', action: 'apply_pesticides', modality: 'prohibition'}]})},
];

export const SQL_EXAMPLES = [
  {id: 'count-period', label: 'Maßnahmen je Bundesland und Periode', description: 'Zählt jede Maßnahmenfassung einmal je geltendem Land und Periode. Länderübergreifende Maßnahmen bleiben im Gesamtkatalog ein Datensatz; Länderzahlen sind deshalb nicht zu einer Gesamtzahl zu addieren.', sql: `SELECT r.name AS bundesland, p.label AS foerderperiode,
       COUNT(DISTINCT m.id) AS massnahmenfassungen
FROM measures m
JOIN measure_regions mr ON mr.measure_id = m.id
JOIN regions r ON r.id = mr.region
JOIN periods p ON p.id = m.period_id
WHERE COALESCE(m.status, '') NOT IN ('placeholder', 'external')
GROUP BY r.id, p.id
ORDER BY r.name, p.start_year`},
  {id: 'count-fertilisation-ban', label: 'Düngungsverbote im Periodenvergleich', description: 'Jede Maßnahmenfassung wird nur einmal gezählt, auch bei mehreren passenden Auflagen.', sql: `SELECT r.name AS bundesland, p.label AS foerderperiode,
       COUNT(DISTINCT m.id) AS massnahmen_mit_duengungsverbot
FROM measures m
JOIN measure_regions mr ON mr.measure_id = m.id
JOIN regions r ON r.id = mr.region
JOIN periods p ON p.id = m.period_id
WHERE COALESCE(m.status, '') NOT IN ('placeholder', 'external')
  AND EXISTS (
    SELECT 1 FROM measure_facts mf
    JOIN facts f ON f.requirement_id = mf.requirement_id AND f.id = mf.fact_id
    JOIN fact_subjects fs ON fs.requirement_id = f.requirement_id AND fs.fact_id = f.id
    WHERE mf.measure_id = m.id
      AND mf.applicability IN ('applicable', 'conditional')
      AND f.indexable = 1
      AND f.modality = 'prohibition'
      AND fs.action = 'fertilise'
  )
GROUP BY r.id, p.id
ORDER BY r.name, p.start_year`},
  {id: 'origin-count', label: 'Wie stark wirken gemeinsame Vorschriften?', description: 'Zählt Fassungen nach Herkunft und Anwendbarkeit. Gruppen können dieselbe Maßnahme enthalten; deshalb nicht addieren.', sql: `SELECT origin AS herkunft, applicability AS anwendbarkeit,
       COUNT(DISTINCT measure_id) AS betroffene_katalogfassungen,
       COUNT(*) AS fakt_massnahmen_bezuege
FROM measure_facts
GROUP BY origin, applicability
ORDER BY herkunft, anwendbarkeit`},
  {id: 'mapping-coverage', label: 'Welche Begriffe sind noch teilweise offen?', description: 'Alle Fakten nach Zuordnung und Suchqualität; ein Status ist keine menschliche Freigabe.', sql: `SELECT mapping_status AS begriffszuordnung,
       indexable AS in_fachlicher_suche,
       reason_code AS suchqualitaet,
       COUNT(*) AS einzelne_fakten
FROM facts
GROUP BY mapping_status, indexable, reason_code
ORDER BY mapping_status, indexable DESC`},
];

export function getQueryPresets(facets = {}) {
  return QUERY_PRESETS.map(preset => {
    const state = createQueryState(preset.state);
    if (preset.id === 'use-code') state.groups[0].code = queryOptions('usecode', facets)[0]?.id || '';
    if (preset.id === 'later-absence') {
      const periods = queryOptions('period', facets).sort((a, b) => Number(b.start_year) - Number(a.start_year));
      if (periods.length) state.groups[0].laterPeriod = periods[0].id;
    }
    return {...preset, state};
  });
}

function sqlLiteral(value) {
  if (value == null) return 'NULL';
  if (typeof value === 'number') { if (!Number.isFinite(value)) throw new QueryValidationError(['Ungültiger SQL-Zahlenwert.']); return String(value); }
  if (typeof value === 'boolean') return value ? '1' : '0';
  return "'" + String(value).replaceAll("'", "''") + "'";
}

/** Lexer for suggestions and parameter presentation; never an SQL evaluator. */
export function sqlTokens(sql) {
  const tokens = []; let i = 0;
  while (i < sql.length) {
    const start = i, c = sql[i];
    if (/\s/.test(c)) { i++; continue; }
    if (sql.startsWith('--', i)) { i = sql.indexOf('\n', i); if (i < 0) i = sql.length; tokens.push({type: 'comment', text: sql.slice(start, i), start, end: i}); continue; }
    if (sql.startsWith('/*', i)) { const end = sql.indexOf('*/', i + 2); i = end < 0 ? sql.length : end + 2; tokens.push({type: 'comment', text: sql.slice(start, i), start, end: i}); continue; }
    if (c === "'" || c === '"' || c === '`' || c === '[') {
      const end = c === '[' ? ']' : c; i++;
      while (i < sql.length) { if (sql[i++] === end) { if (sql[i] === end) { i++; continue; } break; } }
      tokens.push({type: c === "'" ? 'string' : 'quoted', text: sql.slice(start, i), start, end: i}); continue;
    }
    const parameter = sql.slice(i).match(/^[:@$][A-Za-z_][A-Za-z0-9_]*/);
    if (parameter) { i += parameter[0].length; tokens.push({type: 'parameter', text: parameter[0], start, end: i}); continue; }
    const word = sql.slice(i).match(/^[A-Za-z_][A-Za-z0-9_]*/);
    if (word) { i += word[0].length; tokens.push({type: 'word', text: word[0], start, end: i}); continue; }
    i++; tokens.push({type: 'symbol', text: c, start, end: i});
  }
  return tokens;
}

export function renderSQL(sql, params = {}) {
  let result = '', cursor = 0;
  for (const token of sqlTokens(sql)) if (token.type === 'parameter' && Object.hasOwn(params, token.text)) {
    result += sql.slice(cursor, token.start) + sqlLiteral(params[token.text]); cursor = token.end;
  }
  return result + sql.slice(cursor);
}

const KEYWORDS = new Set(('SELECT FROM WHERE JOIN LEFT RIGHT INNER OUTER CROSS ON AS AND OR NOT NULL IS IN EXISTS GROUP BY HAVING ORDER LIMIT OFFSET ASC DESC DISTINCT UNION ALL WITH RECURSIVE CASE WHEN THEN ELSE END').split(' '));
const SQL_SYNTAX = [
  ['AND ', 'Weitere Bedingung muss ebenfalls gelten.'], ['OR ', 'Alternative Bedingung; Klammern beachten.'],
  ['EXISTS (SELECT 1 FROM ', 'Mindestens ein gebundener Datensatz muss passen.'],
  ['NOT EXISTS (SELECT 1 FROM ', 'Kein passender Datensatz im erfassten Bestand; keine Quellenbehauptung.'],
  ['IS NULL', 'Kein gespeicherter Wert.'], ['IS NOT NULL', 'Ein Wert ist gespeichert.'],
];

function dictionaryTables(dictionary) {
  const values = Array.isArray(dictionary) ? dictionary : dictionary?.tables || [];
  return values.filter(t => t && t.name).map(t => ({...t, columns: (t.columns || []).map(c => typeof c === 'string' ? {name: c, label: c} : c)}));
}
function knownAliases(tokens, tables) {
  const aliases = new Map(), tableNames = new Set(tables.map(t => t.name));
  for (let i = 0; i < tokens.length - 1; i++) if (['FROM', 'JOIN'].includes(tokens[i].text.toUpperCase())) {
    const table = tokens[i + 1]?.text;
    if (!tableNames.has(table)) continue;
    aliases.set(table, table);
    let next = tokens[i + 2];
    if (next?.text.toUpperCase() === 'AS') next = tokens[i + 3];
    if (next?.type === 'word' && !KEYWORDS.has(next.text.toUpperCase())) aliases.set(next.text, table);
  }
  return aliases;
}

/** Context-aware, deterministic SQL suggestions. No user text leaves the page. */
export function suggestSQL(sql, cursor = sql.length, dictionary = [], facets = {}) {
  cursor = Math.max(0, Math.min(sql.length, cursor));
  const before = sql.slice(0, cursor), tokens = sqlTokens(before), last = tokens.at(-1);
  const wholeTokens = sqlTokens(sql), covering = wholeTokens.find(t => t.start < cursor && t.end >= cursor);
  if (covering?.type === 'comment') return {from: cursor, to: cursor, options: []};
  const tables = dictionaryTables(dictionary), aliases = knownAliases(wholeTokens.filter(t => !['string', 'comment'].includes(t.type)), tables);
  const fragment = before.match(/[A-Za-z_][A-Za-z0-9_]*$/)?.[0] || '';
  let from = cursor - fragment.length, to = cursor, prefix = fragment.toLowerCase(), options = [];
  const add = (label, insertText, detail, kind = 'syntax') => options.push({label, insertText, detail: detail || '', kind});
  const previous = tokens.filter(t => t.end <= from && t.type !== 'comment').at(-1)?.text?.toUpperCase() || '';
  const allContext = before.slice(0, from).trimEnd();
  const qualified = allContext.match(/([A-Za-z_][A-Za-z0-9_]*)\.$/);
  const operand = !fragment && before.match(/\b([A-Za-z_][A-Za-z0-9_]*)\.([A-Za-z_][A-Za-z0-9_]*)\s+$/);
  const equality = before.match(/(?:\b([A-Za-z_][A-Za-z0-9_]*)\.)?\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|<>|!=)\s*'?([^']*)$/);
  if (equality) {
    const column = equality[2], valueFragment = equality[3];
    const tableNames = [...new Set(aliases.values())];
    const tableName = equality[1] ? aliases.get(equality[1]) || equality[1] : tableNames.length === 1 ? tableNames[0] : null;
    let field = {action: 'action', material: 'material', topic: 'topic', method: 'method', object: 'object', property: 'property',
      reference: 'reference', modality: 'modality', region: 'region', period_id: 'period', scheme: 'scheme', origin: 'origin',
      mapping_status: 'mappingStatus', role: 'role', meaning: 'meaning', basis: 'basis'}[column];
    if (column === 'code') field = tableName === 'land_use_codes' ? 'usecode' : null;
    if (column === 'unit') field = tableName === 'payments' ? 'paymentUnit' : tableName === 'facts' ? 'quantityUnit' : null;
    if (column === 'basis' && tableName === 'payments') field = 'paymentBasis';
    if (column === 'kind' && tableName === 'payments') field = 'paymentKind';
    if (column === 'id' && tableName === 'regions') field = 'region';
    if (column === 'id' && tableName === 'periods') field = 'period';
    if (field) {
      const quoteAt = before.lastIndexOf("'");
      const lastEquals = Math.max(before.lastIndexOf('='), before.lastIndexOf('<>'), before.lastIndexOf('!='));
      const openedQuote = quoteAt > lastEquals;
      from = openedQuote ? quoteAt : cursor - valueFragment.length;
      to = cursor;
      // Replace an existing following quote too, avoiding duplicate quotes.
      if (sql[to] === "'") to++;
      prefix = valueFragment.toLowerCase();
      for (const option of queryOptions(field, facets)) if (!prefix || [option.id, option.label, ...(option.aliases || []), ...(option.hidden_aliases || [])].join(' ').toLowerCase().includes(prefix))
        add(option.id, sqlLiteral(option.id), option.label + (option.definition ? ' · ' + option.definition : ''), 'value');
      if (options.length) return {from, to, options: options.slice(0, 30)};
    }
  }
  if (covering?.type === 'string') return {from: cursor, to: cursor, options: []};
  if (operand && tables.some(t => t.name === aliases.get(operand[1]) && t.columns.some(c => c.name === operand[2]))) {
    for (const [text, detail] of [['= ', 'Ist gleich.'], ['<> ', 'Ist ungleich.'], ['>= ', 'Ist mindestens so groß.'], ['<= ', 'Ist höchstens so groß.'],
      ['IN (', 'Einer von mehreren ausdrücklich angegebenen Werten.'], ['BETWEEN ', 'In einem Bereich einschließlich seiner Grenzen.'],
      ['IS NULL', 'Kein gespeicherter Wert; kein Beweis für Abwesenheit in der Quelle.'], ['IS NOT NULL', 'Ein Wert ist gespeichert.']]) add(text.trim(), text, detail, 'operator');
  } else if (qualified) {
    const table = tables.find(t => t.name === aliases.get(qualified[1]) || t.name === qualified[1]);
    for (const column of table?.columns || []) add(column.name, column.name, [column.label, column.description].filter(Boolean).join(' · '), 'column');
  } else if (['FROM', 'JOIN'].includes(previous)) {
    for (const table of tables) add(table.name, table.name + ' ', table.label + (table.description ? ' · ' + table.description : ''), 'table');
  } else if (!before.trim() || (!tokens.some(t => t.text.toUpperCase() === 'SELECT') && /^\s*[A-Za-z_]*$/.test(before))) {
    add('SELECT', 'SELECT ', 'Welche Spalten sollen im Ergebnis erscheinen?');
    add('WITH', 'WITH ', 'Eine benannte Teilabfrage als Baustein definieren.');
  } else {
    for (const [alias, name] of aliases) {
      if (alias === name && [...aliases.entries()].some(([a, n]) => n === name && a !== name)) continue;
      const table = tables.find(t => t.name === name);
      for (const column of table?.columns || []) add(alias + '.' + column.name, alias + '.' + column.name, [table.label, column.label, column.description].filter(Boolean).join(' · '), 'column');
    }
    if (!aliases.size) for (const table of tables) add(table.name + '.*', table.name + '.*', table.label, 'column');
    if (previous === 'SELECT') {
      add('DISTINCT', 'DISTINCT ', 'Doppelte Ergebniszeilen zusammenfassen.');
      add('COUNT(*)', 'COUNT(*)', 'Passende Zeilen zählen; bei Joins auf Mehrfachbelege achten.');
    }
    if (['WHERE', 'AND', 'OR', 'ON', '('].includes(previous)) for (const [text, detail] of SQL_SYNTAX.filter(([s]) => s.includes('EXISTS'))) add(text.trim(), text, detail);
    else for (const [text, detail] of SQL_SYNTAX) add(text.trim(), text, detail);
    for (const [text, detail] of [['WHERE ', 'Ergebnis auf Bedingungen einschränken.'], ['FROM ', 'Aus welcher Tabelle kommen die Daten?'], ['JOIN ', 'Eine belegte Beziehung zwischen Tabellen verwenden.'], ['GROUP BY ', 'Ergebnisse nach Merkmalen zusammenfassen.'], ['ORDER BY ', 'Ergebnisse sortieren.'], ['LIMIT 100', 'Die Ausgabe auf 100 Zeilen begrenzen.']]) add(text.trim(), text, detail);
  }
  const seen = new Set();
  options = options.filter(option => {
    const match = !prefix || option.label.toLowerCase().startsWith(prefix) || option.detail.toLowerCase().includes(prefix);
    if (!match || seen.has(option.insertText)) return false;
    seen.add(option.insertText); return true;
  });
  return {from, to, options: options.slice(0, 40)};
}

export function sqlCompletions(sql, cursor, {dictionary = [], facets = {}} = {}) {
  const result = suggestSQL(sql, cursor, dictionary, facets);
  return result.options.map(option => ({...option, text: option.insertText, description: option.detail, from: result.from, to: result.to}));
}
