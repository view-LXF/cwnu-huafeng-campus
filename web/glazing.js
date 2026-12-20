// The packet contains independent triangles. Both halves of an upright pane
// span its full rectangle, even after the spatial sort. Store metre lengths
// and corner coordinates once, so blinds and rebates stay inside each frame.
const roomGlass=new Set(('glass skyglass reflectpane reflectglass libpane aqua lyglass mlwindow ct9Glass '+
 'w10Aqua w10Smoky w11Blue w11Pane tjbGlaze d7Tint sc9Aqua sc9Green sc9Cloud sc9Ash sc9Pool sc9Glass '+
 'm8Blue m8Sky m8Shade m8Clear t8Glaze rearGlass12 ly12Glass').split(' '));
function panelCoordinates(geometry){
 const p=geometry.attributes.position.array;
 const panes=new Uint16Array(p.length/3*4);
 for(let i=0,j=0;i<p.length;i+=9,j+=12){
  const x=Math.min(p[i],p[i+3],p[i+6]),y=Math.min(p[i+1],p[i+4],p[i+7]),z=Math.min(p[i+2],p[i+5],p[i+8]);
  const dx=Math.max(p[i],p[i+3],p[i+6])-x,dy=Math.max(p[i+1],p[i+4],p[i+7])-y,dz=Math.max(p[i+2],p[i+5],p[i+8])-z;
  const w=Math.hypot(dx,dz);
  if(w<.12||dy<.12)continue;
  if(dy>.42&&w>.28)registerGlazing(p,i,w,dy);
  const a=dx>=dz?0:2,lo=a===0?x:z,extent=Math.max(dx,dz);
  for(let n=0;n<3;n++){
   const t=j+n*4;
   panes[t]=Math.round(65535*(p[i+3*n+a]-lo)/extent);
   panes[t+1]=Math.round(65535*(p[i+3*n+1]-y)/dy);
   panes[t+2]=Math.min(65535,Math.round(1000*w));
   panes[t+3]=Math.min(65535,Math.round(1000*dy))
  }
 }
 geometry.setAttribute('paneRect',new T.BufferAttribute(panes,4,true))
}

