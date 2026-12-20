// Surface scale and orientation follow the pitches in model/19_fields.py.
// Keep the line work in the recorded mesh so it is also seen in reflections.
const athletics=new Set(['track','court','azure','s12Lane','s12Lane2','s12Apron','s12Navy','s12Blue','s12Peach']);
const localObjects=[];
let laneStencil;
function numberStencil(){
 if(laneStencil)return laneStencil;
 const c=document.createElement('canvas');c.width=2048;c.height=256;
 const pen=c.getContext('2d');
 pen.textAlign='center';pen.textBaseline='middle';pen.font='bold 214px Arial, sans-serif';
 pen.fillStyle='#fff';
 for(let i=0;i<8;i++)pen.fillText(i+1,128+i*256,135,145);
 laneStencil=new T.CanvasTexture(c);laneStencil.anisotropy=compactGPU?2:8;
 return laneStencil
}
function localDetail(o,reach){
 o.updateMatrixWorld(true);scene.add(o);localObjects.push({o,reach})
}
function localVisibility(){
 for(const {o,reach} of localObjects){
  const limit=(quality===0?.6:1)*reach;
  o.visible=camera.position.distanceToSquared(o.position)<limit*limit
 }
}
function sportsFinish(s,k){
 const lawn=k==='s12Lime'||k==='s12Grass';
 const seats=k.startsWith('seat');
 if(!athletics.has(k)&&!lawn&&!seats)return;
 if(seats){
  s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
   vec2 stand=mat2(.995004,-.099833,.099833,.995004)*(wp.xz-vec2(511.,-826.));
   float row=(abs(stand.x)-49.3)/.89;
   float bay=stand.y-13.*floor(stand.y/13.)-6.5;
   float seat=bay/.572;
   float detail=1.-smoothstep(.26,.97,fwidth(seat));
   float joint=1.-smoothstep(.016,.034+fwidth(seat),abs(fract(seat+.5)-.5));
   float tint=texture2D(pattern,(floor(vec2(row+.5,seat))+.5)/512.).r;
   float back=.5-.5*cos(6.283185*seat);
   if(wp.y<25. && row>-.41 && row<23.56){
    diffuseColor.rgb*=mix(.72,(.65+.24*tint)*(.7+.3*back)*(1.-.52*joint),detail);
    roughnessFactor=.45+.21*tint;
   }else{
    float stria=.5+.5*cos(6.283185*stand.y/.36);
    diffuseColor.rgb*=vec3(.78,.72,.71)*(.91+.14*stria*detail);
    roughnessFactor=.49;
   }`);
  return
 }
 const lane=k==='track'||k==='s12Lane'||k==='s12Lane2';
 if(lane){
  s.uniforms.laneInk={value:numberStencil()};
  s.fragmentShader='uniform sampler2D laneInk;\n'+s.fragmentShader
 }
 s.uniforms.pitchGrain={value:lawn?tiles.lawnDetail:tiles.concrete};
 s.uniforms.pitchRelief={value:lawn?tiles.lawnN:tiles.concreteN};
 s.uniforms.pitchWeather=weatherUniform;
 s.fragmentShader='uniform sampler2D pitchGrain,pitchRelief;uniform vec4 pitchWeather;\n'+s.fragmentShader
  .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
   vec2 pitchUV=mat2(.836,-.548,.548,.836)*wp.xz*.623;
   float pore=texture2D(pitchGrain,pitchUV).g;
   vec3 pitchN=texture2D(pitchRelief,pitchUV).rgb;
   float bleaching=texture2D(pattern,wp.xz*.00062).r;
   float scuff=texture2D(pattern,wp.xz*.0057).r;
   float mist=pitchWeather.x;
   ${lawn?`
    float pile=.5+.5*cos(1.845*(wp.z-.0104*wp.x));
    diffuseColor.rgb*=vec3(.91,1.02,.75)*(.29+.48*bleaching+.15*scuff+.068*pile+.82*pore);
    roughnessFactor=.74+.19*pitchN.b-.26*mist;
   `:`
    float resin=clamp(pore*1.81,.42,1.49);
    float fade=smoothstep(.34,.87,.67*bleaching+.33*scuff);
    diffuseColor.rgb*=vec3(.846,.895,.875)*(.38+.42*resin+.31*bleaching+.115*scuff);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.394,.348,.287),fade*.14);
    ${lane?`
     // Distance to the centre line of each straight or curved lane.
     bool west=wp.x<0.;
     vec2 pitch=west?mat2(.999946,-.0104,.0104,.999946)*(wp.xz-vec2(-227.15,-53.84)):
      mat2(.995004,-.099833,.099833,.995004)*(wp.xz-vec2(511.,-826.));
     bool small=!west && max(abs(pitch.x)-45.3,abs(pitch.y)-85.12)>.015;
     if(small)pitch=mat2(.79305,-.60916,.60916,.79305)*(wp.xz-vec2(602.,-712.));
     float radius=west?45.68:small?33.:45.3;
     float straight=west?43.28:small?32.26:39.816;
     float dist=length(vec2(pitch.x,max(abs(pitch.y)-straight,0.)));
     float lane=(radius-dist)/(west?1.187:small?.77:1.07);
     float arc=smoothstep(0.,.23,lane)*(1.-smoothstep(7.78,8.,lane));
     float wear=arc*(1.-smoothstep(.05,.468,abs(fract(lane)-.5)))*(.15+.77*scuff);
     diffuseColor.rgb*=1.-.262*wear;
     float marker=-pitch.y*sign(pitch.x)-straight*.74;
     vec2 printUV=vec2(1.-lane/8.,.5+marker*.586);
     float borderAA=min(.18,max(.001,fwidth(marker)));
     float stripe=1.-smoothstep(.031,.036+borderAA,abs(marker-1.12));
     float number=texture2D(laneInk,printUV).a;
     float paint=(stripe+number)*step(0.,lane)*step(lane,8.)*(1.-smoothstep(.088,.31,borderAA));
     diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.777,.754,.697)*(.46+.47*resin+.12*scuff),paint*.91);
    `:''}
    roughnessFactor=.46+.31*pitchN.b+.13*scuff-.367*mist;
   `}
   diffuseColor.rgb*=1.-.32*mist;`)
  .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   vec2 grainTilt=mat2(.836,.548,-.548,.836)*(pitchN.xy-.5);
   normal=normalize(normal+mat3(viewMatrix)*vec3(grainTilt.x,0.,grainTilt.y)*(.77-.52*mist));`)
}

// A lightly bowed net behind each existing open goal. Use a filtered mesh
// pattern so a distant crossbar never produces a solid white rectangle.
function goalNets(){
 const paint=new T.MeshStandardMaterial({color:0xe9e9df,side:T.DoubleSide,roughness:.88,
  transparent:true,depthWrite:false});
 paint.forceSinglePass=true;
 paint.onBeforeCompile=s=>{
  s.vertexShader='varying vec2 netUV;\n'+s.vertexShader.replace('#include <begin_vertex>',
   '#include <begin_vertex>\n netUV=uv*vec2(7.4,7.4);');
  s.fragmentShader='varying vec2 netUV;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   vec2 aa=max(vec2(.0001),fwidth(netUV));
   vec2 gap=abs(fract(netUV+.5)-.5);
   vec2 strand=(1.-smoothstep(vec2(.01),vec2(.017)+aa,gap))*min(vec2(1.),.034/aa);
   strand=mix(strand,vec2(.03),smoothstep(vec2(.27),vec2(.89),aa));
   diffuseColor.a=max(strand.x,strand.y)*(1.-smoothstep(69.,208.,length(vViewPosition)));
   #include <opaque_fragment>`)
 };
 const wire=new T.MeshStandardMaterial({color:0xbfc5bf,roughness:.52,metalness:.26});
 for(const [x,z,a,y,depth] of [[511,-826,.10,9.63,52.5],[602,-712,.655,9.84,41.5]]){
  const group=new T.Group();group.name='Football netting';group.position.set(x,y,z);group.rotation.y=-a;
  const pts=[],uv=[],indices=[];
  for(const side of [-1,1]){
   const point=(u,v,t)=>new V(u,.088+t*2.495,side*(depth+v));
   function span(u1,v1,t1,u2,v2,t2){
    const A=point(u1,v1,t1),B=point(u2,v2,t2),dir=B.clone().sub(A);
    const o=new T.Mesh(new T.CylinderGeometry(.021,.021,dir.length(),7),wire);
    o.position.copy(A).lerp(B,.5);o.quaternion.setFromUnitVectors(new V(0,1,0),dir.normalize());group.add(o)
   }
   function vertex(u,v,t,sidePanel=false){
    const p=point(u,v,t);
    p.z+=side*.192*Math.max(0,1-u*u/13.4)*Math.sin(t*Math.PI)*v;
    pts.push(...p.toArray());uv.push(sidePanel?v:u,p.y+.21*v)
   }
   for(const d of [-3.66,3.66]){
    span(d,0,0,d,1.86,0);span(d,1.86,0,d,.74,1);span(d,0,1,d,.74,1);
    const i=pts.length/3;
    vertex(d,0,0,true);vertex(d,1.86,0,true);vertex(d,.74,1,true);vertex(d,0,1,true);
    indices.push(i,i+1,i+2,i,i+2,i+3)
   }
   span(-3.66,1.86,0,3.66,1.86,0);
   for(let j=0;j<=9;j++)for(let k=0;k<=12;k++){
    const t=Math.min(1,j/8),r=pts.length/3;
    vertex(.61*(k-6),j===9?0:1.86-1.12*t,t);
    if(j&&k)indices.push(r-14,r-13,r,r,r-1,r-14)
   }
  }
  const net=new T.BufferGeometry();
  net.setAttribute('position',new T.Float32BufferAttribute(pts,3));net.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
  net.setIndex(indices);net.computeVertexNormals();
  const o=new T.Mesh(net,paint);o.receiveShadow=true;group.add(o);
  localDetail(group,depth+157)
 }
}
