import * as THREE from '../vendor/three/three.module.min.js';
import {segmentDistance} from './atlas-label-layout.js';
import {connectionColors,connectionCurve,connectionRibbon,fartherEndpoint} from './atlas-connections.js';
import {overviewIllustrations,overviewModelPlacement} from './taxonomy-illustrations.js';

const COLORS={background:0x101e2b,card:0x294052,structural:0x203748,assigned:0x285981,
 selected:0x765333,path:0x476078,peer:0x486572,edge:0x6c8698,ochre:0xf2bb65,blue:0x70b5ed};
const TYPES={subclass_of:'hierarchy',subclass:'hierarchy',member_of:'membership',component_of:'aggregate',mapping:'mapping',mapped_to:'mapping',same_code:'same_code'};
const keyOf=(width,height)=>`${Math.round(width)}:${Math.round(height)}`;

function roundedShape(width,height,radius=8){
 const x=-width/2,y=-height/2,r=Math.min(radius,width/3,height/3),shape=new THREE.Shape();
 shape.moveTo(x+r,y);shape.lineTo(x+width-r,y);shape.quadraticCurveTo(x+width,y,x+width,y+r);
 shape.lineTo(x+width,y+height-r);shape.quadraticCurveTo(x+width,y+height,x+width-r,y+height);
 shape.lineTo(x+r,y+height);shape.quadraticCurveTo(x,y+height,x,y+height-r);
 shape.lineTo(x,y+r);shape.quadraticCurveTo(x,y,x+r,y);return shape;
}
function ringGeometry(width,height,thickness=1.5,padding=2){
 const shape=roundedShape(width+padding*2,height+padding*2,9+padding);
 const hole=roundedShape(width+padding*2-thickness*2,height+padding*2-thickness*2,8+padding);
 shape.holes.push(new THREE.Path(hole.getPoints(12)));return new THREE.ShapeGeometry(shape,10);
}
function shapeLine(width,height,padding=0){
 const pts=roundedShape(width+padding*2,height+padding*2,12).getPoints(10);pts.push(pts[0]);
 return new THREE.BufferGeometry().setFromPoints(pts.map(p=>new THREE.Vector3(p.x,p.y,0)));
}
const centerOf=box=>({x:box.x+box.w/2,y:box.y+box.h/2});
const relationKind=type=>TYPES[type]||type||'hierarchy';