// Bin upright panes once. A single planar reflection is shared by coplanar
// panes across materials and floors. Off-axis buildings use the height field.
const facadeBins=new Map();
function registerGlazing(p,i,w,h){
 const x=(p[i]+p[i+3]+p[i+6])/3,z=(p[i+2]+p[i+5]+p[i+8])/3;
 const y=(p[i+1]+p[i+4]+p[i+7])/3;
 const pair=Math.abs(p[i+1]-p[i+4])<.005?i:Math.abs(p[i+4]-p[i+7])<.005?i+3:i+6;
 const next=pair===i+6?i:pair+3;
 let nx=(p[pair+2]-p[next+2])/w,nz=(p[next]-p[pair])/w;
 if(nx*nx+nz*nz<.98)return;
 if(nx<0){nx=-nx;nz=-nz}
 const cell=Math.floor(x/32)*512+Math.floor(z/32);
 if(!facadeBins.has(cell))facadeBins.set(cell,new Map());
 const bins=facadeBins.get(cell);
 const angle=Math.round(Math.atan2(nz,nx)*100);
 const depth=Math.round(2*(x*Math.cos(angle*.01)+z*Math.sin(angle*.01)));
 const id=angle*16384+depth;
 let group=bins.get(id);
 if(!group){
  group={origin:new V(x,y,z),normal:new V(nx,0,nz),box:new T.Box3(),area:0};
  bins.set(id,group)
 }
 for(let n=i;n<i+9;n+=3)group.box.expandByPoint(mirrorP.fromArray(p,n));
 group.area+=w*h*.5
}
const paneCam=new T.PerspectiveCamera(),paneTarget=new T.WebGLRenderTarget(1152,648);
const paneMirror={paneImage:{value:null},paneVP:{value:new T.Matrix4()},panePlane:{value:new T.Vector4()},paneWeight:{value:0}};
const lastPane={group:null,mood:-1,eye:new V(),rotation:new T.Quaternion(),lens:0,aspect:0};
const paneFocus=new V(),paneDirection=new V(),paneCenter=new V();
function reflectFacade(){
 paneMirror.paneWeight.value=0;
 if(quality===0||camera.position.y>102)return;
 const photo=studioOpen||shotInProgress;
 if(!photo&&mode==='drive'&&(quality===1||Math.abs(speed)>4.5))return;
 const eye=camera.position,max=photo?78:mode==='drive'?30:quality===2?62:37;
 const cx=Math.floor(eye.x/32),cz=Math.floor(eye.z/32),steps=Math.ceil(max/32);
 camera.getWorldDirection(paneDirection);
 let best=null,score=.021;
 for(let ix=cx-steps;ix<=cx+steps;ix++)for(let iz=cz-steps;iz<=cz+steps;iz++){
  const groups=facadeBins.get(ix*512+iz);
  if(!groups)continue;
  for(const g of groups.values()){
   if(!mirrorFrustum.intersectsBox(g.box))continue;
   const d=g.box.distanceToPoint(eye);
   if(d>max)continue;
   g.box.getCenter(paneCenter);
   paneFocus.subVectors(paneCenter,eye);
   const distance=Math.abs(paneFocus.dot(g.normal));
   if(distance<1.1)continue;
   const facing=Math.min(1,distance/(d+.001));
   const alignment=paneFocus.normalize().dot(paneDirection);
   const merit=facing*Math.min(g.area,130)*(.06+.94*Math.max(.0,alignment)**3)/(12+d*d);
   const rank=merit*(g===lastPane.group&&!photo?1.24:1);
   if(rank>score){score=rank;best=g}
  }
 }
 if(!best)return;
 const g=best,c=paneCam,n=paneFocus.copy(g.normal);
 let distance=n.dot(eye)-n.dot(g.origin);
 if(distance<0){n.negate();distance=-distance}
 const prev=lastPane;
 paneMirror.panePlane.value.set(n.x,n.y,n.z,-n.dot(g.origin));
 const width=quality===2?1536:896;
 if(paneTarget.width!==width){
  paneTarget.setSize(width,width*9/16);prev.mood=-1
 }
 const reuse=!photo&&!frozen&&camera.aspect===prev.aspect&&Math.abs(camera.fov-prev.lens)<.5&&
  eye.distanceToSquared(prev.eye)<Math.min(.48,distance*.019)**2&&Math.abs(camera.quaternion.dot(prev.rotation))>.9999;
 if(g!==prev.group||tod!==prev.mood||!reuse){
  c.position.copy(eye).addScaledVector(n,-2*distance);
  c.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n);
  c.lookAt(paneDirection.reflect(n).add(c.position));c.updateMatrixWorld();
  c.projectionMatrix.copy(camera.projectionMatrix);
  paneMirror.paneVP.value.multiplyMatrices(c.projectionMatrix,c.matrixWorldInverse);
  const clip=new T.Plane().setFromNormalAndCoplanarPoint(n,paneCenter.copy(g.origin).addScaledVector(n,.34)).applyMatrix4(c.matrixWorldInverse);
  const q=new T.Vector4(...clip.normal.toArray(),clip.constant),e=c.projectionMatrix.elements;
  const corner=new T.Vector4((Math.sign(q.x)+e[8])/e[0],(Math.sign(q.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
  const denom=q.dot(corner);
  if(denom<.00001){prev.group=null;return}
  q.multiplyScalar(2/denom);e[2]=q.x;e[6]=q.y;e[10]=q.z+1;e[14]=q.w;
  mirrorRegion.min.set(-1,-1,0);mirrorRegion.max.set(1,1,1);
  // All panes can remain visible in this pass. Never bind its own target
  // as a texture, or project the chase camera's wet-road image.
  const road=wetUniforms.roadFactor,old=road.value;
  try{
   paneMirror.paneImage.value=null;road.value=-1;
   drawMirror(paneTarget,c,null,0,0)
  }finally{road.value=old}
  prev.group=g;prev.eye.copy(eye);prev.rotation.copy(camera.quaternion);
  prev.mood=tod;prev.lens=camera.fov;prev.aspect=camera.aspect
 }
 paneMirror.paneImage.value=paneTarget.texture;
 paneMirror.paneWeight.value=clamp((max-distance)*.11,0,1)
}

function facadeGlass(s,k){
 topUniforms(s);
 Object.assign(s.uniforms,paneMirror);
 s.uniforms.paneTint={value:k==='libpane'?.39:k==='skyglass'?1.15:k==='reflectglass'?1.23:.91};
 s.uniforms.windowDay=power10;
 s.vertexShader='attribute vec4 paneRect;varying vec4 paneLocal;\n'+s.vertexShader.replace('#include <begin_vertex>',
  '#include <begin_vertex>\n paneLocal=vec4(paneRect.xy,paneRect.zw*65.535);');
 s.fragmentShader=`varying vec4 paneLocal;uniform float paneTint,windowDay;
 uniform sampler2D paneImage;uniform mat4 paneVP;uniform vec4 panePlane;uniform float paneWeight;
 vec3 roomRandom(vec3 p){
  p=fract(p*vec3(.1031,.11369,.13787));
  p+=dot(p,p.yzx+19.19);
  return fract((p.xxy+p.yzz)*p.zyx);
 }
 `+s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 face=inverseTransformDirection(normal,viewMatrix);
  vec3 tangent=normalize(vec3(face.z,.00001,-face.x));
  tangent*=sign(abs(tangent.x)>=abs(tangent.z)?tangent.x:tangent.z);
  float cosine=clamp(abs(dot(face,I)),.04,1.);
  float fresnel=pow(1.-cosine,4.);
  float range=length(wp-cameraPosition);
  vec2 dims=max(paneLocal.zw,vec2(.12));
  vec2 cells=max(vec2(1.),floor(dims/vec2(3.24,3.45)+.5));
  vec2 area=dims/cells;
  vec2 coord=clamp(paneLocal.xy,.0001,.9999)*cells;
  vec2 st=fract(coord);
  vec2 offset=(st-.5)*area;
  vec3 center=wp-tangent*offset.x-vec3(0.,offset.y,0.);
  vec3 choice=roomRandom(floor(center*4.+.5));
  vec2 edge=min(st,1.-st)*area;
  float rim=min(edge.x,edge.y);
  float edgeFade=1.-smoothstep(26.,110.,range);
  float seal=1.-smoothstep(.004,.015+fwidth(rim),rim);
  float fit=smoothstep(.12,.27,paneLocal.z)*smoothstep(.12,.26,paneLocal.w);
  float lightOn=smoothstep(.42,.56,choice.x)*weather.y;
  vec3 bulb=mix(vec3(1.,.492,.21),vec3(.89,.91,1.),choice.y*choice.y);
  vec3 roomTint=mix(vec3(.027,.033,.039),vec3(.117,.138,.146),choice.z)*windowDay;
  vec3 interior=roomTint*(.42+choice.y*.61)+bulb*lightOn*(.28+.87*choice.z);
  // Intersect a transmitted view ray with the floor, ceiling, side walls
  // and back wall of a recessed room. Nothing is anchored to screen UVs.
  vec2 ray=vec2(dot(I,tangent),I.y)/cosine;
  vec2 opening=max(area,vec2(1.86,1.76));
  vec2 wallDist=(.5*opening-sign(ray)*offset)/max(abs(ray),vec2(.0001));
  float roomDepth=2.9+choice.x*1.67;
  float travel=min(roomDepth,min(wallDist.x,wallDist.y));
  vec2 hit=offset+ray*travel;
  vec2 at=hit/opening+.5;
  float ceiling=step(wallDist.y,travel+.001)*step(.0,ray.y);
  float floorHit=step(wallDist.y,travel+.001)*(1.-step(0.,ray.y));
  float backWall=step(roomDepth-.001,travel);
  float roomAO=.46+.54*smoothstep(.0,.34,min(abs(wallDist.x-travel)+abs(wallDist.y-travel),abs(wallDist.x-travel)+abs(roomDepth-travel)));
  float furniture=step(.18,choice.z)*backWall*(1.-smoothstep(.29,.314,at.y))*step(.16,at.x)*step(at.x,.87);
  float fixture=ceiling*(1.-smoothstep(.04,.055,abs(at.x-.46)))*(1.-smoothstep(.54,.57,abs(travel-1.74)));
  interior*=mix(1.,1.44,ceiling)*mix(1.,.37,floorHit)*(1.-.71*furniture)*roomAO;
  interior+=bulb*fixture*(.057+lightOn*1.61);
  // A separate depth plane for fabric, with filtered slats at oblique angles.
  vec2 fabric=st+.109*ray/area;
  float foldPhase=fabric.x*area.x*36.;
  float folds=.89+.21*cos(foldPhase)*(1.-smoothstep(1.,4.,fwidth(foldPhase)));
  float sideCurtain=(1.-smoothstep(.12,.133,min(fabric.x,1.-fabric.x)+.09*(choice.y-.5)))*step(.69,choice.z);
  float shade=smoothstep(.41,.64,choice.y)*smoothstep(.012,.027,fabric.y-(.18+.73*choice.x));
  float pitch=fabric.y*area.y*174.;
  float ribs=.84+.33*cos(pitch)*(1.-smoothstep(1.3,3.7,fwidth(pitch)));
  vec3 linen=vec3(.183,.164,.132)*windowDay+bulb*lightOn*.51;
  interior=mix(interior,linen*ribs,shade*.86);
  interior=mix(interior,linen*folds,sideCurtain*.83);
  float pocket=1.-smoothstep(.01,.145,rim);
  interior*=1.-.54*pocket*edgeFade;
  // Trace the survey height field for distant buildings and treetop silhouettes.
  vec3 sight=reflect(I,normalize(face+tangent*(choice.x-.5)*.019));
  vec3 skyColour=clouds(sight);
  vec3 skyReturn=mix(vec3(.108,.126,.121)*windowDay,skyColour,smoothstep(-.08,.17,sight.y));
  vec3 reflected=skyReturn;
  float fill=0.;
  for(int j=0;j<12;j++){
   float t=float(j+1);
   vec3 test=wp+sight*(2.4+t*1.34+t*t*.52);
   vec2 land=topSample(test.xz);
   float ob=(1.-fill)*smoothstep(-.61,1.34,land.x-test.y);
   vec2 grid=(test.xz+vec2(test.y*.4,-test.y*.3))*.006;
   #if __VERSION__ >= 300
   float detail=textureLod(pattern,grid,0.).r;
   #else
   float detail=texture2D(pattern,grid).r;
   #endif
   vec3 bounce=mix(vec3(.21,.219,.213),vec3(.054,.109,.044),land.y)*windowDay;
   reflected+=ob*(bounce*(.49+1.11*detail)-skyReturn);
   fill+=ob;
   if(fill>.998)break;
  }
  float planar=paneWeight*(1.-smoothstep(.14,.53,abs(dot(panePlane,vec4(wp,1.)))));
  planar*=smoothstep(.992,.999,abs(dot(panePlane.xyz,face)));
  if(planar>.001){
   vec4 projected=paneVP*vec4(wp,1.);
   vec2 mirrorUV=.5+.5*projected.xy/max(.001,projected.w);
   vec2 bend=(choice.xy-.5)*.0024+offset*.00091;
   vec2 border=min(mirrorUV,1.-mirrorUV);
   planar*=smoothstep(.0,.043,min(border.x,border.y));
   reflected=mix(reflected,texture2D(paneImage,mirrorUV+bend).rgb,.94*planar);
  }
  vec3 coating=mix(vec3(.78,.919,.97),normalize(diffuse+.05),.28);
  float reflection=(.176+.098*choice.y+.51*fresnel)*paneTint;
  vec3 glazing=interior*(.74-.5*fresnel)+reflected*coating*reflection;
  glazing+=reflectedLight.directSpecular*.73+diffuseColor.rgb*.082*windowDay;
  glazing*=1.-.67*seal*edgeFade;
  outgoingLight=mix(outgoingLight,glazing,fit);
  #include <opaque_fragment>`)
}
