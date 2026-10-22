import {pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL} from '../../web/js/pdf-representation.js';
/** Small deterministic DOM/PDF double for actual SourceViewer lifecycle tests.
 * It models node identity and geometry, not a browser's rendering performance.
 */
import vm from 'node:vm';
import {readFileSync} from 'node:fs';
import {escapeHTML,relationCategory} from '../../web/js/model.js';
import {PdfHighlightIndex,groupPageAnnotations,HIGHLIGHT_PRIORITY} from '../../web/js/pdf-highlight-index.js';

export const deferred=()=>{let resolve,reject;const promise=new Promise((a,b)=>{resolve=a;reject=b;});return {promise,resolve,reject};};
const decode=s=>String(s).replace(/&quot;/g,'"').replace(/&#39;/g,"'").replace(/&lt;/g,'<').replace(/&gt;/g,'>').replace(/&amp;/g,'&');
const dataKey=s=>s.replace(/-([a-z])/g,(_,c)=>c.toUpperCase());

export function makePdfFixture(data=null,{viewerSource=null}={}){
 const stats={shellWrites:0,pageWrites:0,buttons:0,overlays:0,canvases:0,boxWrites:0,pdfRequests:0,getPages:[],renders:[],pulses:[],pulseCancels:0},observers=[],resizers=[],documents=new Map();
 let document;
 class Node {
  constructor(tag='div'){
   this.tagName=tag.toUpperCase();this.children=[];this.parentNode=null;this._text='';this._class='';this._hidden=false;this._title='';this.attributes=new Map();this._height=0;this._width=0;this.scrollTop=0;
   this.dataset=new Proxy({},{set:(target,key,value)=>{if(this._class.startsWith('pdf-box')&&target[key]!==value)stats.boxWrites++;target[key]=String(value);return true;}});
   this.style={cssText:'',setProperty(key,value){this[key]=value;}};
   this.classList={add:(...classes)=>{this.className=[...new Set([...this.className.split(' ').filter(Boolean),...classes])].join(' ');},remove:(...classes)=>{this.className=this.className.split(' ').filter(c=>!classes.includes(c)).join(' ');},toggle:(name,on)=>{const present=this.className.split(' ').includes(name);on=on??!present;if(on)this.classList.add(name);else this.classList.remove(name);return on;},contains:name=>this.className.split(' ').includes(name)};
   if(tag==='button')stats.buttons++;if(tag==='canvas')stats.canvases++;
  }
  get isConnected(){return this===host||this===dashboard||Boolean(this.parentNode?.isConnected);}
  get className(){return this._class;}set className(v){if(this._class.startsWith('pdf-box')&&v!==this._class)stats.boxWrites++;if(!this._class.startsWith('pdf-box')&&String(v).startsWith('pdf-box'))stats.overlays++;this._class=String(v);}
  get hidden(){return this._hidden;}set hidden(v){if(this._class.startsWith('pdf-box')&&Boolean(v)!==this._hidden)stats.boxWrites++;this._hidden=Boolean(v);}
  get title(){return this._title;}set title(v){if(this._class.startsWith('pdf-box')&&v!==this._title)stats.boxWrites++;this._title=String(v);}
  get textContent(){return this._text+this.children.map(c=>c.textContent).join('');}set textContent(v){this._text=String(v);for(const child of this.children)child.parentNode=null;this.children=[];}
  set innerHTML(html){
   if(this===host)stats.shellWrites++;if(this.className==='pdf-pages')stats.pageWrites++;
   for(const child of this.children)child.parentNode=null;this.children=[];this._text='';
   const stack=[this],tokens=String(html).match(/<[^>]+>|[^<]+/g)||[];
   for(const token of tokens){
    if(token.startsWith('</')){if(stack.length>1)stack.pop();continue;}
    if(token.startsWith('<')){
     const tag=token.match(/^<([\w-]+)/)?.[1];if(!tag)continue;const node=new Node(tag);
     for(const match of token.slice(tag.length+1).matchAll(/([\w:-]+)(?:=(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g))node.setAttribute(match[1],decode(match[2]??match[3]??match[4]??''));
     stack.at(-1).append(node);if(!['input','img','br','hr','meta','link'].includes(tag)&&!token.endsWith('/>'))stack.push(node);
    }else stack.at(-1)._text+=decode(token);
   }
  }
  get innerHTML(){return '';}
  setAttribute(key,value){
   value=String(value);if(this.className.startsWith('pdf-box')&&this.attributes.get(key)!==value)stats.boxWrites++;this.attributes.set(key,value);
   if(key==='class')this.className=value;else if(key.startsWith('data-'))this.dataset[dataKey(key.slice(5))]=value;else if(key==='hidden')this.hidden=true;else if(key==='style'){this.style.cssText=value;this._width=Number(value.match(/width:([\d.]+)px/)?.[1]||0);this._height=Number(value.match(/height:([\d.]+)px/)?.[1]||0);}else this[key]=value;
  }
  getAttribute(key){return this.attributes.get(key)??null;}
  append(...children){for(const child of children){child.remove();child.parentNode=this;this.children.push(child);}}
  prepend(child){child.remove();child.parentNode=this;this.children.unshift(child);}
  before(child){const parent=this.parentNode;if(!parent)return;child.remove();child.parentNode=parent;parent.children.splice(parent.children.indexOf(this),0,child);}
  remove(){if(this.parentNode){const parent=this.parentNode;parent.children.splice(parent.children.indexOf(this),1);this.parentNode=null;}}
  matches(selector){
   const attrs=[...selector.matchAll(/\[([^\]=~]+)(?:(~?=)["']?([^\]"']+)["']?)?\]/g)];let simple=selector.replace(/\[[^\]]+\]/g,'');
   const id=simple.match(/#([\w-]+)/)?.[1];if(id&&this.id!==id)return false;
   for(const match of simple.matchAll(/\.([\w-]+)/g))if(!this.className.split(' ').includes(match[1]))return false;
   const tag=simple.match(/^[\w-]+/)?.[0];if(tag&&this.tagName!==tag.toUpperCase())return false;
   return attrs.every(([,key,op,value])=>{const actual=key.startsWith('data-')?this.dataset[dataKey(key.slice(5))]:this.attributes.get(key);return op==='~='?String(actual||'').split(' ').includes(value):op==='='?actual===value:actual!==undefined;});
  }
  querySelectorAll(selector){
   const parts=selector.trim().split(/\s+(?![^[]*\])/),leaf=parts.pop(),result=[];
   const walk=node=>{for(const child of node.children){if(child.matches(leaf)){let ancestor=child.parentNode,index=parts.length-1;while(ancestor&&index>=0){if(ancestor.matches(parts[index]))index--;ancestor=ancestor.parentNode;}if(index<0)result.push(child);}walk(child);}};walk(this);return result;
  }
  querySelector(selector){return this.querySelectorAll(selector)[0]||null;}
  closest(selector){for(let node=this;node;node=node.parentNode)if(node.matches(selector))return node;return null;}
  focus(){document.activeElement=this;}
  get clientWidth(){return this._width||600;}set clientWidth(v){this._width=v;}
  get clientHeight(){return this._height||500;}set clientHeight(v){this._height=v;}
  get offsetTop(){if(!this.classList.contains('pdf-page'))return 0;let top=20;for(const sibling of this.parentNode?.children||[]){if(sibling===this)break;if(sibling.classList.contains('pdf-page'))top+=sibling.clientHeight+19;}return top;}
  getContext(){return {};}
  animate(keyframes,options){const animation={cancel(){stats.pulseCancels++;},onfinish:null};stats.pulses.push({node:this,keyframes,options,animation});return animation;}
 }
 const host=new Node(),dashboard=new Node(),body=new Node();
 document={activeElement:null,baseURI:'http://localhost/',body,createElement:tag=>new Node(tag),getElementById:id=>id==='source-host'?host:id==='app'?dashboard:host.querySelector('#'+id),addEventListener(){}};
 const window={innerWidth:1440,scrollY:0,devicePixelRatio:1,matchMedia:()=>({matches:false}),scrollTo(){}};
 const context=vm.createContext({pdfRepresentationLabel,pdfRepresentationNote,pdfResourceURL,h:escapeHTML,relationCategory,PdfHighlightIndex,groupPageAnnotations,HIGHLIGHT_PRIORITY,document,console,URL,setTimeout,clearTimeout,CSS:{escape:s=>s},window,getComputedStyle:()=>({paddingLeft:'10',paddingRight:'10'}),requestAnimationFrame:callback=>{queueMicrotask(callback);return 1;},IntersectionObserver:class{constructor(callback,options){this.callback=callback;this.options=options;this.targets=[];observers.push(this);}observe(target){this.targets.push(target);}disconnect(){this.disconnected=true;}},ResizeObserver:class{constructor(callback){this.callback=callback;resizers.push(this);}observe(){}disconnect(){this.disconnected=true;}}});
 let source=viewerSource||readFileSync(new URL('../../web/js/pdf-viewer.js',import.meta.url),'utf8');
 source=source.replace(/^import .*;\s*$/gm,'').replace(/^GlobalWorkerOptions\.workerSrc.*;\s*$/gm,'').replace('export class SourceViewer','class SourceViewer');
 vm.runInContext(source+'\nglobalThis.Viewer=SourceViewer;',context);
 if(!data){
  const docs=['a','b'].map(id=>({id,title:id,url:id+'.pdf',page_count:20,pages:Array.from({length:20},(_,i)=>({number:i+1,width:600,height:1000}))}));
  const annotations=[{id:'prefix',doc:'a',page:10,boxes:[[10,80,200,90]],quote:'Antragsberechtigt sind:',owners:[{measure_id:'m1'}]},{id:'body',doc:'a',page:10,boxes:[[10,110,400,120],[10,130,450,140]],quote:'Vollständiger Antragstext',owners:[{measure_id:'m1'}]},{id:'continuation',doc:'a',page:11,boxes:[[10,60,400,70]],quote:'Fortsetzung',owners:[{measure_id:'m1'}]},{id:'other',doc:'a',page:10,boxes:[[10,200,400,210]],quote:'Andere Maßnahme',owners:[{measure_id:'m2'}]},{id:'b-ref',doc:'b',page:2,boxes:[[10,100,200,110]],quote:'Dokument B',owners:[{measure_id:'m2'}]}];
  const measures=[{id:'m1',code:'A1',title:'Erste Maßnahme'},{id:'m2',code:'A2',title:'Zweite Maßnahme'}];
  data={documents:docs,annotations,related:new Map(measures.map(m=>[m.id,[]])),byDoc:new Map(docs.map(d=>[d.id,d])),annotationById:new Map(annotations.map(a=>[a.id,a])),byId:new Map(measures.map(m=>[m.id,m]))};
 }
 const viewer=new context.Viewer(data,()=>{},{host,embedded:true});
 viewer.pdf=async id=>{
  stats.pdfRequests++;
  if(!documents.has(id))documents.set(id,{id,async getPage(no){stats.getPages.push([id,no]);const dimensions=data.byDoc.get(id).pages[no-1];return {getViewport:({scale})=>({width:dimensions.width*scale,height:dimensions.height*scale}),render(){stats.renders.push([id,no]);return {promise:Promise.resolve(),cancel(){}};}};}});
  return documents.get(id);
 };
 return {viewer,data,stats,host,document,window,documents,observers,resizers,Node,
  createWorkspace(options={}){
   context.SourceViewer=context.Viewer;
   context.JsonViewer=class{constructor(){this.opened=false;}async open(descriptor){this.descriptor=descriptor;this.opened=true;return true;}close(){this.opened=false;}};
   const code=readFileSync(new URL('../../web/js/source-workspace.js',import.meta.url),'utf8').replace(/^import .*;\s*$/gm,'').replace('export class SourceWorkspace','class SourceWorkspace');
   vm.runInContext('{\n'+code+'\nglobalThis.Workspace=SourceWorkspace;\n}',context);
   const workspace=new context.Workspace(data,()=>{},{host,...options});workspace.pdf.pdf=viewer.pdf;return workspace;
  },
  async flush(){await new Promise(resolve=>setTimeout(resolve,0));},intersect(numbers){const observer=observers.at(-1);observer.callback(observer.targets.map(target=>({target,isIntersecting:numbers.includes(Number(target.dataset.page))})));}};
}
