/** Original application boot, emitted controls and original event handlers.
 * The DOM fixture verifies behaviour; it makes no native layout assertion.
 */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {createFilterHarness} from './helpers/filter-harness.mjs';
import {filterMeasures,developerFilterOptions,matchingDeveloperRequirements} from '../web/js/model.js';
import {measuresToCSV} from '../web/js/csv-export.js';

const read=path=>JSON.parse(fs.readFileSync(new URL('../'+path,import.meta.url),'utf8'));
const input=read('web/data/catalog.json');
for(const key of ['requirements','classification_assertions','classification_filter_policy','changelog'])input[key]=read('data/'+key+'.json');
input.measures=fs.readdirSync(new URL('../data/measures/',import.meta.url)).filter(n=>n.endsWith('.json')).map(n=>read('data/measures/'+n));
const create=(options={})=>createFilterHarness({catalogue:input,...options});
const live=h=>h.catalogue.measures.filter(m=>!['placeholder','external'].includes(m.status));
const ids=rows=>rows.map(m=>m.id).sort();
const storageKey='deja-mett.developer-mode';

test('Global developer switch is off by default, persists locally and works on Changelog',async()=>{
  const storage=new Map(),h=await create({storage});
  assert.equal(h.developerMode(),false);assert.doesNotMatch(h.panel(),/data-filter="dev(?:Version|Subject|CoverageNote)"/);
  assert.match(h.html(),/role="switch" aria-checked="false" data-action="toggle-developer-mode"/);
  h.setRoute('changelog');
  assert.equal((h.html().match(/data-action="toggle-developer-mode"/g)||[]).length,2);
  h.click('action','toggle-developer-mode');
  assert.equal(h.developerMode(),true);assert.equal(storage.get(storageKey),'1');
  h.setRoute('measures');
  for(const field of ['devVersion','devSubject','devCoverageNote'])assert.ok(h.panel().includes(`data-filter="${field}"`));
  const next=await create({storage});assert.equal(next.developerMode(),true);
  next.setRoute('changelog');next.click('action','toggle-developer-mode');
  assert.equal(next.developerMode(),false);assert.equal(storage.get(storageKey),'0');
  next.setRoute('measures');assert.doesNotMatch(next.panel(),/data-filter="devSubject"/);
});

test('Version, exact Subject and coverage selections round-trip, show evidence and export the same measures',async()=>{
  const h=await create();h.click('action','toggle-developer-mode');
  h.change('filter','devVersion','0.10');assert.equal(h.ids().length,live(h).length);
  h.change('filter','devSubject','plot_area');
  const note=developerFilterOptions(live(h),h.state()).devCoverageNote[0];assert.ok(note);
  h.developerCoverage(note.value);
  const expected=filterMeasures(live(h),h.state());assert.ok(expected.length>0&&expected.length<live(h).length);
  assert.deepEqual(h.ids(),ids(expected));assert.deepEqual(h.renderedIds(),ids(expected));
  assert.ok(expected.every(m=>matchingDeveloperRequirements(m,h.state()).length));
  assert.match(h.html('catalogue-results'),/Zur passenden Auflage/);
  assert.match(h.html('catalogue-results'),/Katalog 0\.10/);
  const params=h.hash().split('?')[1],state=h.readFilters(params);
  assert.equal(state.developerMode,true);assert.equal(state.devVersion,'0.10');assert.equal(state.devSubject,'plot_area');assert.equal(state.devCoverageNote,note.value);
  h.setRoute('measures',params);assert.deepEqual(h.ids(),ids(expected));
  h.click('action','export-csv');const downloads=await h.downloads();
  assert.equal(downloads.length,1);assert.equal(downloads[0].bytes.toString(),measuresToCSV(expected,h.catalogue));
  h.reset();assert.equal(h.state().developerMode,true);assert.equal(h.state().devSubject,'');assert.equal(h.state().devCoverageNote,'');assert.equal(h.state().devVersion,'');assert.equal(h.ids().length,live(h).length);
  h.change('filter','devSubject','plot_area');h.click('action','toggle-developer-mode');
  assert.equal(h.state().developerMode,false);assert.equal(h.ids().length,live(h).length);assert.doesNotMatch(h.hash(),/devSubject|devCoverageNote|devVersion/);
  h.click('action','toggle-developer-mode');assert.equal(h.state().devSubject,'','Switching back on cannot silently revive a hidden restriction');
});

