// Metre-space road wear, wet reflections, directional lamp pools and glazing.
let lampField;
function makeLampField(){
 const c=document.createElement('canvas');c.width=c.height=2048;
 const ctx=c.getContext('2d');ctx.fillStyle='black';ctx.fillRect(0,0,2048,2048);
 ctx.globalCompositeOperation='lighter';
 for(const [x,y,z] of D.lamps){
  const h=clamp(y-level(x,z),2.8,6.4);
  const u=848+x,v=1328-z,r=h*2.45;
  const g=ctx.createRadialGradient(u,v,0,u,v,r);
  g.addColorStop(0,'white');g.addColorStop(.25,'#adadad');g.addColorStop(.6,'#353535');g.addColorStop(1,'black');
  ctx.fillStyle=g;ctx.fillRect(u-r,v-r,r*2,r*2)
 }
 lampField=new T.CanvasTexture(c);lampField.flipY=false;
}
function surfacePass(s,k,surface,land,glass){
 const road=surface==='road',stones=['footpath','gwalk','sidewalk'].includes(k),paving=road||stones||['stone','tread','pave','stripe','curb','edging','s12Lane','ly12Pave','kPave12','chalk'].includes(k);
 const facade=surface==='wall',pane=glass&&k!=='lake'&&k!=='solar';
 const hedge=['hedge5','hedge6','hedge','mlLeaf','mlLeaf2','mlLeaf3'].includes(k);
 if(!(paving||land||facade||pane||hedge||k==='lake'))return;
 Object.assign(s.uniforms,{weather:weatherUniform,dayVector:day10});
 s.fragmentShader='uniform vec4 weather;uniform vec3 dayVector;\n'+s.fragmentShader;
 const inject=(tag,code)=>{const marker='#include <'+tag+'>';s.fragmentShader=s.fragmentShader.replace(marker,tag==='opaque_fragment'?code+'\n'+marker:marker+'\n'+code)};
 if(road||stones){
  s.uniforms.micro={value:road?tiles.roadN:tiles.paversN};
  s.uniforms.photo={value:road?tiles.road:tiles.pavers};
  s.fragmentShader='uniform sampler2D micro,photo;\n'+s.fragmentShader;
  inject('roughnessmap_fragment',`
   vec2 worldTile=mat2(.992,.126,-.126,.992)*wp.xz*${road?'.333333':'.391'};
   vec3 albedo=texture2D(photo,worldTile).rgb;
   vec3 microData=texture2D(micro,worldTile).rgb;
   vec2 tangentNoise=microData.rg*2.-1.;
   float regionBlend=texture2D(pattern,wp.xz*.00064).r;
   ${road?`
    vec2 asphaltUV=mat2(-.6,-.8,.8,-.6)*worldTile*.81+vec2(.77,.48);
    vec3 altTex=texture2D(photo,asphaltUV).rgb;
    vec3 altN=texture2D(micro,asphaltUV).rgb;
    float regrain=smoothstep(.24,.72,regionBlend)*.76;
    tangentNoise=mix(tangentNoise,mat2(-.6,.8,-.8,-.6)*(altN.xy*2.-1.),regrain);
    albedo=mix(albedo,altTex,regrain);
    float tar=clamp(dot(albedo,vec3(.31,.56,.13))*2.84,.3,2.1);
    diffuseColor.rgb*=mix(1.,tar*tar, .67)*vec3(.87,.91,.975);
    diffuseColor.rgb*=.91+.15*smoothstep(.12,.83,regionBlend);
   `:`
    vec3 aggregate=pow(max(vec3(.01),albedo*vec3(1.61,1.65,2.045)),vec3(1.56));
    diffuseColor.rgb*=clamp(mix(vec3(1.),aggregate,.70),.26,1.68);
   `}
   float pore=smoothstep(.3,.68,microData.b);
   roughnessFactor=clamp(.39+.47*pore+.076*(regionBlend-.5),.42,.95);`);
  inject('normal_fragment_maps',`
   vec3 reliefVector=vec3(tangentNoise.x,0.,-tangentNoise.y);
   normal=normalize(normal+mat3(viewMatrix)*reliefVector*${road?'.38':'.26'}*(1.-weather.x*.62));`)
 }
 if(land){
  inject('roughnessmap_fragment',`
   float meadowNoise=texture2D(pattern,wp.xz*.00039).r;
   vec3 grassBase=vec3(.135,.216,.063)*(.61+.59*meadowNoise);
   grassBase*=clamp(turfNoise*1.85,vec3(.42),vec3(1.38));
   grassBase*=.56+.44*contact;
   diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.70,.938,.86),grassBase,${k==='hills'?'.21':'.41'});
   diffuseColor.rgb*=1.-.24*weather.x;`);
 }
 if(facade){
  inject('roughnessmap_fragment',`
   float strata=texture2D(pattern,vec2(wp.x+.7*wp.z,wp.y*.09)*.0148).r;
   roughnessFactor=.62+.245*strata-weather.x*.21;
   diffuseColor.rgb*=vec3(.975,.985,1.)*(1.-weather.x*(.105+.138*strata));`);
  if(k==='city')inject('opaque_fragment',`
   vec2 towers=vec2(wp.x+.83*wp.z,wp.y)/vec2(3.28,3.1);
   vec2 tb=abs(fract(towers)-.5);
   float windowBand=(1.-smoothstep(.27,.33,tb.x))*(1.-smoothstep(.249,.32,tb.y))*(1.-norm.y);
   outgoingLight*=1.-.635*windowBand;
   if(weather.y>0.){
    float toneCity=texture2D(pattern,(floor(towers)+.5)/512.).r;
    outgoingLight+=vec3(1.,.56,.26)*smoothstep(.65,.96,toneCity)*weather.y*windowBand;
   }`)
 }
 if(pane){
  inject('opaque_fragment',`
   vec3 axis=normalize(cross(dFdx(wp),dFdy(wp)));
   float glazing=pow(clamp(1.-abs(dot(axis,I)),0.,1.),3.);
   vec2 wallCell=vec2(wp.x*.82+wp.z,wp.y)/vec2(3.46,3.32);
   float bay=texture2D(pattern,(floor(wallCell)+.5)/512.).r;
   vec2 fr=fract(wallCell-vec2(dot(I,vec3(axis.z,0.,-axis.x)),I.y)*.116);
   float warm=smoothstep(.385,.63,bay)*weather.y;
   vec3 lampTint=mix(vec3(1.,.54,.21),vec3(.97,.84,.65),smoothstep(.58,.97,bay));
   float mullion=.47+.53*smoothstep(.012,.075,min(fr.x,1.-fr.x));
   float blind=.6+.4*smoothstep(.18,.26,fr.y+.48*(bay-.5));
   vec3 inside=lampTint*(.49+bay*.44)*warm*blind*mullion;
   vec3 worldReflection=clouds(normalize(r+vec3(0.,.035*(bay-.5),0.)))*vec3(.50,.70,.81);
   outgoingLight=outgoingLight*mix(.63,.91,glazing)+worldReflection*(.07+.17*glazing)*smoothstep(-.12,.24,r.y)+inside;`)
 }
 if(hedge){
  inject('opaque_fragment',`
   vec3 hedgeN=normalize(cross(dFdx(wp),dFdy(wp)));
   vec2 ph=abs(hedgeN.y)>.61?wp.xz:vec2(wp.x+.937*wp.z,wp.y);
   float shade=texture2D(pattern,ph*.083).r;
   float bunch=texture2D(pattern,ph*.016).r;
   outgoingLight=outgoingLight*vec3(.85,1.04,.92)*(.69+.48*shade)+vec3(.012,.025,.005)*(.25+.64*bunch)*(.37+abs(hedgeN.y));`)
 }
 if(!paving&&!land)return;
 s.uniforms.poolMap={value:lampField};s.uniforms.hfSignal=hfSignal;
 s.fragmentShader='uniform sampler2D poolMap; uniform vec4 hfSignal;\n'+s.fragmentShader;
 inject('opaque_fragment',`
  float laneLight=0.;
  if(weather.y>0.){
   laneLight=texture2D(poolMap,(vec2(848.,1328.)+wp.xz*vec2(1.,-1.))/2048.).r;
   outgoingLight+=diffuseColor.rgb*vec3(1.96,1.12,.424)*laneLight*weather.y;
  }
  vec2 delta=wp.xz-hfCarPose.xz;
  if(hfCarSun.w>.001&&weather.y>.01&&dot(delta,delta)<625.){
   vec2 lx=mat2(hfCarPose.w,hfCarSun.x,-hfCarSun.x,hfCarPose.w)*delta;
   float heightError=abs(wp.y-hfCarPose.y+lx.y*hfSignal.z-lx.x*hfSignal.w);
   float deckMask=1.-smoothstep(.42,1.15+.052*abs(lx.y),heightError);
   float rangeFront=-lx.y-1.97;
   float lampSpread=1.-smoothstep(.32,1.16,abs(abs(lx.x)-.72)/max(.01,.38+rangeFront*.31));
   float falloff=smoothstep(0.,.89,rangeFront)*(1.-smoothstep(4.,22.,rangeFront));
   outgoingLight+=vec3(.872,.92,1.)*diffuseColor.rgb*lampSpread*falloff*weather.y*deckMask*1.49;
   float stopGlow=exp(-1.52*length(vec2(abs(lx.x)-.68,lx.y-2.5)));
   outgoingLight+=vec3(.132,.006,.004)*stopGlow*weather.y*deckMask*(1.+2.25*hfSignal.x);
   float reversePool=1.-smoothstep(.27,1.26,length(vec2((abs(lx.x)-.51)*.74,(lx.y-3.32)*.46)));
   outgoingLight+=vec3(.72,.83,1.)*diffuseColor.rgb*reversePool*weather.y*deckMask*hfSignal.y;
  }`);
 if(!paving)return;
 Object.assign(s.uniforms,wetUniforms);
 s.fragmentShader='uniform sampler2D roadMirror;uniform mat4 roadProject;uniform vec4 roadPlane,roadShift,roadTurn;uniform float roadFactor;\n'+s.fragmentShader;
 if(!glass)s.fragmentShader=skyGLSL+s.fragmentShader;
 const hmap=!!(surface&&surface!=='wall'&&surface!=='roof');
 if(!hmap)topUniforms(s);
 inject('roughnessmap_fragment',`
  float wetFloor=0.,waterNoise=.5,pool=0.;
  if(weather.x>0.){
   wetFloor=weather.x*smoothstep(.52,.95,abs(normalize(cross(dFdx(wp),dFdy(wp))).y));
   if(roadFactor>=0.)waterNoise=texture2D(pattern,wp.xz*.00147).r*.62+texture2D(pattern,wp.xz*.0073).r*.26+texture2D(pattern,wp.xz*.054).r*.12;
   pool=wetFloor*smoothstep(.459,.632,waterNoise);
   roughnessFactor=mix(roughnessFactor,.36-.253*pool,wetFloor*.99);
   diffuseColor.rgb*=1.-.33*wetFloor-.21*pool;
  }`);
 inject('opaque_fragment',`
  if(wetFloor>.01&&roadFactor>=0.){
   vec3 eye=normalize(wp-cameraPosition);
   vec3 roadNormal=inverseTransformDirection(normal,viewMatrix);
   vec3 rr=reflect(eye,mix(roadNormal,vec3(0.,1.,0.),.45+.44*pool));
   vec3 air=clouds(normalize(rr))*vec3(.82,.92,.97);
   vec3 reflected=air,realWorld=vec3(0.);
   float horizonBlend=0.;
   float grazing=1.-abs(eye.y);
   if(roadFactor>.5){
    // Reproject only the cached footprint. World-space deck and headlight
    // masks continue to use the current point, including on overpasses.
    vec3 mirrorPos=wp;
    float carDist2=dot(delta,delta);
    if(roadShift.w>.5&&carDist2<70.){
     vec3 rel=wp-hfCarPose.xyz,qv=roadTurn.xyz;
     vec3 warp=roadShift.xyz+2.*cross(qv,cross(qv,rel)+roadTurn.w*rel);
     mirrorPos+=warp*(1.-smoothstep(26.,70.,carDist2));
    }
    vec4 projected=roadProject*vec4(mirrorPos,1.);
    vec2 uv=projected.xy/max(projected.w,.0001)*.5+.5;
    vec2 border=min(uv,1.-uv);
    float separation=abs(dot(roadPlane,vec4(wp,1.)));
    float farPlane=smoothstep(21.,98.,length(cameraPosition-wp));
    float keep=step(.0001,projected.w)*(1.-smoothstep(.12,1.06,separation))*smoothstep(.001,.051,min(border.x,border.y));
    vec2 ripples=texture2D(pattern,wp.xz*.031+vec2(.00023,.00057)*clock).rg-.5;
    vec2 perturb=vec2(.0034,.017)*ripples*(.76+weather.z*.34);
    realWorld=texture2D(roadMirror,clamp(uv+perturb,.001,.999),.69+.81*(1.-pool)+.44*farPlane).rgb;
    horizonBlend=keep*(1.-.76*farPlane);
   }
   // topSample uses explicit LOD. Keep sky and ripple derivatives outside
   // this varying branch, and trace only the part the planar image misses.
   if(horizonBlend<1.){
    float canopy=0.,solidHit=0.;
    for(int j=1;j<=8;j++){
     float tx=float(j)*float(j)*.72;
     vec3 sp=wp+rr*tx;
     vec2 ht=topSample(sp.xz);
     float hit=(1.-solidHit)*smoothstep(.35,1.92,ht.x-sp.y);
     canopy+=hit*ht.y;solidHit+=hit;
     if(solidHit>=1.)break;
    }
    reflected=mix(air,mix(vec3(.09,.098,.103),vec3(.032,.08,.035),canopy),solidHit);
   }
   if(roadFactor>.5)reflected=mix(reflected*vec3(.63,.72,.74),realWorld*(.82+.15*pool),horizonBlend);
   float edge=pow(max(grazing,0.),4.);
   float mirror=(.036+.165*pool+.49*edge)*wetFloor;
   mirror*=mix(.48,1.,horizonBlend)*(.75+.25*waterNoise);
   mirror*=1.-.38*(1.-smoothstep(.0,4.,length(wp.xz-hfCarPose.xz)))*step(.001,hfCarSun.w);
   outgoingLight=mix(outgoingLight,reflected,clamp(mirror,0.,.75));
   outgoingLight+=vec3(.8,.58,.28)*laneLight*pool*weather.y*.28;
  }`)
}
function enhanceBark(s){
 s.uniforms.barkTex={value:tiles.bark};s.uniforms.barkMicro={value:tiles.barkN};
 s.fragmentShader='uniform sampler2D barkTex,barkMicro;\n'+s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   vec2 barkUV=vec2(atan(treeP.z,treeP.x)*.15915494+.5,treeP.y*3.22);
   vec3 barkAlbedo=texture2D(barkTex,barkUV).rgb;
   vec3 barkN=texture2D(barkMicro,barkUV).rgb;
   diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.115,.085,.059)*pow(1.93*barkAlbedo,vec3(1.77)),.75);
   normal=normalize(normal+vec3((barkN.xy-.5)*.46,0.));`);
}


// The economy preset keeps metre-scaled photo textures and the original
// geometry. Use a diffuse terrain pass without the close-up relief layers.
const groundVariants=new Map(),groundMeshes=[];
function terrainVariant(k,base){
 if(groundVariants.has(k))return groundVariants.get(k);
 const m=new T.MeshLambertMaterial({color:base.color,side:T.DoubleSide});
 m.onBeforeCompile=s=>{
  Object.assign(s.uniforms,{ground:{value:tiles.grass},detail:{value:tiles.lawnDetail},soil:{value:soilMap},variation:{value:noise},weather:weatherUniform});
  s.vertexShader='varying vec3 groundPos;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n groundPos=position;');
  s.fragmentShader='varying vec3 groundPos;uniform sampler2D ground,detail,soil,variation;uniform vec4 weather;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
   vec2 point=groundPos.xz;
   float wide=texture2D(variation,point*.00064).r;
   float wear=texture2D(variation,point*.0095).r;
   vec3 tint=texture2D(ground,point*.034).rgb;
   vec3 meadow=texture2D(detail,point*.207).rgb;
   float shade=texture2D(soil,(point+vec2(1000.,1400.))/2400.).r;
   vec3 field=mix(diffuseColor.rgb*vec3(.61,.84,.71),vec3(.117,.185,.051),.34);
   field*=mix(vec3(1.),tint*1.5,.54)*mix(vec3(1.),meadow*1.99,.53);
   field*=mix(vec3(.7,.86,.7),vec3(1.24,1.07,.87),wide)*(.74+.48*wear);
   diffuseColor.rgb=field*(.26+.74*shade)*(1.-.24*weather.x);`)
 };
 groundVariants.set(k,m);return m
}
function setGroundQuality(low){
 for(const {mesh,k,base} of groundMeshes)mesh.material=low?terrainVariant(k,base):base
}
