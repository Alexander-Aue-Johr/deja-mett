import * as THREE from '../vendor/three/three.module.min.js';

export const connectionColors={same_code:0xd996b2,mapping:0x76bddd,mapped_to:0x76bddd,
 member_of:0x81d3b2,membership:0x81d3b2,subclass_of:0x81d3b2,hierarchy:0x81d3b2,
 component_of:0xd8bc80,aggregate:0xd8bc80,occurrence:0x9bbee8};

/** A shallow arc in the endpoints' plane, rather than a detour through a hub. */
export function connectionCurve(a,b){
 const delta=b.clone().sub(a),bend=new THREE.Vector3(-delta.y,delta.x,0);
 if(bend.lengthSq()>0)bend.normalize().multiplyScalar(Math.min(100,delta.length()*.16));
 return new THREE.CubicBezierCurve3(a,a.clone().addScaledVector(delta,1/3).add(bend),
  a.clone().addScaledVector(delta,2/3).add(bend),b);
}

export function fartherEndpoint(pointer,from,to){
 return Math.hypot(pointer.x-from.x,pointer.y-from.y)>Math.hypot(pointer.x-to.x,pointer.y-to.y)?'from':'to';
}

/** Screen-space ribbon: constant pixel width, with an animated dashed centre. */
export function connectionRibbon(points,color){
 const positions=[],neighbours=[],sides=[],distances=[],indices=[];
 const curves=Array.isArray(points[0])?points:[points];
 for(const points of curves){
  let distance=0;const base=sides.length;
  for(let i=0;i<points.length;i++){
   if(i)distance+=points[i].distanceTo(points[i-1]);
   const tangent=points[Math.min(i+1,points.length-1)].clone().sub(points[Math.max(0,i-1)]);
   for(const side of [-1,1]){positions.push(...points[i]);neighbours.push(...points[i].clone().add(tangent));sides.push(side);distances.push(distance);}
   if(i){const n=base+i*2;indices.push(n-2,n-1,n,n-1,n+1,n);}
  }
 }
 const geometry=new THREE.BufferGeometry();
 geometry.setAttribute('position',new THREE.Float32BufferAttribute(positions,3));
 geometry.setAttribute('neighbour',new THREE.Float32BufferAttribute(neighbours,3));
 geometry.setAttribute('side',new THREE.Float32BufferAttribute(sides,1));
 geometry.setAttribute('distanceAlong',new THREE.Float32BufferAttribute(distances,1));geometry.setIndex(indices);
 const material=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,
  uniforms:{color:{value:new THREE.Color(color)},resolution:{value:new THREE.Vector2(1,1)},width:{value:7},
   opacity:{value:.24},offset:{value:0},dashed:{value:0}},
  vertexShader:`attribute vec3 neighbour; attribute float side; attribute float distanceAlong;
   uniform vec2 resolution; uniform float width; varying float along;
   void main(){vec4 p=projectionMatrix*modelViewMatrix*vec4(position,1.);
    vec4 q=projectionMatrix*modelViewMatrix*vec4(neighbour,1.);
    vec2 direction=(q.xy/q.w-p.xy/p.w)*resolution;
    vec2 normal=normalize(vec2(-direction.y,direction.x));
    p.xy+=normal*side*width/resolution*p.w;gl_Position=p;along=distanceAlong;}`,
  fragmentShader:`uniform vec3 color;uniform float opacity;uniform float offset;uniform float dashed;varying float along;
   void main(){if(dashed>0.5&&mod(along+offset,26.)>15.)discard;gl_FragColor=vec4(color,opacity);}`});
 const band=new THREE.Mesh(geometry,material),innerMaterial=material.clone();
 innerMaterial.uniforms.width.value=2;innerMaterial.uniforms.opacity.value=.9;innerMaterial.uniforms.dashed.value=1;
 const inner=new THREE.Mesh(geometry,innerMaterial);return {band,inner,geometry,material,innerMaterial};
}
