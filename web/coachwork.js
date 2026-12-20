// Additional formed panels share the existing vehicle batches. Coordinates are
// metres in the chassis frame, with the nose on the negative Z axis.
function finishCoachwork({coat,trim,front,stop,wheel,caliper,ribbon,panel,lens,rod,arcs,ring}){
 const satin=0xe9edf1,lip=0x27292d,black=0x0e151b,silver=0xc4cdd2;
 for(const side of [-1,1]){
  // Chamfered lower valance wraps onto the quarter panels at each end.
  for(const end of [-1,1]){
   const rear=end>0;
   const contour=[[0,2.188],[.37,2.186],[.57,2.179],[.68,2.171],[.774,2.132],[.832,2.063],[.864,1.969],[.879,1.818]];
   const strip=(bank,c,profile)=>ribbon(bank,contour.map(([x,z],j)=>profile.map(([h,d])=>{
    const r=j/(contour.length-1);
    return [side*(x+r*d),h,end*(z+d*(1-r))]
   })),c,end===side);
   strip(trim,lip,[[.391,.009],[.374,.025],[.303,.027],[.24,.012],[.192,-.022],[.165,-.067]]);
   strip(trim,black,[[.247,.025],[.209,.01],[.202,.0]]);
   strip(coat,satin,[[.429,-.023],[.406,.003],[.383,.015],[.372,.011]]);
   for(const x of [.321,.565]){
    lens(trim,side*x,.343,end*2.217,.018,.018,.003,0x444c52);
    lens(trim,side*x,.343,end*2.221,.012,.012,.002,black)
   }
   // Rounded metal surrounds and deeply recessed vents.
   const u=rear?.512:.508,y=rear?.26:.309,z=end*(rear?2.21:2.213);
   const surround=(w,h,offset,tint)=>{
    const loop=arcs(32,f=>{
     const a=f*2*Math.PI,soft=q=>Math.sign(q)*Math.abs(q)**.55;
     return [[side*(u+w*soft(Math.cos(a))),y+h*soft(Math.sin(a)),z+end*offset],
      [side*(u+(w-.012)*soft(Math.cos(a))),y+(h-.011)*soft(Math.sin(a)),z+end*(offset+.003)]]
    });
    ribbon(trim,loop,tint)
   };
   surround(.117,.044,.008,0x828a90);
   surround(.107,.034,.011,0x383e41);
   lens(trim,side*u,y,z+end*.015,.102,.029,.005,0x060a0d);
   if(!rear)for(let i=-1;i<=1;i++)rod(trim,[side*(u-.083),y+i*.012,z-.022],[side*(u+.083),y+i*.012,z-.022],.0037,lip)
  }
  // Slender reflector and a segmented strip inside a dark tail lamp housing.
  rod(trim,[side*.418,.385,2.203],[side*.631,.385,2.192],.017,0x421315);
  rod(stop,[side*.427,.385,2.218],[side*.619,.385,2.208],.006,0xb42e1a);
  for(let i=0;i<10;i++){
   const x=.332+i*.03;
   panel(trim,[[side*x,.832,2.196],[side*(x+.005),.832,2.196],
    [side*(x+.016),.858,2.196],[side*(x+.012),.858,2.196]],0x520d12)
  }
  for(let j=0;j<4;j++){
   const x=side*(.057+j*.082);
   ribbon(trim,[[[x-.007,.257,2.22],[x-.007,.181,2.18],[x-.007,.159,2.09]],
    [[x+.007,.257,2.22],[x+.007,.181,2.18],[x+.007,.159,2.09]]],black)
  }
  // Blacked-out front air intakes, projector cells and a flush bonnet lip.
  const surround=[[.269,.649],[.527,.649],[.635,.584],[.682,.393],[.347,.393]];
  ribbon(trim,surround.map(([x,y])=>[[side*x,y,-2.19],[side*(x-.024),y,-2.196]]),lip);
  panel(trim,[[.247*side,.639,-2.191],[.561*side,.639,-2.191],[.644*side,.424,-2.191],[.335*side,.424,-2.191]],black);
  for(let j=0;j<5;j++){
   const y=.448+j*.036;
   rod(trim,[side*(.342-j*.013),y,-2.199],[side*(.614-j*.013),y,-2.199],.0065,0x343a40)
  }
  for(let j=0;j<3;j++){
   const x=side*(.409+j*.087);
   lens(trim,x,.66,-2.204,.037,.023,.009,0x47515c);
   lens(front,x,.662,-2.218,.026,.014,.006,0xe6fbff)
  }
  rod(trim,[side*.017,.732,-2.183],[side*.575,.731,-2.179],.003,0x262626);
  // Window pillars, bright window edging and the side repeater.
  for(const [z,bottom,top] of [[.232,.966,1.55],[1.23,1.006,1.515]]){
   ribbon(trim,[[[side*.854,bottom,z-.038],[side*.854,bottom,z+.063]],
    [[side*.791,bottom+.39*(top-bottom),z-.062],[side*.791,bottom+.39*(top-bottom),z+.034]],
    [[side*.679,top-.008,z-.094],[side*.679,top-.008,z+.002]]],black)
  }
  rod(trim,[side*.794,1.016,1.77],[side*.834,1.006,1.23],.005,silver);
  rod(front,[side*1.086,1.108,-.773],[side*1.092,1.107,-.728],.0041,0xeedcbe);
  rod(trim,[side*.36,.406,2.193],[side*.599,.406,2.185],.004,silver)
 }
 // Tailgate camera, bezel lip, pressings and a rear high-level stop lens.
 lens(trim,0,.64,2.189,.046,.014,.014,black);
 lens(trim,0,.641,2.204,.008,.008,.006,0x406573);
 rod(trim,[-.294,.628,2.191],[.294,.628,2.191],.005,silver);
 rod(trim,[-.289,1.493,1.532],[.289,1.493,1.532],.015,black);
 for(let j=-9;j<=9;j++)lens(stop,j*.026,1.496,1.553,.011,.006,.002,0xff3a23);
 // The disc and lug seats spin. The caliper follows steering only.
 for(let k=0;k<5;k++){
  const a=2*Math.PI*(k+.5)/5;
  lens(wheel,...ring(.128,.046,a),.003,.011,.011,black);
  lens(wheel,...ring(.133,.046,a),.005,.006,.006,silver)
 }
 for(const a of [-1.9,-1.64,-1.4]){
  lens(caliper,...ring(.101,.153,a),.008,.031,.03,0x912717)
 }
 rod(caliper,[.111,-.032,-.163],[.111,.036,-.163],.004,0xbb5132);
 rod(caliper,[.111,-.032,-.143],[.111,.036,-.143],.004,0xc0461c)
}

