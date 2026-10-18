from pathlib import Path
import sys,json,time,traceback,os,shutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from qa_native_taxonomy_fixture import setup
from playwright.sync_api import sync_playwright
out=ROOT/'docs/qa/native-v10_4';out.mkdir(parents=True,exist_ok=True)
results=[];errors=[];hashes={}
def run(name,fn):
 t=time.monotonic()
 try:
  detail=fn();results.append({'name':name,'passed':True,'seconds':round(time.monotonic()-t,2),'detail':detail});print('PASS',name,flush=True)
 except Exception as e:
  results.append({'name':name,'passed':False,'error':str(e),'trace':traceback.format_exc()});print('FAIL',name,e,flush=True);raise
 finally:
  (out/'results.json').write_text(json.dumps({'environment':'Native Chromium renderer fixture; no browser navigation/network. Original application modules and DOM, canonical JSON from allowlisted fixture; PDF transport test double. Real HTTP tested separately.','checks':results,'page_errors':errors,'module_sha256':hashes},ensure_ascii=False,indent=2))
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox'] if hasattr(os,'geteuid') and os.geteuid()==0 else [])
 page=browser.new_page(viewport={'width':1600,'height':1000})
 page.on('pageerror',lambda e:errors.append(str(e)))
 hashes=setup(page)
 def measures():
  page.evaluate("location.hash='#measures'");page.wait_for_selector('[data-search-mode="code"]')
 def detail(mid):
  page.evaluate('(id)=>location.hash="#measure?id="+id',mid)
  page.wait_for_selector(f'.classification-chip [data-measure="{mid}"]')
 def openclass(s,id):
  page.locator(f'[data-class-action="taxonomy"][data-class-scheme="{s}"][data-class-id="{id}"]').first.click()
  page.wait_for_selector(f'dialog[open] [data-tax-node="{id}"].selected')
 def initial():
  assert page.evaluate('fixture.ids().length')==453
  return {'measures':453,'dialog_initially_closed':page.locator('dialog[open]').count()==0}
 run('Original application boots with 453 active measures',initial)
 def count_picker():
  picker=page.locator('[data-class-picker="jrc"]');picker.locator('summary').click()
  n=picker.locator('[data-select-class="jrc"]').count();assert n==366,n
  zeros=picker.locator('[data-select-class="jrc"]:disabled');assert zeros.count()>200
  for text in zeros.locator('.classification-count').all_text_contents():assert text=='0'
  picker.locator('[data-search-class="jrc"]').fill('P211')
  visible=picker.locator('[data-select-class="jrc"]:not([data-class-value=""]):visible');assert visible.count()==1,visible.count()
  assert visible.first.get_attribute('data-class-value')=='jrc:P211'
  picker.locator('summary').click()
  return {'verified_classes':n-1,'disabled_zero':zeros.count(),'visible_after_search':1}
 run('Full classification picker, disabled zero counts and code search',count_picker)
 def scoped_search():
  counts={}
  page.locator('[data-filter="q"]').fill('K10')
  for mode in ['code','title','requirements','all']:
   page.locator(f'[data-search-mode="{mode}"]').click()
   ids=page.evaluate('fixture.ids()');counts[mode]=len(ids)
   if mode=='code':
    assert len(ids)>0
    assert page.evaluate('fixture.ids().every(id=>fixture.data().byId.get(id).code.toLowerCase().includes("k10"))')
    assert page.evaluate('location.hash.includes("searchMode=code")')
  assert counts['all']>=counts['code']
  page.locator('[data-filter="q"]').fill('');page.locator('[data-search-mode="all"]').click()
  return counts
 run('Search toggle scopes code/title/requirements/all and stores URL',scoped_search)
 def jrc_open():
  detail('by-2014-b30-2015');openclass('jrc','jrc:F112')
  selected=page.locator('.taxonomy-node.selected');assert selected.count()==1
  assert selected.evaluate('(e)=>getComputedStyle(e).animationName')=='taxonomy-pulse'
  assert page.locator('.taxonomy-node.assigned:not(.selected)').count()>0
  assert page.locator('dialog [data-tax-node]').count()==385
  assert page.evaluate('fixture.modal().index.nodes.get("jrc:F112").parent_id')=='jrc:F11X'
  page.screenshot(path=str(out/'jrc-taxonomy-labels.png'))
  return {'nodes':385,'selected':'F112','other_assigned':page.locator('.taxonomy-node.assigned:not(.selected)').count()}
 run('JRC floating diagram pulses selected class and highlights other assignments',jrc_open)
 def zoompan():
  v=page.locator('.taxonomy-viewport').bounding_box();assert v
  before=page.evaluate('({...fixture.modal().view,builds:fixture.modal().renderNumber})')
  x,y=v['x']+v['width']*.8,v['y']+v['height']*.7
  page.mouse.move(x,y);page.mouse.wheel(0,-240)
  page.wait_for_function('(old)=>fixture.modal().view.k>old',arg=before['k'])
  zoom=page.evaluate('({...fixture.modal().view})')
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x-140,y-100,steps=10);page.mouse.up()
  after=page.evaluate('({...fixture.modal().view,builds:fixture.modal().renderNumber})')
  assert after['x']!=zoom['x'] and after['y']!=zoom['y']
  assert before['builds']==after['builds']
  page.locator('[data-tax-action="focus"]').click()
  return {'zoom_before':before['k'],'zoom_after':zoom['k'],'rebuilds_during_pan_zoom':after['builds']-before['builds']}
 run('Native mouse-wheel zoom and diagonal drag reuse graph elements',zoompan)
 def description():
  page.locator('[data-tax-mode="descriptions"]').click()
  label=page.locator('[data-tax-node="jrc:F112"] .tax-description').inner_text();assert len(label)>30,label
  page.screenshot(path=str(out/'jrc-taxonomy-descriptions.png'))
  return {'description_chars':len(label),'pages':page.evaluate('fixture.modal().index.nodes.get("jrc:F112").pages')}
 run('Descriptions are visible original source excerpts',description)
 def assigned_navigation():
  page.locator('[data-tax-mode="labels"]').click()
  page.locator('.taxonomy-find').fill('F113');page.locator('[data-tax-action="find"]').click()
  page.locator('[data-tax-node="jrc:F113"]').click()
  page.wait_for_function('fixture.modal().lastNavigation!==null')
  target=page.evaluate('fixture.modal().lastNavigation')
  assert target['kind'] in ['requirement','structured_fact','source_context'],target['kind']
  page.wait_for_function('(id)=>decodeURIComponent(location.hash).includes(id)',arg=target['fieldId'])
  assert page.locator('dialog[open]').count()==1
  assert page.locator('[data-tax-node="jrc:F113"].selected.assigned').count()==1
  page.locator('[data-tax-action="close"]').click()
  targetrow=page.locator('[data-detail-anchor='+json.dumps(target.get('anchorField',target['fieldId']))+']').first
  assert targetrow.count()>0
  page.wait_for_function('(field)=>{const es=[...document.querySelectorAll("#app [data-detail-anchor]")].filter(e=>e.dataset.detailAnchor===field);return es.some(e=>{const b=e.getBoundingClientRect();return b.width>0&&b.y>=0&&b.y<innerHeight;});}',arg=target.get('anchorField',target['fieldId']),timeout=8000)
  b=targetrow.bounding_box();assert b and b['y']<1000
  return {'dashboard_target':target['fieldId'],'kind':target['kind']}
 run('Clicking another assigned node selects it and reveals real requirement behind modal',assigned_navigation)
 def jsonaction():
  detail('by-2014-b30-2015')
  btn=page.locator('[data-class-action="json"][data-class-id="jrc:F112"]').first
  f=btn.get_attribute('data-class-field');d=page.evaluate('(field)=>fixture.index().get("by-2014-b30-2015",field)',f)
  btn.click();page.wait_for_selector('.json-selected')
  assert page.locator('.json-selected').first.get_attribute('data-json-pointer')==d['pointer']
  assert page.locator('.json-file-line code').inner_text()==d['file']
  page.screenshot(path=str(out/'classification-json.png'))
  return {'field':f,'file':d['file'],'pointer':d['pointer']}
 run('Classification JSON button opens exact canonical class assignment',jsonaction)
 def pdfaction():
  # Transport outside fixture; spy only the workspace boundary, not the app handler.
  page.evaluate('()=>{window.pdfSpy=[];window.savedPdf=fixture.viewer().open;fixture.viewer().open=(payload)=>window.pdfSpy.push(payload);}')
  btn=page.locator('[data-class-action="pdf"][data-class-id="jrc:F113"]').first
  f=btn.get_attribute('data-class-field');d=page.evaluate('(field)=>fixture.index().get("by-2014-b30-2015",field)',f)
  btn.click();payload=page.evaluate('window.pdfSpy.at(-1)')
  assert payload['refs']==d['refs'] and payload['fieldId']==f
  page.evaluate('()=>{fixture.viewer().open=window.savedPdf;}')
  return {'field':f,'pdf_refs':len(payload['refs']),'transport':'not run in browser fixture'}
 run('PDF segment sends original assignment evidence to unchanged viewer',pdfaction)
 def cspaliases():
  openclass('jrc_csp','jrc-csp:SHGT');page.locator('[data-tax-mode="all"]').click()
  selected=page.locator('[data-tax-node="jrc-csp:SHGT"]');text=selected.inner_text()
  assert 'Schafe' in text and 'Ziegen' in text and 'RGV' in text
  assert 'Kein gesonderter Beschreibungstext' in text
  assert page.locator('dialog [data-tax-node]').count()==17
  page.screenshot(path=str(out/'csp-aliases.png'))
  page.keyboard.press('Escape');page.wait_for_selector('dialog[open]',state='detached')
  return {'nodes':17,'aliases_from_institute':True,'invented_descriptions':False}
 run('CSP aliases in all-information mode; native Escape closes modal',cspaliases)
 def mobile():
  page.set_viewport_size({'width':600,'height':900});openclass('capri','capri:regio_row:SHEP')
  page.locator('[data-tax-mode="labels"]').click()
  box=page.locator('dialog').bounding_box();v=page.locator('.taxonomy-viewport').bounding_box()
  assert box['width']<=600.5 and box['height']<=900.5
  assert v['height']>=150
  assert page.locator('[data-tax-action="close"]').is_visible()
  page.screenshot(path=str(out/'taxonomy-mobile.png'));page.locator('[data-tax-action="close"]').click();page.set_viewport_size({'width':1600,'height':1000})
  return {'modal':box,'viewport_height':v['height']}
 run('Floating modal remains usable on 600px screen',mobile)
 def combos():
  page.evaluate("location.hash='#combinations?region=BY&period=p2023'")
  page.wait_for_selector('[data-combo="q"]')
  page.locator('[data-search-mode="code"]').click();page.locator('[data-combo="q"]').fill('K10')
  page.wait_for_function('fixture.ids().length>0&&fixture.ids().every(id=>fixture.data().byId.get(id).code.includes("K10"))')
  assert page.evaluate('location.hash.includes("searchMode=code")')
  return {'filtered_measures':page.evaluate('fixture.ids()')}
 run('Combinations page shares scoped search and URL state',combos)
 run('No uncaught renderer exceptions',lambda: {'exceptions':len(errors)} if not errors else (_ for _ in ()).throw(AssertionError(errors)))
 browser.close()
