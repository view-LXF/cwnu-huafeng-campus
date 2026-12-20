// All coordinates are fractions of tree height. Each spray starts at a fork.
// The three broadleaf scans and one conifer spray share a single alpha atlas.
function sprigUV(out,index,u,v){
 out.push(((index&1)+u)*.5,((index<2?1:0)+v)*.5)
}
function crownGeometry(kind){
 const pine=kind===1,shrub=kind===4,random=seeded(7397+kind*47);
 const p=[],uv=[],normal=[],wood=[],barkNormals=[],tips=[];
 function branch(a,b,r0,r1,sides){
  const axis=b.clone().sub(a).normalize(),u=axis.clone().cross(new V(0,0,1)).normalize(),v=axis.clone().cross(u);
  function edge(o,r,i){
   const angle=i*2*Math.PI/sides;
   const n=u.clone().multiplyScalar(Math.cos(angle)).addScaledVector(v,Math.sin(angle));
   wood.push(...o.clone().addScaledVector(n,r).toArray());barkNormals.push(...n.toArray())
  }
  for(let i=0;i<sides;i++){
   edge(a,r0,i);edge(a,r0,i+1);edge(b,r1,i);
   edge(b,r1,i);edge(a,r0,i+1);edge(b,r1,i+1)
  }
 }
 // Retain a low-cost stem at distance. Up close, share the exact rings
 // through the flared foot and taper into the crown.
 branch(new V(0,-.07,0),new V(0,pine?.96:.78,0),.017,.005,7);
 const pole=wood.splice(0),poleNormals=barkNormals.splice(0);
 const profile=[[-.065,.026],[.009,.0204],[.041,.0168],[.095,.0157],[.216,.0143],
  [.344,.0124],[.475,.0101],[.603,.0079],[.715,.0059],[pine?.96:.803,.0025]];
 function trunk(j,i){
  const [y,r]=profile[j],a=i*Math.PI/6;
  const n=new V(Math.cos(a),j<3?.19:.02,-Math.sin(a)).normalize();
  const radius=r*(1.+(.048+.092*(j<3))*Math.cos(5*a+y*6.)+.035*Math.sin(3*a+y*41.));
  wood.push(n.x*radius,y,n.z*radius);barkNormals.push(...n.toArray())
 }
 for(let j=0;j<profile.length-1;j++)for(let i=0;i<12;i++){
  trunk(j,i);trunk(j,i+1);trunk(j+1,i);
  trunk(j+1,i);trunk(j,i+1);trunk(j+1,i+1)
 }
 const arms=pine?18:15;
 for(let i=0;i<arms;i++){
  const t=i/(arms-1),theta=i*2.39996+kind+random()*.3;
  const base=new V(0,(pine?.22:shrub?.055:.207)+t*(pine?.62:.46)+random()*.031,0);
  const spread=pine?.19-.139*t:(.153+.053*Math.sin(t*Math.PI*1.19))*(.78+random()*.37);
  const axis=new V(Math.cos(theta),0,Math.sin(theta));
  const joint=base.clone().addScaledVector(axis,spread*.46);
  const cross=new V(-axis.z,0,axis.x);
  joint.addScaledVector(cross,(random()-.5)*.06);
  joint.y+=pine?.02:.044+random()*.076;
  const end=joint.clone().addScaledVector(axis,spread*.31);
  end.addScaledVector(cross,(random()-.5)*.069);
  end.y+=pine?.008:.023+.064*random();
  const elbow=base.clone().lerp(joint,.47).addScaledVector(cross,.023*(random()-.5));
  elbow.y-=random()*.016;
  const radius=pine?.005:.0085-.0039*t;
  branch(base,elbow,radius,.77*radius,5);
  branch(elbow,joint,.79*radius,.0039,5);
  branch(joint,end,.004,.0028,4);
  for(let j=0;j<4;j++){
   const angle=theta+(j-1.5)*.71+(random()-.5)*.52;
   const dir=new V(Math.cos(angle),0,Math.sin(angle));
   const start=j===1?joint:end;
   const root=start.clone().addScaledVector(dir,spread*(.12+.22*random()));
   root.y+=.012+random()*(pine?.025:.049);
   branch(start,root,.0032,.00095,3);
   const length=(pine?.2-.082*t:.215+.068*random())*(.86+random()*.32);
   const lift=pine?-.21+.67*random():.08+.86*random()+t*.35;
   tips.push({root,dir,length,lift})
  }
 }
 // Interleave branches at all heights so distance thinning preserves the outline.
 for(let j=0;j<tips.length;j++){
  const {root,dir,length,lift}=tips[(j*29)%tips.length];
  const across=new V(-dir.z,0,dir.x);
  const up=new V(0,1,0);
  const stem=dir.clone().multiplyScalar(Math.cos(lift)).addScaledVector(up,Math.sin(lift));
  across.applyAxisAngle(stem,(random()-.5)*2.84);
  const outward=stem.clone().cross(across);
  const width=length*(pine?.44:.42+random()*.19);
  const sprig=pine?3:Math.floor(random()*3);
  for(const [x,y] of [[-1,0],[1,0],[0,.5],[1,0],[1,1],[0,.5],[1,1],[-1,1],[0,.5],[-1,1],[-1,0],[0,.5]]){
   const tip=root.clone().addScaledVector(stem,length*y).addScaledVector(across,width*x);
   tip.addScaledVector(outward,.14*length*(1-x*x));
   tip.y-=y*y*length*.17;
   const n=new V(tip.x,.055+(tip.y-.49)*.82,tip.z).normalize();
   n.addScaledVector(across,.39*x).addScaledVector(stem,.37*(y-.3)).normalize();
   p.push(...tip.toArray());normal.push(...n.toArray());sprigUV(uv,sprig,.5+.5*x,y)
  }
 }
 const geometry=(xyz,normals)=>new T.BufferGeometry()
  .setAttribute('position',new T.Float32BufferAttribute(xyz,3))
  .setAttribute('normal',new T.Float32BufferAttribute(normals,3));
 const trunkMesh=geometry(wood,barkNormals);
 trunkMesh.userData.pole=geometry(pole,poleNormals);
 return [geometry(p,normal).setAttribute('uv',new T.Float32BufferAttribute(uv,2)),trunkMesh]
}
// Use the same bend on woody and leafy parts so branch tips stay attached.
const treeBend=`
 float phase=dot(instanceMatrix[3].xz,vec2(.668,.0971));
 float edge=smoothstep(.05,.29,length(position.xz));
 float height=smoothstep(.12,.95,position.y);
 float wave=sin(1.48*clock+phase+position.x*6.+position.y);
 float breeze=sin(2.72*clock+phase+position.z*18.+position.x*9.);
 float root=smoothstep(-.012,.23,position.y);
 transformed.xz*=.975+.084*sin(phase*2.91)+.138*edge*sin(phase*.73+position.y*13.+position.z*5.);
 transformed.y+=edge*(.036*cos(phase*2.+position.x*14.)+.045*sin(phase+position.z*9.));
 transformed.x+=.086*height*sin(phase)+.011*height*wave+.003*edge*breeze;
 transformed.z+=.072*height*cos(phase*1.61)+.006*height*wave;
 transformed.xz+=root*vec2(.012*sin(phase+position.y*15.),.012*sin(phase*.84+position.y*11.));`;
