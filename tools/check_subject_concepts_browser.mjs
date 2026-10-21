#!/usr/bin/env node
/** Real browser checks for controlled concepts; canonical PDFs stay required. */
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import path from 'node:path';
import {runBrowserSuite} from '../tests/browser/browser-session.mjs';
import {prepareCatalogue,filterMeasures} from '../web/js/model.js';

const args=process.argv.slice(2);
const option=(key,fallback)=>args.includes(key)?args[args.indexOf(key)+1]:fallback;
if(args.includes('--help')){
  console.log('Usage: node tools/check_subject_concepts_browser.mjs [--url http://127.0.0.1:8765] [--output directory]');
  console.log('Requires the built catalogue, original PDFs, Playwright and Chromium.');
  process.exit(0);
}
const raw=JSON.parse(await fs.readFile(new URL('../web/data/catalog.json',import.meta.url),'utf8'));
const data=prepareCatalogue(raw),live=data.measures.filter(m=>!['placeholder','external'].includes(m.status));
const result=await runBrowserSuite({
  name:'subject-concepts',url:option('--url','http://127.0.0.1:8765').replace(/\/$/,''),
  output:path.resolve(option('--output','test-results/subject-concepts')),
  viewport:{width:1440,height:1000},
  run:async({page,url,check,screenshot,report})=>{
    const count=()=>page.locator('#catalogue-results .catalogue-toolbar strong').innerText().then(s=>Number(s.match(/[\d.]+/)[0].replaceAll('.','')));
    const shownIds=()=>page.locator('#catalogue-results .measure-title').evaluateAll(nodes=>nodes.map(n=>new URLSearchParams(n.hash.split('?')[1]).get('id')));
    const rules=()=>new URLSearchParams(page.url().split('?')[1]||'').get('rules');
    const expected=rule=>filterMeasures(live,{rules:[rule]}).map(m=>m.id);
    const load=async(route='measures',params={})=>{
      const query=new URLSearchParams(Object.entries(params).map(([key,value])=>[key,typeof value==='object'?JSON.stringify(value):value]));
      await page.goto(url+'/#'+route+(query.size?'?'+query:''));
      await page.locator('#main').waitFor();
      if(route==='measures')await page.locator('#catalogue-results .catalogue-toolbar').waitFor();
    };
    const csv=async()=>{
      const download=page.waitForEvent('download');
      await page.locator('[data-action="export-csv"]').click();
      return fs.readFile(await (await download).path(),'utf8');
    };
    await check('Definitions and coverage render; glossary search does not change measure filters',async()=>{
      await load('about',{section:'concepts'});
      const section=page.locator('#subject-concepts');await section.waitFor();
      await page.waitForFunction(()=>{
        const heading=document.querySelector('#subject-concepts h2')?.getBoundingClientRect();
        const bar=document.querySelector('.topbar')?.getBoundingClientRect();
        return heading&&bar&&heading.top>=bar.bottom&&heading.top<innerHeight;
      });
      const total=Object.values(raw.vocabularies.subject_model).filter(Array.isArray).reduce((n,rows)=>n+rows.length,0);
      assert.match(await section.innerText(),new RegExp(total+' Einträge'));
      assert.match(await section.innerText(),/menschliche Freigabe/);
      await section.locator('[data-concept-glossary] > summary').click();
      const before=page.url();await section.locator('[data-concept-glossary-query]').fill('Düngung');
      assert.equal(page.url(),before);
      assert.ok(await section.locator('[data-concept-search]:not([hidden])').count()>0);
      await screenshot('01-concept-definitions');
      return {concepts:total,facts:raw.fact_search_index.coverage.facts};
    });
    await check('Typing and Escape leave result IDs and URL unchanged; keyboard selection stores an ID',async()=>{
      await load();await page.locator('[data-action="add-rule"]').click();
      const input=page.locator('[data-concept-query="0"]');
      const before={count:await count(),ids:await shownIds(),url:page.url()};
      await input.fill('Düngung');
      await page.locator('[data-rule-concept="action"][data-concept-id="fertilise"]').waitFor();
      assert.equal(await count(),before.count);assert.deepEqual(await shownIds(),before.ids);assert.equal(page.url(),before.url);
      await input.press('Escape');assert.equal(await input.inputValue(),'');assert.equal(page.url(),before.url);
      await input.fill('Düngung');
      const choice=page.locator('[data-rule-concept="action"][data-concept-id="fertilise"]');
      await choice.focus();await choice.press('Enter');
      await page.locator('[data-rule="modality"]').selectOption('prohibition');
      assert.equal(JSON.parse(rules())[0].action,'fertilise');
      const ids=expected({action:'fertilise',modality:'prohibition'});
      assert.ok(ids.includes('by-2023-g45'));
      assert.equal(await count(),ids.length);
      const persisted=page.url();await page.reload();await page.locator('#catalogue-results .catalogue-toolbar').waitFor();
      assert.equal(page.url(),persisted);assert.equal(await count(),ids.length);
      await screenshot('02-concept-filter');return {measures:ids.length};
    });
    await check('Material and exception searches remain distinct from the main activity',async()=>{
      const rule={modality:'exception',action:'lime'};await load('measures',{rules:[rule]});
      const ids=expected(rule);assert.ok(ids.length>0);assert.equal(await count(),ids.length);
      const materialRule={modality:'exception',material:'solid_manure'};
      await load('measures',{rules:[materialRule]});
      assert.ok(expected(materialRule).length>0);assert.equal(await count(),expected(materialRule).length);
      const details=page.locator('.rule-concept-details');if(await details.count()&&!await details.evaluate(el=>el.open))await details.locator('summary').click();
      assert.ok(await page.locator('[data-rule="material"]').count());
      assert.ok(await page.locator('[data-rule="mapping"]').count());
      return {exceptionMeasures:ids.length};
    });
    await check('A percentage ratio uses its correct denominator in UI and URL',async()=>{
      const rule={dimension:'width_ratio',unit:'percent',basis:'tree_row_spacing',value:'70',mode:'threshold_eq'};
      await load('measures',{rules:[rule]});
      const ids=expected(rule);assert.ok(ids.length>0);assert.equal(await count(),ids.length);
      assert.equal(await page.locator('[data-rule="basis"]').inputValue(),'tree_row_spacing');
      assert.match(await page.locator('#semantic-rules').innerText(),/Baumreihen/);
      return {measures:ids};
    });
    await check('Label preferences leave the concept query, result IDs and CSV unchanged',async()=>{
      const before={ids:await shownIds(),url:page.url(),count:await count(),csv:await csv()};
      const settings=page.locator('[data-class-label-settings]');await settings.locator('summary').click();
      for(const scheme of ['capri','jrc','jrc_csp','eurostat_animals'])await settings.locator('[data-class-label-setting="systems"][value="'+scheme+'"]').uncheck();
      await settings.locator('[data-class-label-close]').click();
      assert.equal(page.url(),before.url);assert.equal(await count(),before.count);assert.deepEqual(await shownIds(),before.ids);assert.equal(await csv(),before.csv);
      await settings.locator('summary').click();await settings.locator('[data-class-label-preset="reset"]').click();await settings.locator('[data-class-label-close]').click();
    });
    await check('A corrected canonical fact opens its real JSON and matching original PDF',async()=>{
      const fid='fact-ef8127e125288544',mid='by-2023-k33';
      await load('measure',{id:mid,field:fid});
      await page.evaluate(async()=>{
        const {SourceWorkspace}=await import('./js/source-workspace.js');
        for(const name of ['open','openJson']){
          const original=SourceWorkspace.prototype[name];
          SourceWorkspace.prototype[name]=function(...args){window.__subjectSource=this;return original.apply(this,args);};
        }
      });
      const fact=page.locator('.structured-fact[data-detail-anchor="'+fid+'"]');await fact.waitFor({state:'visible'});
      assert.match(await fact.innerText(),/Anfall oder Aufnahme/);
      assert.equal(await fact.locator('.tag.gray').first().innerText(),'Bedingung');
      await fact.locator('[data-json-field]').click();
      await page.waitForFunction(()=>window.__subjectSource?.json?.root);
      const saved=await page.evaluate(()=>{
        const j=window.__subjectSource.json;let value=j.root;
        for(const key of j.descriptor.pointer.slice(1).split('/').filter(Boolean))value=value[key.replaceAll('~1','/').replaceAll('~0','~')];
        return {file:j.descriptor.file,value};
      });
      assert.equal(saved.file,'data/requirements.json');assert.equal(saved.value.id,fid);
      assert.equal(saved.value.modality,'condition');assert.equal(saved.value.subject.normalized.material,'organic_fertiliser');
      assert.equal(saved.value.subject.normalized.action,undefined);
      await page.locator('[data-json="close"]').click();
      await fact.locator('button.source-button').click();
      await page.waitForFunction(()=>window.__subjectSource?.pdf?.documentId==='doc-01'&&window.__subjectSource.pdf.pageNo===67);
      await page.locator('.pdf-page canvas').first().waitFor({state:'visible'});
      await screenshot('03-corrected-fact-pdf');
      await page.locator('[data-source-ui="close"]').click();
      return {fact:fid,document:'doc-01',physicalPage:67};
    });
    await check('Narrow layout, glossary keyboard access and filter reset remain usable',async()=>{
      await page.setViewportSize({width:390,height:844});await load('about',{section:'concepts'});
      await page.locator('#subject-concepts').waitFor();
      await page.locator('[data-concept-glossary] > summary').focus();await page.keyboard.press('Enter');
      await page.locator('[data-concept-glossary-query]').fill('Kalkung');
      assert.ok(await page.locator('[data-concept-search]:not([hidden])').count()>0);
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      await screenshot('04-concepts-narrow');
      await load('measures',{rules:[{action:'fertilise',modality:'prohibition'}]});
      await page.locator('[data-action="toggle-filters"]').click();await page.locator('[data-action="reset-filters"]').click();
      assert.equal(await count(),live.length);assert.equal(rules(),null);
    });
    await check('No browser errors or failed local assets during the exercised workflows',()=>{
      assert.deepEqual(report.pageErrors,[]);assert.deepEqual(report.failedResponses,[]);
    });
  },
});
if(result.failed)process.exitCode=1;
