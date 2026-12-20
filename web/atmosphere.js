// The captured hemispheres use sqrt(L / (1 + L)). Each azimuth points to
// the brightest sample, so reflections and directional shadows agree.
const weatherUniform={value:new T.Vector4()},atmosphereClock={value:0};
// The local map follows the player. A zero-radiance light supplies a second
// depth map over both campuses, refreshed only when the sun changes.
let campusSun;
function setupCampusSun(){
 campusSun=new T.DirectionalLight(0xffffff,0);
 campusSun.castShadow=true;
 campusSun.target.position.set(205,20,-300);
 const s=campusSun.shadow;
 s.autoUpdate=false;s.normalBias=.32;s.bias=-.000082;
 const span=925;
 Object.assign(s.camera,{left:-span,right:span,top:span,bottom:-span,near:1,far:3200});
 s.camera.updateProjectionMatrix();
 scene.add(campusSun,campusSun.target)
}
function setCampusShadowSize(){
 const s=campusSun.shadow;
 campusSun.visible=quality>0;
 const edge=Math.min(renderer.capabilities.maxTextureSize,quality===2?4096:3072);
 if(!campusSun.visible||s.mapSize.x!==edge){
  s.map?.dispose();s.map=null;s.mapSize.set(edge,edge)
 }
 s.needsUpdate=true
}
function receiveCampusShadow(s){
 s.fragmentShader=s.fragmentShader.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
  #if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS == 2
   vec2 localUV=abs(vDirectionalShadowCoord[0].xy-.5);
   float farWeight=smoothstep(.435,.498,max(localUV.x,localUV.y));
   if(farWeight>0.){
    DirectionalLightShadow ds=directionalLightShadows[1];
    float visibility=getShadow(directionalShadowMap[1],ds.shadowMapSize,ds.shadowBias,ds.shadowRadius,vDirectionalShadowCoord[1]);
    float attenuation=mix(1.,visibility,.87*farWeight);
    reflectedLight.directDiffuse*=attenuation;
    reflectedLight.directSpecular*=attenuation;
   }
  #endif`)
}
const moods=[
 ['夕照',0x5e8ac3,0xffd0a4,0xffbd73,5.55,1.47,[-.88,.1016,.475],.00119,'sunset',.638916,[1.05,.895,.81],1.09],
 ['晴昼',0x417cbb,0xbdd6e7,0xfff0d6,3.78,1.56,[.672,1.107,.740],.00114,'day',.59497,[1.38,1.48,1.61],.955],
 ['蓝调',0x192c62,0x7b87a7,0xff9869,.44,.98,[-.84,.285,-.54],.00143,'evening',.60376,[.068,.103,.206],1.26],
 ['微雨',0x577693,0x97b3bf,0xe4f5ff,.52,2.48,[.3,1.865,.954],.00212,'rainSky',.25488,[.76,.95,1.06],1.02],
 ['雨后',0x456fad,0xe4d4c3,0xffc589,4.85,1.84,[.848,.1016,.53],.00137,'sunset',.638916,[.89,.94,1.08],1.23]
];
function light(i){
 tod=(i+moods.length)%moods.length;
 const [label,z,h,c,b,e,dir,density,key,az,tint,exposure]=moods[tod],u=sky.material.uniforms;
 const night=tod===2,rain=tod===3,wet=rain||tod===4;
 day10.value.fromArray(dir).normalize();power10.value=[.76,1,.195,.58,.79][tod];
 skyTex.value=tiles[key];skyTurn.value=az-Math.atan2(dir[2],dir[0])/(2*Math.PI);
 skyTint.value.fromArray(tint);
 weatherUniform.value.set(wet?(rain?1:.86):0,night?1:rain?.22:tod===1?0:.19,rain?1:0,tod===0||tod===4?1:0);
 $('time').textContent=label;
 u.zen.value.setHex(z);u.hz.value.setHex(h);u.light.value.copy(day10.value);
 scene.fog.color.setHex(h);scene.fog.density=density;
 hemi.groundColor.setHex([0x957055,0xb09d82,0x5c5871,0x878473,0x948570][tod]);
 hemi.intensity=e;hemi.color.setHex([0xffebdd,0xd2e7ff,0x97b5ff,0xd8e5f6,0xffebdf][tod]);
 sun.color.setHex(c);sun.intensity=b;
 campusSun.position.copy(campusSun.target.position).addScaledVector(day10.value,1500);
 campusSun.shadow.needsUpdate=true;
 renderer.toneMappingExposure=exposure;
 if(mat.yxLamp8)mat.yxLamp8.emissiveIntensity=night?3.8:tod===1?.12:1.28;
 for(let k of ['glass','dark','skyglass','glow','sun','distant']){
  if(!mat[k])continue;
  mat[k].emissive.set(night?0xffb465:D.palette[k]);
  mat[k].emissiveIntensity=night?({glow:5.2,glass:.032,sun:1.45,skyglass:.029,distant:.055,dark:.016}[k]):k==='glow'?(tod===1?.018:1.4):.078
 }
 if(typeof updateWeather==='function')updateWeather();
 if(typeof syncHUD==='function')syncHUD();
 lastShadow.x=1e6;
}
function skyDome(){
 const uniforms={...skyUniforms,zen:{value:new T.Color()},hz:{value:new T.Color()},light:{value:new V()},weather:weatherUniform};
 const m=new T.ShaderMaterial({uniforms,side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:skyGLSL+`
 varying vec3 v;uniform vec3 zen,hz,light;uniform vec4 weather;
 void main(){
  vec3 d=normalize(v);float f=clamp(dot(d,light),0.,1.);
  vec3 c=clouds(d);
  float a=smoothstep(-.08,.118,d.y);
  c=mix(hz*.83,c,a);
  vec3 disk=mix(vec3(1.,.925,.82),vec3(1.,.62,.29),weather.w);
  c+=disk*(1.-weather.z)*(1.-weather.y)*(pow(f,23.)*.088+pow(f,1700.)*.643+smoothstep(.999979,.999994,f)*9.);
  gl_FragColor=vec4(c,1.);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
 }`});
 sky=new T.Mesh(new T.SphereGeometry(5400,48,28),m);sky.renderOrder=3;sky.frustumCulled=false;scene.add(sky)
}
const sourceKeys=new Map();
// Cache by the actual shader pair. Per-building paint and samplers remain
// independent uniforms. Equivalent materials share one compiled GL program.
function programKey(m){
 const shader={uniforms:{},vertexShader:T.ShaderLib.standard.vertexShader,fragmentShader:T.ShaderLib.standard.fragmentShader};
 m.onBeforeCompile(shader);
 const pair=shader.vertexShader+'\n'+shader.fragmentShader;
 if(!sourceKeys.has(pair))sourceKeys.set(pair,'huafeng-'+sourceKeys.size);
 const id=sourceKeys.get(pair);m.customProgramCacheKey=()=>id;
}
function decodeB64(text){
 if(Uint8Array.fromBase64)return Uint8Array.fromBase64(text);
 const raw=atob(text),a=new Uint8Array(raw.length);
 for(let i=0;i<a.length;i++)a[i]=raw.charCodeAt(i);
 return a
}
