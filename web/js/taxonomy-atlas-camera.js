import * as THREE from '../vendor/three/three.module.min.js';

export const ATLAS_CAMERA_FOV=38;
export const clamp=(value,min,max)=>Math.max(min,Math.min(max,value));
export const smoothStep=value=>value*value*(3-2*value);
const RAD=Math.PI/180;

/** Pure camera math, shared by wheel/pointer framing and regression tests. */
export function distanceForBounds(width,height,viewportWidth,viewportHeight,fill=.78){
 const aspect=Math.max(.2,viewportWidth/Math.max(1,viewportHeight));
 const tangent=Math.tan(ATLAS_CAMERA_FOV*RAD/2);
 return Math.max(height/(2*tangent*fill),width/(2*tangent*aspect*fill),8);
}
export function boundedCameraState(input,bounds={}){
 const finite=(n,otherwise)=>Number.isFinite(Number(n))?Number(n):otherwise;
 return {...input,targetX:clamp(finite(input.targetX,0),bounds.minX??-100000,bounds.maxX??100000),
  targetY:clamp(finite(input.targetY,0),bounds.minY??-100000,bounds.maxY??100000),
  targetZ:clamp(finite(input.targetZ,0),bounds.minZ??-10000,bounds.maxZ??10000),
  distance:clamp(finite(input.distance,900),bounds.minDistance??12,bounds.maxDistance??60000),
  yaw:clamp(finite(input.yaw,0),-48,48),pitch:clamp(finite(input.pitch,0),-34,34)};
}
export function interpolateCameraState(from,to,progress){
 const amount=smoothStep(clamp(progress,0,1)),value={...to};
 for(const key of ['targetX','targetY','targetZ','distance','yaw','pitch'])value[key]=from[key]+(to[key]-from[key])*amount;
 return value;
}

