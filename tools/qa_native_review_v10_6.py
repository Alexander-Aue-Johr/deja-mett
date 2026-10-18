"""Native renderer fixture, zero browser network. Public local assets and the
feedback store are bridged in memory for component integration. HTTP, HTTPS,
origin checks are tested separately with actual requests. No policy bypass."""
from pathlib import Path
import sys,json,tempfile,traceback
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'tools'))
from qa_native_taxonomy_fixture import setup
from review_feedback import FeedbackStore, FeedbackError
sys.path.insert(0,str(ROOT))
from start import feedback_cluster_registry
from playwright.sync_api import sync_playwright
OUT=ROOT/'docs/qa/native-v10_6';OUT.mkdir(parents=True,exist_ok=True)
review=json.loads((ROOT/'web/data/canonical/review/assignment-review.json').read_text(encoding='utf-8'));ids,aliases=feedback_cluster_registry(review)
checks=[];errors=[]
def run(name,fn):
 try:detail=fn();checks.append({'name':name,'passed':True,'detail':detail});print('PASS',name,flush=True)
 except Exception as e:checks.append({'name':name,'passed':False,'error':str(e),'trace':traceback.format_exc()});print('FAIL',name,str(e),flush=True);raise
 finally:(OUT/'checks.json').write_text(json.dumps({'environment':'Chromium renderer fixture, no browser navigation/network; real app modules and feedback store bridged locally. PDF transport is a test double. Real network API tested separately.','checks':checks,'page_errors':errors},ensure_ascii=False,indent=2))
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 store=FeedbackStore(Path(tmp)/'comments.json',ids,aliases)
 def bridge(req):
  try:
   if req['method']=='POST':return {'status':200,'body':{'comment':store.save(req['body'])}}
   return {'status':200,'body':store.current(req.get('key'))}
  except FeedbackError as e:return {'status':e.status,'body':{'error':e.message}}
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1510,'height':1040});page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate('()=>{window.actualNativeFetch=window.fetch;}')
 setup(page)
 code=(ROOT/'web/js/review-feedback.js').read_text(encoding='utf-8').replace('export function','function').replace('export class','class')
 page.add_script_tag(content='(()=>{'+code+'\nwindow.NativeTestReviewFeedback=ReviewFeedback;})();')
 def native_fetch_context():
  result=page.evaluate("""async()=>{
    const raw=window.actualNativeFetch;
    let broken='';try{await ({fetch:raw}).fetch('data:text/plain,native-ok');}catch(e){broken=e.message;}
    const fixed=new window.NativeTestReviewFeedback({root:document.createElement('div'),notify(){},fetchImpl:raw});
    const response=await fixed.fetch('data:text/plain,native-ok');
    return {before:broken,after:await response.text()};
  }""")
  assert 'Illegal invocation' in result['before'];assert result['after']=='native-ok';return result
 run('Native Window.fetch fails as old object method but succeeds through fixed binding',native_fetch_context)
 page.expose_function('fixtureFeedback',bridge)
 page.evaluate('''()=>{
  const vals=new Map();Object.defineProperty(window,'localStorage',{value:{getItem:k=>vals.get(k)||null,setItem:(k,v)=>vals.set(k,v),removeItem:k=>vals.delete(k)}});
  const old=fetch;window.feedbackPosts=[];window.fetch=async(url,opts={})=>{
   const u=new URL(String(url),document.baseURI);
   if(u.pathname==='/api/review/comments'){
    const req={method:opts.method||'GET',body:opts.body?JSON.parse(opts.body):null,key:opts.headers?.['X-Review-Writer']};
    if(req.method==='POST')window.feedbackPosts.push(req.body);
    const response=await fixtureFeedback(req);return new Response(JSON.stringify(response.body),{status:response.status,headers:{'Content-Type':'application/json'}});
   }return old(url,opts);
  };
 }''')
 def openpage():
  page.locator('a.nav-item[href="#reconciliation"]').click();page.locator('.review-cluster').first.wait_for(timeout=40000)
  page.evaluate('fixFixtureBrand()')
 def first():
  openpage();assert page.locator('.review-cluster').count()==109;assert page.locator('.review-case').count()==269
  assert page.locator('.review-preference').count()==4;assert page.locator('.review-preference .review-group').count()==12;assert page.locator('[data-filter]').count()==0;assert page.locator('.review-api-warning').count()==0
  page.screenshot(path=str(OUT/'01-zuordnungsabgleich.png'))
  return {'clusters':109,'cards':269,'filters':0}
 run('Preference groups and three nested mismatch groups retain all cases without filters',first)
 def adoption():
  page.get_by_role('button',name='Übernahmeprüfung',exact=True).click();page.locator('#review-adoptions').scroll_into_view_if_needed()
  text=page.locator('#review-adoptions').inner_text();assert '47' in text and '37' in text and '75' in text and '38' in text;assert 'Alle bestätigten Handzuordnungen' in text
  page.screenshot(path=str(OUT/'02-uebernahmepruefung.png'))
  return {'unique_editions':37,'added_codes':75,'existing_codes':38}
 run('Adoption status computed from loaded catalogue',adoption)
 def save():
  cluster=page.locator('.review-cluster').first;cluster.locator('[data-review-name]').fill('Prüftest')
  cluster.locator('[data-review-comment]').fill('Bitte den Geltungsbereich für die Handzuordnung prüfen.')
  page.wait_for_function('window.feedbackPosts.length===1',timeout=10000)
  page.wait_for_function('document.querySelector("#notice").textContent==="Gespeichert"')
  current=store.current();assert len(current['clusters'])==1
  cluster.locator('[data-review-comment]').fill('Präzisierung: nur für die ausdrücklich genannte Nutzungsalternative.')
  page.wait_for_function('window.feedbackPosts.length===2');page.wait_for_timeout(250)
  raw=json.loads(store.path.read_text(encoding='utf-8'));record=next(iter(next(iter(raw['clusters'].values())).values()))
  assert len(record['history'])==1;assert record['history'][0]['author']=='Prüftest';assert record['current']['revision']==2
  assert 'Historie' not in page.locator('.review-feedback').first.inner_text()
  page.screenshot(path=str(OUT/'03-kommentar.png'))
  return {'debounced_posts':2,'current_revision':2,'previous_version_internal':True,'success_toast':'Gespeichert'}
 run('Native typing debounces, saves current comment and retains older version privately',save)
 def reloadroute():
  page.locator('a.nav-item[href="#measures"]').click();page.locator('[data-search-mode="code"]').wait_for();openpage()
  assert page.locator('[data-review-comment]').first.input_value().startswith('Präzisierung')
  return 'Gespeicherter Text wieder vorhanden'
 run('Returning to page restores persisted comment',reloadroute)
 def snapshotjson():
  b=page.locator('[data-review-action="json"]').first;expected=b.get_attribute('data-review-code');b.click()
  page.locator('.json-selected').wait_for(timeout=15000)
  assert '/cases/' in page.locator('.json-selected').first.get_attribute('data-json-pointer')
  assert expected in page.locator('.json-selected').first.inner_text();assert 'review/assignment-review.json' in page.locator('.json-file-line').inner_text()
  page.screenshot(path=str(OUT/'04-abgleich-json.png'))
  return {'code':expected,'file':'data/review/assignment-review.json'}
 run('Snapshot JSON chip opens exact original code, not a fabricated current assignment',snapshotjson)
 def currentjson():
  b=page.locator('.review-case [data-class-action="json"]').first;b.click();page.wait_for_function('document.querySelector(".json-file-line")?.textContent.includes("data/measures/")')
  assert '/classifications/' in page.locator('.json-selected').first.get_attribute('data-json-pointer')
  return 'Existing canonical classification navigation reused'
 run('Current code JSON uses original canonical measure field',currentjson)
 def topology():
  page.locator('[data-source-ui="close"]').click()
  b=page.locator('[data-review-action="taxonomy"]').first;code=b.get_attribute('data-review-code');b.click()
  page.wait_for_selector('dialog[open] .taxonomy-node.selected');assert code in page.locator('.taxonomy-node.selected').inner_text()
  page.screenshot(path=str(OUT/'05-taxonomie.png'));page.locator('[data-tax-action="close"]').click()
  return {'selected':code}
 run('Snapshot code opens existing zoomable taxonomy modal in current measure context',topology)
 def pdfroute():
  page.evaluate('()=>{window.pdfSpy=[];window.pdfOld=fixture.viewer().open;fixture.viewer().open=x=>window.pdfSpy.push(x);}')
  c=page.locator('.review-case').filter(has=page.locator('a[href="#measure?id=by-2014-b20-2015"]')).first
  c.locator('.review-source-warning [data-review-action="evidence"]').click()
  payload=page.evaluate('pdfSpy.at(-1)');assert 'a-460f846150df124d' in payload['refs'];assert payload['measureId']=='by-2014-b20-2015'
  page.evaluate('()=>{fixture.viewer().open=window.pdfOld;}')
  return {'evidence_refs':len(payload['refs']),'pdf_transport':'test double, real PDF fetched separately'}
 run('B20 warning sends corrected existing evidence anchors to unchanged PDF viewer',pdfroute)
 def methods():
  page.get_by_role('button',name='Methodische Grenzen',exact=True).click();page.locator('#review-method-title').scroll_into_view_if_needed();page.screenshot(path=str(OUT/'06-methodik.png'))
  assert 'DCOW hat dadurch keine andere Definition' in page.locator('#review-methodology').inner_text()
  assert 'Streuwiesen' in page.locator('#review-methodology').inner_text();assert 'B40' in page.locator('#review-methodology').inner_text()
  route=page.evaluate('location.hash')
  page.locator('[data-review-scroll="review-source-capri"]').first.click()
  assert page.evaluate('location.hash')==route
  assert page.locator('#review-source-capri').count()==1
  return 'Definitions, inconsistency and recommendations visibly separated'
 run('Methodology section includes verified definitions and open discussion',methods)
 def study_links():
  page.locator('#review-finding-sheep-usage details > summary').click()
  row=page.locator('#review-finding-sheep-usage tr').filter(has=page.locator('a[href="#measure?id=by-2014-b40-2015"]'))
  row.locator('[data-review-study="json"]').first.click()
  page.wait_for_function('document.querySelector(".json-selected")?.getAttribute("data-json-pointer").startsWith("/consistency_analysis/cases/")')
  assert 'GRAS' in page.locator('.json-selected').inner_text()
  page.locator('[data-source-ui="close"]').click()
  row.locator('[data-review-study="taxonomy"]').click()
  page.wait_for_selector('dialog[open] .taxonomy-node.selected');assert 'GRAS' in page.locator('.taxonomy-node.selected').inner_text()
  page.locator('[data-tax-action="close"]').click()
  page.evaluate('()=>{window.studySpy=[];window.pdfOld=fixture.viewer().open;fixture.viewer().open=x=>window.studySpy.push(x);}')
  row.locator('[data-review-study="pdf"]').first.click()
  payload=page.evaluate('studySpy.at(-1)');assert payload['measureId']=='by-2014-b40-2015';assert 'a-df6ebd35ba81bfcf' in payload['refs']
  page.evaluate('()=>{fixture.viewer().open=window.pdfOld;}')
  page.screenshot(path=str(OUT/'08-b40-quellen.png'))
  return {'matched_spreadsheet_case':'B40','links':['actual spreadsheet JSON','taxonomy','existing PDF anchors']}
 run('Discussion includes matched B40 case with working JSON, taxonomy and PDF navigation',study_links)
 def tone():
  text=page.locator('.review-page').inner_text()
  for forbidden in ['Meeting','Jour fixe','Umsetzungsprüfung','fachliche Freigabe']:
   assert forbidden not in text,forbidden
  return 'No personal discussion references or rejected disclaimer in displayed page'
 run('Displayed page tone including collapsed summaries',tone)
 def mobile():
  page.set_viewport_size({'width':630,'height':940});page.locator('.review-group').first.scroll_into_view_if_needed()
  b=page.locator('.review-cluster').first.bounding_box();assert b['width']<=630
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+2')
  page.screenshot(path=str(OUT/'07-mobile.png'));page.set_viewport_size({'width':1510,'height':1040})
  return {'cluster_width':b['width']}
 run('Narrow page remains scrollable without whole-page horizontal overflow',mobile)
 run('No uncaught renderer exceptions',lambda: {'errors':errors} if not errors else (_ for _ in ()).throw(AssertionError(errors)))
 browser.close()