// Depth passes use the same wind phase and stem curvature as the visible
// mesh. Only two materials are needed across all species and LODs.
const treeDepthMaterials=[];
function treeDepth(leaves){
 const k=leaves?1:0;
 if(treeDepthMaterials[k])return treeDepthMaterials[k];
 const m=new T.MeshDepthMaterial({depthPacking:T.RGBADepthPacking,side:T.DoubleSide,
  map:leaves?tiles.sprigs:null,alphaTest:leaves?.36:0});
 m.onBeforeCompile=s=>{
  s.uniforms.clock=clock;
  s.vertexShader='uniform float clock;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+treeBend)
 };
 return treeDepthMaterials[k]=m
}
function canopyPaint(kind){
 const m=new T.MeshLambertMaterial({map:tiles.sprigs,side:T.DoubleSide,alphaTest:.36});
 const hues=[0xaab6b2,0x759887,0xb4b697,0xffffff,0xffffff];
 m.color.setHex(hues[kind]);
 m.onBeforeCompile=s=>{
  receiveCampusShadow(s);
  Object.assign(s.uniforms,{clock,backLight:day10,sunPower:power10,species:{value:kind}});
  s.vertexShader='uniform float clock;varying vec2 growing;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   ${treeBend}
   growing=vec2(height,edge);
  `);
  s.fragmentShader='varying vec2 growing;uniform vec3 backLight;uniform float sunPower,species;\n'+s.fragmentShader
   .replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal*=faceDirection;')
   .replace('#include <alphatest_fragment>',`
    // Restore brightness lost when a mip averages transparent texels.
    float span=length(vViewPosition);
    float threshold=mix(.46,.30,smoothstep(12.,137.,span));
    float coverage=diffuseColor.a;
    if(coverage<threshold)discard;
    diffuseColor.rgb/=max(.48,coverage);
    float value=dot(diffuseColor.rgb,vec3(.25,.65,.10));
    if(species>3.5)diffuseColor.rgb=value*vec3(1.72,.495,.66);
    else if(species>2.5)diffuseColor.rgb=value*vec3(1.54,.66,.21);
    else diffuseColor.rgb=mix(diffuseColor.rgb,vec3(value),.14);
    float openSky=.54*growing.x+.46*growing.y;
    diffuseColor.rgb*=mix(vec3(.34,.44,.52),vec3(1.09,1.03,.96),openSky);
    diffuseColor.rgb*=.84+.22*smoothstep(.35,.89,coverage);
   `)
   .replace('#include <opaque_fragment>',`
    vec3 sight=normalize((vec4(-vViewPosition,0.)*viewMatrix).xyz);
    float trans=pow(max(0.,dot(sight,backLight)),3.);
    outgoingLight+=diffuseColor.rgb*vec3(.99,.81,.31)*sunPower*(.055+trans*.88)*openSky;
    #include <opaque_fragment>`)
 };
 return m
}