/** Camera never rolls. An input cancels the current single transition immediately. */
export class AtlasCameraRig{
 constructor({width=1,height=1,onChange}={}){
  this.width=Math.max(1,width);this.height=Math.max(1,height);this.onChange=onChange;
  this.camera=new THREE.PerspectiveCamera(ATLAS_CAMERA_FOV,this.width/this.height,.25,150000);
  this.state=boundedCameraState({targetX:0,targetY:0,targetZ:0,distance:1200,yaw:0,pitch:0});
  this.scale=1;this.bounds={};this.transition=null;this.apply();
 }
 setBounds(bounds){this.bounds={...bounds};}
 setScale(scale){this.scale=scale||1;this.apply(false);}
 snapshot(){return {...this.state};}
 restore(state,{animate=true,reducedMotion=false}={}){this.set(state,{animate,reducedMotion});}
 set(next,{animate=false,reducedMotion=false,duration=500}={}){
  const target=boundedCameraState({...this.state,...next},this.bounds);
  // The last rendered position is the next animation's starting point.
  this.transition=animate&&!reducedMotion?{from:{...this.state},to:target,start:performance.now(),duration:clamp(duration,350,650)}:null;
  if(!this.transition){this.state=target;this.apply();}
  return !!this.transition;
 }
 cancel(){this.transition=null;}
 tick(time){
  if(!this.transition)return false;
  const transition=this.transition,progress=clamp((time-transition.start)/transition.duration,0,1);
  this.state=interpolateCameraState(transition.from,transition.to,progress);
  if(progress>=1)this.transition=null;
  this.apply();return !!this.transition;
 }
 resize(width,height){
  this.width=Math.max(1,width);this.height=Math.max(1,height);this.camera.aspect=this.width/this.height;
  this.camera.updateProjectionMatrix();this.apply();
 }
 apply(notify=true){
  const s=this.state,yaw=s.yaw*RAD,pitch=s.pitch*RAD;
  const target=new THREE.Vector3(s.targetX,s.targetY,s.targetZ);
  this.camera.position.set(target.x+Math.sin(yaw)*Math.cos(pitch)*s.distance,
   target.y+Math.sin(pitch)*s.distance,target.z+Math.cos(yaw)*Math.cos(pitch)*s.distance);
  this.camera.up.set(0,1,0);this.camera.lookAt(target);this.camera.updateMatrixWorld();
  // k is the visible scale of a source card, independent of chapter scale.
  s.k=this.height/(2*s.distance*Math.tan(ATLAS_CAMERA_FOV*RAD/2))*this.scale;
  s.x=-s.targetX;s.y=s.targetY;
  if(notify)this.onChange?.(s);
 }
 frame(target,{width=600,height=340,yaw=0,pitch=0,animate=true,reducedMotion=false,fill=.78}={}){
  return this.set({targetX:target.x,targetY:target.y,targetZ:target.z,
   distance:distanceForBounds(width,height,this.width,this.height,fill),yaw,pitch},{animate,reducedMotion});
 }
 drag(start,dx,dy,rotate=false){
  if(rotate)return this.set({...start,yaw:start.yaw-dx*.19,pitch:start.pitch+dy*.16});
  const scale=2*start.distance*Math.tan(ATLAS_CAMERA_FOV*RAD/2)/this.height;
  const yaw=start.yaw*RAD,pitch=start.pitch*RAD;
  // Translate in the camera's current screen plane, never using stale CSS pixels.
  const right=new THREE.Vector3(Math.cos(yaw),0,-Math.sin(yaw));
  const up=new THREE.Vector3(-Math.sin(yaw)*Math.sin(pitch),Math.cos(pitch),-Math.cos(yaw)*Math.sin(pitch));
  const delta=right.multiplyScalar(-dx*scale).add(up.multiplyScalar(dy*scale));
  return this.set({...start,targetX:start.targetX+delta.x,targetY:start.targetY+delta.y,targetZ:start.targetZ+delta.z});
 }
 pointOnPlane(pointer,planeZ=this.state.targetZ){
  const ndc=new THREE.Vector2(pointer.x/this.width*2-1,1-pointer.y/this.height*2);
  const ray=new THREE.Raycaster();ray.setFromCamera(ndc,this.camera);
  return ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0,0,1),-planeZ),new THREE.Vector3());
 }
 zoom(factor,pointer={x:this.width/2,y:this.height/2},anchorWorld=null){
  factor=clamp(Number(factor)||1,.2,5);this.cancel();
  // Chapters sit at different depths. Rebase the orbit target onto the picked
  // surface without moving the camera, so wheel steps use its actual distance.
  // Otherwise an old target can stop the zoom in front of a distant chapter,
  // or make the first steps towards a nearer chapter disproportionately large.
  if(anchorWorld){
   const forward=this.camera.getWorldDirection(new THREE.Vector3());
   const depth=anchorWorld.clone().sub(this.camera.position).dot(forward);
   if(depth>0){
    const target=this.camera.position.clone().addScaledVector(forward,depth);
    const distance=clamp(depth/factor,this.bounds.minDistance??12,this.bounds.maxDistance??60000);
    target.sub(anchorWorld).multiplyScalar(distance/depth).add(anchorWorld);
    this.state=boundedCameraState({...this.state,targetX:target.x,targetY:target.y,targetZ:target.z,distance},this.bounds);
    this.apply();return;
   }
  }
  const anchorZ=anchorWorld?.z??this.state.targetZ;
  const before=anchorWorld?.clone?.()||this.pointOnPlane(pointer,anchorZ),distance=clamp(this.state.distance/factor,this.bounds.minDistance??12,this.bounds.maxDistance??60000);
  this.state=boundedCameraState({...this.state,distance},this.bounds);this.apply(false);
  const after=this.pointOnPlane(pointer,anchorZ);
  if(before&&after){
   const delta=before.sub(after);this.state=boundedCameraState({...this.state,
    targetX:this.state.targetX+delta.x,targetY:this.state.targetY+delta.y},this.bounds);
  }
  this.apply();
 }
}
