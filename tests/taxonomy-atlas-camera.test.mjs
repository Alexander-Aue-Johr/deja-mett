import test from 'node:test';
import assert from 'node:assert/strict';
import {AtlasCameraRig,boundedCameraState,distanceForBounds,interpolateCameraState} from '../web/js/taxonomy-atlas-camera.js';

const close=(actual,expected,tolerance=1e-7)=>assert.ok(Math.abs(actual-expected)<=tolerance,`${actual} ≈ ${expected}`);

test('camera framing respects both viewport dimensions and bounded orientation',()=>{
 assert.ok(distanceForBounds(800,300,400,800)>distanceForBounds(800,300,1000,600));
 const state=boundedCameraState({targetX:Infinity,targetY:-50000,targetZ:NaN,distance:-20,yaw:180,pitch:-150},
  {minY:-300,maxY:300,minDistance:10,maxDistance:4000});
 assert.equal(state.targetX,0);assert.equal(state.targetY,-300);assert.equal(state.targetZ,0);
 assert.equal(state.distance,10);assert.equal(state.yaw,48);assert.equal(state.pitch,-34);
});

test('a wheel zoom keeps the world point under the cursor at different viewport sizes',()=>{
 for(const [width,height]of [[1200,700],[420,360],[800,540],[798.4375,143.625]]){
  const rig=new AtlasCameraRig({width,height});rig.set({targetX:120,targetY:-80,targetZ:-200,distance:1300,yaw:14,pitch:9});
  const cursor={x:width*.73,y:height*.31},before=rig.pointOnPlane(cursor);
  rig.zoom(1.34,cursor);const after=rig.pointOnPlane(cursor);
  close(before.x,after.x);close(before.y,after.y);close(before.z,after.z);
  assert.ok(rig.state.distance<1300);
 }
});

test('new camera input immediately replaces the current transition at its rendered position',()=>{
 const rig=new AtlasCameraRig({width:1000,height:650});
 rig.set({targetX:1000,distance:800},{animate:true});
 const first=rig.transition;rig.tick(first.start+250);const midpoint=rig.snapshot();
 rig.set({targetX:-200,distance:700},{animate:true});
 assert.notEqual(rig.transition,first);close(rig.transition.from.targetX,midpoint.targetX);
 // Move past the endpoint: subtracting fractional performance timestamps can
 // leave an exact-duration sample infinitesimally short of completion.
 rig.tick(rig.transition.start+rig.transition.duration+1);assert.equal(rig.transition,null);close(rig.state.targetX,-200);
});

test('reduced motion is immediate and dragging is absolute from the gesture start',()=>{
 const rig=new AtlasCameraRig({width:1000,height:600});
 rig.set({targetX:80,targetY:30,distance:1000},{animate:true,reducedMotion:true});
 assert.equal(rig.transition,null);assert.equal(rig.state.targetX,80);
 const start=rig.snapshot();rig.drag(start,40,10);const first=rig.snapshot();
 rig.drag(start,40,10);close(rig.state.targetX,first.targetX);close(rig.state.targetY,first.targetY);
 rig.drag(start,100000,-100000,true);assert.equal(rig.state.yaw,-48);assert.equal(rig.state.pitch,-34);
});

test('interpolation reaches exact endpoints without overshoot and preserves the target state',()=>{
 const from={targetX:0,targetY:5,targetZ:-100,distance:1000,yaw:-8,pitch:0};
 const to={targetX:500,targetY:-15,targetZ:-400,distance:800,yaw:6,pitch:3};
 assert.deepEqual(interpolateCameraState(from,to,0),from);
 assert.deepEqual(interpolateCameraState(from,to,1),to);
 assert.deepEqual(interpolateCameraState(from,to,2),to);
 const mid=interpolateCameraState(from,to,.5);close(mid.targetX,250);close(mid.distance,900);
});


test('wheel zoom preserves a picked card anchor at a different actual depth',()=>{
 const rig=new AtlasCameraRig({width:900,height:600});
 rig.set({targetX:20,targetY:80,targetZ:-200,distance:1200,yaw:-11,pitch:8});
 const cursor={x:680,y:200},anchor=rig.pointOnPlane(cursor,120);
 rig.zoom(1.22,cursor,anchor);
 const projected=anchor.clone().project(rig.camera);
 close((projected.x+1)*rig.width/2,cursor.x);close((1-projected.y)*rig.height/2,cursor.y);
});

test('wheel steps follow the hovered chapter depth rather than the last selected target',()=>{
 for(const z of [-3500,850]){
  const rig=new AtlasCameraRig({width:1000,height:700});
  rig.set({targetZ:0,distance:1000,yaw:0,pitch:0});
  const cursor={x:650,y:280},anchor=rig.pointOnPlane(cursor,z);
  for(let step=0;step<20;step++){
   const before=rig.camera.position.z-z;
   rig.zoom(1.2,cursor,anchor);
   close(rig.camera.position.z-z,Math.max(12,before/1.2));
   const projected=anchor.clone().project(rig.camera);
   close((projected.x+1)*500,cursor.x);close((1-projected.y)*350,cursor.y);
  }
 }
});

test('switching hovered depths keeps wheel sensitivity consistent in both directions',()=>{
 const rig=new AtlasCameraRig({width:900,height:600});
 rig.set({targetZ:-400,distance:1400,yaw:17,pitch:-8});
 const cursor={x:590,y:220};
 for(const separation of [3000,180,2200,240]){
  const z=rig.camera.position.z-separation;
  const anchor=rig.pointOnPlane(cursor,z),forward=rig.camera.getWorldDirection(rig.camera.position.clone());
  const before=anchor.clone().sub(rig.camera.position).dot(forward);
  rig.zoom(1.15,cursor,anchor);
  const after=anchor.clone().sub(rig.camera.position).dot(forward);
  close(after,before/1.15);
 }
});
