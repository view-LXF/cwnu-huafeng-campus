// The campus depth maps are intentionally cached while the camera stays
// still. Moving people need their own depth pass or their shadows linger
// after they leave. The proxy meshes share the live instance matrices.
const walkingLight=(()=>{
 const stage=new T.Scene(),cam=new T.OrthographicCamera(-21,21,21,-21,1,145);
 const depth=new T.MeshBasicMaterial({colorWrite:false,side:T.DoubleSide});
 const target=new T.WebGLRenderTarget(1024,1024,{depthTexture:new T.DepthTexture(1024,1024,T.UnsignedIntType)});
 const objects=[],focus=new V();
 const uniforms={footMap:{value:null},footVP:{value:new T.Matrix4()},footFocus:{value:new T.Vector4()}};
 let nearest=Infinity;
 function attach(source){
  const proxy=new T.InstancedMesh(source.geometry,depth,1);
  proxy.instanceMatrix=source.instanceMatrix;proxy.frustumCulled=false;
  objects.push({source,proxy});stage.add(proxy)
 }
 function draw(){
  const extent=quality===2?24:18;
  uniforms.footFocus.value.w=0;
  if(!quality||nearest>(extent+3)**2||tod===3||!renderer.capabilities.isWebGL2)return;
  for(const {source,proxy} of objects){
   proxy.visible=source.visible&&source.count>0;
   proxy.count=source.count
  }
  const size=quality===2?1536:1024;
  if(target.width!==size)target.setSize(size,size);
  if(cam.right!==extent){
   Object.assign(cam,{left:-extent,right:extent,bottom:-extent,top:extent});cam.updateProjectionMatrix()
  }
  focus.copy(camera.position);
  cam.position.copy(focus).addScaledVector(day10.value,73);cam.lookAt(focus);cam.updateMatrixWorld();
  uniforms.footVP.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
  uniforms.footFocus.value.set(focus.x,focus.y,focus.z,extent);
  const restore=renderer.getRenderTarget();
  try{
   renderer.setRenderTarget(target);renderer.render(stage,cam);
   uniforms.footMap.value=target.depthTexture
  }finally{renderer.setRenderTarget(restore)}
 }
 function receive(s){
  Object.assign(s.uniforms,uniforms);
  s.fragmentShader='uniform highp sampler2D footMap;uniform mat4 footVP;uniform vec4 footFocus;\n'+s.fragmentShader
   .replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
    #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS == 2
     if(footFocus.w>0.){
      vec3 feet=wp-footFocus.xyz;
      float fade=1.-smoothstep(.63,1.,dot(feet,feet)/(footFocus.w*footFocus.w));
      if(fade>0.){
       vec3 texel=(footVP*vec4(wp,1.)).xyz*.5+.5;
       vec2 size=vec2(textureSize(footMap,0));
       vec2 px=texel.xy*size-.5,uv=(floor(px)+.5)/size,f=fract(px);
       vec4 z=vec4(texture2D(footMap,uv).x,texture2D(footMap,uv+vec2(1.,0.)/size).x,
                   texture2D(footMap,uv+vec2(0.,1.)/size).x,texture2D(footMap,uv+1./size).x);
       vec4 hits=step(z,vec4(texel.z-.000135));
       float shadow=mix(mix(hits.x,hits.y,f.x),mix(hits.z,hits.w,f.x),f.y);
       float pass=1.-.94*fade*shadow;
       reflectedLight.directDiffuse*=pass;
       reflectedLight.directSpecular*=pass;
      }
     }
    #endif`)
 }
 return {attach,draw,receive,begin(){nearest=Infinity},observe(d){nearest=Math.min(nearest,d)}}
})();
// Local decimetre-derived face and hand parts from MakeHuman's CC0 hm08
// base. Only the exposed head, neck and hands are packed, at 0.1 mm units.
// +X faces along the walk, +Y is up, and +Z is the right side of the body.
function walkingDetails(){
 const [head,hand]=embeddedJSON("pedestrian");
 function geometry([raw,indices],mirror=false){
  const g=new T.BufferGeometry(),p=new Float32Array(raw.length),tri=new Uint16Array(indices);
  for(let i=0;i<p.length;i++)p[i]=raw[i]*(mirror&&i%3===2?-.0001:.0001);
  if(mirror)for(let i=0;i<tri.length;i+=3){const v=tri[i];tri[i]=tri[i+1];tri[i+1]=v}
  g.setAttribute('position',new T.BufferAttribute(p,3));g.setIndex(new T.BufferAttribute(tri,1));g.computeVertexNormals();
  return g
 }
 const face=geometry(head),left=geometry(hand),right=geometry(hand,true);
 const skin=new T.MeshStandardMaterial({roughness:.67});
 skin.onBeforeCompile=s=>{
  receiveCampusShadow(s);
  s.vertexShader='varying vec3 feature;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nfeature=position*1000.;');
  s.fragmentShader='varying vec3 feature;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    vec3 p=feature;
    float front=smoothstep(41.,73.,p.x);
    float u=abs(p.z);
    vec2 cheekbone=vec2(u-41.,p.y+22.);
    float cheek=exp(-.0025*dot(cheekbone,cheekbone));
    diffuseColor.rgb*=mix(vec3(1.),vec3(1.04,.82,.84),front*cheek);
    float lipWidth=1.-smoothstep(14.,24.,u);
    float lips=lipWidth*(1.-smoothstep(5.,9.,abs(p.y+68.-.002*u*u)))*smoothstep(84.,91.,p.x);
    diffuseColor.rgb*=mix(vec3(1.),vec3(.76,.41,.47),lips);
    diffuseColor.rgb*=1.-.44*lips*(1.-smoothstep(.4,1.8,abs(p.y+69.)));
    float socket=length(vec2((u-30.7)*.45,p.y-.4));
    diffuseColor.rgb*=1.-front*.42*(1.-smoothstep(2.,11.,socket));
    float browY=17.4-.018*(u-35.)*(u-35.);
    float brow=smoothstep(10.,18.,u)*(1.-smoothstep(43.,56.,u));
    float aa=max(1.,fwidth(p.y));
    diffuseColor.rgb*=1.-.9*front*brow*(1.-smoothstep(1.8,3.1+aa,abs(p.y-browY)));
    diffuseColor.rgb*=.6+.4*smoothstep(-119.,-82.,p.y);
    float roots=smoothstep(22.+51.*front,37.+51.*front,p.y);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.019,.012,.009),roots);
   `).replace('#include <opaque_fragment>',`
    outgoingLight+=diffuseColor.rgb*vec3(.063,.027,.017)*(1.-smoothstep(.25,.76,dot(normal,normalize(vViewPosition))));
    #include <opaque_fragment>`)
 };
 const eyes=new T.SphereGeometry(.01495,20,14);
 const eyeMat=new T.MeshStandardMaterial({color:0xd7c8b9,roughness:.23});
 eyeMat.onBeforeCompile=s=>{
  s.vertexShader='varying vec3 cornea;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\ncornea=position*1000.;');
  s.fragmentShader='varying vec3 cornea;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float r=length(cornea.yz-vec2(.6,0.));
   float spot=length(cornea.yz-vec2(2.,-1.5));
   vec3 iris=mix(vec3(.004),vec3(.083,.041,.018),smoothstep(1.9,3.4,r))*(1.-.55*smoothstep(4.5,5.4,r));
   diffuseColor.rgb=mix(iris,diffuseColor.rgb,smoothstep(5.6,6.1,r))*.68;
   diffuseColor.rgb+=vec3(1.1)*(1.-smoothstep(.25,1.,spot));`)
 };
 const hairMat=new T.MeshStandardMaterial({roughness:.57,side:T.DoubleSide});
 hairMat.onBeforeCompile=s=>{
  s.uniforms.fibres={value:noise};
  s.vertexShader='varying vec3 lock;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nlock=position;');
  s.fragmentShader='varying vec3 lock;uniform sampler2D fibres;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float strand=texture2D(fibres,vec2(lock.z+lock.x*.55+.68*lock.y*lock.y,lock.y)*vec2(2.11,.17)).r;
   float part=atan(lock.z+.005,lock.x+.009)+lock.y*3.97;
   float fibres2=texture2D(fibres,vec2(part*.123,lock.y*.24)).r;
   diffuseColor.rgb*=(.28+1.32*strand)*(.18+1.84*fibres2);`)
 };
 function cut(long){
  const p=[],idx=[],n=54,m=16,random=seeded(long?513:712);
  function strand(t,u,extend,thickness){
   const front=Math.cos(t),side=Math.sin(t);
   const fringe=.24*Math.cos(t*3+.8)+.093*Math.sin(9*t+2.);
   const back=Math.max(0,-front);
   const start=(long?.56:.422)*Math.max(0,front)-.68*back-.086+fringe*.41-extend;
   const lat=start+(Math.PI/2-start)*u;
   const length=long?.038*back*(1.-u)**3:0;
   const r=Math.cos(lat)*(.998+thickness+.025*Math.sin(6*t+4*u)+.029*Math.cos(8*t-3*u));
   p.push(-.004+.111*r*front-.01*u-length,.015+(.126+.066*thickness)*Math.sin(lat)-length,.091*r*side+.009*u);
  }
  for(let j=0;j<=m;j++)for(let i=0;i<n;i++){
   strand(i*2*Math.PI/n,j/m,0,0);
   if(j<m){
    const a=j*n+i,b=j*n+(i+1)%n;
    idx.push(a,a+n,b,b,a+n,b+n)
   }
  }
  for(let i=0;i<95;i++){
   const t=i*2*Math.PI/95,part=Math.cos(t),width=.036+random()*.045;
   const streak=.046+random()*.148+.22*Math.exp(-42*(part-.27)**2);
   const sweep=.067+.25*random();
   for(let j=0;j<=6;j++){
    const u=j/6,v=t+sweep*u,thick=.044+.071*Math.sin(u*Math.PI);
    const a=p.length/3,w=width*Math.sin(.04+2.75*u)**.66;
    for(const side of [-1,0,1])strand(v+w*side,.71*u,streak*(1-u),thick-.054*Math.abs(side));
    if(j)for(let q=a;q<a+2;q++)idx.push(q-3,q,q-2,q-2,q,q+1)
   }
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(idx);g.computeVertexNormals();
  return g
 }
 const hairstyles=[cut(false),cut(true)];
 const cotton=new T.MeshStandardMaterial({roughness:.93,side:T.DoubleSide});
 cotton.onBeforeCompile=s=>{
  receiveCampusShadow(s);
  s.uniforms.fabricMap={value:noise};
  s.vertexShader='varying vec3 drape;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   drape=position*vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz));`);
  s.fragmentShader='varying vec3 drape;uniform sampler2D fabricMap;\n'+s.fragmentShader
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
    vec2 uvCloth=vec2(drape.z+drape.x*.76,drape.y);
    float weave=texture2D(fabricMap,uvCloth*.79).r;
    float band=sin(uvCloth.y*111.+2.8*sin(uvCloth.x*21.)+uvCloth.x*15.);
    float weight=exp(-abs(uvCloth.y-.045)*16.)+.64*exp(-abs(uvCloth.y+.145)*77.);
    diffuseColor.rgb*=.89+.19*weave+.08*weight*band;
    vec3 down=mat3(viewMatrix)*vec3(0.,1.,0.);
    normal=normalize(normal+down*(band*weight*.175+.22*(weave-.5)));`)
 };
 const {trainer,leather}=sneaker();
 return {face,left,right,eyes,skin,eyeMat,hairMat,hairstyles,cotton,trainer,leather,straps:bagStraps()}
}
function bagStraps(){
 const xyz=[],indices=[];
 for(const side of [-1,1]){
  const path=new T.CatmullRomCurve3([[-.161,.425,.097],[-.106,.472,.104],[-.043,.506,.116],
   [.012,.506,.127],[.064,.487,.126],[.111,.438,.116],[.128,.371,.103],
   [.124,.299,.104],[.108,.237,.122],[.065,.192,.164],[.009,.171,.179],
   [-.074,.161,.157],[-.159,.161,.119]].map(([x,y,z])=>new V(x,y,side*z)));
  for(let j=0;j<=32;j++){
   const t=j/32,p=path.getPoint(t),tangent=path.getTangent(t);
   const normal=new V(tangent.y,-tangent.x,0).normalize();
   const across=normal.clone().cross(tangent),start=xyz.length/3;
   const width=t>.7?.014:.026;
   for(let k=0;k<8;k++){
    const a=k*Math.PI*.25;
    const point=p.clone().addScaledVector(normal,Math.sin(a)*.009).addScaledVector(across,Math.cos(a)*width);
    xyz.push(...point.toArray());
    if(j){
     const b=start+k,c=start+(k+1)%8;
     indices.push(b-8,b,c-8,c-8,b,c)
    }
   }
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(xyz,3));
 g.setIndex(indices);g.computeVertexNormals();return g
}
// Cross sections from heel to toe. Keep the sole, heel cup, eyelets and
// laces in one animated batch with rigid ankle motion.
function sneaker(){
 const p=[],indices=[];
 const profile=[[-.131,.021,.031,-.039],[-.123,.042,.057,-.05],[-.109,.048,.066,-.052],
  [-.086,.05,.068,-.052],[-.051,.049,.071,-.051],[-.024,.046,.064,-.048],
  [.004,.046,.044,-.05],[.042,.055,.021,-.052],[.076,.055,.013,-.05],
  [.109,.046,.009,-.043],[.13,.027,-.002,-.035],[.135,.005,-.014,-.023]];
 const section=[[0,0],[-.76,0],[-.97,.027],[-1,.16],[-.96,.21],[-.91,.26],[-.91,.48],
  [-.82,.76],[-.51,.955],[0,1],[.51,.955],[.82,.76],[.91,.48],[.91,.26],[.96,.21],
  [1,.16],[.97,.027],[.76,0]];
 const n=section.length;
 for(let j=0;j<profile.length;j++){
  const [x,r,top,bottom]=profile[j];
  for(let i=0;i<n;i++){
   const [z,t]=section[i];p.push(x,bottom+(top-bottom)*t,z*r);
   if(!j)continue;
   const a=(j-1)*n+i,b=(j-1)*n+(i+1)%n;
   indices.push(a,b,a+n,b,b+n,a+n)
  }
 }
 const tail=n*(profile.length-1);
 for(let j=1;j<n-1;j++)indices.push(0,j+1,j,tail,tail+j,tail+j+1);
 const trainer=new T.BufferGeometry();
 trainer.setAttribute('position',new T.Float32BufferAttribute(p,3));trainer.setIndex(indices);trainer.computeVertexNormals();
 const leather=new T.MeshStandardMaterial({roughness:.74});
 leather.onBeforeCompile=s=>{
  s.vertexShader='varying vec3 toe;\n'+s.vertexShader.replace('#include <begin_vertex>',
   '#include <begin_vertex>\n toe=position*1000.;');
  s.fragmentShader='varying vec3 toe;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   float sole=toe.y-12.*smoothstep(76.,135.,toe.x);
   float side=abs(toe.z);
   float soleBand=1.-smoothstep(-32.,-29.,sole);
   float facing=1.-smoothstep(15.,33.,side);
   float support=1.-smoothstep(12.,17.,abs(toe.x+toe.y*.57+45.));
   float edge=1.-smoothstep(3.,5.,abs(toe.y-.225*toe.x-12.));
   vec3 upper=diffuseColor.rgb*(1.-.54*(support+.46*edge)*(1.-facing));
   vec2 laces=abs(fract((toe.xx+toe.z*vec2(.24,-.24))/17.)-.5);
   float threads=1.-smoothstep(.074,.16,min(laces.x,laces.y));
   float tongue=facing*smoothstep(-46.,-32.,toe.x)*(1.-smoothstep(29.,48.,toe.x))*smoothstep(9.,20.,toe.y);
   upper=mix(upper,vec3(.029),.48*tongue);
   upper=mix(upper,vec3(.676,.657,.60),threads*tongue);
   diffuseColor.rgb=mix(upper,vec3(.61,.597,.551)*(.18+.82*smoothstep(-46.,-43.,sole)),soleBand);`)
 };
 return {trainer,leather}
}
