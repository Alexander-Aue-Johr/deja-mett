/** One isolated editor per browser/cluster. Saves are sequential and idempotent. */
const PREFIX='deja-mett.review.';
function stored(key,otherwise){try{return localStorage.getItem(PREFIX+key)||otherwise;}catch{return otherwise;}}
function remember(key,value){try{localStorage.setItem(PREFIX+key,value);}catch{/* Session drafts still stay in memory. */}}
function forget(key){try{localStorage.removeItem(PREFIX+key);}catch{}}
function keyForBrowser(){
 let key=stored('writer','');if(!/^[a-f0-9]{64}$/.test(key)){key=Array.from(crypto.getRandomValues(new Uint8Array(32)),b=>b.toString(16).padStart(2,'0')).join('');remember('writer',key);}return key;
}
export function reviewEndpoint(baseURI){return new URL('api/review/comments',baseURI);}
export class ReviewFeedback {
 constructor({root,notify,fetchImpl=(...args)=>globalThis.fetch(...args),delay=800}={}){
  this.root=root;this.notify=notify;this.fetch=(...args)=>Reflect.apply(fetchImpl,globalThis,args);this.delay=delay;this.key=keyForBrowser();
  this.editors=new Map();this.remote={};this.loadError='';this.clusterAliases={};
  root.addEventListener('input',e=>{
   const form=e.target.closest('[data-review-editor]');if(!form)return;
   const id=form.dataset.reviewEditor,state=this.editor(id);
   state.author=form.querySelector('[data-review-name]').value;state.comment=form.querySelector('[data-review-comment]').value;
   if(state.author.trim()){
    remember('name',state.author);
    if(e.target.matches('[data-review-name]'))for(const [otherId,other]of this.editors)if(otherId!==id&&!other.author&&!other.dirty){
     other.author=state.author;const field=this.root.querySelector(`[data-review-editor="${otherId}"] [data-review-name]`);if(field)field.value=state.author;
    }
   }
   state.dirty=true;state.error='';this.persist(id,state);this.showError(id,'');
   clearTimeout(state.timer);state.timer=setTimeout(()=>this.save(id),this.delay);
  });
  root.addEventListener('click',e=>{const b=e.target.closest('[data-review-retry]');if(b)this.save(b.dataset.reviewRetry);});
  window.addEventListener('hashchange',()=>this.flush());
  window.addEventListener('pagehide',()=>this.flush(true));
 }
 async load(){
  try{
   const res=await this.fetch(reviewEndpoint(document.baseURI),{headers:{'X-Review-Writer':this.key},cache:'no-store'});
   if(!res.ok){let reason='';try{reason=(await res.json()).error||'';}catch{}throw new Error(reason||`Kommentare sind gerade nicht erreichbar (HTTP ${res.status}).`);}
   const obj=await res.json();if(!obj.clusters)throw new Error('Ungültige Antwort des Kommentarservice.');
   this.remote=obj.clusters;this.loadError='';
   // Never overwrite unsent or in-flight local edits when revisiting the page.
   for(const [id,state] of this.editors)if(!state.dirty&&!state.saving){const mine=this.remote[id]?.find(x=>x.mine);if(mine){Object.assign(state,{author:mine.author,comment:mine.comment,revision:mine.revision});}}
  }catch(error){this.loadError=error.message==='Failed to fetch'?'Die Verbindung zum Kommentarspeicher ist unterbrochen.':error.message;}
 }
 editor(id){
  if(this.editors.has(id))return this.editors.get(id);
  const mine=this.remote[id]?.find(c=>c.mine);
  let draft=null;try{draft=JSON.parse(stored('draft.'+id,'null'));if(!draft&&this.clusterAliases[id])draft=JSON.parse(stored('draft.'+this.clusterAliases[id],'null'));}catch{}
  const s={author:mine?.author||stored('name',''),comment:mine?.comment||'',revision:mine?.revision||0,dirty:false,error:'',saving:false};
  if(draft&&typeof draft.author==='string'&&typeof draft.comment==='string'){
   Object.assign(s,{author:draft.author,comment:draft.comment,revision:draft.revision,dirty:true});
   if(mine&&draft.comment===mine.comment&&draft.author===mine.author){s.dirty=false;s.revision=mine.revision;forget('draft.'+id);}
   else if(mine&&mine.revision!==draft.revision)s.error='Ein anderer Tab hat diesen Kommentar geändert. Der lokale Entwurf ist erhalten; bitte vor dem Speichern vergleichen.';
  }
  this.editors.set(id,s);return s;
 }
 persist(id,s){remember('draft.'+id,JSON.stringify({author:s.author,comment:s.comment,revision:s.revision}));}
 showError(id,text){const node=this.root.querySelector(`[data-review-error="${id}"]`);if(node){node.textContent=text;node.hidden=!text;}const retry=this.root.querySelector(`[data-review-retry="${id}"]`);if(retry)retry.hidden=!text;}
 async save(id,keepalive=false){
  const state=this.editor(id);clearTimeout(state.timer);
  if(!state.dirty||state.saving)return;
  if(!state.author.trim()){state.error='Bitte einen Namen angeben; der Entwurf bleibt lokal erhalten.';this.showError(id,state.error);return;}
  if(this.loadError){await this.load();if(this.loadError){this.showError(id,this.loadError);return;}}
  state.saving=true;
  const sent={cluster_id:id,writer_key:this.key,author:state.author.trim(),comment:state.comment,revision:state.revision};
  try{
   const res=await this.fetch(reviewEndpoint(document.baseURI),{
    method:'POST',headers:{'Content-Type':'application/json','X-Deja-Mett-Write':'1'},body:JSON.stringify(sent),keepalive});
   const obj=await res.json();if(!res.ok)throw new Error(obj.error||`Speichern fehlgeschlagen (${res.status}).`);
   const saved=obj.comment;if(!saved?.revision)throw new Error('Speicherung nicht bestätigt.');
   state.revision=saved.revision;state.error='';this.showError(id,'');
   this.remote[id]=[...(this.remote[id]||[]).filter(c=>!c.mine),saved];
   if(state.author.trim()===sent.author&&state.comment===sent.comment){state.dirty=false;forget('draft.'+id);}else this.persist(id,state);
   this.notify('Gespeichert');
  }catch(error){state.error=error.message;this.showError(id,state.error);this.persist(id,state);}
  finally{state.saving=false;if(state.dirty&&!state.error)state.timer=setTimeout(()=>this.save(id),this.delay);}
 }
 flush(keepalive=false){for(const [id,state]of this.editors)if(state.dirty&&!state.error)void this.save(id,keepalive);}
}
