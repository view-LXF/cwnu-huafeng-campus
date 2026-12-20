// Reconstruct thin geometry in display space. Only the final view is jittered.
// Offscreen mirrors, the sun and the map keep the unmodified camera.
let stability=null;
function createStability(film){
 const gl=renderer.getContext(),lean=!film,desktop=!compactGPU;
 const sceneTarget=film?.target||new T.WebGLRenderTarget(1,1,{
  type:gl.getExtension('EXT_color_buffer_float')?T.HalfFloatType:T.UnsignedByteType,
  depthTexture:new T.DepthTexture(1,1,T.UnsignedIntType)
 });
 if(lean&&desktop){
  const fmt=sceneTarget.texture.type===T.HalfFloatType?gl.RGBA16F:gl.RGBA8;
  const counts=gl.getInternalformatParameter(gl.RENDERBUFFER,fmt,gl.SAMPLES);
  sceneTarget.samples=Math.max(0,...Array.from(counts||[]).filter(n=>n<=4))
 }
 function buffer(){return new T.WebGLRenderTarget(1,1,{depthBuffer:false})}
 const current=lean?sceneTarget:buffer();
 let history=buffer(),next=buffer();
 const sc=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,0,1);
 const tri=new T.BufferGeometry().setAttribute('position',new T.Float32BufferAttribute([-1,-1,0,3,-1,0,-1,3,0],3));
 const quad=new T.Mesh(tri,null);quad.frustumCulled=false;sc.add(quad);
 const vertexShader=`varying vec2 coord;void main(){
   coord=.5+.5*position.xy;gl_Position=vec4(position.xy,0.,1.);
 }`;
 const px={value:new T.Vector2()},raster={value:new T.Vector2()},shift={value:new T.Vector2()};
 const transform={value:new T.Matrix4()},previous=new T.Matrix4(),vp=new T.Matrix4();
 const u={
  now:{value:current.texture},dep:{value:sceneTarget.depthTexture},prior:{value:null},
  state:{value:new T.Vector4()},mapping:transform,px,raster,shift,up:{value:false},exposure:{value:1}
 };
 function pass(uniforms,fragmentShader){
  return new T.ShaderMaterial({uniforms,vertexShader,fragmentShader,depthWrite:false,depthTest:false,toneMapped:false})
 }
 const view=`
  uniform sampler2D now;
  uniform float exposure;
  vec3 fetchView(vec2 uv){
   vec3 c=texture2D(now,uv).rgb;
   ${lean?`
    c=max(vec3(.0),c)*exposure;
    c=(c*(2.21*c+.117))/(c*(2.12*c+.657)+.191);
    c=mix(c,vec3(dot(c,vec3(.213,.715,.072))),.068);
    c=sqrt(clamp(c+vec3(.003,.005,.006),0.,1.));`:''}
   return c;
  }
 `;
 const resolve=pass(u,`
  varying vec2 coord;
  uniform highp sampler2D dep;
  uniform sampler2D prior;
  uniform vec2 px,raster,shift;
  uniform bool up;
  uniform mat4 mapping;
  uniform vec4 state;
  ${view}
  // A Catmull-Rom reconstruction avoids repeatedly blurring the history
  // under slow subpixel pans. Discard the small negative corner lobes.
  vec4 reproject(vec2 q){
   vec4 result=vec4(0.);
   if(state.w>0.)result=texture2D(prior,coord);
   else if(!up&&${desktop?'false':'true'})result=texture2D(prior,q);
   else{
    vec2 p=q/px-.5,base=floor(p),f=p-base;
    vec2 b=.5*f*(1.-f);
    vec2 a=-b*(1.-f),d=-b*f;
    vec2 mc=1.-a-d;
    vec2 mid=f*f*(3.-2.*f)+b*(1.-f);
    vec2 uv=(base+.5+mid/mc)*px;
    vec4 t=texture2D(prior,uv);
    vec3 sum=t.rgb*mc.x*mc.y;
    vec2 neg=(base-.5)*px,pos=(base+2.5)*px;
    sum+=(texture2D(prior,vec2(neg.x,uv.y)).rgb*a.x+texture2D(prior,vec2(pos.x,uv.y)).rgb*d.x)*mc.y;
    sum+=(texture2D(prior,vec2(uv.x,neg.y)).rgb*a.y+texture2D(prior,vec2(uv.x,pos.y)).rgb*d.y)*mc.x;
    result=vec4(sum/(1.-b.x*b.y),t.a);
   }
   return result;
  }
  float code(float z){return clamp(.076*log2(1.+z),0.,1.);}
  // Distance from an output pixel to the nearest sample in the coarse
  // raster. The tent is narrower than a bilinear upsample, but overlaps
  // across successive subpixel phases.
  float kernel(vec2 offset){
   vec2 d=fract(offset)-.5;
   float k=max(0.,1.-2.4*dot(d,d));
   return k*k+.012;
  }
  void main(){
   vec2 p=coord/raster-shift;
   vec2 uv=up&&state.z>0.?(floor(p)+.5)*raster:coord;
   float depth=texture2D(dep,uv).r;
   float z=state.x/(1.-depth*(1.-state.x/state.y));
   vec3 c=fetchView(uv);
   float metadata=code(z);
   vec4 old=mapping*vec4(coord*2.-1.,depth*2.-1.,1.);
   vec2 q=old.xy/max(old.w,.0001)*.5+.5;
   vec2 border=min(q,1.-q);
   if(state.z>0.&&old.w>0.&&min(border.x,border.y)>0.){
    vec4 stored=reproject(q);
    vec3 l=fetchView(uv-vec2(raster.x,0.)),r=fetchView(uv+vec2(raster.x,0.));
    vec3 b=fetchView(uv-vec2(0.,raster.y)),t=fetchView(uv+vec2(0.,raster.y));
    vec3 lo=min(c,min(min(l,r),min(b,t))),hi=max(c,max(max(l,r),max(b,t)));
    vec3 span=hi-lo;
    float v=length((q-coord)/px);
    float range=max(span.r,max(span.g,span.b));
    float change=max(abs(c.r-stored.r),max(abs(c.g-stored.g),abs(c.b-stored.b)));
    float miss=abs(stored.a-code(z*old.w));
    float disocclusion=state.w<0.?0.:smoothstep(.006,.031,miss);
    float nearField=1.-smoothstep(9.,38.,z);
    float travel=smoothstep(.65,15.,v);
    // Bound the previous colour by the new local neighbourhood. New surfaces
    // and the close chase camera respond faster than a stable distant facade.
    float expand=up?(.09+.18*range)*(1.-.92*max(travel,nearField)):${desktop?'.012+.045*range':'.042+.15*range'};
    vec3 oldColor=clamp(stored.rgb,lo-expand,hi+expand);
    float moving=travel*(.12+.26*nearField)+nearField*.17;
    float reject=${desktop?
     'disocclusion*(.31+.6*travel)+.21*smoothstep(.16,.53,change)':
     'disocclusion*(.08+.85*travel)+.025*smoothstep(.16,.53,change)'};
    float keep=state.z*(1.-clamp(moving+reject,0.,1.));
    if(state.w>0.){
     // A stationary camera needs a running mean, including the samples
     // that miss a thin mullion. Still reject objects crossing the view.
     oldColor=clamp(stored.rgb,lo-.055,hi+.055);
     if(up){
      // A fixed camera doesn't need motion depth during reconstruction.
      // Borrow alpha as a weight sum, restoring depth on the last sample.
      float before=state.w<1.5?1.:stored.a*9.25;
      float weight=kernel(p),total=before+weight;
      keep=before/total;
      oldColor=stored.rgb;
      if(state.w<15.5)metadata=total/9.25;
     }else keep=state.z*(1.-.55*disocclusion*smoothstep(.24,.65,change));
    }else if(up){
     float confidence=kernel(p);
     keep=mix(keep,min(.974,keep+.092),1.-confidence);
     keep*=1.-.65*travel*disocclusion;
     c=mix(fetchView(coord-shift*raster),c,(.61+.39*confidence)*(1.-.82*travel));
    }
    c=mix(c,oldColor,keep);
   }
   gl_FragColor=vec4(c,metadata);
  }
 `);
 const screen=pass({tex:{value:null},px,foot:{value:new T.Vector2()},
  now:u.now,exposure:u.exposure,locked:{value:false},reference:{value:null}},`
  varying vec2 coord;
  uniform sampler2D tex,reference;
  uniform bool locked;
  uniform vec2 px,foot;
  ${view}
  vec3 sampleAt(vec2 uv){
   vec3 result=texture2D(tex,uv).rgb;
   if(!locked)return result;
   // Both images are sampled at pixel centres. Preserve the correction for
   // static geometry only. Moving leaves, rain and people use live colour.
   vec3 current=fetchView(uv);
   vec3 delta=current-texture2D(reference,uv).rgb;
   float change=max(abs(delta.x),max(abs(delta.y),abs(delta.z)));
   float moving=smoothstep(.008,.075,change);
   return mix(result+delta,current,moving);
  }
  void main(){
   vec3 c=sampleAt(coord);
   float ratio=max(foot.x,foot.y);
   if(ratio>1.08){
    // An odd integer reduction (e.g. 3840 -> 1280) otherwise selects just
    // one central texel. Integrate the footprint before browser compositing.
    vec2 d=px*max(vec2(0.),1.-1./foot);
    d+=px*.24*max(foot-3.,vec2(0.));
    vec2 e=vec2(d.x,-d.y);
    vec3 box=(sampleAt(coord-d)+sampleAt(coord+d)+sampleAt(coord-e)+sampleAt(coord+e))*.25;
    c=mix(c,box,smoothstep(1.08,1.73,ratio));
   }else{
    vec2 a=vec2(px.x,0.),b=vec2(0.,px.y);
    vec3 mean=(sampleAt(coord-a)+sampleAt(coord+a)+sampleAt(coord-b)+sampleAt(coord+b))*.25;
    c+=clamp((c-mean)*.24,vec3(-.029),vec3(.029));
   }
   c=clamp(c,0.,1.);
   gl_FragColor=vec4(c*c,1.);
   #include <colorspace_fragment>
  }
 `);
 // The first eight samples cover all eight strata on both axes. A second
 // rotated set fills gaps only when reconstructing a larger display grid.
 const samples=[[1,-3],[-1,3],[5,1],[-5,-1],[-3,-7],[3,7],[-7,5],[7,-5],
  [3,-1],[-3,1],[1,5],[-1,-5],[7,3],[-7,-3],[5,-7],[-5,7]];
 const eye=new V(),angle=new T.Quaternion(),lastOptics=new V();
 let valid=false,still=0,phase=0,weather=-1,lastMode='',lastFov=0,photo=false;
 function draw(material,target){
  quad.material=material;renderer.setRenderTarget(target);renderer.render(sc,cam)
 }
 function resize(w,h,dw,dh){
  if(w===current.width&&h===current.height&&dw===history.width&&dh===history.height)return;
  if(dw!==history.width||dh!==history.height)valid=false;
  // Keep the previous high resolution image during adaptive raster changes.
  // The reference image belongs to the old size and must be sampled anew.
  still=0;
  current.setSize(w,h);history.setSize(dw,dh);next.setSize(dw,dh);
  u.up.value=w!==dw||h!==dh;
  raster.value.set(1/w,1/h);px.value.set(1/dw,1/dh)
 }
 function run(){
  const lens=camera.projectionMatrix,e=lens.elements;
  const x=e[8],y=e[9],w=current.width,h=current.height;
  camera.updateMatrixWorld();
  vp.multiplyMatrices(lens,camera.matrixWorldInverse);
  const moved=eye.distanceToSquared(camera.position),turn=Math.abs(angle.dot(camera.quaternion));
  const reset=!valid||weather!==tod||lastMode!==mode||photo!==studioOpen||moved>36||turn<.985||
   Math.abs(camera.fov-lastFov)>4||u.exposure.value!==renderer.toneMappingExposure||!lastOptics.equals(optics.value);
  const stationary=!reset&&vp.equals(previous);
  const count=u.up.value?samples.length:8;
  const weights=u.up.value&&still>0&&still<count;
  still=stationary?still+1:0;
  if(reset||still===1)phase=0;
  const locked=still>count;
  const amount=reset||locked?0:stationary?1/16:u.up.value?(desktop?.023:.053):desktop?.017:0;
  const offset=samples[phase++%count];
  shift.value.set(offset[0]*amount,offset[1]*amount);
  const keep=reset||locked?0:stationary?still/(still+1):u.up.value?.90:.844;
  u.state.value.set(camera.near,camera.far,keep,!stationary&&weights?-1:still);
  u.exposure.value=renderer.toneMappingExposure;
  transform.value.copy(vp).invert().premultiply(previous);
  u.prior.value=valid?history.texture:current.texture;
  const scale=devicePixelRatio||1;
  screen.uniforms.foot.value.set(history.width/(scale*Math.max(1,innerWidth)),history.height/(scale*Math.max(1,innerHeight)));
  try{
   e[8]=x+2*shift.value.x/w;e[9]=y+2*shift.value.y/h;
   camera.projectionMatrixInverse.copy(lens).invert();
   if(film)film.draw(current);
   else{renderer.setRenderTarget(sceneTarget);renderer.render(scene,camera)}
   // At rest reuse the second ping-pong buffer for an unjittered reference.
   // Freeze neither the simulation nor the live render. No extra target.
   if(!locked||still===count+1)draw(resolve,next);
   screen.uniforms.tex.value=locked?history.texture:next.texture;
   screen.uniforms.locked.value=locked;
   screen.uniforms.reference.value=next.texture;
   draw(screen,null)
  }finally{
   e[8]=x;e[9]=y;camera.projectionMatrixInverse.copy(lens).invert();
   renderer.setRenderTarget(null)
  }
  if(!locked){const old=history;history=next;next=old}
  lastMode=mode;weather=tod;photo=studioOpen;valid=true;lastFov=camera.fov;
  lastOptics.copy(optics.value);
  previous.copy(vp);eye.copy(camera.position);angle.copy(camera.quaternion)
 }
 return {target:sceneTarget,resize,run,reset(){valid=false},dispose(){
  for(const r of [current,history,next,resolve,screen,tri])r.dispose()
 }}
}
