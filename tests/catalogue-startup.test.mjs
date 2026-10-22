import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const source=fs.readFileSync(new URL('../web/js/app.js',import.meta.url),'utf8');
const start=source.indexOf("window.addEventListener('hashchange'");
assert.ok(start>=0,'Application registers its hash navigation');
// Exercise the actual registration and asynchronous boot body, including both
// fetch and JSON awaits. Rendering is an observer; no catalogue loader is copied.
const bootstrap=source.slice(start).replace(/boot\(\);\s*$/,'globalThis.bootPromise=boot();');
const deferred=()=>{let resolve,reject;const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});return {promise,resolve,reject};};
function session(fetch){
  const listeners=new Map(),rendered=[],errors=[];
  const context=vm.createContext({
    URL,fetch,location:{hash:'#measures'},document:{baseURI:'http://localhost/'},
    app:{innerHTML:'Katalog wird geladen'},console:{error:error=>errors.push(error.message)},
    window:{addEventListener:(event,listener)=>listeners.set(event,listener)},
    prepareCatalogue:value=>value,createDetailIndex:()=>({}),
    SourceWorkspace:class {},TaxonomyDialog:class {},
    navigateToDetail(){},taxonomyTargets(){},h:value=>String(value),rendered,
  });
  vm.runInContext(`let data,detailIndex,viewer,taxonomyDialog;
    function render(){if(!data)throw new Error('Catalogue rendered before ready');rendered.push({hash:location.hash,data});}
    ${bootstrap}`,context,{filename:'app-startup-under-test.js'});
  return {context,listeners,rendered,errors};
}

test('Hash changes during fetch and JSON loading wait, then boot renders the latest requested route',async()=>{
  const response=deferred(),json=deferred(),jsonStarted=deferred();
  const s=session(()=>response.promise);
  const change=hash=>{s.context.location.hash=hash;assert.doesNotThrow(()=>s.listeners.get('hashchange')());};
  change('#regions');
  change('#measures?region=NI&period=p2014');
  assert.equal(s.rendered.length,0);
  response.resolve({ok:true,json:()=>{jsonStarted.resolve();return json.promise;}});
  await jsonStarted.promise;
  change('#measures?region=HB&period=p2014');
  assert.equal(s.rendered.length,0,'A fetched response is not a prepared catalogue');
  const catalogue={measures:[{id:'ni-2014-nib-aum-bv1-2021'}]};
  json.resolve(catalogue);
  await s.context.bootPromise;
  assert.equal(s.rendered.length,1);
  assert.equal(s.rendered[0].hash,'#measures?region=HB&period=p2014');
  assert.equal(s.rendered[0].data,catalogue);
  change('#measure?id=ni-2014-nib-aum-bv1-2021');
  assert.equal(s.rendered.length,2,'Navigation resumes after initialization');
  assert.deepEqual(s.errors,[]);
});

test('Failed catalogue loading retains the startup error when a hash changes',async()=>{
  const response=deferred(),s=session(()=>response.promise);
  response.resolve({ok:false,status:503});
  await s.context.bootPromise;
  assert.match(s.context.app.innerHTML,/Katalog nicht erreichbar \(503\)/);
  const errorHTML=s.context.app.innerHTML;
  s.context.location.hash='#measure?id=ni-2014-nib-aum-bv1-2021';
  assert.doesNotThrow(()=>s.listeners.get('hashchange')());
  assert.equal(s.rendered.length,0);
  assert.equal(s.context.app.innerHTML,errorHTML);
  assert.deepEqual(s.errors,['Katalog nicht erreichbar (503)']);
});
