import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {
 taxonomyLabel,taxonomySearchText,taxonomyLanguageToggle,TAXONOMY_LANGUAGE_KEY,
} from '../web/js/taxonomy-labels.js';

const registry=JSON.parse(readFileSync(new URL('../data/taxonomies.json',import.meta.url),'utf8'));
let preferenceSession=0;
// A fresh module models a page reload without changing the application's cache.
const freshPreferences=()=>import(`../web/js/taxonomy-labels.js?preferences-test=${++preferenceSession}`);
async function withStorage(descriptor,callback){
 const original=Object.getOwnPropertyDescriptor(globalThis,'localStorage');
 Object.defineProperty(globalThis,'localStorage',{configurable:true,...descriptor});
 try{return await callback();}finally{
  if(original)Object.defineProperty(globalThis,'localStorage',original);
  else delete globalThis.localStorage;
 }
}

test('explicit German/English labels take precedence without changing source quotations or node identity',()=>{
 const node={id:'capri:test:DCOW',code:'DCOW',namespace:'test',label:'legacy label',
  labels:{de:'Milchkühe',en:'Dairy cows'},original_label:'Original source wording',
  description:'A source quotation remains in its original language.'};
 const saved=structuredClone(node);
 assert.equal(taxonomyLabel(node),'Milchkühe');
 assert.equal(taxonomyLabel(node,'de'),'Milchkühe');
 assert.equal(taxonomyLabel(node,'en'),'Dairy cows');
 assert.equal(taxonomyLabel(node,'fr'),'Milchkühe');
 assert.deepEqual(node,saved);
 // The formatter supplies text; escaping belongs at the HTML rendering boundary.
 assert.equal(taxonomyLabel({labels:{de:'Flächen < 10 ha & Teilflächen'}}),'Flächen < 10 ha & Teilflächen');
});

test('legacy nodes have deliberate source-language fallbacks and empty input is harmless',()=>{
 const old={label:'Deutsches Projektlabel',original_label:'English source label',code:'EXAMPLE'};
 assert.equal(taxonomyLabel(old,'de'),'Deutsches Projektlabel');
 assert.equal(taxonomyLabel(old,'en'),'English source label');
 assert.equal(taxonomyLabel({labels:{en:'English only'},label:'Alter Text'},'de'),'Alter Text');
 assert.equal(taxonomyLabel({labels:{de:'Deutsches Label'},original_label:'Source label'},'en'),'Source label');
 assert.equal(taxonomyLabel({code:'EXAMPLE'}),'EXAMPLE');
 assert.equal(taxonomyLabel({id:'unresolved:node'}),'unresolved:node');
 assert.equal(taxonomyLabel({}),'');
 assert.equal(taxonomyLabel(null),'');
 assert.equal(taxonomyLabel(undefined),'');
});

test('every real taxonomy node and scheme has complete labels in both languages',()=>{
 let count=0;
 for(const [scheme,tree] of Object.entries(registry.schemes)){
  for(const language of ['de','en'])assert.ok(tree.labels[language].trim(),scheme+' scheme label '+language);
  for(const node of tree.nodes){
   count++;
   for(const language of ['de','en']){
    assert.equal(typeof node.labels?.[language],'string',node.id+' has '+language+' label');
    assert.ok(node.labels[language].trim(),node.id+' has nonempty '+language+' label');
    assert.equal(taxonomyLabel(node,language),node.labels[language]);
   }
  }
 }
 assert.equal(count,1088,'covers existing structural nodes and all four complete registries, including 213 Eurostat classes and its root');
});

test('every real node is searchable using either complete label, independent of displayed language',()=>{
 for(const tree of Object.values(registry.schemes)){
  for(const node of tree.nodes){
   const search=taxonomySearchText(node).toLocaleLowerCase('de');
   assert.ok(search.includes(node.labels.de.toLocaleLowerCase('de')),node.id+' German search');
   assert.ok(search.includes(node.labels.en.toLocaleLowerCase('de')),node.id+' English search');
   assert.ok(search.includes(node.id.toLocaleLowerCase('de')),node.id+' ID search');
   if(node.namespace)assert.ok(search.includes(node.namespace.toLocaleLowerCase('de')),node.id+' namespace search');
   for(const alias of node.aliases||[])assert.ok(search.includes(alias.toLocaleLowerCase('de')),node.id+' alias '+alias);
  }
 }
 const animals=registry.schemes.jrc_csp.nodes;
 const search=query=>animals.filter(node=>taxonomySearchText(node).toLocaleLowerCase('de').includes(query.toLocaleLowerCase('de'))).map(node=>node.id);
 assert.ok(search('Milchkühe').includes('jrc-csp:DCOW'));
 assert.ok(search('Dairy cows').includes('jrc-csp:DCOW'));
 assert.ok(search('Sheep and goats').includes('jrc-csp:SHGT'));
 assert.ok(search('Schafe und Ziegen').includes('jrc-csp:SHGT'));
 assert.equal(taxonomySearchText(null),'');
 assert.equal(taxonomySearchText({id:'test',aliases:[]}).includes('undefined'),false);
});

