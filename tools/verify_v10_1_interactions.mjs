#!/usr/bin/env node
/** HTTP-delivered original app and handlers, with an explicitly limited DOM fixture. */
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import crypto from 'node:crypto';
import {fileURLToPath} from 'node:url';
import {createFilterHarness} from '../tests/helpers/filter-harness.mjs';
import {filterMeasures,developerFilterOptions,matchingDeveloperRequirements} from '../web/js/model.js';
import {CSV_COLUMNS,measuresToCSV} from '../web/js/csv-export.js';

const args=process.argv.slice(2);
function argument(name,fallback){const index=args.indexOf(name);return index<0?fallback:args[index+1];}
const baseURL=argument('--url');
if(!baseURL)throw new Error('Use --url with the application, or use run_v10_1_interactions.py to start it.');
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const output=path.resolve(argument('--report',path.join(root,'docs/qa/interactions-v10-1.json')));
const h=await createFilterHarness({baseURL});
const checks=[],extraHTTP=[],ids=rows=>rows.map(row=>row.id).sort();
const live=h.catalogue.measures.filter(row=>!['placeholder','external'].includes(row.status));
function save(name,details={}){checks.push({name,result:'passed',...details});console.log(JSON.stringify({name,result:'passed',...Object.fromEntries(Object.entries(details).filter(([key])=>key.endsWith('_count')))}));}
function snapshot(){return {state:h.state(),url:h.hash(),ids:h.ids()};}
function renderMatches(){assert.deepEqual(h.renderedIds(),h.ids(),'Original result pages must match the executed filters.');}
async function canonicalHTTP(relative){
  const response=await fetch(new URL(relative,baseURL));assert.ok(response.ok);
  const bytes=Buffer.from(await response.arrayBuffer());assert.ok(bytes.equals(fs.readFileSync(path.join(root,'web',relative))),relative+' differs over HTTP');
  extraHTTP.push({path:relative,status:response.status,bytes:bytes.length,sha256:crypto.createHash('sha256').update(bytes).digest('hex'),matches_local_bytes:true});
  return bytes;
}
async function verifyCSV(expected,context){
  h.click('action','export-csv');const download=(await h.downloads()).at(-1);
  assert.ok(download.clicked);assert.equal(download.filename,'deja-mett-massnahmen.csv');
  const text=download.bytes.toString('utf8');assert.ok(text.startsWith('\uFEFF'));
  const rows=text.slice(1).trimEnd().split('\r\n').map(line=>[...line.matchAll(/"((?:[^"]|"")*)"(?:;|$)/g)].map(match=>match[1].replace(/""/g,'"')));
  assert.deepEqual(rows[0],CSV_COLUMNS.map(column=>column.label));
  assert.equal(rows.length,expected.length+1);assert.deepEqual(rows.slice(1).map(row=>row[0]).sort(),ids(expected));
  assert.equal(text,measuresToCSV(expected,h.catalogue));
  return {context,row_count:expected.length,column_count:rows[0].length,ids:ids(expected),sha256:crypto.createHash('sha256').update(download.bytes).digest('hex')};
}

assert.equal(h.catalogue.release_version,'10.1.0');assert.equal(h.catalogue.catalog_version,'0.10');
assert.ok(h.catalogue.measures.length>400);
assert.ok(h.catalogue.measures.every(measure=>typeof measure.version==='string'&&measure.version==='0.10'));
await canonicalHTTP('developer-controls.css');await canonicalHTTP('js/developer-filters.js');
const changelog=JSON.parse(await canonicalHTTP('data/canonical/changelog.json'));
assert.deepEqual(changelog,h.catalogue.changelog);
const canonicalRequirements=await canonicalHTTP('data/canonical/requirements.json');
assert.ok(canonicalRequirements.equals(fs.readFileSync(path.join(root,'data/requirements.json'))));
assert.equal(h.developerMode(),false);assert.doesNotMatch(h.panel(),/data-filter="dev(?:Version|Subject|CoverageNote)"/);
renderMatches();const unfiltered=h.ids();assert.deepEqual(unfiltered,ids(live));
save('actual_http_boot_and_catalogue_string_version',{measure_count:h.catalogue.measures.length,visible_measure_count:live.length,
  release:'10.1.0',catalogue_version:'0.10',synthetic_versions_in_runtime:false});