function wheelFinish(material){
 const cv=document.createElement('canvas');cv.width=2048;cv.height=128;
 const ctx=cv.getContext('2d');ctx.fillStyle='#000';ctx.fillRect(0,0,cv.width,cv.height);
 ctx.fillStyle='white';ctx.textAlign='center';ctx.font='bold 34px Arial';
 for(let x of [512,1536]){
  ctx.fillText('H U A F E N G     •     T O U R I N G',x,73);
  ctx.fillText('225  /  55   R18',x-502,73)
 }
 const rubber=new T.CanvasTexture(cv);
 rubber.wrapS=T.RepeatWrapping;rubber.anisotropy=4;
 material.onBeforeCompile=s=>{
  Object.assign(s.uniforms,{sidewall:{value:rubber},hubProbe:cabinProbe.map,
   oldHubProbe:cabinProbe.previous,hubMix:cabinProbe.fade,hubWeight:cabinProbe.weight});
  s.vertexShader='varying vec3 hub;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n hub=position;');
  s.fragmentShader='varying vec3 hub; uniform sampler2D sidewall; uniform samplerCube hubProbe,oldHubProbe;uniform float hubMix,hubWeight;\n'+s.fragmentShader
   .replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    float radius=length(hub.yz);
    vec2 sideUV=vec2(atan(hub.y,hub.z)*.159154943+.5,.5+(radius-.298)*10.);
    float lettering=texture2D(sidewall,sideUV).r*step(.11,hub.x);
    float rubber=step(.226,radius);
    roughnessFactor=mix(.275,.71,rubber);
    diffuseColor.rgb+=vec3(.048,.047,.045)*lettering;`)
   .replace('#include <opaque_fragment>',`
    vec3 dir=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
    vec3 shine=textureCube(hubProbe,dir,1.85).rgb;
    if(hubMix<1.)shine=mix(textureCube(oldHubProbe,dir,1.85).rgb,shine,hubMix);
    float metal=smoothstep(.05,.62,diffuseColor.r);
    outgoingLight+=shine*hubWeight*(.029+.49*metal)*(1.-.77*rubber);
    outgoingLight*=.84+metal*.24;
    #include <opaque_fragment>`)
 }
}
