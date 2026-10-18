"""Native Chromium renderer fixture; NOT a bypass of blocked site navigation.

No browser network access. Locally authored modules are transpiled into isolated
CommonJS-like wrappers in memory. The original modal, app HTML/event handlers,
model and JSON viewer run in Chromium. PDF transport/worker is a test double;
real HTTP delivery and existing PDF viewer regressions are tested separately.
"""
from __future__ import annotations
from pathlib import Path
import base64,json,re,posixpath,hashlib,os,shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
WEB=ROOT/'web'

def js_bundle():
    funcs=[];checks={}
    for path in sorted((WEB/'js').glob('*.js')):
        key=path.relative_to(WEB).as_posix();raw=path.read_text(encoding='utf-8');checks[key]=hashlib.sha256(path.read_bytes()).hexdigest();exports={};code=raw
        def resolve(spec):return posixpath.normpath(posixpath.join(posixpath.dirname(key),spec))
        def imports(m):
            names=m[1].strip();spec=resolve(m[2]);names=re.sub(r'\bas\b',':',names)
            return f'const {names}=require({json.dumps(spec)});'
        code=re.sub(r"^import\s+(\{.*?\})\s+from\s+['\"]([^'\"]+)['\"];?\s*$",imports,code,flags=re.M)
        def reexports(m):
            names=m[1];spec=m[2]
            pairs=[]
            for item in names.split(','):
                bits=item.strip().split(' as ');local=bits[0];name=bits[-1];pairs.append(f'{json.dumps(name)}:require({json.dumps(resolve(spec))})[{json.dumps(local)}]')
            return 'Object.assign(exports,{'+','.join(pairs)+'});'
        code=re.sub(r"^export\s*\{([^}]+)\}\s*from\s*['\"]([^'\"]+)['\"];?",reexports,code,flags=re.M)
        def local_exports(m):
            for item in m[1].split(','):
                bits=item.strip().split(' as ');exports[bits[-1]]=bits[0]
            return ''
        code=re.sub(r'^export\s*\{([^}]+)\};?',local_exports,code,flags=re.M)
        for name in re.findall(r'^export\s+(?:async\s+)?(?:function|class)\s+(\w+)',code,re.M):exports[name]=name
        for name in re.findall(r'^export\s+const\s+(\w+)\s*=',code,re.M):exports[name]=name
        for names in re.findall(r'^export\s+const\s*\{([^}]+)\}',code,re.M):
            for name in names.split(','):exports[name.strip()]=name.strip()
        code=re.sub(r'^export\s+(?=(?:async\s+)?(?:function|class|const)\b)','',code,flags=re.M)
        code=code.replace('import.meta.url',json.dumps('http://local-fixture.invalid/'+key))
        if key=='js/app.js':
            code=code.replace('boot();','window.fixtureBoot=boot;')
            code+='\nwindow.fixture={start:boot,ids:()=>filterMeasures(allLive(),activeFilters()).map(m=>m.id),state:()=>activeFilters(),data:()=>data,index:()=>detailIndex,modal:()=>taxonomyDialog,viewer:()=>viewer,render};'
        funcs.append(json.dumps(key)+':function(require,exports){\n'+code+'\nObject.assign(exports,{'+','.join(json.dumps(k)+':'+v for k,v in exports.items())+'});\n}')
    funcs.append('"vendor/pdfjs/pdf.min.mjs":function(require,exports){exports.GlobalWorkerOptions={};exports.getDocument=()=>({promise:Promise.reject(new Error("PDF transport is outside the renderer fixture"))});}')
    return '(()=>{const factories={'+',\n'.join(funcs)+'};const cache={};function require(id){if(cache[id])return cache[id];if(!factories[id])throw new Error("No fixture module "+id);const exports={};cache[id]=exports;factories[id](require,exports);return exports;}require("js/app.js");})();',checks

def setup(page):
    # Every asset stays inside the local fixture. No network or permission changes.
    html=(WEB/'index.html').read_text(encoding='utf-8');html=re.sub(r'<script[\s\S]*?</script>','',html);html=re.sub(r'<link[^>]+>','',html)
    css='\n'.join((WEB/name).read_text(encoding='utf-8') for name in ['styles.css','deja-mett.css','source-workspace.css','classification-controls.css','fact-segments.css','developer-controls.css','taxonomy.css','review.css'])
    def asset_url(m):
        name=m[1].strip("\"'")
        file=WEB/name
        if file.is_file():
            mime='image/png' if file.suffix=='.png' else 'image/svg+xml' if file.suffix=='.svg' else 'image/webp'
            return f'url(data:{mime};base64,{base64.b64encode(file.read_bytes()).decode()})'
        return 'none'
    css=re.sub(r'url\(([^)]+)\)',asset_url,css)
    page.set_content(html,wait_until='domcontentloaded');page.add_style_tag(content=css)
    page.evaluate('Object.defineProperty(document,"baseURI",{get:()=>"http://local-fixture.invalid/"})')
    def read_asset(name):
        file=(WEB/name).resolve()
        if not file.is_relative_to(WEB) or not file.is_file():raise ValueError('Unknown fixture asset')
        return file.read_text(encoding='utf-8')
    page.expose_function('fixtureReadJSON',read_asset)
    page.evaluate('''()=>{window.fixtureFetches=[];window.fetch=async url=>{const u=new URL(String(url),document.baseURI);if(u.host!=='local-fixture.invalid')throw new Error('No network in fixture');const path=decodeURIComponent(u.pathname.slice(1));window.fixtureFetches.push(path);const body=await window.fixtureReadJSON(path);return new Response(body,{status:200,headers:{'Content-Type':'application/json'}});};}''')
    bundle,hashes=js_bundle();page.add_script_tag(content=bundle)
    page.evaluate('window.fixtureBoot()')
    image='data:image/png;base64,'+base64.b64encode((WEB/'assets/deja-mett-sidebar.png').read_bytes()).decode()
    page.evaluate('(url)=>{for(const img of document.querySelectorAll(".sidebar-brand-image"))img.src=url;window.fixFixtureBrand=()=>{for(const img of document.querySelectorAll(".sidebar-brand-image"))img.src=url;};}',image)
    return hashes

if __name__=='__main__':
    out=ROOT/'docs/qa/native-v10_4';out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium'),headless=True,args=['--no-sandbox'] if hasattr(os,'geteuid') and os.geteuid()==0 else [])
        page=browser.new_page(viewport={'width':1600,'height':1000},reduced_motion='reduce')
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        hashes=setup(page)
        page.wait_for_selector('[data-class-action="taxonomy"]',timeout=60000)
        page.locator('[data-class-action="taxonomy"]').first.click()
        page.wait_for_selector('dialog[open] [data-tax-node]')
        page.screenshot(path=str(out/'taxonomy-initial.png'))
        print('Nodes',page.locator('dialog [data-tax-node]').count(),'selected',page.locator('.taxonomy-node.selected').inner_text(),'errors',errors)
        print('measure count',page.evaluate('fixture.ids().length'))
        browser.close()