test('Combination matrix and CSV use the same developer-filtered set and clear it on exit',async()=>{
  const h=await create({initialHash:'#combinations?region=BY&period=p2023&program=VNP&developerMode=1'});
  const original=h.comboIds();assert.ok(original.length>10);
  h.change('filter','devVersion','0.10');h.change('filter','devSubject','plot_area');
  const expected=filterMeasures(live(h),h.state());assert.ok(expected.length>0&&expected.length<original.length);
  assert.deepEqual(h.comboIds(),ids(expected));assert.ok(h.hash().startsWith('#combinations?'));
  assert.match(h.html('combo-body'),new RegExp(expected.length+' Maßnahmen'));
  const params=h.hash().split('?')[1];h.setRoute('combinations',params);assert.deepEqual(h.comboIds(),ids(expected));
  h.click('action','export-csv');assert.equal((await h.downloads())[0].bytes.toString(),measuresToCSV(expected,h.catalogue));
  h.click('action','toggle-developer-mode');assert.deepEqual(h.comboIds(),original);assert.equal(h.state().region,'BY');assert.equal(h.state().program,'VNP');
});

test('Explicit URL mode is restored visibly; inactive and unavailable technical filters are safe',async()=>{
  // 0.1 is an unavailable saved-query probe. No real measure is assigned 0.1.
  const storage=new Map([[storageKey,'0']]);
  const h=await create({storage,initialHash:'#measures?developerMode=1&devVersion=0.1&devSubject=not_in_catalogue'});
  assert.equal(h.developerMode(),true);assert.equal(storage.get(storageKey),'1');assert.equal(h.ids().length,0);
  assert.match(h.panel(),/not_in_catalogue.*aktuell keine Treffer/);
  assert.match(h.panel(),/value="0.1" selected/);
  h.setRoute('measures','developerMode=0&devVersion=0.1&devSubject=not_in_catalogue');
  assert.equal(h.developerMode(),false);assert.equal(h.ids().length,live(h).length);assert.equal(h.state().devSubject,'');
  h.setRoute('measures','devSubject=not_in_catalogue');assert.equal(h.ids().length,live(h).length);
  h.change('filter','devSubject','injected');assert.equal(h.state().devSubject,'');
});

test('Changelog renders all ten ordered versions and separates the current addendum',async()=>{
  const legacy=structuredClone(input);delete legacy.changelog.commits;
  const h=await create({catalogue:legacy});h.setRoute('changelog');const html=h.html();
  assert.deepEqual([...html.matchAll(/data-changelog-version="([^"]+)"/g)].map(m=>m[1]),['0.10','0.9','0.8','0.7','0.6','0.5','0.4','0.3','0.2','0.1']);
  assert.match(html,/Nachtrag zur Katalogversion 0\.10/);assert.match(html,/class="changelog-addendum"/);
  assert.match(html,/Förderperiode und Dokumentfassung/);assert.match(html,/href="#changelog" aria-current="page"/);
  assert.doesNotMatch(html,/<a[^>]+href="(?:\.\.\/)?docs\//,'Unpublished project evidence paths must not be broken browser links');
  h.setRoute('changelog','version=0.1');assert.match(h.html(),/href="#changelog\?version=0.1" aria-current="true"/);
});

test('Searching the technical Subject picker changes choices without applying a hidden filter',async()=>{
  const h=await create({initialHash:'#measures?developerMode=1'}),before=h.ids();
  const options=h.searchDeveloperSubject('plot_area');
  assert.match(options,/value="plot_area"/);assert.doesNotMatch(options,/value="mowing_date"/);
  assert.deepEqual(h.ids(),before);assert.equal(h.state().devSubject,'');
  const unavailable=h.searchDeveloperSubject('never_existing_subject_74905');
  assert.equal((unavailable.match(/<option/g)||[]).length,1);
  assert.deepEqual(h.ids(),before);
  h.reset();assert.doesNotMatch(h.panel(),/value="never_existing_subject_74905"/);
});
