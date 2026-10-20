import * as THREE from '../vendor/three/three.module.min.js';

// Low-detail project symbols complement the sourced models. They carry no
// taxonomy semantics; each use is explicitly authored in a recipe.
export const ILLUSTRATION_PRIMITIVES=Object.freeze(['plot','water','tank','cross','ring','arrow','cycle','clock','limit','document','chart','coins','shield','thermometer','fence','soil','seed','leaf','sun','snow','droplet','barn','magnifier','gear','flame','wall','rocks','terraces','wind-turbine','solar-panel','beehive','check','mushroom','granules','bottle','weight','map']);

export function createIllustrationPrimitive(name){
 if(!ILLUSTRATION_PRIMITIVES.includes(name))throw new Error('Unbekanntes Illustrationssymbol: '+name);
 const object=new THREE.Group(),geometries=new Set(),materials=new Set(),palette=new Map();
 object.name='project-symbol:'+name;
 function material(color){if(!palette.has(color)){const value=new THREE.MeshStandardMaterial({color,roughness:.72,metalness:.04});palette.set(color,value);materials.add(value);}return palette.get(color);}
 function mesh(geometry,color,x=0,y=0,z=0){geometries.add(geometry);const value=new THREE.Mesh(geometry,material(color));value.position.set(x,y,z);object.add(value);return value;}
 const box=(w,h,d,color,x=0,y=0,z=0)=>mesh(new THREE.BoxGeometry(w,h,d),color,x,y,z);
 const sphere=(radius,color,x=0,y=0,z=0)=>mesh(new THREE.SphereGeometry(radius,12,8),color,x,y,z);
 const cylinder=(top,bottom,height,color,x=0,y=0,z=0)=>mesh(new THREE.CylinderGeometry(top,bottom,height,16),color,x,y,z);
 const torus=(radius,tube,color,x=0,y=0,z=0,arc=Math.PI*2)=>mesh(new THREE.TorusGeometry(radius,tube,6,32,arc),color,x,y,z);
 const line=(a,b,width,color)=>{
  const from=new THREE.Vector3(...a),to=new THREE.Vector3(...b),delta=to.clone().sub(from);
  const value=cylinder(width,width,delta.length(),color);value.position.copy(from.add(to).multiplyScalar(.5));value.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta.normalize());return value;
 };
 const arrow=(color=0x385f76)=>{box(.12,.6,.1,color,0,-.08);mesh(new THREE.ConeGeometry(.25,.35,3),color,0,.35).rotation.y=Math.PI/2;};
 const paper=()=>{box(.72,.92,.055,0xe8e4d8);for(let i=0;i<4;i++)box(.45,.025,.02,0x82939c,0,.25-i*.15,.04);};
 const field=(color=0x77934c)=>{box(1,.09,.74,0x785c42,0,-.05);box(.98,.04,.72,color);};
 const green=0x638c53,blue=0x417c9a,red=0xb84239,stone=0x8c8e85,metal=0x526b78;
 switch(name){
 case 'plot':field();for(let i=0;i<4;i++)box(.85,.035,.035,0x9eac61,0,.04,-.27+i*.18);break;
 case 'soil':field(0x997552);for(let i=0;i<4;i++)box(.85,.035,.05,0x6e5039,0,.04,-.27+i*.18);break;
 case 'water':box(1,.12,.75,blue);for(let i=0;i<3;i++)box(.55,.02,.025,0x8fbdc8,(i%2-.5)*.2,.07,-.22+i*.22);break;
 case 'tank':cylinder(.32,.32,.7,metal,0,.15);torus(.29,.025,0xb6c5ca,0,.12).rotation.x=Math.PI/2;box(.1,.15,.12,metal,.36,-.1);break;
 case 'cross':box(.13,.95,.1,red).rotation.z=Math.PI/4;box(.13,.95,.1,red).rotation.z=-Math.PI/4;break;
 case 'check':line([-.35,0,0],[-.1,-.23,0],.055,green);line([-.1,-.23,0],[.4,.38,0],.055,green);break;
 case 'ring':torus(.42,.06,red);break;
 case 'arrow':arrow();break;
 case 'cycle':torus(.36,.035,blue,0,0,0,Math.PI*1.65);mesh(new THREE.ConeGeometry(.13,.22,3),blue,.2,-.32).rotation.z=-.65;break;
 case 'clock':cylinder(.43,.43,.07,0xe5e4d9).rotation.x=Math.PI/2;torus(.42,.04,metal);line([0,0,.06],[0,.27,.06],.025,metal);line([0,0,.06],[.2,-.09,.06],.025,metal);break;
 case 'limit':box(.9,.09,.12,red,0,.3);arrow(metal);object.children.slice(1).forEach(n=>{n.scale.multiplyScalar(.65);n.position.y-=.15;});break;
 case 'document':paper();break;
 case 'map':box(.9,.7,.05,0xdfdac9);for(const [x,y,r]of[[-.25,.1,.3],[0,-.04,-.4],[.25,.08,.2]]){const m=box(.24,.47,.03,green,x,y,.04);m.rotation.z=r;}break;
 case 'chart':box(.85,.035,.06,metal,0,-.4);for(let i=0;i<3;i++)box(.15,.2+i*.22,.16,[green,blue,0xad8c47][i],-.28+i*.28,-.29+i*.11);break;
 case 'coins':for(let i=0;i<3;i++)cylinder(.22,.22,.065,0xb8994e,-.24+i*.23,i*.1);break;
 case 'shield':{const shape=new THREE.Shape();shape.moveTo(-.38,.42);shape.lineTo(.38,.42);shape.lineTo(.32,-.15);shape.lineTo(0,-.48);shape.lineTo(-.32,-.15);shape.closePath();mesh(new THREE.ExtrudeGeometry(shape,{depth:.06,bevelEnabled:false}),blue);break;}
 case 'thermometer':cylinder(.07,.07,.65,0xe9e7dd,0,.08);cylinder(.025,.025,.5,red,0,0,.068);sphere(.16,red,0,-.36);for(let i=0;i<3;i++)box(.1,.02,.025,metal,.12,i*.14,.04);break;
 case 'fence':for(const x of[-.4,0,.4])box(.055,.7,.055,0x8d7250,x);box(.9,.055,.055,0xa48b65,0,.17,.02);box(.9,.055,.055,0xa48b65,0,-.16,.02);break;
 case 'seed':{const m=sphere(.18,0x997448);m.scale.set(.65,1,1.5);m.rotation.z=-.5;break;}
 case 'leaf':{const shape=new THREE.Shape();shape.moveTo(0,-.4);shape.quadraticCurveTo(-.55,.05,.18,.47);shape.quadraticCurveTo(.5,-.05,0,-.4);mesh(new THREE.ExtrudeGeometry(shape,{depth:.035,bevelEnabled:false}),green);line([0,-.4,.06],[.15,.36,.06],.015,0xb1c58d);break;}
 case 'sun':sphere(.22,0xd6b260);for(let i=0;i<8;i++){const a=i*Math.PI/4;line([Math.cos(a)*.31,Math.sin(a)*.31,0],[Math.cos(a)*.46,Math.sin(a)*.46,0],.02,0xd6b260);}break;
 case 'snow':for(let i=0;i<6;i++){const a=i*Math.PI/3,c=Math.cos(a),s=Math.sin(a);line([0,0,0],[c*.45,s*.45,0],.02,0xb1ccd3);for(const side of[-1,1])line([c*.27,s*.27,0],[c*.29-s*.1*side,s*.29+c*.1*side,0],.015,0xb1ccd3);}break;
 case 'droplet':sphere(.25,blue,0,-.12);mesh(new THREE.ConeGeometry(.23,.55,12),blue,0,.13);break;
 case 'barn':box(.7,.5,.6,0xa1644f,0,-.12);mesh(new THREE.ConeGeometry(.57,.38,4),metal,0,.32).rotation.y=Math.PI/4;box(.2,.3,.02,0x5d5447,0,-.2,.31);break;
 case 'magnifier':torus(.28,.055,metal,-.12,.12);line([.07,-.1,0],[.38,-.4,0],.06,metal);break;
 case 'gear':torus(.27,.08,metal);for(let i=0;i<8;i++){const a=i*Math.PI/4,m=box(.12,.17,.1,metal,Math.cos(a)*.36,Math.sin(a)*.36);m.rotation.z=a-Math.PI/2;}break;
 case 'flame':{const shape=new THREE.Shape();shape.moveTo(0,-.45);shape.bezierCurveTo(-.55,-.2,-.23,.2,-.1,.25);shape.lineTo(.03,.55);shape.bezierCurveTo(.09,.17,.55,-.08,0,-.45);mesh(new THREE.ExtrudeGeometry(shape,{depth:.07,bevelEnabled:false}),0xbf793e);break;}
 case 'wall':for(let row=0;row<3;row++)for(let col=0;col<3;col++)box(.27,.17,.25,stone,-.31+col*.3+(row%2)*.06,row*.19-.2);break;
 case 'rocks':for(const [x,y,z,r]of[[-.22,-.18,0,.25],[.22,-.18,.05,.25],[0,.12,0,.22],[0,-.18,-.2,.22]]){const m=mesh(new THREE.DodecahedronGeometry(r,0),stone,x,y,z);m.scale.y=.7;m.rotation.set(.3+x,0,z+.4);}break;
 case 'terraces':for(let i=0;i<3;i++){box(.85,.16+i*.15,.23,0x8a7152,0,i*.075,-.3+i*.28);box(.85,.025,.23,green,0,.1+i*.15,-.3+i*.28);}break;
 case 'wind-turbine':cylinder(.025,.055,.8,0xbec9cc,0,-.1);sphere(.07,metal,0,.32,.04);for(let i=0;i<3;i++){const a=i*Math.PI*2/3;line([0,.32,.06],[Math.sin(a)*.38,.32+Math.cos(a)*.38,.06],.025,0xbec9cc);}break;
 case 'solar-panel':box(.8,.05,.58,0x344f67,0,.18).rotation.x=.3;for(let i=0;i<4;i++)box(.008,.02,.54,0x9fb3c1,-.3+i*.2,.22).rotation.x=.3;box(.05,.35,.05,metal,0,-.04);break;
 case 'beehive':for(let i=0;i<3;i++)box(.57,.18,.48,[0xc6a66d,0xb4955f,0xd0b784][i],0,i*.19-.15);box(.68,.055,.58,metal,0,.37);box(.24,.035,.05,0x57442b,0,-.2,.26);break;
 case 'mushroom':cylinder(.07,.11,.42,0xd8cfb9,0,-.2);mesh(new THREE.SphereGeometry(.35,16,8,0,Math.PI*2,0,Math.PI/2),0xa17c5e,0,.04).scale.y=.6;break;
 case 'granules':for(const [x,z]of[[-.25,-.15],[.05,-.19],[.28,.02],[-.2,.16],[.04,.15]])sphere(.1,0xc6c8b5,x,0,z);sphere(.1,0xc6c8b5,0,.16,0);break;
 case 'bottle':cylinder(.18,.18,.55,0x739291,0,-.1);cylinder(.075,.15,.17,0x739291,0,.26);cylinder(.08,.08,.12,metal,0,.39);box(.2,.2,.02,0xe2dfca,0,-.1,.18);break;
 case 'weight':cylinder(.24,.34,.52,metal,0,-.1);torus(.12,.035,metal,0,.27);break;
 }
 object.updateMatrixWorld(true);
 return {object,geometries,materials};
}
