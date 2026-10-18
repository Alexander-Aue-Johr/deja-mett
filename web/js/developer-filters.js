/** Exact technical filters over the current catalogue records.
 * These never search labels, synthesized search facets or archived facts.
 * Subject and coverage restrictions must belong to the same active requirement.
 */
export const DEVELOPER_FILTER_KEYS = ['devVersion', 'devSubject', 'devCoverageNote'];
export const COVERAGE_NOTE_MISSING = 'status:missing';
export const COVERAGE_NOTE_EMPTY = 'status:empty';

export function developerFilterDefaults() {
  return {developerMode:false, devVersion:'', devSubject:'', devCoverageNote:''};
}

export function normalizeDeveloperFilters(input={}) {
  const result=developerFilterDefaults();
  result.developerMode=input.developerMode===true || input.developerMode==='1' || input.developerMode==='true';
  if(result.developerMode)for(const key of DEVELOPER_FILTER_KEYS) {
    if(typeof input[key]==='string')result[key]=input[key];
  }
  return result;
}

export function coverageNoteValue(requirement) {
  const value=requirement.structured?.coverage_note;
  if(value==null)return COVERAGE_NOTE_MISSING;
  return typeof value==='string'&&value.trim()===''?COVERAGE_NOTE_EMPTY:'note:'+String(value);
}

export function coverageNoteLabel(value) {
  if(value===COVERAGE_NOTE_MISSING)return 'coverage_note fehlt';
  if(value===COVERAGE_NOTE_EMPTY)return 'coverage_note ist leer';
  return String(value||'').replace(/^note:/,'');
}

function factAppliesTo(fact,measure) {
  const full=String(measure.code||'');
  const codes=[...new Set(full.match(/[A-Za-z]*\d+[A-Za-z]?/g)||[full].filter(Boolean))];
  const {measure_codes:yes,excluded_measure_codes:no}=fact.applies_to||{};
  return (!yes?.length||yes.includes(full)||codes.some(code=>yes.includes(code))) &&
    (!no?.length||!(no.includes(full)||(codes.length&&codes.every(code=>no.includes(code)))));
}

const recordCache=new WeakMap();
function requirementRecords(measure) {
  if(recordCache.has(measure))return recordCache.get(measure);
  const result=[];
  for(const requirement of measure.requirements||[]) {
    if(requirement.lifecycle?.status==='superseded')continue;
    const subjects=new Map();
    function visit(subject) {
      if(!subject||typeof subject!=='object'||Array.isArray(subject))return;
      if(typeof subject.id==='string'&&subject.id) {
        if(!subjects.has(subject.id))subjects.set(subject.id,new Set());
        if(typeof subject.label==='string'&&subject.label)subjects.get(subject.id).add(subject.label);
      }
      for(const item of subject.items||[])visit(item);
    }
    for(const fact of requirement.structured?.facts||[])if(factAppliesTo(fact,measure))visit(fact.subject);
    result.push({requirement,subjects,coverage:coverageNoteValue(requirement)});
  }
  recordCache.set(measure,result);
  return result;
}

function recordMatches(record,filters) {
  return (!filters.devSubject||record.subjects.has(filters.devSubject)) &&
    (!filters.devCoverageNote||record.coverage===filters.devCoverageNote);
}

export function matchingDeveloperRequirements(measure,input={}) {
  const filters=normalizeDeveloperFilters(input);
  if(!filters.developerMode||!filters.devSubject&&!filters.devCoverageNote)return [];
  return requirementRecords(measure).filter(record=>recordMatches(record,filters)).map(record=>record.requirement);
}

export function measureMatchesDeveloperFilters(measure,input={}) {
  const filters=normalizeDeveloperFilters(input);
  if(!filters.developerMode)return true;
  // A catalogue version is an identifier, never a decimal number or a date.
  if(filters.devVersion&&measure.version!==filters.devVersion)return false;
  return !filters.devSubject&&!filters.devCoverageNote ||
    requirementRecords(measure).some(record=>recordMatches(record,filters));
}

/** Self-excluding facets, with counts of distinct measures, not fact counts. */
export function buildDeveloperFilterOptions(measures,input,filterMeasures) {
  const filters=normalizeDeveloperFilters(input),result={devVersion:[],devSubject:[],devCoverageNote:[]};
  if(!filters.developerMode)return result;
  for(const field of DEVELOPER_FILTER_KEYS) {
    const state={...input,...filters,[field]:''},options=new Map();
    for(const measure of filterMeasures(measures,state)) {
      const seen=new Set();
      function add(value,label,labels=[]) {
        if(!value)return;
        if(!options.has(value))options.set(value,{value,label,count:0,labels:new Set()});
        const option=options.get(value);
        for(const item of labels)option.labels.add(item);
        if(!seen.has(value)){option.count++;seen.add(value);}
      }
      if(field==='devVersion') {
        if(typeof measure.version==='string')add(measure.version,measure.version);
      } else for(const record of requirementRecords(measure)) {
        if(!recordMatches(record,state))continue;
        if(field==='devSubject')for(const [id,labels] of record.subjects)add(id,id,labels);
        else add(record.coverage,coverageNoteLabel(record.coverage));
      }
    }
    result[field]=[...options.values()].map(option=>({...option,labels:[...option.labels].sort((a,b)=>a.localeCompare(b,'de'))}));
    result[field].sort(field==='devCoverageNote'
      ?(a,b)=>b.count-a.count||a.label.localeCompare(b.label,'de')
      :(a,b)=>a.label.localeCompare(b.label,'de',{numeric:true}));
  }
  return result;
}