/** All graphics and world placement are derived. Semantic data never gains positions. */
export class AtlasScene{
 constructor(host,{onContextLost,onContextRestored,quality='balanced'}={}){
  this.host=host;this.geometries=new Set();this.materials=new Set();this.cardGeometries=new Map();
  this.renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'low-power',preserveDrawingBuffer:false});
  this.renderer.domElement.className='taxonomy-atlas-canvas';
  Object.assign(this.renderer.domElement.style,{position:'absolute',inset:'0',width:'100%',height:'100%',display:'block'});
  this.renderer.domElement.setAttribute('aria-hidden','true');host.append(this.renderer.domElement);
  this.renderer.outputColorSpace=THREE.SRGBColorSpace;this.renderer.toneMapping=THREE.ACESFilmicToneMapping;
  this.renderer.toneMappingExposure=1.12;this.renderer.info.autoReset=false;
  this.renderer.setClearColor(COLORS.background,1);
  this.scene=new THREE.Scene();this.scene.background=new THREE.Color(COLORS.background);
  this.scene.add(new THREE.HemisphereLight(0xd6e7f3,0x132231,2.4));
  const key=new THREE.DirectionalLight(0xffe7c8,2.4);key.position.set(-1800,2400,4500);this.scene.add(key);
  const fill=new THREE.DirectionalLight(0x6babe4,1.5);fill.position.set(2000,-1200,1600);this.scene.add(fill);
  this.world=new THREE.Group();this.scene.add(this.world);this.panels=new Map();this.occurrences=new Map();
  this.pickTargets=[];this.raycaster=new THREE.Raycaster();this.raycaster.params.Line.threshold=4;
  this.contextLost=e=>{e.preventDefault();this.lost=true;onContextLost?.(new Error('Der WebGL-Kontext wurde unterbrochen. Die 2D-Ansicht bleibt verfügbar.'));};
  this.contextRestored=()=>{this.lost=false;onContextRestored?.();};
  this.renderer.domElement.addEventListener('webglcontextlost',this.contextLost);
  this.renderer.domElement.addEventListener('webglcontextrestored',this.contextRestored);
  this.setQuality(quality);
 }
 geometry(value){this.geometries.add(value);return value;}
 material(value){this.materials.add(value);return value;}
 setQuality(quality='balanced'){
  this.quality=['low','balanced','high'].includes(quality)?quality:'balanced';
  const cap={low:1,balanced:1.5,high:2}[this.quality];
  this.renderer.setPixelRatio(Math.min(globalThis.devicePixelRatio||1,cap));
 }
 cardGeometry(width,height){
  const key=keyOf(width,height);if(!this.cardGeometries.has(key)){
   const geometry=new THREE.ExtrudeGeometry(roundedShape(width,height,8),{depth:5,bevelEnabled:true,bevelSegments:2,steps:1,bevelSize:1.2,bevelThickness:1.2,curveSegments:5});
   geometry.translate(0,0,-2.5);this.cardGeometries.set(key,this.geometry(geometry));
  }
  return this.cardGeometries.get(key);
 }
 setAtlas(atlas){
  this.clearAtlas();this.atlas=atlas;
  const count=atlas.panels.length,columns=count<=7?Math.min(3,count):Math.min(5,Math.ceil(Math.sqrt(count*1.5)));
  const rows=Math.ceil(count/columns);this.columns=columns;this.rows=rows;
  // This space is reserved from data, never from the current visibility toggle.
  const overviewModels=atlas.panels.some(panel=>overviewIllustrations(panel.id,atlas.index).length);
  const columnPitch=overviewModels?1900:1700;
  for(const [i,panel]of atlas.panels.entries()){
   const layout=atlas.layouts.get(panel.id);if(!layout)continue;
   const col=i%columns,row=Math.floor(i/columns),scale=Math.min(1,1280/Math.max(1,layout.width),920/Math.max(1,layout.height));
   const origin=new THREE.Vector3((col-(columns-1)/2)*columnPitch,((rows-1)/2-row)*1320,0);
   const rotationY=0;
   const group=new THREE.Group();group.position.copy(origin);group.rotation.y=rotationY;group.scale.setScalar(scale);this.world.add(group);
   const details=new THREE.Group();group.add(details);
   const backdropWidth=Math.max(layout.width,540/scale),backdropHeight=Math.max(layout.height,480/scale);
   const backgroundMaterial=this.material(new THREE.MeshStandardMaterial({color:0x1a3042,roughness:.88,metalness:.14}));
   const plate=new THREE.Mesh(this.geometry(new THREE.ExtrudeGeometry(roundedShape(backdropWidth+70,backdropHeight+70,18/scale),{depth:4/scale,bevelEnabled:true,bevelSegments:2,bevelSize:1.3/scale,bevelThickness:1/scale,curveSegments:5})),backgroundMaterial);
   plate.position.z=-14/scale;plate.userData={kind:'panel',panelId:panel.id};group.add(plate);this.pickTargets.push(plate);
   const borderMaterial=this.material(new THREE.LineBasicMaterial({color:0x526d81,transparent:true,opacity:.32}));
   const border=new THREE.Line(this.geometry(shapeLine(backdropWidth+70,backdropHeight+70)),borderMaterial);border.position.z=-8/scale;group.add(border);
   const entry={panel,layout,group,details,plate,border,scale,origin,rotationY,width:backdropWidth*scale,height:backdropHeight*scale,
    meshes:[],occurrences:[],edgeObjects:[],edgeMap:new Map(),backgroundMaterial};this.panels.set(panel.id,entry);
   // Equal card geometries share GPU buffers and one draw call per height/chapter.
   const buckets=new Map();
   for(const box of layout.boxes.values()){
    const key=keyOf(box.w,box.h);if(!buckets.has(key))buckets.set(key,[]);buckets.get(key).push(box);
   }
   for(const boxes of buckets.values()){
    const material=this.material(new THREE.MeshStandardMaterial({color:0xffffff,roughness:.87,metalness:.12}));
    const mesh=new THREE.InstancedMesh(this.cardGeometry(boxes[0].w,boxes[0].h),material,boxes.length);
    mesh.instanceMatrix.setUsage(THREE.StaticDrawUsage);mesh.userData={kind:'cards',panelId:panel.id,occurrenceIds:boxes.map(b=>b.id)};
    const transform=new THREE.Object3D();
    boxes.forEach((box,instanceId)=>{
     const point=centerOf(box);transform.position.set(point.x-layout.width/2,layout.height/2-point.y,0);
     transform.updateMatrix();mesh.setMatrixAt(instanceId,transform.matrix);
     const occurrence=atlas.occurrences.get(box.id),definition=atlas.index.nodes.get(box.definitionId);
     const structural=definition&&['root','section','group','unverified_group'].includes(definition.kind);
     const card={id:box.id,definitionId:box.definitionId,occurrence,definition,box,panelId:panel.id,entry,mesh,instanceId,
      local:transform.position.clone(),structural,unverified:definition?.kind==='unverified_group'};
     mesh.setColorAt(instanceId,new THREE.Color(structural?COLORS.structural:COLORS.card));
     this.occurrences.set(box.id,card);entry.occurrences.push(card);
    });
    mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
    mesh.computeBoundingSphere();mesh.computeBoundingBox();details.add(mesh);entry.meshes.push(mesh);this.pickTargets.push(mesh);
   }
   this.buildEdges(entry);this.buildGroups(entry);
  }
  this.overlayGroup=new THREE.Group();this.world.add(this.overlayGroup);
  this.bridgeGroup=new THREE.Group();this.world.add(this.bridgeGroup);this.bridges=[];
  this.scene.updateMatrixWorld(true);
  const worldBox=new THREE.Box3();
  for(const entry of this.panels.values()){
   const size=new THREE.Vector3(entry.width,entry.height,80),box=new THREE.Box3().setFromCenterAndSize(entry.origin,size);worldBox.union(box);
   if(overviewIllustrations(entry.panel.id,atlas.index).length){
    const p=overviewModelPlacement(entry),size=new THREE.Vector3(p.size*1.5,p.size*1.4,p.size*1.5);
    worldBox.union(new THREE.Box3().setFromCenterAndSize(new THREE.Vector3(p.x,p.y+p.size*.6,p.z),size));
   }
  }
  this.worldBounds=worldBox;this.createLocator();return this;
 }
 createLocator(){
  this.locatorScene=new THREE.Scene();this.locatorScene.background=new THREE.Color(0x132330);
  this.locatorScene.add(new THREE.HemisphereLight(0xdeebf2,0x223342,2.6));
  const light=new THREE.DirectionalLight(0xddeaff,2.2);light.position.set(-4000,6000,9000);this.locatorScene.add(light);
  this.locatorGroup=new THREE.Group();this.locatorScene.add(this.locatorGroup);this.locatorTargets=[];
  this.locatorMaterials={normal:this.material(new THREE.MeshStandardMaterial({color:0x405b70,roughness:.8,metalness:.1})),
   active:this.material(new THREE.MeshStandardMaterial({color:0xc5a168,roughness:.75,metalness:.15})),
   related:this.material(new THREE.MeshStandardMaterial({color:0x8499a7,roughness:.8,metalness:.1}))};
  for(const entry of this.panels.values()){
   const plate=new THREE.Mesh(entry.plate.geometry,this.locatorMaterials.normal);
   plate.applyMatrix4(entry.plate.matrixWorld);plate.userData={kind:'locator-panel',panelId:entry.panel.id};
   this.locatorGroup.add(plate);this.locatorTargets.push(plate);
  }
  this.locatorCamera=new THREE.PerspectiveCamera(38,198/112,1,100000);
  const size=this.worldBounds.getSize(new THREE.Vector3()),target=this.worldBounds.getCenter(new THREE.Vector3());
  const distance=Math.max(size.y,size.x/(198/112))/(2*Math.tan(19*Math.PI/180)*.83);
  this.locatorCamera.position.copy(target).add(new THREE.Vector3(-distance*.18,distance*.25,distance));
  this.locatorCamera.lookAt(target);this.locatorCamera.updateMatrixWorld();this.locatorScene.updateMatrixWorld(true);
 }
 locatorRect(){
  if(this.mode==='overview'||this.width<720||this.height<420)return null;
  return {x:14,y:14,width:198,height:112};
 }
 pickLocator(pointer){
  const rect=this.locatorRect();if(!rect)return null;
  const x=pointer.x-rect.x,y=pointer.y-(this.height-rect.y-rect.height);
  if(x<0||x>rect.width||y<0||y>rect.height)return null;
  this.raycaster.setFromCamera(new THREE.Vector2(x/rect.width*2-1,1-y/rect.height*2),this.locatorCamera);
  return this.raycaster.intersectObjects(this.locatorTargets,false)[0]?.object.userData.panelId||null;
 }
 buildEdges(entry){
  const buckets=new Map();
  for(const edge of entry.layout.edges||[]){
   const from=entry.layout.boxes.get(edge.from),to=entry.layout.boxes.get(edge.to);if(!from||!to)continue;
   const kind=edge.type||edge.kind||'subclass_of',positions=buckets.get(kind)||[];
   const a=this.localPoint(entry,from,1),b=this.localPoint(entry,to,-1),middle=(a.x+b.x)/2;
   const curve=new THREE.CubicBezierCurve3(a,new THREE.Vector3(middle,a.y,-2),new THREE.Vector3(middle,b.y,-2),b);
   positions.push(curve.getPoints(20));
   buckets.set(kind,positions);entry.edgeMap.set(edge.id||`${edge.from}:${edge.to}`,{edge,curve});
  }
  for(const [kind,positions]of buckets){
   const ribbon=connectionRibbon(positions,connectionColors[kind]||COLORS.edge);
   this.geometry(ribbon.geometry);this.material(ribbon.material);this.material(ribbon.innerMaterial);
   ribbon.material.uniforms.width.value=5;ribbon.material.uniforms.opacity.value=.16;
   ribbon.innerMaterial.uniforms.width.value=1.4;ribbon.innerMaterial.uniforms.opacity.value=.55;
   entry.details.add(ribbon.band,ribbon.inner);entry.edgeObjects.push(ribbon);
  }
 }
 buildGroups(entry){
  for(const group of entry.layout.groups||[]){
   // Loose source lanes are layout only; an enclosure would suggest membership.
   if(group.kind==='independent-definitions')continue;
   if(!Number.isFinite(group.x)||!group.w||!group.h)continue;
   const outline=new THREE.Line(this.geometry(shapeLine(group.w+24,group.h+24)),this.material(new THREE.LineDashedMaterial({color:0x6089a1,transparent:true,opacity:.28,dashSize:12,gapSize:7})));
   outline.computeLineDistances();outline.position.set(group.x+group.w/2-entry.layout.width/2,entry.layout.height/2-group.y-group.h/2,-5);entry.details.add(outline);
  }
 }
 localPoint(entry,box,side=0){return new THREE.Vector3(box.x+box.w/2+side*box.w/2-entry.layout.width/2,entry.layout.height/2-box.y-box.h/2,1);}
 worldPoint(occurrenceId,side=0){
  const card=this.occurrences.get(occurrenceId);if(!card)return null;
  return card.entry.group.localToWorld(this.localPoint(card.entry,card.box,side));
 }
 chapterPoint(panelId){
  const entry=this.panels.get(panelId);if(!entry)return null;
  return entry.origin.clone().add(new THREE.Vector3(0,entry.height/2+58,-4));
 }
 cardCorners(occurrenceId){
  const card=this.occurrences.get(occurrenceId);if(!card)return [];
  const {box,entry}=card,position=this.localPoint(entry,box);
  return [[-1,1],[1,1],[1,-1],[-1,-1]].map(([x,y])=>entry.group.localToWorld(new THREE.Vector3(position.x+x*box.w/2,position.y+y*box.h/2,5)));
 }
 cardBoundaryPoint(occurrenceId,toward){
  const card=this.occurrences.get(occurrenceId);if(!card||!toward)return null;
  const {box,entry}=card,center=this.localPoint(entry,box),destination=entry.group.worldToLocal(toward.clone());
  const direction=new THREE.Vector2(destination.x-center.x,destination.y-center.y);
  if(direction.lengthSq()<1e-10)direction.set(0,1);
  direction.normalize();
  // Intersect the ray with the same sampled rounded contour as the extruded
  // face. Performing this in the chapter's local plane also handles its yaw.
  const contour=roundedShape(box.w,box.h,8).getPoints(5);let distance=Infinity;
  for(let i=0;i<contour.length;i++){
   const a=contour[i],b=contour[(i+1)%contour.length],edge=new THREE.Vector2().subVectors(b,a);
   const denominator=direction.cross(edge);if(Math.abs(denominator)<1e-10)continue;
   const rayDistance=a.cross(edge)/denominator,edgeFraction=a.cross(direction)/denominator;
   if(rayDistance>=0&&edgeFraction>=-1e-8&&edgeFraction<=1+1e-8)distance=Math.min(distance,rayDistance);
  }
  if(!Number.isFinite(distance))return this.worldPoint(occurrenceId);
  center.x+=direction.x*distance;center.y+=direction.y*distance;center.z=5;
  return entry.group.localToWorld(center);
 }
 setFocus({selectedOccurrenceId,selectedId,currentPanelId,pathIds=[],peerIds=[],comparisonIds=[],isAssigned=()=>false,mode='work'}={}){
  this.selectedOccurrenceId=selectedOccurrenceId;this.currentPanelId=currentPanelId;this.mode=mode;
  this.pathIds=new Set(pathIds);this.peerIds=new Set(peerIds);this.comparisonIds=new Set(comparisonIds);
  const current=this.panels.get(currentPanelId),relatedPanels=new Set(comparisonIds.map(id=>this.occurrences.get(id)?.panelId).filter(Boolean));
  for(const plate of this.locatorTargets||[])plate.material=plate.userData.panelId===currentPanelId?this.locatorMaterials.active:relatedPanels.has(plate.userData.panelId)?this.locatorMaterials.related:this.locatorMaterials.normal;
  for(const entry of this.panels.values()){
   const active=entry.panel.id===currentPanelId,related=relatedPanels.has(entry.panel.id);
   // Every chapter is already built. Let WebGL cull its meshes by camera,
   // rather than hiding content based on the last clicked chapter.
   entry.details.visible=true;
   entry.backgroundMaterial.color.setHex(active?0x243d51:related?0x1e374a:0x162b3b);
   entry.border.material.opacity=active?.65:.26;
   for(const card of entry.occurrences){
    const selected=card.id===selectedOccurrenceId,assigned=!!isAssigned(card.definitionId),path=this.pathIds.has(card.id),peer=this.peerIds.has(card.id);
    const color=selected?COLORS.selected:assigned?COLORS.assigned:path?COLORS.path:peer?COLORS.peer:card.structural?COLORS.structural:COLORS.card;
    card.mesh.setColorAt(card.instanceId,new THREE.Color(color));
    Object.assign(card,{selected,assigned,path,peer,related:this.comparisonIds.has(card.id)});
   }
   for(const mesh of entry.meshes)if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
  }
  this.clearTransient(this.overlayGroup);this.pulseMaterials=[];
  for(const id of [selectedOccurrenceId,...peerIds]){
   const card=this.occurrences.get(id);if(!card)continue;
   const selected=id===selectedOccurrenceId,color=selected?COLORS.ochre:0xb1c8d6;
   const ring=new THREE.Group();ring.position.copy(card.local);ring.position.z=6;
   for(const [padding,thickness,opacity]of selected?[[2,1.65,1],[5,2,.16],[10,4,.055]]:[[3,1.1,.65]]){
    const material=new THREE.MeshBasicMaterial({color,transparent:true,opacity,depthWrite:false,blending:padding>2?THREE.AdditiveBlending:THREE.NormalBlending});
    const geometry=ringGeometry(card.box.w,card.box.h,thickness,padding);
    const mesh=new THREE.Mesh(geometry,material);mesh.userData.transient=true;ring.add(mesh);
    if(selected&&padding>2)this.pulseMaterials.push({material,base:opacity});
   }
   // Keep these accents exactly at the existing card world transform.
   ring.applyMatrix4(card.entry.group.matrixWorld);this.overlayGroup.add(ring);
  }
  const pathSet=this.pathIds;
  for(const entry of this.panels.values())for(const {edge,curve}of entry.edgeMap.values()){
   if(!pathSet.has(edge.from)||!pathSet.has(edge.to))continue;
   const geometry=new THREE.BufferGeometry().setFromPoints(curve.getPoints(24).map(point=>entry.group.localToWorld(point.clone())));
   const material=new THREE.LineBasicMaterial({color:COLORS.ochre,transparent:true,opacity:.86});
   const line=new THREE.Line(geometry,material);this.overlayGroup.add(line);
  }
 }
 setBridges(specifications=[]){
  this.clearTransient(this.bridgeGroup);this.bridges=[];this.hoveredBridge=null;this.hoverKey=null;
  this.localHoverGroup=new THREE.Group();this.bridgeGroup.add(this.localHoverGroup);this.localHover=[];
  for(const specification of specifications){
   const segments=[];
   const {from,to,type='mapping',directed=false}=specification;
   const color=connectionColors[type]||0x88c1e7;
   const drawCurve=(a,b,{arrow=directed}={})=>{
    const span=a.distanceTo(b),curve=connectionCurve(a,b);
    const points=curve.getPoints(72);
    const ribbon=connectionRibbon(points,color),halo=ribbon.band;
    this.bridgeGroup.add(ribbon.band,ribbon.inner);
    if(arrow){
     const tangent=curve.getTangent(.84),position=curve.getPoint(.84),cone=new THREE.Mesh(new THREE.ConeGeometry(Math.min(10,span*.009),Math.min(26,span*.022),5),new THREE.MeshBasicMaterial({color}));
     cone.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),tangent);cone.position.copy(position);this.bridgeGroup.add(cone);
    }
    const segment={curve,line:ribbon.inner,halo,points,color,ribbon};segments.push(segment);return segment;
   };
   const fromCenter=this.worldPoint(from),toCenter=this.worldPoint(to);if(!fromCenter||!toCenter||from===to)continue;
   const a=this.cardBoundaryPoint(from,toCenter),b=this.cardBoundaryPoint(to,fromCenter);
   const {curve,line}=drawCurve(a,b);this.bridges.push({...specification,curve,position:curve.getPoint(.5),line,segments});
  }
 }

 bridgeAt(pointer,camera,width,height){
  let nearest=null,distance=10;
  const hit=this.pick(pointer,camera,width,height);
  const entry=this.panels.get(hit?.panelId);
  if(entry&&!entry.localConnections)entry.localConnections=[...entry.edgeMap].map(([id,{edge,curve}])=>({
   id:`local:${id}`,from:edge.from,to:edge.to,type:edge.type||edge.kind,caption:'Übergeordneter Pfad',
   segments:[{points:curve.getPoints(24).map(point=>entry.group.localToWorld(point))}],local:true,
  }));
  const connections=[...(this.bridges||[]),...(entry?.localConnections||[])];
  for(const bridge of connections)for(const segment of bridge.segments){
   const projected=segment.points.map(point=>this.project(point,camera,width,height));
   for(let i=1;i<projected.length;i++){
    if(!projected[i-1].visible||!projected[i].visible)continue;
    const candidate=segmentDistance(pointer,projected[i-1],projected[i]);
    if(candidate>=distance)continue;
    const world=segment.points[i];
    if(hit&&hit.distance+3<camera.position.distanceTo(world))continue;
    const from=this.project(this.worldPoint(bridge.from),camera,width,height),to=this.project(this.worldPoint(bridge.to),camera,width,height);
    const endpoint=fartherEndpoint(pointer,from,to);
    distance=candidate;nearest={bridge,segment,targetOccurrenceId:bridge[endpoint],direction:endpoint==='to'?1:-1};
   }
  }
  return nearest;
 }
 highlightBridge(id,direction=1,occurrenceId=null){
  const key=`${id||''}:${direction}:${occurrenceId||''}`;
  if(this.hoverKey===key)return false;
  this.hoverKey=key;this.hoveredBridge=id;this.hoveredOccurrence=occurrenceId;
  this.clearTransient(this.localHoverGroup);this.localHover=[];
  const card=this.occurrences.get(occurrenceId);
  if(card)for(const {edge,curve}of card.entry.edgeMap.values()){
   if(edge.from!==occurrenceId&&edge.to!==occurrenceId)continue;
   const points=curve.getPoints(48).map(point=>card.entry.group.localToWorld(point));
   const ribbon=connectionRibbon(points,connectionColors[edge.type||edge.kind]||0x81d3b2);
   this.localHoverGroup.add(ribbon.band,ribbon.inner);this.localHover.push({ribbon,flow:edge.from===occurrenceId?1:-1});
  }
  if(id?.startsWith('local:')){
   const link=[...this.panels.values()].flatMap(entry=>entry.localConnections||[]).find(link=>link.id===id);
   if(link){const ribbon=connectionRibbon(link.segments[0].points,connectionColors[link.type]||0x81d3b2);
    this.localHoverGroup.add(ribbon.band,ribbon.inner);this.localHover.push({ribbon,flow:direction});}
  }
  for(const bridge of this.bridges||[])for(const segment of bridge.segments){
   const active=bridge.id===id||!!occurrenceId&&[bridge.from,bridge.to].includes(occurrenceId);
   segment.flow=active?(occurrenceId?(bridge.from===occurrenceId?1:-1):direction):0;
   segment.ribbon.material.uniforms.opacity.value=active?.5:.24;
  }
  return true;
 }
 animateConnections(time,animate=true){
  let moving=false;
  for(const entry of this.panels.values())for(const ribbon of entry.edgeObjects)
   for(const material of [ribbon.material,ribbon.innerMaterial])material.uniforms.resolution.value.set(this.width,this.height);
  for(const segment of [...(this.bridges||[]).flatMap(bridge=>bridge.segments),...(this.localHover||[])]){
   for(const material of [segment.ribbon.material,segment.ribbon.innerMaterial])material.uniforms.resolution.value.set(this.width,this.height);
   segment.ribbon.innerMaterial.uniforms.offset.value=animate&&segment.flow?-time*.045*segment.flow:0;
   moving||=animate&&!!segment.flow;
  }
  return moving;
 }

 pulse(time){for(const {material,base}of this.pulseMaterials||[])material.opacity=base*(.8+.2*Math.sin(time/700));}
 project(world,camera,width,height){
  const point=world.clone().project(camera);return {x:(point.x+1)*width/2,y:(1-point.y)*height/2,z:point.z,visible:point.z>=-1&&point.z<=1};
 }
 pick(pointer,camera,width,height){
  this.raycaster.setFromCamera(new THREE.Vector2(pointer.x/width*2-1,1-pointer.y/height*2),camera);
  const targets=this.pickTargets.filter(object=>object.visible&&object.parent?.visible!==false&&object.parent?.parent?.visible!==false);
  const hit=this.raycaster.intersectObjects(targets,false)[0];if(!hit)return null;
  if(hit.object.userData.kind==='cards')return {kind:'card',occurrenceId:hit.object.userData.occurrenceIds[hit.instanceId],panelId:hit.object.userData.panelId,distance:hit.distance,point:hit.point};
  return {kind:'panel',panelId:hit.object.userData.panelId,distance:hit.distance,point:hit.point};
 }
 isOccluded(occurrenceId,camera,width,height){
  const point=this.worldPoint(occurrenceId);if(!point)return true;
  const screen=this.project(point,camera,width,height);if(!screen.visible)return true;
  const hit=this.pick(screen,camera,width,height);return hit?.kind!=='card'||hit.occurrenceId!==occurrenceId;
 }
 resize(width,height){this.width=Math.max(1,width);this.height=Math.max(1,height);this.setQuality(this.quality);this.renderer.setSize(this.width,this.height,false);}
 render(camera){
  if(this.lost)return;this.renderer.info.reset();this.renderer.setViewport(0,0,this.width,this.height);this.renderer.render(this.scene,camera);
  const rect=this.locatorRect();if(!rect)return;
  this.renderer.setScissorTest(true);this.renderer.setScissor(rect.x,rect.y,rect.width,rect.height);this.renderer.setViewport(rect.x,rect.y,rect.width,rect.height);
  this.renderer.render(this.locatorScene,this.locatorCamera);
  this.renderer.setScissorTest(false);this.renderer.setViewport(0,0,this.width,this.height);
 }

 clearTransient(group){
  if(!group)return;group.traverse(object=>{object.geometry?.dispose();if(Array.isArray(object.material))object.material.forEach(material=>material.dispose());else object.material?.dispose();});group.clear();
 }
 clearAtlas(){
  this.clearTransient(this.overlayGroup);this.clearTransient(this.bridgeGroup);
  for(const entry of this.panels.values())for(const mesh of entry.meshes)mesh.dispose();
  for(const geometry of this.geometries)geometry.dispose();for(const material of this.materials)material.dispose();
  this.geometries.clear();this.materials.clear();this.cardGeometries.clear();this.locatorGroup?.clear();this.locatorTargets=[];this.locatorScene=null;this.world.clear();this.panels.clear();this.occurrences.clear();this.pickTargets=[];
 }
 dispose(){
  this.clearAtlas();this.renderer.domElement.removeEventListener('webglcontextlost',this.contextLost);this.renderer.domElement.removeEventListener('webglcontextrestored',this.contextRestored);
  this.renderer.renderLists.dispose();this.renderer.dispose();this.renderer.forceContextLoss();this.renderer.domElement.remove();
 }
}
