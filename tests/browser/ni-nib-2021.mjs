import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {existsSync} from 'node:fs';
import path from 'node:path';
import {fileURLToPath, pathToFileURL} from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
export const projectRoot = [process.env.DEJA_METT_PROJECT, path.resolve(here, '../..'), path.resolve(here, '../../work/project')]
  .filter(Boolean).find(root => existsSync(path.join(root, 'web/js/model.js')));
if (!projectRoot) throw new Error('Set DEJA_METT_PROJECT to the current SCE project root.');
const {prepareCatalogue, classificationEvidence} = await import(pathToFileURL(path.join(projectRoot, 'web/js/model.js')));
const {selectClassificationLabels, defaultClassificationLabelPreferences} = await import(pathToFileURL(path.join(projectRoot, 'web/js/classification-labels.js')));
const prefix = 'ni-2014-nib-aum-';
const editionPattern = /^ni-2014-nib-aum-.+-2021$/;
const mid = code => prefix + code.toLowerCase().replaceAll('.', '-') + '-2021';
const expectedCodes = [
  'BV1','BV2','BV3','AL1','AL2','AL2.1','AL2.2','AL3','AL4','AL5',
  'BS1','BS1.1','BS1.2','BS2','BS3','BS4','BS5','BS6','BS7','BS7.1','BS7.2','BS8','BS9',
  'GL1','GL1.1','GL1.2','GL2','GL2.1','GL2.2','GL3','GL3.1','GL3.2','GL4','GL5','GL5.1','GL5.2','GL5.3',
  'BB1','BB2','NG1','NG2','NG3','NG4',
];