h.click('action','toggle-developer-mode');assert.equal(h.developerMode(),true);
assert.equal(h.storage.get('deja-mett.developer-mode'),'1');
for(const field of ['devVersion','devSubject','devCoverageNote'])assert.ok(h.panel().includes(`data-filter="${field}"`));
const versionSelect=h.panel().match(/<select\b[^>]*data-filter="devVersion"[^>]*>([\s\S]*?)<\/select>/)?.[1];
assert.ok(versionSelect);assert.deepEqual([...versionSelect.matchAll(/<option value="([^"]*)"/g)].map(match=>match[1]).filter(Boolean),['0.10']);
h.change('filter','devVersion','0.10');assert.deepEqual(h.ids(),unfiltered);
assert.match(h.hash(),/developerMode=1/);assert.match(h.hash(),/devVersion=0.10/);
const choices=h.searchDeveloperSubject('plot_area');assert.match(choices,/value="plot_area"/);
assert.doesNotMatch(choices,/value="mowing_date"/);assert.deepEqual(h.ids(),unfiltered);
h.change('filter','devSubject','plot_area');renderMatches();
const subject=snapshot();assert.ok(subject.ids.length>0&&subject.ids.length<unfiltered.length);
assert.match(h.html('catalogue-results'),/Zur passenden Auflage/);
assert.match(h.html('catalogue-results'),/Katalog 0\.10/);
save('developer_mode_version_and_exact_subject',{subject_match_count:subject.ids.length,query:subject,
  note:'Search in the Subject picker changes choices only. Applying the offered canonical ID filters current facts, including subject.items.'});

const notes=developerFilterOptions(live,h.state()).devCoverageNote;assert.ok(notes.length);
const note=notes[0];h.developerCoverage(note.value);renderMatches();
assert.equal(h.ids().length,note.count);
const expected=filterMeasures(live,h.state());
assert.ok(expected.every(measure=>matchingDeveloperRequirements(measure,h.state()).length));
const withCoverage=snapshot(),restored=h.readFilters(withCoverage.url.split('?')[1]);
for(const field of ['devVersion','devSubject','devCoverageNote','developerMode'])assert.deepEqual(restored[field],withCoverage.state[field]);
h.setRoute('measures',withCoverage.url.split('?')[1]);assert.deepEqual(h.ids(),withCoverage.ids);renderMatches();
const selectedCSV=await verifyCSV(expected,'measures: catalogue version + Subject + exact coverage note');
h.reset();assert.equal(h.state().developerMode,true);
for(const field of ['devVersion','devSubject','devCoverageNote'])assert.equal(h.state()[field],'');
assert.deepEqual(h.ids(),unfiltered);
save('exact_coverage_same_requirement_url_and_csv',{coverage_value_count:notes.length,selected_measure_count:expected.length,
  query:withCoverage,offered_notes:notes.map(row=>({value:row.value,count:row.count})),csv:selectedCSV,
  absence_contract:'Missing and empty notes are separate choices only when those actual values occur; unreviewed data is not treated as reviewed absence.'});

h.setRoute('combinations','region=BY&period=p2023&program=VNP');
const combinationBaseline=h.comboIds();assert.ok(combinationBaseline.length>10);
h.change('filter','devVersion','0.10');h.change('filter','devSubject','plot_area');
const matrixExpected=filterMeasures(live,h.state()),matrixIds=ids(matrixExpected);
assert.ok(matrixIds.length>0&&matrixIds.length<combinationBaseline.length);
assert.deepEqual(h.comboIds(),matrixIds);
const matrixHTML=h.html('combo-body');
const columns=[...matrixHTML.matchAll(/<a class="th-link"[^>]*href="#measure\?id=([^"&]+)"/g)].map(match=>decodeURIComponent(match[1])).sort();
const rows=[...matrixHTML.matchAll(/<th scope="row"><a href="#measure\?id=([^"&]+)"/g)].map(match=>decodeURIComponent(match[1])).sort();
assert.deepEqual(columns,matrixIds);assert.deepEqual(rows,matrixIds);
const matrixURL=h.hash();h.setRoute('combinations',matrixURL.split('?')[1]);assert.deepEqual(h.comboIds(),matrixIds);
const matrixCSV=await verifyCSV(matrixExpected,'combinations: both axes with catalogue version + Subject');
h.click('action','toggle-developer-mode');
assert.equal(h.developerMode(),false);assert.deepEqual(h.comboIds(),combinationBaseline);
assert.equal(h.state().region,'BY');assert.equal(h.state().period,'p2023');assert.equal(h.state().program,'VNP');
for(const field of ['devVersion','devSubject','devCoverageNote'])assert.equal(h.state()[field],'');
assert.doesNotMatch(h.hash(),/devVersion|devSubject|devCoverageNote/);
assert.doesNotMatch(h.panel(),/data-filter="dev(?:Version|Subject|CoverageNote)"/);
save('combination_axes_csv_and_exit_without_hidden_filters',{baseline_count:combinationBaseline.length,filtered_count:matrixIds.length,
  query_url:matrixURL,ids:matrixIds,csv:matrixCSV});

h.setRoute('changelog');let html=h.html();
const versions=[...html.matchAll(/data-changelog-version="([^"]+)"/g)].map(match=>match[1]);
assert.deepEqual(versions,Array.from({length:10},(_,index)=>'0.'+(10-index)));
assert.equal((html.match(/data-action="toggle-developer-mode"/g)||[]).length,2);
assert.match(html,/class="changelog-addendum"/);assert.match(html,/Nachtrag zur Katalogversion 0\.10/);
assert.doesNotMatch(html,/<a[^>]+href="(?:\.\.\/)?docs\//);
h.setRoute('changelog','version=0.1');assert.match(h.html(),/href="#changelog\?version=0.1" aria-current="true"/);
h.click('action','toggle-developer-mode');assert.equal(h.developerMode(),true);
const reloaded=await createFilterHarness({baseURL,storage:h.storage});
assert.equal(reloaded.developerMode(),true);assert.match(reloaded.panel(),/data-filter="devSubject"/);
assert.equal(reloaded.state().devSubject,'');assert.equal(reloaded.state().devCoverageNote,'');
reloaded.click('action','toggle-developer-mode');
assert.equal(reloaded.storage.get('deja-mett.developer-mode'),'0');assert.deepEqual(reloaded.ids(),unfiltered);
save('ten_changelog_versions_addendum_and_locally_persistent_toggle',{changelog_entry_count:versions.length,versions,
  persistence:'Original localStorage reads/writes through a storage fixture; a new app boot sees the setting.',
  historical_scope:'0.1–0.10 are Changelog identifiers. Every real measure in this release carries only 0.10.'});

// Exercise a saved URL that opts in visibly, then an explicit opt-out. The absent
// Subject ID is an invalid saved-filter probe, not a synthetic catalogue record.
h.setRoute('measures','developerMode=1&devVersion=0.10&devSubject=__qa_missing_saved_subject__');
assert.equal(h.developerMode(),true);assert.equal(h.ids().length,0);assert.match(h.panel(),/aktuell keine Treffer/);
h.setRoute('measures','developerMode=0&devVersion=0.10&devSubject=__qa_missing_saved_subject__');
assert.equal(h.developerMode(),false);assert.deepEqual(h.ids(),unfiltered);assert.equal(h.state().devSubject,'');
save('explicit_mode_url_and_safe_unavailable_saved_selection',{restored_measure_count:h.ids().length,
  probe_kind:'Unavailable saved Subject value; no invented or injected measure record.'});

const report={release:h.catalogue.release_version,catalogue_version:h.catalogue.catalog_version,result:'passed',
  check_count:checks.length,checks,requirements_sha256:crypto.createHash('sha256').update(canonicalRequirements).digest('hex'),
  delivered:[...h.delivered,...reloaded.delivered],additional_http_checks:extraHTTP,
  scope:'Real start.py HTTP delivery and byte-verified original app modules; original app boot, rendered HTML and delegated handlers executed in the maintained explicit DOM fixture.',
  limitations:['This is not native browser rendering or visual layout certification.',
    'SourceWorkspace and localStorage are explicit fixtures; the runtime files and canonical catalogue are delivered by the real application.',
    'The unchanged Windows launcher is checked separately as configuration; it is not executed on Windows here.']};
fs.mkdirSync(path.dirname(output),{recursive:true});fs.writeFileSync(output,JSON.stringify(report,null,2)+'\n');
console.log(JSON.stringify({result:report.result,release:report.release,catalogue_version:report.catalogue_version,
  checks:checks.length,visible_measures:live.length,report:output}));
