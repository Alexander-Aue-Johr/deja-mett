/** Synthetic, deliberately conflicting sources; never presented as real PDF QA. */
export function classificationContextFixture(){
 const schemes=['capri','jrc','jrc_csp','eurostat_animals'];
 const definitions={capri:['capri:GRAS','capri:OPOU'],jrc:['jrc:F111','jrc:G24'],jrc_csp:['jrc-csp:GRAS'],eurostat_animals:['eurostat:animals:A0011','eurostat:animals:A4100','eurostat:animals:A2000']};
 const measures=['own','parent','ancestor','common','land','alternative','group','banned','jrc-ban','open','condition','exception','unused'].map(id=>({
  id,title:'Prüfmaßnahme '+id,code:id,region:'BY',period_id:'p2023',program:'Prüfprogramm',edition:'Prüffassung',status:'extracted',
  requirement_ids:[],title_source_refs:[],source_documents:['source-own'],payments:[],classifications:[],quality_notes:[],
 }));
 const raw={measures,requirements:[],relations:[],regions:[{id:'BY',name:'Bayern'}],periods:[{id:'p2023',label:'2023–2027'}],
  documents:[{id:'source-own',title:'Eigene Prüffassung',short_title:'Prüffassung',page_count:2,url:'own.pdf'},{id:'source-shared',title:'Gemeinsame Vorschrift',short_title:'Gemeinsam',page_count:2,url:'shared.pdf'}],annotations:[],
  requirement_applicability:{groups:[],assignments:[]},classification_assertions:{schema_version:'2.0.0',context_model_version:'1.0.0',assertions:[]},
  classification_context_index:{schema_version:'1.0.0',by_measure:Object.fromEntries(measures.map(m=>[m.id,{}]))},
  vocabularies:Object.fromEntries(schemes.map(scheme=>[scheme,definitions[scheme].map(id=>({id,code:id.split(':').at(-1),label:id,labels:{de:id,en:id}}))])),
  taxonomies:{schemes:{eurostat_animals:{graph:{relations:[{from:'eurostat:animals:A4100',to:'eurostat:animals:A0011',type:'member_of'}]}}}},
 };
 function add(mid,aid,scheme,classId,context={},derived={}){
  const m=measures.find(row=>row.id===mid),rid='requirement-'+aid,fid='fact-'+aid,ref='quote-'+aid;
  const c={role:'management',meaning:'obligation',scope:'plot',evidence_kind:'explicit_mention',mapping_status:'exact',review:{source:'pdf_text_and_layout',taxonomy:'machine_reviewed',human:'not_reviewed'},...context};
  const projection={origin:'measure',applicability:'applicable',meaning:c.meaning,scope:c.scope,position:'fact',positions:['fact'],conditional:false,
   land_use_codes:[],source_refs:[ref],characterizing:true,default_visible:true,display_group:'characteristic',default_reason:'Eigene belegte Bewirtschaftung.',...derived};
  raw.requirements.push({id:rid,text:'Belegte Testaussage '+aid,source_refs:[ref],structured:{facts:[{id:fid,kind:'action',modality:c.meaning,operator:'required',subject:{id:aid,label:'Belegte Handlung'},evidence:{source_refs:[ref]}}],rules:[]}});
  raw.annotations.push({id:ref,doc:projection.origin==='shared_rule'?'source-shared':'source-own',page:1,boxes:[[1,1,10,10]],quote:'Exakter Testbeleg '+aid,owners:[{measure_id:mid}]});
  raw.requirement_applicability.assignments.push({requirement_id:rid,measure_ids:[mid],scope:projection.origin==='shared_rule'?'common':projection.origin==='direct_parent'?'parent':'direct',...(projection.origin_measure_id?{parent_measure_id:projection.origin_measure_id}:{})});
  raw.classification_assertions.assertions.push({id:aid,scheme,class_id:classId,relation:'source_reference',requirement_id:rid,fact_id:fid,measure_ids:[mid],source_refs:[ref],facet_fact_ids:[],rule_context:[],context:c,status:c.mapping_status==='open'?'unresolved':'proposed'});
  raw.classification_context_index.by_measure[mid][aid]=projection;m.requirement_ids.push(rid);
 }
 add('own','own-grass','capri','capri:GRAS');
 add('own','own-grass-second','capri','capri:GRAS');
 add('own','shared-grass','capri','capri:GRAS',{}, {origin:'shared_rule',default_visible:false});
 add('own','inherited-grass','capri','capri:GRAS',{}, {origin:'direct_parent',origin_measure_id:'parent',inheritance_path:['own','parent']});
 add('own','shared-poultry','capri','capri:OPOU',{role:'input_origin',meaning:'description'}, {origin:'shared_rule',display_group:'input_origin',characterizing:false,default_visible:false});
 add('own','own-jrc','jrc','jrc:G24');
 add('own','own-csp','jrc_csp','jrc-csp:GRAS');
 add('parent','parent-grass','capri','capri:GRAS',{}, {origin:'direct_parent',origin_measure_id:'own',inheritance_path:['parent','own']});
 add('ancestor','ancestor-grass','capri','capri:GRAS',{}, {origin:'ancestor',origin_measure_id:'own',inheritance_path:['ancestor','parent','own'],default_visible:false});
 add('common','common-grass','capri','capri:GRAS',{}, {origin:'shared_rule',default_visible:false});
 add('land','land-sheep','eurostat_animals','eurostat:animals:A4100',{role:'eligible_land_use',meaning:'eligibility',scope:'land_use'}, {display_group:'land_use',land_use_codes:['422'],characterizing:false,default_visible:false});
 add('alternative','alternative-sheep','eurostat_animals','eurostat:animals:A4100',{meaning:'permission'}, {position:'alternative',positions:['fact','alternative'],marker:'alternative'});
 add('group','group-roughage','eurostat_animals','eurostat:animals:A0011',{role:'stocking_requirement',meaning:'condition'});
 add('banned','banned-cattle','eurostat_animals','eurostat:animals:A2000',{meaning:'prohibition'}, {display_group:'other',characterizing:false,default_visible:false,marker:'prohibition'});
 add('jrc-ban','jrc-defining-ban','jrc','jrc:F111',{meaning:'prohibition'}, {marker:'prohibition'});
 add('open','open-grass','capri','capri:GRAS',{evidence_kind:'uncertain_mapping',mapping_status:'open',qualification:'Die Passage belegt die Kategorie nicht hinreichend.'}, {display_group:'unresolved',characterizing:false,default_visible:false});
 add('open','unmapped-csp','jrc_csp',null,{role:'other',mapping_status:'unmapped',mention:'Nicht abgedeckter Begriff',qualification:'Keine passende Klasse.'}, {display_group:'unresolved',characterizing:false,default_visible:false});
 add('condition','conditional-grass','capri','capri:GRAS',{}, {origin:'shared_rule',applicability:'conditional',position:'condition',positions:['fact','condition'],conditional:true,default_visible:false});
 add('exception','exception-grass','capri','capri:GRAS',{meaning:'exception'}, {display_group:'other',position:'exception',positions:['fact','exception'],characterizing:false,default_visible:false});
 add('unused','nonapplicable-poultry','capri','capri:OPOU',{}, {origin:'shared_rule',applicability:'not_applicable',display_group:'unresolved',characterizing:false,default_visible:false});
 return raw;
}