/** Exercises original app loaders, source workspaces and the real sql.js worker. */
export async function checkNiNib2021({page, url, report, check, screenshot}) {
  const raw = JSON.parse(await fs.readFile(path.join(projectRoot, 'web/data/catalog.json'), 'utf8'));
  const data = prepareCatalogue(raw);
  const measures = data.measures.filter(m => editionPattern.test(m.id));
  const schemes = ['capri', 'jrc', 'jrc_csp', 'eurostat_animals'];
  const sourceDoc = 'doc-ni-nib-aum-2014-fassung-2021';
  const annexDoc = 'doc-supp-ni-nib-aum-anlagen-2019';
  const bsIds = new Set(measures.filter(m => m.code.startsWith('BS')).map(m => m.id));
  report.limitations.push('Historical catalogue/source-flow regression: no individual parcel eligibility, archived annual map overlay or authority approval is adjudicated.');
  report.limitations.push('The suite covers all 43 measure records and numbered annexes 1–19, including the 2020 replacement point table and appendix; per-check results record actual execution. Browser navigation does not replace the separate page-image legal extraction review.');
  const closeSource = async () => {
    const button = page.locator('[data-source-ui="close"]');
    if (await button.isVisible()) await button.click();
  };
  const hook = () => page.evaluate(async () => {
    if (window.__niNibHook) return;
    const {SourceWorkspace} = await import('./js/source-workspace.js');
    for (const name of ['open', 'openJson']) {
      const original = SourceWorkspace.prototype[name];
      SourceWorkspace.prototype[name] = function (...args) {
        window.__niNibSource = this;
        return original.apply(this, args);
      };
    }
    window.__niNibHook = true;
  });
  const jsonValue = () => page.evaluate(() => {
    const json = window.__niNibSource.json;
    let value = json.root;
    for (const key of json.descriptor.pointer.split('/').slice(1)) value = value[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    return {file: json.descriptor.file, value};
  });
  const waitJson = (file, id) => page.waitForFunction(({file, id}) => {
    const json = window.__niNibSource?.json;
    if (json?.descriptor?.file !== file || json.root === undefined) return false;
    let value = json.root;
    for (const key of json.descriptor.pointer.split('/').slice(1)) value = value?.[key.replaceAll('~1', '/').replaceAll('~0', '~')];
    return value?.id === id;
  }, {file, id});
  const waitPdf = async annotation => {
    await page.waitForFunction(({doc, number}) => window.__niNibSource?.pdf.documentId === doc &&
      window.__niNibSource.pdf.renderedPages?.has(number), {doc: annotation.doc, number: annotation.page}, {timeout: 60000});
    await page.locator('.pdf-page.rendered .pdf-box.selected').first().waitFor({state: 'visible', timeout: 60000});
    assert.equal(await page.locator('#pdf-original').getAttribute('href'), data.byDoc.get(annotation.doc).url + '#page=' + annotation.page);
  };
  const detail = async (measure, field = '') => {
    await closeSource();
    await page.goto(url + '/#measure?id=' + measure.id + (field ? '&field=' + encodeURIComponent(field) : ''));
    await page.locator('.detail-hero h1').waitFor({timeout: 90000});
    await hook();
    assert.equal(await page.locator('.detail-hero h1').innerText(), measure.title);
  };
  const allResultIds = async () => {
    const ids = [];
    while (true) {
      const links = await page.locator('#catalogue-results .measure-title').evaluateAll(nodes => nodes.map(n => n.getAttribute('href')));
      ids.push(...links.map(link => new URLSearchParams(link.split('?')[1]).get('id')));
      const next = page.locator('.pages button').last();
      if (!await next.count() || await next.isDisabled()) break;
      await next.click();
    }
    return ids.sort();
  };

  await page.goto(url + '/');
  await page.evaluate(() => {
    localStorage.removeItem('deja-mett.classification-labels');
    for (const scheme of ['capri','jrc','jrc_csp','eurostat_animals']) localStorage.setItem('deja-mett.taxonomy-dimension.'+scheme, '2d');
  });
  await page.reload();

  await check('NiB-AUM 2021 has all 43 exact codes, 84 physical main pages and separate legal dates', async () => {
    assert.equal(measures.length, 43);
    assert.equal(new Set(measures.map(m => m.id)).size, 43);
    assert.deepEqual(measures.map(m => m.code).sort(), [...expectedCodes].sort());
    assert.equal(data.byDoc.get(sourceDoc).page_count, 84);
    assert.equal(data.byDoc.get(annexDoc).page_count, 109);
    assert.equal(measures.filter(m => (m.region_ids || [m.region]).includes('NI')).length, 43);
    assert.equal(measures.filter(m => (m.region_ids || [m.region]).includes('HB')).length, 32);
    for (const m of measures) {
      assert.equal(m.period_id, 'p2014');
      assert.ok(m.edition.includes('01.03.2021'), m.code+' has the actual edition date');
    }
    assert.equal(measures.filter(m => /^(GL|BB|NG)/.test(m.code)).length, 20);
    return {records:43, NI:43, HB:32, physicalPages:84};
  });

  for (const region of ['NI', 'HB']) {
    await check(`${region}: p2014 filter returns the exact NiB-AUM IDs without duplicating shared editions`, async () => {
      await page.goto(url + '/#measures?region=' + region + '&period=p2014');
      await page.locator('.catalogue-toolbar').waitFor({timeout:90000});
      assert.equal(await page.locator('[data-filter="region"]').inputValue(), region);
      assert.equal(await page.locator('[data-filter="period"]').inputValue(), 'p2014');
      const ids = await allResultIds();
      const sourceIds = ids.filter(id => editionPattern.test(id));
      const expected = measures.filter(m => (m.region_ids || [m.region]).includes(region)).map(m => m.id).sort();
      assert.deepEqual(sourceIds, expected);
      assert.equal(sourceIds.length, region==='NI'?43:32);
      assert.equal(new Set(ids).size,ids.length);
      await screenshot('01-filter-'+region.toLowerCase());
      return {sourceCount:sourceIds.length, allPeriodCount:ids.length};
    });
  }

  await check('Edition selection and code search find all 43 records without mixing another funding period', async () => {
    await page.goto(url + '/#measures?region=NI&period=p2014');
    await page.locator('.catalogue-toolbar').waitFor({timeout:90000});
    await page.locator('[data-filter="edition"]').selectOption(measures[0].edition);
    await page.locator('[data-search-mode="code"]').click();
    assert.deepEqual(await allResultIds(), measures.map(m => m.id).sort());
    for (const code of expectedCodes) {
      await page.locator('[data-filter="q"]').fill(code);
      const found = await allResultIds();
      const expected = measures.filter(m => m.code.toLowerCase().includes(code.toLowerCase())).map(m => m.id).sort();
      assert.deepEqual(found, expected, code + ' code search respects the exact selected edition');
      assert.ok(found.includes(mid(code)), code + ' remains findable');
    }
    await page.locator('[data-filter="q"]').fill('NG');
    await screenshot('01b-edition-code-ng');
    return {searchedCodes:expectedCodes, edition:measures[0].edition};
  });

  for (const measure of measures) {
    await check(`${measure.code}: dated detail, original PDF highlight, canonical fact JSON and clean default labels`, async () => {
      await detail(measure);
      assert.ok((await page.locator('.detail-meta').innerText()).includes('01.03.2021'));
      const regionText = await page.locator('.detail-hero .tag.state').innerText();
      assert.ok(regionText.includes('Niedersachsen'));
      assert.equal(regionText.includes('Bremen'),(measure.region_ids || [measure.region]).includes('HB'));
      assert.equal(await page.locator('.payment-card').count(),measure.payments.length);
      const defaults = selectClassificationLabels(schemes.flatMap(s => classificationEvidence(measure,s)),defaultClassificationLabelPreferences());
      assert.ok(defaults.every(row => row.context.default_visible && ['measure','direct_parent'].includes(row.context.origin)));
      assert.ok(!defaults.some(row => ['calculation','input_origin','conservation_target'].includes(row.context.role)));
      const labels = await page.locator('.detail-hero [data-class-action="json"]').evaluateAll(nodes => nodes.map(n => n.dataset.classScheme+':'+n.dataset.classId).sort());
      assert.deepEqual(labels,defaults.map(row => row.scheme+':'+row.class_id).sort());
      if (bsIds.has(measure.id)) assert.ok(!defaults.some(row => row.scheme==='eurostat_animals'));
      const button = page.locator('.hero-source-actions [data-sources]').first();
      const ref = (await button.getAttribute('data-sources')).split(',')[0];
      assert.equal(ref,measure.title_source_refs[0]);
      const annotation = data.annotationById.get(ref);
      assert.equal(annotation.doc,sourceDoc);
      await button.click();await waitPdf(annotation);await closeSource();
      const original = measure.requirements.find(r => r.structured?.facts?.length);
      assert.ok(original,measure.code+' has an applicable fact');
      const fact = original.structured.facts[0];
      await detail(measure,fact.id);
      const chip = page.locator(`[data-fact-json-field="${fact.id}"]`).first();
      await chip.click();await waitJson('data/requirements.json',fact.id);
      assert.deepEqual((await jsonValue()).value,fact);
      await closeSource();
      if (['BV3','AL2.2','BS1.2','BS7.2','GL1.2','GL4','GL5.3','BB1','BB2','NG4'].includes(measure.code)) await screenshot('02-detail-'+measure.code.toLowerCase().replace('.','-'));
      return {measure:measure.id,page:annotation.page,fact:fact.id,defaultLabels:labels};
    });
  }

  await check('Additional funding in AL2.2, BV3 and BS1.2 never duplicates its base payment',async () => {
    for (const [code,amount,excluded] of [['AL2.2',45,[75,55]],['BV3',115,[273,403]],['BS1.2',175,[700]]]) {
      const m = data.byId.get(mid(code));await detail(m);
      const regular=m.payments.filter(p=>!['cap','reduction','deduction'].includes(p.kind));
      assert.ok(regular.some(p=>p.amount===amount));
      assert.ok(!regular.some(p=>p.kind==='base'||excluded.includes(p.amount)));
      const card=page.locator(`.payment-card[data-detail-anchor="${regular.find(p=>p.amount===amount).id}"]`);
      assert.ok((await card.innerText()).includes(String(amount)));
    }
    const bs=data.byId.get(mid('BS1.2'));
    assert.equal(bs.payments.find(p=>p.kind==='cap').amount,975);
    return {AL2_2:45,BV3:115,BS1_2:175,BS1_2_total_cap:975};
  });

  await check('GL1.2 and GL4 show point coefficients and calculations without a flat 13 EUR/ha payment or filter match',async()=>{
    for(const code of ['GL1.2','GL4']) {
      const m=data.byId.get(mid(code));await detail(m);
      const coefficient=m.payments.find(p=>p.kind==='calculation_coefficient');
      assert.ok(coefficient,code+' has its own coefficient');
      assert.equal(coefficient.amount,13);
      assert.equal(coefficient.unit,'ha_point');
      assert.equal(coefficient.basis,'calculation');
      assert.equal(coefficient.calculation.automatic_amount_available,false);
      const card=page.locator(`.payment-card[data-detail-anchor="${coefficient.id}"]`);
      assert.match(await card.locator('.payment-value').innerText(),/13.*ha.*Punkt/);
      assert.match(await card.locator('.payment-kind').innerText(),/Berechnung|Koeffizient/);
      assert.ok(!m.payments.some(p=>p.kind==='base'&&p.amount===13&&p.unit==='ha'));
      assert.ok(m.payments.some(p=>p.kind==='calculated'&&p.amount===null));
      await page.goto(url+'/#measures?region=NI&period=p2014&q='+encodeURIComponent(code)+'&searchMode=code');
      await page.locator('.catalogue-toolbar').waitFor();
      const row=page.locator(`.measure-row:has(a.measure-title[href="#measure?id=${m.id}"])`);
      assert.match(await row.innerText(),/Förderbetrag nach Berechnung/);
      const paymentFilter=page.locator('.filter-section:has([data-filter="payMin"])');
      if(!await paymentFilter.evaluate(el=>el.open))await paymentFilter.locator('summary').click();
      await page.locator('[data-filter="payMin"]').fill('13');
      await page.locator('[data-filter="payMax"]').fill('13');
      assert.deepEqual(await allResultIds(),[],code+' coefficient is not a payable amount filter hit');
    }
    await detail(data.byId.get(mid('GL4')));await screenshot('02c-point-calculation-gl4');
    return {coefficient:13,unit:'EUR/(ha × point)',automaticAmount:false,flatPaymentFilterMatches:0};
  });

  await check('GL5 four/six/eight indicator tiers remain separate annual payments and evidence criteria',async()=>{
    const results=[];
    for(const [code,indicators,amount]of[['GL5.1',4,190],['GL5.2',6,220],['GL5.3',8,310]]) {
      const m=data.byId.get(mid(code));await detail(m);
      const base=m.payments.filter(p=>p.kind==='base');
      assert.equal(base.length,1);assert.equal(base[0].amount,amount);
      assert.equal(base[0].alternative_group,'ni-nib-2021-gl5-indicator-tier');
      const card=page.locator(`.payment-card[data-detail-anchor="${base[0].id}"]`);
      assert.match(await card.locator('.payment-label').innerText(),new RegExp(indicators+'\\s*Kennarten'));
      assert.match(await card.locator('.payment-value').innerText(),new RegExp(String(amount)+'.*ha.*Jahr'));
      assert.match(await card.innerText(),/Nachweis|Transekt/);
      assert.match(await card.innerText(),/nicht addieren/);
      results.push({code,indicators,amount});
    }
    await screenshot('02d-gl5-indicator-tier');return results;
  });

  await check('NG zone rates and deductions stay separate from conditional water/rest-area premiums',async()=>{
    const results=[];
    for(const [code,zone1,zone2]of[['NG1',410,330],['NG3',275,220],['NG4',290,235]]) {
      const m=data.byId.get(mid(code));await detail(m);
      const base=m.payments.filter(p=>p.kind==='base');
      assert.deepEqual(base.map(p=>p.amount),[zone1,zone2]);
      for(const [i,p]of base.entries()) {
        const card=page.locator(`.payment-card[data-detail-anchor="${p.id}"]`);
        assert.match(await card.innerText(),new RegExp('Zone '+(i+1)));
        assert.match(await card.locator('.payment-value').innerText(),new RegExp(String(p.amount)+'.*ha.*Jahr'));
      }
      for(const p of m.payments.filter(p=>p.kind==='deduction')) {
        const card=page.locator(`.payment-card[data-detail-anchor="${p.id}"]`);
        assert.match(await card.locator('.payment-kind').innerText(),/abzug|kürzung/i);
      }
      results.push({code,zone1,zone2});
    }
    const ng1=data.byId.get(mid('NG1'));
    assert.deepEqual(ng1.payments.filter(p=>p.kind==='deduction').map(p=>p.amount),[100,75]);
    const ng4=data.byId.get(mid('NG4'));
    assert.deepEqual(ng4.payments.filter(p=>p.kind==='addon').map(p=>p.amount),[100,180,180,75,145,175,100]);
    await screenshot('02e-ng4-zones-options');return results;
  });

  await check('Combination inspector preserves actual base rates, grouped maxima and conditional exclusions',async()=>{
    const openPair=async(a,b)=>{
      await closeSource();
      await page.goto(url+'/#combinations?region=NI&period=p2014&pair='+mid(a)+','+mid(b));
      await page.locator('.combo-inspector').waitFor({timeout:90000});
    };
    await openPair('BV3','BV1');
    let card=page.locator('[data-detail-anchor="rel-ni-nib-2021-matrix-eler-bv3-2021-bv1-2021"]');
    await card.locator('[data-combo-payment$="-b"]').selectOption('pay-ni-nib-2021-bv1-maintenance-arable');
    assert.match(await card.locator('.combo-result').innerText(),/388/);
    await card.locator('[data-combo-payment$="-b"]').selectOption('pay-ni-nib-2021-bv1-control');
    assert.match(await card.locator('.combo-result').innerText(),/nicht gedeckt/);
    for(const[a,b,rid,total]of[
      ['AL2.2','AL2.1','rel-ni-nib-2021-al2-2-extends-al2-1',120],
      ['BS1.2','BS1.1','rel-ni21-bs1-2-extends-bs1-1',875],
    ]){
      await openPair(a,b);card=page.locator(`[data-detail-anchor="${rid}"]`);
      assert.ok((await card.locator('.combo-result').innerText()).includes(String(total)));
    }
    await openPair('BS3','BV1');
    card=page.locator('[data-detail-anchor="rel-ni-nib-2021-matrix-eler-bs3-2021-bv1-2021"]');
    assert.match(await card.innerText(),/BV1-Prämie/);
    assert.match(await card.innerText(),/BV3/);
    assert.equal(await card.locator('.combo-result').count(),0);
    await detail(data.byId.get(mid('AL5')));
    const conditional=raw.relations.find(r=>r.from===mid('AL5')&&r.matrix_symbol==='DF*');
    assert.ok(conditional);
    card=page.locator(`[data-detail-anchor="${conditional.id}"]`);
    assert.match(await card.locator('.relation-meta').first().innerText(),/Bedingter Ausschluss/);
    assert.match(await card.innerText(),/Herbst/);
    await screenshot('02b-combination-conditions');
  });

  const annexTargets = [
    ['1', 'BV2','req-ni-nib-2021-bv2-annex1-calves'],
    ['2','BS1.1','req-ni-nib-2021-bs-annex2'],
    ['3','BS7.2','req-ni-nib-2021-bs-annex3'],
    ['4','BS2','req-ni-nib-2021-bs-annex4'],
    ['5a','BS3','req-ni-nib-2021-bs-annex5a'],
    ['5b','BS5','req-ni-nib-2021-bs-annex5b'],
    ['6','BS5','req-ni-nib-2021-bs-annex6'],
    ['7','BS6','req-ni-nib-2021-bs-annex7'],
    ['8','GL1.1','req-ni-nib-2021-annex8-permanent-grassland'],
    ['9','GL1.1','req-ni-nib-2021-annex9-allowed-fertilisers'],
    ['11','NG4','req-ni-nib-2021-annex11-milk-producers'],
    ['12','NG3','req-ni-nib-2021-annex12-water-protocol'],
    ['13','GL3.1','req-ni-nib-2021-annex13-intensive-portion-grazing'],
    ['14','GL5.3','req-ni-nib-2021-annex14-indicator-list'],
    ['15','BB1','req-ni-nib-2021-bb-annex15-plan'],
    ['16','BB2','req-ni-nib-2021-bb-annex16-slope'],
    ['17','BB2','req-ni-nib-2021-bb-annex17-plan'],
    ['18','NG1','req-ni-nib-2021-ng-annex18-stock-survey'],
    ['19','NG3','req-ni-nib-2021-ng-annex19-half-area'],
  ];
  const sourceTargets = annexTargets.map(row=>[...row,annexDoc]);
  sourceTargets.push(
    ['10 point table 2020','GL1.2','req-ni-nib-2021-annex10-row-a','doc-supp-ni-nib-aum-aenderung-2020'],
    ['10 appendix 2020','GL4','req-ni-nib-2021-annex10-appendix-b-4','doc-supp-ni-nib-aum-aenderung-2020'],
    ['ELER table 2021','BS1.2','req-ni-nib-2021-matrix-eler-legend-pooled-higher','doc-supp-ni-nib-aum-kombinationen-2021'],
    ['Water table 2021','AL2','req-ni-nib-2021-matrix-water-legend-conditional-minus','doc-supp-ni-nib-aum-wasserschutz-kombinationen-2021'],
    ['AL3 administration from 2019','AL3','req-ni-nib-2021-al3-merkblatt-nitrogen-demand-from-2019','doc-supp-ni-al3-merkblatt-2019'],
    ['LBEG water method context','BS7.1','req-ni-nib-2021-bs7-water-method-classes','doc-supp-ni-lbeg-geoberichte19-2020'],
    ['LBEG wind method context','BS8','req-ni-nib-2021-bs8-wind-method-classes','doc-supp-ni-lbeg-geoberichte19-2020'],
  );
  for (const [annex,code,rid,documentId] of sourceTargets) {
    await check(`Source ${annex}: original bytes and canonical shared requirement remain navigable from ${code}`,async () => {
      const m=data.byId.get(mid(code));const r=raw.requirements.find(x=>x.id===rid);assert.ok(r);
      if (annex.startsWith('LBEG')) {
        assert.equal(r.role,'source_context');
        assert.deepEqual(r.structured.rules,[]);
        assert.equal(data.byDoc.get(documentId).source_version_date,'2021-03-04');
        assert.equal(data.byDoc.get(documentId).page_count,386);
      }
      assert.ok(m.requirement_ids.includes(rid));await detail(m,rid);
      const source=page.locator(`.requirement-header [data-sources][data-field="${rid}"], .source-context-header [data-sources][data-field="${rid}"]`).first();
      const refs=(await source.getAttribute('data-sources')).split(',');
      const annotation=data.annotationById.get(refs[0]);assert.equal(annotation.doc,documentId);
      await source.click();await waitPdf(annotation);
      if(annex.startsWith('10 ')||['14','19'].includes(annex))await screenshot('03-pdf-'+annex.toLowerCase().replaceAll(' ','-'));
      await closeSource();
      await page.locator(`[data-json-field="${rid}"]`).first().click();await waitJson('data/requirements.json',rid);
      assert.deepEqual((await jsonValue()).value.source_refs,r.source_refs);
      await closeSource();
      if (['1','4','7','14','15','19'].includes(annex)) await screenshot('03-annex-'+annex);
      if (annex.startsWith('LBEG')) await screenshot('03-lbeg-'+code.toLowerCase().replace('.','-'));
      return {annex,measure:m.id,requirement:rid,page:annotation.page};
    });
  }

  for (const scheme of schemes) {
    await check(`${scheme}: assertion JSON, taxonomy and PDF keep the same source-bound context`,async () => {
      const candidates=measures.flatMap(m=>classificationEvidence(m,scheme).map(row=>({measure:m,row})));
      const candidate=candidates.find(x=>x.row.class_id&&x.row.source_refs.length&&x.row.context.default_visible)||candidates.find(x=>x.row.class_id&&x.row.source_refs.length);
      assert.ok(candidate);const {measure,row}=candidate;await detail(measure,row.fieldId);
      const article=page.locator(`.classification-assertion[data-detail-anchor="${row.fieldId}"]`);
      assert.equal(await article.count(),1);
      await article.evaluate(el=>{for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;});
      const evidence=article.locator('.classification-evidence-detail');
      if (!await evidence.evaluate(el=>el.open)) await evidence.locator('summary').click();
      assert.ok((await article.innerText()).includes('Nicht menschlich freigegeben'));
      await article.locator('[data-class-action="json"]').click();await waitJson('data/classification_assertions.json',row.id);
      assert.deepEqual((await jsonValue()).value.source_refs,row.source_refs);await closeSource();
      await article.locator('[data-class-action="taxonomy"]').click();await page.locator('.taxonomy-dialog[open]').waitFor();
      assert.ok((await page.locator('.taxonomy-selection').innerText()).includes('Nicht menschlich freigegeben'));
      await page.locator('.taxonomy-dialog[open] [data-tax-action="json"]').click();await waitJson('data/classification_assertions.json',row.id);
      assert.equal((await jsonValue()).value.id,row.id);await closeSource();
      if(await page.locator('.taxonomy-dialog[open]').count())await page.keyboard.press('Escape');
      await article.locator('[data-class-action="pdf"]').last().click();await waitPdf(data.annotationById.get(row.source_refs[0]));
      assert.deepEqual(await page.evaluate(()=>window.__niNibSource.pdf.selectedIds),row.source_refs);await closeSource();
      return {scheme,assertion:row.id,class:row.class_id,role:row.context.role,origin:row.context.origin};
    });
  }

  await check('NG wild-bird habitats create no default husbandry label; milk and horse conditions retain their own source actions',async()=>{
    for(const code of ['NG1','NG2','NG3','NG4']) {
      const m=data.byId.get(mid(code));await detail(m);
      const defaults=selectClassificationLabels(schemes.flatMap(s=>classificationEvidence(m,s)),defaultClassificationLabelPreferences());
      assert.ok(!defaults.some(row=>row.scheme==='eurostat_animals'),code+' has no unconditional livestock label');
      assert.equal(await page.locator('.detail-hero [data-class-scheme="eurostat_animals"]').count(),0);
      const habitat=classificationEvidence(m,'eurostat_animals').find(row=>row.requirement_id==='req-ni-nib-2021-ng-common-purpose');
      assert.ok(habitat);assert.equal(habitat.class_id,null);assert.equal(habitat.context.role,'conservation_target');
    }
    const ng4=data.byId.get(mid('NG4'));
    const evidence=classificationEvidence(ng4,'eurostat_animals');
    const horse=evidence.find(row=>row.requirement_id==='req-ni-nib-2021-ng4-150-4-1'&&row.class_id==='eurostat:animals:A1100');
    const milk=evidence.find(row=>row.requirement_id==='req-ni-nib-2021-annex11-milk-producers'&&row.class_id==='eurostat:animals:A2300F');
    assert.ok(horse);assert.ok(milk);
    const results=[];
    for(const row of [horse,milk]) {
      assert.equal(row.context.applicability,'conditional');
      assert.equal(row.context.conditional,true);
      assert.equal(row.context.default_visible,false);
      assert.equal(row.context.review.human,'not_reviewed');
      await detail(ng4,row.fieldId);
      const article=page.locator(`.classification-assertion[data-detail-anchor="${row.fieldId}"]`);
      await article.evaluate(el=>{for(let p=el.parentElement;p;p=p.parentElement)if(p.tagName==='DETAILS')p.open=true;});
      assert.match(await article.locator('.classification-context-line').innerText(),/Bedingung|Bedingt|bedingt/);
      await article.locator('[data-class-action="json"]').click();
      await waitJson('data/classification_assertions.json',row.id);
      assert.deepEqual((await jsonValue()).value.source_refs,row.source_refs);await closeSource();
      await article.locator('[data-class-action="taxonomy"]').click();
      await page.locator('.taxonomy-dialog[open]').waitFor();
      assert.match(await page.locator('.taxonomy-selection').innerText(),/Nicht menschlich freigegeben/);
      await page.locator('.taxonomy-dialog[open] [data-tax-action="json"]').click();
      await waitJson('data/classification_assertions.json',row.id);await closeSource();
      if(await page.locator('.taxonomy-dialog[open]').count())await page.keyboard.press('Escape');
      await article.locator('[data-class-action="pdf"]').last().click();
      await waitPdf(data.annotationById.get(row.source_refs[0]));
      assert.deepEqual(await page.evaluate(()=>window.__niNibSource.pdf.selectedIds),row.source_refs);
      await screenshot('04-ng4-'+(row===horse?'horse':'milk')+'-conditional-source');await closeSource();
      results.push({assertion:row.id,class:row.class_id,origin:row.context.origin,scope:row.context.scope});
    }
    return results;
  });

  await check('GVE calculation labels require explicit opt-in without changing the region/period result set',async () => {
    await page.goto(url+'/#measures?region=HB&period=p2014&q=BV2&searchMode=code');
    await page.locator('.catalogue-toolbar').waitFor();
    const idsBefore=await allResultIds();assert.ok(idsBefore.includes(mid('BV2')));
    const count=await page.locator('.catalogue-toolbar p strong').innerText();
    const scope=page.locator(`[data-measure-labels="${mid('BV2')}"]`);
    assert.equal(await scope.locator('[data-class-action="json"][data-class-scheme="eurostat_animals"]').count(),0);
    const settings=page.locator('[data-class-label-settings]');await settings.locator('summary').click();
    for(const origin of ['shared_rule','linked_source','ancestor'])await settings.locator(`[data-class-label-setting="origins"][value="${origin}"]`).check();
    for(const context of ['calculation','input_origin','conservation'])await settings.locator(`[data-class-label-setting="contexts"][value="${context}"]`).check();
    await settings.locator('[data-class-label-close]').click();
    assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(),count);
    assert.ok(await scope.locator('[data-class-action="json"][data-class-scheme="eurostat_animals"]').count()>0);
    assert.deepEqual(await allResultIds(),idsBefore);await screenshot('04-explicit-gve-labels');
    await settings.locator('summary').click();await settings.locator('[data-class-label-preset="reset"]').click();await settings.locator('[data-class-label-close]').click();
    assert.equal(await scope.locator('[data-class-action="json"][data-class-scheme="eurostat_animals"]').count(),0);
    assert.equal(await page.locator('.catalogue-toolbar p strong').innerText(),count);
  });

  await check('Real browser SQLite preserves 43 editions / 75 country memberships and separate supplementary payments',async () => {
    await page.goto(url+'/#query');
    const ready=()=>page.waitForFunction(()=>document.querySelector('[data-ql-action="run"]')&&!document.querySelector('[data-ql-action="run"]').disabled,null,{timeout:90000});
    await ready();await page.locator('[data-ql-action="mode-sql"]').first().click();
    const query=async sql=>{
      await page.locator('[data-ql-sql]').fill(sql);await page.locator('[data-ql-sql]').press('Escape');await page.locator('[data-ql-action="run"]').click();await ready();
      return page.locator('.ql-result-table tbody tr').evaluateAll(nodes=>nodes.map(n=>[...n.querySelectorAll('td')].map(td=>td.textContent)));
    };
    assert.deepEqual(await query("SELECT region, COUNT(*) FROM measure_regions WHERE measure_id LIKE 'ni-2014-nib-aum-%-2021' GROUP BY region ORDER BY region"),[['HB','32'],['NI','43']]);
    assert.deepEqual(await query("SELECT COUNT(DISTINCT measure_id),COUNT(*) FROM measure_regions WHERE measure_id LIKE 'ni-2014-nib-aum-%-2021'"),[['43','75']]);
    for(const [code,expected]of[['AL2.2',45],['BV3',115],['BS1.2',175]]) {
      assert.deepEqual(await query(`SELECT COUNT(*) FROM payments WHERE measure_id='${mid(code)}' AND kind='base'`),[['0']]);
      assert.deepEqual(await query(`SELECT amount FROM payments WHERE measure_id='${mid(code)}' AND amount=${expected}`),[[String(expected)]]);
    }
    assert.deepEqual(await query(`SELECT amount FROM payments WHERE measure_id='${mid('BS1.2')}' AND kind='cap'`),[['975']]);
    for(const code of ['GL1.2','GL4']) {
      assert.deepEqual(await query(`SELECT amount, unit, basis FROM payments WHERE measure_id='${mid(code)}' AND kind='calculation_coefficient'`),[['13','ha_point','calculation']]);
      assert.deepEqual(await query(`SELECT COUNT(*) FROM payments WHERE measure_id='${mid(code)}' AND amount=13 AND basis='area'`),[['0']]);
    }
    assert.deepEqual(await query(`SELECT m.code,p.amount FROM measures m JOIN payments p ON p.measure_id=m.id WHERE m.id IN ('${mid('GL5.1')}','${mid('GL5.2')}','${mid('GL5.3')}') AND p.kind='base' ORDER BY m.code`),[['GL5.1','190'],['GL5.2','220'],['GL5.3','310']]);
    assert.deepEqual(await query(`SELECT amount FROM payments WHERE measure_id='${mid('NG1')}' AND kind='base' ORDER BY amount DESC`),[['410'],['330']]);
    assert.deepEqual(await query(`SELECT value_number, unit FROM facts WHERE id='fact-ni-nib-2021-ng-annex19-half-area-max-half-share'`),[['50','percent']]);
    assert.deepEqual(await query(`SELECT COUNT(*) FROM documents WHERE id IN ('${sourceDoc}','${annexDoc}','doc-supp-ni-nib-aum-aenderung-2020') AND LENGTH(sha256)=64`),[['3']]);
    await screenshot('05-sql-regions-and-supplements');return{uniqueMeasures:43,regionMemberships:75,pointCoefficient:13,GL5Tiers:[190,220,310],originalPDFChecksums:3};
  });

  await check('390px details retain legal edition, payment roles and source navigation without page overflow',async()=>{
    await page.setViewportSize({width:390,height:844});
    for(const code of['AL2.2','BV3','BS1.2','BS7.2','GL1.2','GL4','GL5.3','BB2','NG4']) {
      await detail(data.byId.get(mid(code)));await page.waitForFunction(()=>document.querySelector('.sidebar')?.getBoundingClientRect().right<=1);
      const dimensions=await page.evaluate(()=>({width:innerWidth,scroll:document.documentElement.scrollWidth}));
      assert.ok(dimensions.scroll<=dimensions.width+1,code+' has no horizontal overflow');
    }
    await screenshot('06-mobile-ng4');await page.setViewportSize({width:1440,height:1000});
  });
  await check('Exercised data/source flows have no page errors, failed responses or external runtime requests',async()=>{
    assert.deepEqual(report.pageErrors,[]);assert.deepEqual(report.failedResponses,[]);assert.deepEqual(report.externalRequests,[]);
  });
}
