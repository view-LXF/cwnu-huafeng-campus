// All additions live in world space. A fixed seed stabilises small features
// across launches and gives the same placement in every weather preset.
function seeded(n){
 return ()=>((n=Math.imul(n,1664525)+1013904223>>>0)/4294967296)
}
const avenue=(u,v)=>[384.5+u*.99169+v*.12864,-627.6-u*.12864+v*.99169];
// Terrain-draped verges can extend straight up the two abutments. Only
// reject steep sidewalk faces inside the embankment, never the deck or lane.
let omittedVergeTriangles=0;
function cleanAbutments(vertices){
 let end=0;
 for(let i=0;i<vertices.length;i+=9){
  const x=(vertices[i]+vertices[i+3]+vertices[i+6])/3,z=(vertices[i+2]+vertices[i+5]+vertices[i+8])/3;
  let omit=false;
  if(x> -86&&x<192&&z> -299&&z< -194){
   const y=(vertices[i+1]+vertices[i+4]+vertices[i+7])/3;
   for(const [[a,b],[c,d],height] of D.bridges){
    const dx=c-a,dz=d-b,len=Math.hypot(dx,dz);
    const along=((x-a)*dx+(z-b)*dz)/len,side=Math.abs((x-a)*dz-(z-b)*dx)/len;
    const u=Math.min(along,len-along);
    if(side>18||u<2.9||u>9.2||y>=height-.49)continue;
    const p=vertices[i+3]-vertices[i],q=vertices[i+4]-vertices[i+1],r=vertices[i+5]-vertices[i+2];
    const s=vertices[i+6]-vertices[i],t=vertices[i+7]-vertices[i+1],v=vertices[i+8]-vertices[i+2];
    const nx=q*v-r*t,ny=r*s-p*v,nz=p*t-q*s;
    if(nx*nx+nz*nz>.24*ny*ny){omit=true;break}
   }
  }
  if(omit){omittedVergeTriangles++;continue}
  if(i!==end)vertices.copyWithin(end,i,i+9);
  end+=9
 }
 return vertices.subarray(0,end)
}
let rainVeil,pointsLamp,fieldDetails=[],blueHour,drizzle;
const vehicleTints=[0xe45229,0x08737c,0xc4cdd0,0x2b3550,0x8f2031];
let paintIndex=0;
function setPaint(i){
 wetHistory.mood=-1;
 paintIndex=(i+vehicleTints.length)%vehicleTints.length;
 const body=car.getObjectByName('Pearl body');
 if(body)body.material.color.setHex(vehicleTints[paintIndex]);
 if($('paint'))$('paint').style.setProperty('--paint','#'+vehicleTints[paintIndex].toString(16).padStart(6,'0'))
}
function makeOptics(){
 const points=[],seeds=[],rng=seeded(531);
 for(let i=0;i<5200;i++){
  const x=rng()*44,y=rng()*20,z=rng()*44,f=rng();
  points.push(x,y,z,x,y,z);seeds.push(f,0,f,1)
 }
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(points,3));
 g.setAttribute('state',new T.Float32BufferAttribute(seeds,2));
 const m=new T.ShaderMaterial({transparent:true,depthWrite:false,
 uniforms:{tm:clock,top:{value:topMap.texture}},
 vertexShader:`attribute vec2 state;uniform float tm;uniform sampler2D top;varying float intensity;
 void main(){
  float n=state.x;
  vec3 center=cameraPosition;
  vec3 drift=vec3(1.78+sin(tm*.6)*.35,-12.-n*5.,.76);
  vec3 q=mod(position+drift*tm-center+vec3(22.,10.,22.),vec3(44.,20.,44.))-vec3(22.,10.,22.);
  vec3 w=q+center+drift*state.y*(.010+.013*n);
  vec2 mask=texture2D(top,(vec2(848.,720.)+w.xz*vec2(1.,-1.))/2048.).rg;
  float roof=mask.x*144.-16.;
  intensity=(.18+.82*state.y)*(.06+.21*n)*smoothstep(1.,4.,length(q))*(1.-smoothstep(13.,22.,length(q)));
  intensity*=smoothstep(roof-.32,roof+.04,w.y+mask.y*3.);
  gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
 }`,
 fragmentShader:`varying float intensity;void main(){
  gl_FragColor=vec4(.53,.72,.79,intensity);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
 }`});
 rainVeil=new T.LineSegments(g,m);rainVeil.frustumCulled=false;rainVeil.renderOrder=9;rainVeil.visible=false;scene.add(rainVeil);
 const lamp=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute(D.lamps.flat(),3));
 pointsLamp=new T.Points(lamp,new T.ShaderMaterial({transparent:true,depthWrite:false,blending:T.AdditiveBlending,
  uniforms:{weather:weatherUniform,height:{value:720}},
  vertexShader:`uniform float height;varying float amount;
   void main(){
    vec4 view=modelViewMatrix*vec4(position,1.);
    amount=1.-smoothstep(110.,525.,-view.z);
    view.z+=min(.45,-view.z*.09);
    gl_Position=projectionMatrix*view;
    gl_PointSize=clamp(height*projectionMatrix[1][1]*1.66/max(.2,-view.z),2.,178.);
   }`,
  fragmentShader:`uniform vec4 weather;varying float amount;
   void main(){
    vec2 o=gl_PointCoord-.5;
    float t=length(o)*2.;
    float f=exp(-t*5.8)*.75+.067*exp(-t*t*4.);
    float glint=.147*exp(-abs(o.y)*87.-abs(o.x)*9.);
    gl_FragColor=vec4(1.,.60,.26,(f+glint)*amount*weather.y*1.27*(1.-smoothstep(.58,1.,t)));
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
   }`}));
 pointsLamp.renderOrder=8;scene.add(pointsLamp)
}
function clusterGeometry(rng,flowers=false){
 const p=[],n=[],c=[],ix=[];
 const leafCount=flowers?32:55;
 for(let i=0;i<leafCount;i++){
  const a=2.39996*i,r=.44*Math.sqrt(rng()),v=Math.sqrt(.26-r*r);
  const x=r*Math.cos(a),z=r*Math.sin(a),y=.17+v*.41+.071*rng(),yaw=rng()*6.283;
  const long=new V(Math.cos(yaw),.68*rng()-.15,Math.sin(yaw)).normalize();
  const side=new V(-Math.sin(yaw),0,Math.cos(yaw));
  const normal=new V().crossVectors(side,long).normalize().lerp(new V(x,.6,z).normalize(),.45).normalize();
  const len=.09+.126*rng(),w=len*(.27+.09*rng()),o=new V(x,y,z);
  const stem=o.clone().addScaledVector(long,-.42*len);
  const tip=o.clone().addScaledVector(long,.68*len);tip.y-=.024;
  const k=p.length/3,lum=(.55+.67*rng())*(.37+1.62*y);
  const green=new T.Color().setRGB(lum*.081,lum*.171,lum*.032);
  for(let [u,l] of [[stem,.39],[o.clone().addScaledVector(side,-w),.86],[o.clone().add(new V(0,.026,0)),1],[o.clone().addScaledVector(side,w),.96],[tip,1.19]]){
    p.push(u.x,u.y,u.z);n.push(normal.x,normal.y,normal.z);c.push(green.r*l,green.g*l,green.b*l)
  }
  ix.push(k,k+1,k+2,k+1,k+4,k+2,k+2,k+4,k+3,k+3,k,k+2);
  if(flowers&&i%3===1){
   const petal=new T.Color(i%2===0?0xffb9b5:0xffecce);
   const b=o.clone().add(new V(0,.108*rng()+.056,0));
   for(let j=0;j<5;j++){
    const a=1.2566*j+yaw,v=new V(Math.cos(a),.34+.41*rng(),Math.sin(a)).multiplyScalar(.062);
    const t=new V(-Math.sin(a),0,Math.cos(a)).multiplyScalar(.026),idx=p.length/3;
    for(const [v1,u]of [[b,.55],[b.clone().addScaledVector(v,.61).add(t),.96],[b.clone().add(v),1.22],[b.clone().addScaledVector(v,.61).sub(t),.98]]){
     p.push(...v1.toArray());n.push(...normal.toArray());c.push(petal.r*u,petal.g*u,petal.b*u)
    }
    ix.push(idx,idx+1,idx+2,idx,idx+2,idx+3)
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setAttribute('normal',new T.Float32BufferAttribute(n,3));g.setIndex(ix);return g
}
function addBeds(){
 const rng=seeded(813),leaf=clusterGeometry(rng),petal=clusterGeometry(rng,true);
 const m=new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide});
 m.onBeforeCompile=s=>{
  s.uniforms.wind=clock;s.vertexShader='uniform float wind;\n'+s.vertexShader.replace('#include <begin_vertex>',`
  #include <begin_vertex>
  transformed.x+=.012*position.y*sin(wind*1.95+position.x*15.+instanceMatrix[3].z*.56);`);
  s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal*=faceDirection;')
 };
 const groups=new Map();
 function plant(x,y,z,w,h,flower=false,rot=0){
  const key=[Math.floor(x/55),Math.floor(z/55),Number(flower)].join('/');
  if(!groups.has(key))groups.set(key,[]);
  groups.get(key).push({x,y,z,w,h,flower,rot});
 }
 // Top, shoulders and sides of the continuous beds on Dingxin Avenue.
 for(const sg of [-1,1]){
  for(let v=103.8;v<250.7;v+=.425){
   for(let u of [11.19,11.65,12.17]){
    const [x,z]=avenue(sg*(u+rng()*.13-.065),v+rng()*.256);
    const h=level(x,z,'road');
    plant(x,h+.85+rng()*.088,z,.68+rng()*.25,.65+rng()*.35,rng()<.087,6.28*rng());
    if(u<11.5){
     for(let row=0;row<3;row++){
      const [fx,fz]=avenue(sg*(11.04+.11*rng()),v+rng()*.33);
      plant(fx,h+.14+row*.34+rng()*.085,fz,.51+rng()*.22,.7,false,-sg*.815)
     }
    }
   }
  }
  for(let v=38;v<66;v+=.5){
   const [x,z]=avenue(sg*(v<46?24.84:17.3),v);
   plant(x,level(x,z)+.09,z,.84,.93,true)
  }
 }
 // Actual hedge face positions from the embedded mesh, thinned in world cells.
 const occupied=new Set();
 scene.traverse(o=>{
  if(!o.isMesh||![mat.hedge5,mat.hedge6,mat.mlLeaf,mat.mlLeaf2,mat.mlLeaf3,mat.s12Hedge].includes(o.material))return;
  const a=o.geometry.attributes.position;
  for(let i=0;i<a.count;i+=3){
   const x=(a.getX(i)+a.getX(i+1)+a.getX(i+2))/3,z=(a.getZ(i)+a.getZ(i+1)+a.getZ(i+2))/3,y=Math.max(a.getY(i),a.getY(i+1),a.getY(i+2));
   const key=(Math.floor(x*1.82)+4096)*8192+Math.floor(z*1.82);
   if(occupied.has(key)||y-level(x,z)<.17)continue;
   occupied.add(key);plant(x,y-.135,z,.69+rng()*.46,.55+rng()*.39,rng()<.052)
  }
 });
 // Low, discontinuous vines root in the sloping banks, clear of both decks.
 const ivy=seeded(406);
 for(const [[ax,az],[bx,bz],deck] of D.bridges){
  const d=Math.hypot(bx-ax,bz-az),dx=(bx-ax)/d,dz=(bz-az)/d;
  const road=level((ax+bx)*.5,(az+bz)*.5,'road');
  for(const end of [0,1])for(let i=0;i<690;i++){
   const v=ivy()*36-18,s=3.7+ivy()*3.65,u=end?d-s:s;
   const x=ax+dx*u-dz*v,z=az+dz*u+dx*v;
   const h=level(x,z,'road');
   if(h<road+.51||h>deck-.8)continue;
   const slope=Math.abs(level(x+.52*dx,z+.52*dz,'road')-level(x-.52*dx,z-.52*dz,'road'));
   if(slope<.39||Math.sin(v*.82+u*.65)+ivy()*1.5<.13)continue;
   plant(x,h-.12,z,.48+ivy()*.48,.59+ivy()*.77)
  }
 }
 for(const arr of groups.values()){
  const obj=new T.InstancedMesh(arr[0].flower?petal:leaf,m,arr.length),t=new T.Object3D();
  arr.forEach(({x,y,z,w,h,rot,flower},i)=>{
   t.position.set(x,y,z);t.rotation.set(0,rot?0:rng()*6.28,rot);t.scale.set(w,h,w);t.updateMatrix();obj.setMatrixAt(i,t.matrix);
   const g=.7+rng()*.4;obj.setColorAt(i,flower?new T.Color(1,.85+rng()*.16,.72):new T.Color(g*(.8+rng()*.32),g,g*(.76+rng()*.46)))
  });
  obj.computeBoundingSphere();obj.receiveShadow=true;scene.add(obj);fieldDetails.push(obj)
 }
}
function addLeafLitter(){
 const rng=seeded(2076),p=[],c=[];
 for(const side of [-1,1]){
  for(let j=0;j<1808;j++){
   const v=68+rng()*180,ed=9-Math.pow(rng(),3)*5.68;
   const [x,z]=avenue(side*ed,v);
   const y=9+clamp((233-v)/169,0,1)*3+.268;
   const l=.039+rng()*.065,w=l*.46,a=rng()*6.28;
   const s=Math.sin(a),o=Math.cos(a);
   const k=new T.Color([0x958048,0xc88c37,0x83582a,0xa59241,0x718439][j%5]);
   for(const [r,u,b,q]of [[-l,0,0,.74],[0,w,0,.9],[0,0,.014,1.16],[0,w,0,.9],[l,0,.005,1.02],[0,0,.014,1.16],[l,0,.005,1.02],[0,-w,0,.95],[-l,0,0,.74]]){
    p.push(x+o*r-s*u,y+b,z+s*r+o*u);c.push(k.r*q,k.g*q,k.b*q)
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();
 const o=new T.Mesh(g,new T.MeshLambertMaterial({vertexColors:true,side:T.DoubleSide,polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-1}));o.receiveShadow=true;scene.add(o)
}
function vehicleDetails(){
 const cv=document.createElement('canvas');cv.width=512;cv.height=144;
 const c=cv.getContext('2d');c.fillStyle='#15528d';c.fillRect(0,0,512,144);c.strokeStyle='#d9edff';c.lineWidth=5;c.strokeRect(7,7,498,130);
 c.fillStyle='#eef6ff';c.font='bold 86px "Microsoft YaHei",sans-serif';c.textAlign='center';c.fillText('华 凤 · 1946',256,102,467);
 const tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=8;
 const plate=new T.Mesh(new T.PlaneGeometry(.451,.126),new T.MeshStandardMaterial({map:tex,roughness:.32,emissiveMap:tex,emissive:0x888888}));
 plate.position.set(0,.539,2.204);car.add(plate);
 const front=plate.clone();front.position.z=-2.204;front.rotation.y=Math.PI;car.add(front);
 const windowMap=document.createElement('canvas');windowMap.width=512;windowMap.height=96;
 const w=windowMap.getContext('2d');w.font='bold 74px Bahnschrift,Arial';w.textAlign='center';w.fillStyle='#e5e7e3';w.fillText('H  U  A  F  E  N  G',256,75,490);
 const label=new T.Mesh(new T.PlaneGeometry(.49,.092),new T.MeshStandardMaterial({map:new T.CanvasTexture(windowMap),metalness:.34,roughness:.18,alphaTest:.45}));
 label.position.set(0,.726,2.184);car.add(label);
 setPaint(0);installSuspension()
}
function createLandscape(){makeOptics();addBeds();addLeafLitter();vehicleDetails()}
function updateWeather(){
 if(!rainVeil)return;
 rainVeil.visible=tod===3;pointsLamp.visible=tod!==1;
 const lamp=car?.getObjectByName('Running lights');
 if(lamp)lamp.material.emissiveIntensity=tod===2?4.2:tod===3?2.55:.61
}
function livingCampus(){treeRange();
 pointsLamp.material.uniforms.height.value=renderHeight;
 const reach=quality===2?115:quality===1?85:46;
 for(const o of fieldDetails)o.visible=o.boundingSphere.center.distanceToSquared(camera.position)<(o.boundingSphere.radius+reach)**2;
 if(rainVeil.visible)rainVeil.geometry.setDrawRange(0,[3100,7800,10400][quality]);
}

// Between the local crowns and the skyline keep the same trunks and colours.
// Subset the existing cluster fans, avoiding per-frame instance matrix copies.
const woodLots=[],standGeometry=new Map();
function registerStand(leaf,bark,kind){
 if(!standGeometry.has(kind)){
  const src=leaf.geometry,b=bark.geometry;
  function lod(stride,scale){
   const g=new T.BufferGeometry();
   for(const attr of ['position','normal','uv']){
    const a=src.attributes[attr],arr=[],s=a.itemSize;
    for(let i=0;i<a.count;i+=12*stride){
     for(let j=i;j<i+12;j++)for(let k=0;k<s;k++){
      let v=a.array[j*s+k];
      if(attr==='position'){
       const center=a.array[(i+2)*s+k];
       v=center+(v-center)*scale;
      }
      arr.push(v)
     }
    }
    g.setAttribute(attr,new T.Float32BufferAttribute(arr,s))
   }
   g.computeBoundingSphere();return g
  }
  const trunk=new T.BufferGeometry();
  for(let name of ['position','normal'])trunk.setAttribute(name,new T.BufferAttribute(b.attributes[name].array.slice(0,42*3),3));
  const hollow=new T.BufferGeometry();
  const stems=[];
  for(let i=0;i<7;i+=2)for(const j of [0,1,2])stems.push(...b.attributes.position.array.slice((i*6+j)*3,(i*6+j+1)*3));
  hollow.setAttribute('position',new T.Float32BufferAttribute(stems,3));hollow.computeVertexNormals();
  standGeometry.set(kind,[[src,b],[lod(3,1.17),trunk],[lod(5,1.31),trunk],[lod(8,1.57),hollow]])
 }
 leaf.computeBoundingBox();bark.computeBoundingBox();
 woodLots.push({leaf,bark,kind,bounds:leaf.boundingBox.clone().expandByScalar(4),lod:0})
}
function treeRange(){
 for(const group of woodLots){
  const distance=group.bounds.distanceToPoint(camera.position);
  group.distance=distance;
  const lod=distance>[642,853,1156][quality]?3:distance>[316,445,734][quality]?2:distance>[94,142,259][quality]?1:0;
  if(group.lod!==lod){
   group.lod=lod;
   const pair=standGeometry.get(group.kind)[lod];
   group.leaf.geometry=pair[0];group.bark.geometry=pair[1]
  }
 }
}


// Projected pavement mirror. On sloping roads the plane is fitted to the
// decks under the camera; high camera angles fall back to a height-field ray.
const wetEye=new T.PerspectiveCamera();
const wetTarget=new T.WebGLRenderTarget(800,450,{depthBuffer:true,generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const wetUniforms={roadMirror:{value:null},roadProject:{value:new T.Matrix4()},roadPlane:{value:new T.Vector4()},roadFactor:{value:0}};
const wetHistory={t:-1,position:new V(1e6,0,1e6),rotation:new T.Quaternion(),mood:-1,lens:0,aspect:0,car:false,brake:0};
function wetPavement(){
 const u=wetUniforms;
 u.roadFactor.value=0;
 if(weatherUniform.value.x<=0||quality===0||camera.position.y-level(camera.position.x,camera.position.z)>14)return;
 const eye=camera.position,now=clock.value,lens=camera.fov;
 const brake=car.visible?car.getObjectByName('Stop lights').material.emissiveIntensity:0;
 if(wetHistory.mood===tod&&wetHistory.aspect===camera.aspect&&wetHistory.car===car.visible&&wetHistory.brake===brake){
  // The projection matrix saved with the image remains valid between frames.
  // Speed-dependent FoV changes must not force a second full render each tick.
  const move=eye.distanceToSquared(wetHistory.position),angle=camera.quaternion.angleTo(wetHistory.rotation);
  const steady=move<.00018&&angle<.0007&&Math.abs(lens-wetHistory.lens)<.015;
  const slow=quality===1;
  if(steady||(!shotInProgress&&Math.abs(lens-wetHistory.lens)<1.15&&(now-wetHistory.t)<(slow?.047:.025)&&move<(slow?.78:.252)&&angle<(slow?.041:.022))){
   u.roadFactor.value=1;return
  }
 }
 const dir=camera.getWorldDirection(new V());
 const x=mode==='drive'?pos.x:eye.x+dir.x*2,z=mode==='drive'?pos.z:eye.z+dir.z*2;
 const y=hfWheelHeight(x,z,level(x,z));
 const planePoint=new V(x,y-.035,z);
 const h=(xx,zz)=>hfWheelHeight(xx,zz,clamp(level(xx,zz),y-.32,y+.32));
 const gx=clamp((h(x+1.8,z)-h(x-1.8,z))/3.6,-.155,.155);
 const gz=clamp((h(x,z+1.8)-h(x,z-1.8))/3.6,-.155,.155);
 const norm=new V(-gx,1,-gz).normalize();
 const plane=new T.Plane().setFromNormalAndCoplanarPoint(norm,planePoint);
 const dist=plane.distanceToPoint(eye);if(dist<.27)return;
 wetHistory.position.copy(eye);wetHistory.rotation.copy(camera.quaternion);wetHistory.lens=lens;wetHistory.mood=tod;wetHistory.t=now;
 wetHistory.aspect=camera.aspect;wetHistory.car=car.visible;wetHistory.brake=brake;
 const cam=wetEye;
 cam.position.copy(eye).addScaledVector(norm,-2*dist);
 cam.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(norm);
 cam.lookAt(cam.position.clone().add(dir.reflect(norm)));cam.updateMatrixWorld();
 cam.projectionMatrix.copy(camera.projectionMatrix);
 const a=cam.projectionMatrix.elements;a[0]*=.92;a[5]*=.92;
 u.roadProject.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 u.roadPlane.value.set(norm.x,norm.y,norm.z,plane.constant);
 plane.constant-=.096;plane.applyMatrix4(cam.matrixWorldInverse);
 const n=new T.Vector4(...plane.normal.toArray(),plane.constant);
 const corner=new T.Vector4((Math.sign(n.x)+a[8])/a[0],(Math.sign(n.y)+a[9])/a[5],-1,(1+a[10])/a[14]);
 n.multiplyScalar(2/n.dot(corner));
 a[2]=n.x;a[6]=n.y;a[10]=n.z+1;a[14]=n.w;
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
 const prev=renderer.getRenderTarget(),shadow=renderer.shadowMap.autoUpdate,rain=rainVeil.visible;
 // Avoid a read/write loop even on fragments that do not use the mirror.
 u.roadMirror.value=null;
 try{
  rainVeil.visible=false;renderer.shadowMap.autoUpdate=false;sky.position.copy(cam.position);
  renderer.setRenderTarget(wetTarget);secondaryPass(false);renderer.render(scene,cam)
 }finally{
  primaryPass();
  renderer.setRenderTarget(prev);renderer.shadowMap.autoUpdate=shadow;sky.position.copy(eye);
  rainVeil.visible=rain;u.roadMirror.value=wetTarget.texture;u.roadFactor.value=1
 }
}

// The paint and tinted glass share a local cubemap. A moving update renders
// one face at a time into a second cube and swaps only after all six finish.
// Stopped vehicles reuse the probe, even while the user orbits the camera.
const cabinProbe={map:{value:null},weight:{value:0},front:null,back:null,eye:null,
 position:new V(1e6,0,0),mood:-1,face:0,frame:0};
function refreshCoachwork(){
 const c=cabinProbe;
 c.weight.value=0;
 if(!car.visible||quality===0||cameraRig===2)return;
 if(!c.eye){
  const buffer=()=>new T.WebGLCubeRenderTarget(160,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
  c.front=buffer();c.back=buffer();c.eye=new T.CubeCamera(.36,335,c.back);
 }
 const moved=car.position.distanceToSquared(c.position);
 const reset=c.mood!==tod||moved>256;
 c.weight.value=1;
 if(!reset&&!c.face&&moved<(quality===2?2.5:8.6))return;
 if(!reset&&quality===1&&(c.frame++%3)!==0)return;
 const old=renderer.getRenderTarget(),rain=rainVeil.visible,glow=pointsLamp.visible;
 const skyScale=sky.scale.x,oldShadow=renderer.shadowMap.autoUpdate;
 try{
  car.visible=rainVeil.visible=pointsLamp.visible=false;
  renderer.shadowMap.autoUpdate=false;secondaryPass(true);
  sky.scale.setScalar(.060);
  if(!c.face||reset){
   c.face=0;c.position.copy(car.position);
   c.eye.position.copy(c.position);c.eye.position.y+=1.18;
   c.eye.updateMatrixWorld();c.eye.renderTarget=c.back;
  }
  sky.position.copy(c.eye.position);
  if(reset){
   c.back.texture.generateMipmaps=true;c.eye.update(renderer,scene);c.face=6
  }else{
   c.back.texture.generateMipmaps=c.face===5;
   renderer.setRenderTarget(c.back,c.face);
   renderer.render(scene,c.eye.children[c.face]);c.face++
  }
  if(c.face===6){
   c.mood=tod;c.face=0;c.map.value=c.back.texture;
   [c.front,c.back]=[c.back,c.front]
  }
 }finally{
  primaryPass();renderer.shadowMap.autoUpdate=oldShadow;renderer.setRenderTarget(old);car.visible=true;rainVeil.visible=rain;pointsLamp.visible=glow;
  sky.scale.setScalar(skyScale);sky.position.copy(camera.position)
 }
}

// The reflections use sub-resolution buffers. Exclude grass blades and
// twig clusters below a pixel, and keep a coarser version of each tree.
const hiddenInReflection=[],simplifiedStands=[];
function secondaryPass(cube){
 const skip=o=>{if(o?.visible){o.visible=false;hiddenInReflection.push(o)}};
 if(meadow7)skip(meadow7);
 for(const {twigs,branches} of woody7){skip(twigs);skip(branches)}
 for(const o of fieldDetails)skip(o);
 for(const lot of woodLots){
  const far=cube?305:quality===1?565:815;
  if(lot.distance>far){skip(lot.leaf);skip(lot.bark);continue}
  const tier=cube?(lot.distance>95?3:1):(lot.distance>236?3:lot.distance>66?2:quality===2?0:1);
  if(tier<=lot.lod)continue;
  const p=standGeometry.get(lot.kind)[tier];simplifiedStands.push(lot);
  lot.leaf.geometry=p[0];lot.bark.geometry=p[1]
 }
}
function primaryPass(){
 for(const lot of simplifiedStands){
  const p=standGeometry.get(lot.kind)[lot.lod];
  lot.leaf.geometry=p[0];lot.bark.geometry=p[1]
 }
 simplifiedStands.length=0;
 for(const o of hiddenInReflection)o.visible=true;
 hiddenInReflection.length=0
}