test('flags use accessible SVG buttons with exactly one active language in each supported context',()=>{
 for(const scheme of ['jrc','capri','jrc_csp']){
  for(const language of ['de','en']){
   for(const context of ['dialog','filter']){
    const html=taxonomyLanguageToggle(scheme,language,context);
    assert.equal((html.match(/<button /g)||[]).length,2);
    assert.equal((html.match(/<svg /g)||[]).length,2,'works without emoji flag rendering');
    assert.equal((html.match(/aria-pressed="true"/g)||[]).length,1);
    assert.equal((html.match(/aria-pressed="false"/g)||[]).length,1);
    assert.equal((html.match(/aria-hidden="true"/g)||[]).length,2,'flags are decorative; button labels name the language');
    assert.ok(html.includes('aria-label="Deutsche Klassifikationslabels"'));
    assert.ok(html.includes('aria-label="English classification labels"'));
    assert.equal((html.match(new RegExp(`data-language-scheme="${scheme}"`,'g'))||[]).length,2);
    const attribute=context==='filter'?'data-class-language':'data-tax-language';
    assert.ok(html.includes(`${attribute}="de"`));assert.ok(html.includes(`${attribute}="en"`));
    assert.ok(!/<script\b|on(?:click|error|load)=|javascript:/i.test(html));
   }
  }
 }
});

test('toggle parameters cannot inject markup or arbitrary event attributes',()=>{
 const payload='\"><img src=x onerror="alert(1)">';
 for(const scheme of [payload,'__proto__','CSD','csp',null,undefined,{}]){
  assert.equal(taxonomyLanguageToggle(scheme,'en'),'',String(scheme)+' is not an allowed scheme');
 }
 const html=taxonomyLanguageToggle('jrc',payload,payload);
 assert.ok(!html.includes(payload));assert.ok(!html.includes('<img'));
 assert.ok(html.includes('data-tax-language="de"'),'an unknown context selects the static dialog attribute');
 assert.ok(!html.includes('data-class-language'));
});

test('language preferences persist independently per scheme and survive a new page session',async()=>{
 const values=new Map(),writes=[],reads=[];
 await withStorage({value:{getItem(key){reads.push(key);return values.get(key)??null;},
  setItem(key,value){writes.push([key,value]);values.set(key,value);}}},async()=>{
  const first=await freshPreferences();
  assert.equal(first.getTaxonomyLanguage('jrc'),'de');
  assert.equal(first.setTaxonomyLanguage('jrc','en'),'en');
  assert.equal(first.setTaxonomyLanguage('capri','de'),'de');
  assert.equal(first.setTaxonomyLanguage('jrc_csp','en'),'en');
  assert.equal(first.getTaxonomyLanguage('jrc'),'en');
  assert.equal(first.getTaxonomyLanguage('capri'),'de');
  assert.equal(first.getTaxonomyLanguage('jrc_csp'),'en');
  assert.deepEqual(writes,[
   [TAXONOMY_LANGUAGE_KEY+'jrc','en'],[TAXONOMY_LANGUAGE_KEY+'capri','de'],[TAXONOMY_LANGUAGE_KEY+'jrc_csp','en'],
  ]);
  assert.deepEqual(reads,[TAXONOMY_LANGUAGE_KEY+'jrc'],'in-session reads use the remembered preference');
  const second=await freshPreferences();
  assert.equal(second.getTaxonomyLanguage('jrc'),'en');
  assert.equal(second.getTaxonomyLanguage('capri'),'de');
  assert.equal(second.getTaxonomyLanguage('jrc_csp'),'en');
  assert.match(second.taxonomyLanguageToggle('jrc'),/data-tax-language="en"[^>]+aria-pressed="true"/);
 });
});

test('stored invalid values and unsupported requested languages normalize to German',async()=>{
 const values=new Map([[TAXONOMY_LANGUAGE_KEY+'jrc','EN'],[TAXONOMY_LANGUAGE_KEY+'capri','fr']]);
 await withStorage({value:{getItem:key=>values.get(key),setItem:(key,value)=>values.set(key,value)}},async()=>{
  const preferences=await freshPreferences();
  assert.equal(preferences.getTaxonomyLanguage('jrc'),'de');
  assert.equal(preferences.getTaxonomyLanguage('capri'),'de');
  assert.equal(preferences.setTaxonomyLanguage('jrc','en'),'en');
  assert.equal(preferences.setTaxonomyLanguage('jrc','FR'),'de');
  assert.equal(values.get(TAXONOMY_LANGUAGE_KEY+'jrc'),'de');
  assert.equal(preferences.getTaxonomyLanguage('jrc'),'de');
 });
});

test('unknown schemes never read or write persistent storage',async()=>{
 const accesses=[];
 await withStorage({value:{getItem(key){accesses.push(key);},setItem(key){accesses.push(key);}}},async()=>{
  const preferences=await freshPreferences();
  for(const scheme of ['__proto__','CSD','other',null,undefined,{}]){
   assert.equal(preferences.getTaxonomyLanguage(scheme),'de');
   assert.equal(preferences.setTaxonomyLanguage(scheme,'en'),'de');
  }
  assert.deepEqual(accesses,[]);
 });
});

test('absent, blocked and unwritable storage still permits language changes for the session',async()=>{
 const disabled=[
  {value:undefined},
  {get(){throw new Error('Storage access blocked');}},
  {value:{getItem(){throw new Error('Storage access blocked');},setItem(){throw new Error('Quota exceeded');}}},
 ];
 for(const descriptor of disabled){
  await withStorage(descriptor,async()=>{
   const preferences=await freshPreferences();
   assert.equal(preferences.getTaxonomyLanguage('jrc'),'de');
   assert.equal(preferences.setTaxonomyLanguage('jrc','en'),'en');
   assert.equal(preferences.getTaxonomyLanguage('jrc'),'en');
   assert.equal(preferences.getTaxonomyLanguage('capri'),'de','other schemes remain independent');
   assert.equal(preferences.setTaxonomyLanguage('jrc','de'),'de');
   assert.equal(preferences.getTaxonomyLanguage('jrc'),'de');
  });
 }
});
