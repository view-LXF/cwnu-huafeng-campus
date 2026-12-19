'use strict';
const localImages=embeddedPhotos();
'use strict';
const $=id=>document.getElementById(id),T=THREE,V=T.Vector3,D=META;
for(const k in D.palette)D.palette[k]='#'+D.palette[k];
const shots=[
// title, camera, target, walk, drive, forward direction, lens
['朝阳楼',[396,17,-543],[384,32,-631],[390,-586],[400,-492],.128,38],
['朝阳门',[424,14,-303],[389,26,-608],[419,-373],[412,-401],.128,31],
['毓秀湖',[262,67,-575],[284,13,-679],[315,-615],[269,-700],.02,47],
['西河体育场',[352,122,-670],[525,8,-838],[420,-764],[393,-773],-.8,47],
['图书馆',[179,20,-438],[217,24,-506],[190,-460],[186,-455],-.66,49],
['迎曦湖',[106,25,-300],[92,12,-425],[103,-304],[132,-309],0,47],
['西河片区',[33,314,-134],[342,20,-637],[201,-610],[204,-619],-.65,47],
['钟鼓楼',[194,76,-63],[148,57,-114],[161,-98],[235,-117],.74,32],
['西山体育中心',[284,116,302],[442,11,128],[369,146],[365,140],-1.52,45],
['西山片区',[-95,245,339],[201,20,-28],[268,103],[248,96],-1.99,51],
['华凤全景',[197,1250,178],[190,0,-275],[398,-524],[398,-474],.128,64],
['西山实训楼',[239,87,-30],[123,28,113],[145,55],[145,55],2.77,32]];
const path=[
[0,[425,65,-479],[401,37,-523],[378,29,-624],[387,30,-629],39],
[1,[424,17,-311],[422,15,-330],[410,17,-411],[404,20,-467],36],
[0,[394,16.4,-551],[391.4,16,-573],[384,29,-630],[385,31,-630],48],
[3,[340,95,-676],[447,129,-644],[508,8,-832],[513,10,-837],47],
[4,[162,53,-406],[186,38,-420],[221,23,-511],[224,21,-509],43],
[5,[33,45,-301],[80,36,-303],[117,10,-420],[140,16,-444],44],
[7,[209,81,-51],[185,72,-67],[148.7,56,-114],[148.7,56,-114],32],
[8,[310,137,314],[377,102,316],[437,19,119],[440,18,127],44],
[9,[33,210,312],[-65,305,373],[309,0,-56],[248,0,-139],49],
[11,[252,93,-31],[228,82,-24],[124,29,109],[123,28,114],32],
[10,[60,471,378],[20,774,657],[226,0,-338],[201,0,-335],54]];
for(const [i,...row] of embeddedJSON("cameras"))shots[i]=row;
path.splice(4,path.length-5,...[[4, [294.7, 26, -608.7], [297.7, 20, -594.8], [251.5, 25.4, -546.6], [251.5, 24.9, -546.6], 43], [5, [47, 15.2, -330], [59, 15.55, -341], [152, 16.3, -449], [162, 16.5, -449], 40], [12, [162, 34, -308], [165, 33, -256], [160, 12, -232], [178, 16, -184], 46], [13, [-104, 44, -258], [-84, 37, -240], [-51, 16, -229], [-51, 16, -219], 48], [7, [202, 82, -44], [181, 75, -58], [134, 55, -99], [134, 55, -99], 33], [15, [374, 72, -88], [362, 61, -115], [280, 23, -135], [280, 22, -131], 48], [17, [190, 105, 157], [221, 86, 155], [306, 18, 36], [320, 21, 45], 47], [8, [312, 98, 39], [280, 83, 92], [442, 17, 129], [443, 18, 129], 39], [14, [610, 123, 387], [548, 106, 428], [442, 19, 245], [433, 21, 248], 46], [16, [-136, 49, -39], [-115, 42, -1], [-25, 20, -23], [-28, 21, -32], 42], [11, [247, 85, -9], [208, 72, -21], [114, 29, 164], [116, 27, 153], 36], [9, [107, 275, 460], [216, 261, 439], [259, 4, 16], [244, 6, 21], 51]]);
let camera,scene,renderer,sun,hemi,sky,grid,car,now=0,mode='fly',idx=0,tod=0,playing=false,speed=0,pos=new V(),yaw=0,pitch=0,filmStart=0,previous=performance.now(),lastShadow=new V(1e4,0,0),pressed={},frozen=false,foliage=[],mat={},drag=null;
const vec=a=>new V(...a),clamp=T.MathUtils.clamp;
function stairLevel(z){
 const [x,n,s,l,w,f,b]=D.passage;
 const d=Math.min(z-n,s-z);
 return b-.15-(b-f)*clamp((d-clamp(d-8,0,2))/16,0,1)
}

// Local coordinates follow the building, not the oblique front beam grid.
// The campus controller adds 1.94 m above level(), including its 0.15 m
// road allowance. Match the treads to the same datum.
function tianLocal13(x,z){
 const t=D.tian13;
 if(!t)return null;
 const [x0,z0,c,s]=t.axes, u=(x-x0)*c+(z-z0)*s, v=(z-z0)*c-(x-x0)*s;
 if(u>=22.4&&u<=28.84&&v>=36.2&&v<=36.93)return [u,v];
 for(const [left,right,near,far] of t.flats)
  if(u>=left&&u<=right&&v>=near&&v<=far)return [u,v];
 for(const [left,right,near,far] of t.stairs)
  if(u>=left&&u<=right&&v>=near&&v<=far)return [u,v];
 return null
}
function tianFloor13(u,v,h){
 if(v>36.2)return h+(9.49-h)*(36.93-v)/.73;
 for(const [left,right,near,far,n,bottom,top] of D.tian13.stairs)
  if(u>=left&&u<=right&&v>=near&&v<=far){
   const k=Math.min(n,1+Math.floor((far-v)*n/(far-near)));
   return bottom+(top-bottom)*k/n-.15
  }
 for(const [left,right,near,far,y] of D.tian13.flats)
  if(u>=left&&u<=right&&v>=near&&v<=far)return y-.15;
 return h
}
function level(x,z,layer='auto'){
 let X=clamp((x+1000)/4,0,599.99),Z=clamp((z+1400)/4,0,549.99),i=Math.floor(X),j=Math.floor(Z),t=X-i,v=Z-j,k=j*601+i;
 let h=((1-t-v)*grid[k]+t*grid[k+1]+v*grid[k+601]+Math.min(t,v)*(grid[k]+grid[k+602]-grid[k+1]-grid[k+601]))/100;
 const lu6=(x-534.63902539)*(-.84483035)+(z-211.45115753)*.53503428,lv6=(x-534.63902539)*(-.53503428)-(z-211.45115753)*.84483035;
 if(lu6>8.65&&lu6<21.71&&lv6<0&&lv6>-9.07)h=D.liBase+.112;
 if(lu6>9.6&&lu6<22.92&&lv6< -3.9&&lv6> -8.11){
  const steps=lv6< -6.22?32:28;
  h=D.liBase+.11+4.67*(1.-clamp(Math.floor((lu6-12)*steps/9.08)/steps,0,1));
  if(lv6< -6.22&&lu6>=21.08&&lu6<22.77)h=D.liBase+.196;
 }
 if(lu6>9.6&&lu6<=12&&lv6< -.3&&lv6>=-3.91&&(layer==='li13'||(pos.y>D.liBase+2.6&&Math.hypot(x-pos.x,z-pos.z)<1.6)))h=D.liBase+4.78;
 if(lu6>12&&lu6<21.68&&lv6< -.3&&lv6> -3.15&&(layer==='li13'||(pos.y>D.liBase+2.6&&Math.hypot(x-pos.x,z-pos.z)<1.6)))h=D.liBase+4.78;
 const uu=-(x+394.6)*.30220027+(z-4.5)*.95324446,vv=-(x+394.6)*.95324446-(z-4.5)*.30220027;
 if(uu>=42&&uu<50&&vv>=-26.9&&vv<=30.99)h=15.98-(uu-42)*.2375;
 if(Math.abs(uu)<42 && vv>=-27 && vv<35.6){
   if(vv<31)h=15.98;
   else if(Math.abs(uu-24*Math.round(uu/24))<5.42)h=15.98-.153*(1+Math.floor((vv-31)/.383));
 }
 let u=(x-384.5)*.99169-(z+627.6)*.12864,b=(x-384.5)*.12864+(z+627.6)*.99169;
 if(Math.abs(u)<(b<46?24:9)&&b>0&&b<260)h=b<29?14.47-clamp((b-17)/.55,0,20)*.116:9.26+clamp((233-b)/169,0,1)*3;
 for(let [[a,b],[c,d],height] of D.bridges){
  let L=(c-a)**2+(d-b)**2,t=clamp(((x-a)*(c-a)+(z-b)*(d-b))/L,0,1);
  let r=Math.hypot(x-a-t*(c-a),z-b-t*(d-b));
  if(r<(height<15?6.22:5.25) && t>0 && t<1 && layer!=='road' && (layer==='deck'||pos.y>height-3.32||h>height-2.4))h=Math.max(h,height-.115+(r>(height<15?4.06:3.71)?.203:0))
 }
 const [tx,tn,ts,tl,tw,tf,tt]=D.passage;
 if(layer!=='road'&&Math.abs(x-tx)<tw&&z>=tn&&z<=ts&&
   (layer==='tunnel'||pos.y<tt-.15||Math.min(z-tn,ts-z)<tl+.3))return stairLevel(z);

 if(D.lab13&&x>416&&x<441&&z>10&&z<29){
  const [cx,cz,c,s,half,ls,rs,depth,run,n,lo,hi,b,top]=D.lab13;
  const u=(x-cx)*c+(z-cz)*s,v=-(x-cx)*s+(z-cz)*c;
  if(v>=-9.36&&v<depth&&u>=-half+ls*Math.max(v,0)&&u<=half+rs*Math.max(v,0)) h=b+top-.15;
  if(v>=depth&&v<depth+n*run&&u>=lo&&u<=hi){
   const steps=n-1-Math.floor((v-depth)/run);
   h=b+.152+steps*(top-.152)/n-.15;
  }
 }
 const mu=(x-265+z+144)*Math.SQRT1_2,mv=(265-x+z+144)*Math.SQRT1_2;
 if(mu>-10&&mu<11&&mv>-23&&mv<10){
   const st=D.museumStairs;
   for(const [v,w,lo,hi,y] of st.steps)if(mv>=v&&mv<w&&mu>=lo&&mu<=hi)h=Math.max(h,st.base+y-.15);
   if(mv>=st.steps[56][1]&&mu>=-6.52&&mu<=.72)h=st.base+8.97;
 }
 const a=.675-Math.PI,dx=x-248.66,dz=z+543.10;
 const lu=dx*Math.cos(a)+dz*Math.sin(a),lv=-dx*Math.sin(a)+dz*Math.cos(a);
 if(Math.abs(lu)<6.13&&lv>=4.44&&lv<17.42)h=16.667-clamp(Math.round((lv-4.95)/.452),0,27)*.142-.15;
 if(layer!=='road' && x>329&&x<361&&z>86&&z<123){
  const p=tianLocal13(x,z);
  if(p)h=tianFloor13(p[0],p[1],h)
 }
 return h
}
function inPoly(x,z,p){let inside=false;for(let i=0,j=p.length-1;i<p.length;j=i++){let [a,b]=p[i],[c,d]=p[j];if((b>z)!=(d>z)&&x<(c-a)*(z-b)/(d-b)+a)inside=!inside}return inside}
const solid=[...D.blocks,...D.lakes,D.river].map(p=>[Math.min(...p.map(v=>v[0])),Math.max(...p.map(v=>v[0])),Math.min(...p.map(v=>v[1])),Math.max(...p.map(v=>v[1])),p]);
function canTravel(x,z){
 const n=Math.max(1,Math.ceil(Math.hypot(x-pos.x,z-pos.z)/.18));let last=level(pos.x,pos.z);
 for(let i=1;i<=n;i++){
  const X=pos.x+(x-pos.x)*i/n,Z=pos.z+(z-pos.z)*i/n,y=level(X,Z);
  if(blocked(X,Z)||sideImpact(X,Z)||Math.abs(y-last)>.49)return false;
  last=y;
 }
 return true
}
function sideImpact(x,z){
 if(mode==='drive'&&D.lab13&&x>416&&x<441&&z>10&&z<29){
  const [cx,cz,c,s,half,ls,rs,depth,run,n,lo,hi]=D.lab13;
  const u=(x-cx)*c+(z-cz)*s,v=-(x-cx)*s+(z-cz)*c;
  if(v>=-6.1&&v<depth+n*run+1.4&&u>=lo-.94&&u<=hi+.94)return true;
 }
 if(mode==='drive' && x>329&&x<361&&z>86&&z<123 && tianLocal13(x,z))return true;
 
 if(x>-465&&x<-264&&z>70&&z<90){
  for(const [ox,oz,end,doors] of [[-463.5,78.3,112,[14,56,98]],[-331,89.6,65,[32.5]]]){
   let u=(x-ox)*.996881+(z-oz)*.078918,v=(z-oz)*.996881-(x-ox)*.078918;
   if(u>-.42&&u<end+.42&&Math.abs(v+6.55)<.43&&!doors.some(a=>Math.abs(u-a)<3))return true;
  }
 }
 
 if(trafficStop11(x,z))return true;
 if(mode==='drive'&&Math.abs((x-548.5)*.995-(z-114.09)*.1)<2.6&&Math.abs((x-548.5)*.10+(z-114.09)*.995)<8)return true;
 const [tx,tn,ts,tl,tw,tf,tt]=D.passage;
 const delta=Math.abs(x-tx),progress=Math.min(z-tn,ts-z);
 if(progress>0 && (progress<tl+.45||pos.y<tt-.3) && delta>tw-.43&&delta<tw+.68)return true;
 if(mode==='drive'&&progress>=0&&progress<tl+.45&&delta<tw+1)return true;
 for(const [[a,b],[c,d],e] of D.bridges){
  const l=Math.hypot(c-a,d-b),u=((x-a)*(c-a)+(z-b)*(d-b))/l,v=Math.abs((z-b)*(c-a)-(x-a)*(d-b))/l;
  if(u>0&&u<l&&pos.y>e-2.7&&v>(e<15?5.78:4.84)&&v<(e<15?6.49:5.52))return true;
  if(pos.y<e-2.7&&v<5.1&&(Math.abs(u-2.3)<.87||Math.abs(u-l+2.3)<.87))return true;
  if(pos.y<e-2.7&&v<3.77&&Math.abs(z+242.82+.087*x)<.91)return true;
 }
 if(x>171&&x<190&&z> -439&&z< -420){
  for(let j=1;j<D.balcony6.length;j++){
   const [a,b]=D.balcony6[j-1],[c,d]=D.balcony6[j];
   const t=clamp(((x-a)*(c-a)+(z-b)*(d-b))/((c-a)**2+(d-b)**2),0,1);
   if(Math.hypot(x-a-t*(c-a),z-b-t*(d-b))<.34)return true
  }
 }
 const uLi=(x-534.63902539)*(-.84483035)+(z-211.45115753)*.53503428,vLi=(x-534.63902539)*(-.53503428)-(z-211.45115753)*.84483035;
 if(Math.abs(vLi+2.52)<.47&&[8.93,12.32,14.857,20.698].some(uu=>Math.abs(uu-uLi)<.47))return true;
 if(mode==='drive'&&uLi>8.15&&uLi<26&&vLi>-10.5&&vLi<0)return true;
 if(uLi>22.035&&uLi<22.85&&Math.abs(Math.abs(vLi+7.26)-.99)<.215)return true;
 if(uLi>8.2&&uLi<12.1&&vLi<0&&vLi> -4.05&&pos.y>D.liBase+2.6&&vLi>-0.71)return true;
 const u6=-(x+394.6)*.30220027+(z-4.5)*.95324446,v6=-(x+394.6)*.95324446-(z-4.5)*.30220027;
 if(Math.abs(u6)<42&&v6>31&&v6<35.63&&(mode==='drive'||Math.abs(u6-24*Math.round(u6/24))>5.16))return true;
 return false;
}
function blocked(x,z){return solid.some(([a,b,c,d,p])=>x>=a&&x<=b&&z>=c&&z<=d&&inPoly(x,z,p))}
function noiseTexture(){
 let ar=new Uint8Array(512*512),seed=8437;
 for(let i=0;i<ar.length;i++){seed=(seed*16807)%2147483647;ar[i]=seed%255}
 let t=new T.DataTexture(ar,512,512,T.RedFormat);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipMapLinearFilter;t.generateMipmaps=true;t.needsUpdate=true;return t
}

let noise,baseHeight;const soilMap=soilOcclusion();
function surfaceHeight(grid){
 const a=new Uint8Array(grid.length*2);
 for(let i=0;i<grid.length;i++){let n=32768+grid[i];a[i*2]=n>>8;a[i*2+1]=n&255}
 const t=new T.DataTexture(a,601,551,T.RGFormat);
 t.magFilter=t.minFilter=T.LinearFilter;t.needsUpdate=true;return t
}
const tiles={},skyTex={value:null},skyTurn={value:0},skyTint={value:new V()},clock={value:0};
localImages.lawnDetail=embeddedPhoto("lawnDetail");
localImages.plasterN=embeddedPhoto("plasterN");
localImages.lawnN=embeddedPhoto("lawnN");
async function loadImages(){
 const loader=new T.TextureLoader();
 await Promise.all(Object.entries(localImages).map(async ([k,url])=>{
  let tex=await loader.loadAsync(url);
  tex.wrapS=T.RepeatWrapping;
  if(!['day','evening'].includes(k)){tex.wrapT=T.RepeatWrapping;tex.anisotropy=4}
  tiles[k]=tex
 }))
}
const skyUniforms={skyTex,skyTurn,skyTint};
const skyGLSL=`
uniform sampler2D skyTex;
uniform float skyTurn;
uniform vec3 skyTint;
vec3 clouds(vec3 ray){
 vec2 u=vec2(atan(ray.z,ray.x)*.159154943+skyTurn,.5+asin(clamp(ray.y,.004,1.))*.318309886);
 // Correct derivative across the atan branch cut without blurring the sky.
 #if __VERSION__ >= 300
 vec2 dx6=dFdx(u),dy6=dFdy(u);
 dx6.x-=floor(dx6.x+.5);dy6.x-=floor(dy6.x+.5);
 vec3 x=textureGrad(skyTex,u,dx6,dy6).rgb;
 #else
 vec3 x=texture2D(skyTex,u).rgb;
 #endif
 x*=x;
 return min(x/max(vec3(.01),1.-x),vec3(5.))*skyTint;
}
`;

const museumMap = new T.WebGLCubeRenderTarget(384,{generateMipmaps:true,minFilter:T.LinearMipmapLinearFilter});
const museumEye = new T.CubeCamera(1.1,1800,museumMap);
let museumMood=-1;
function updateMuseum(){
 if(museumMood===tod||camera.position.distanceToSquared(new V(282,23,-128))>240*240)return;
 const surfaces=[mat.mglass,mat.mglass2,mat.mglass3].filter(Boolean);
 const auto=renderer.shadowMap.autoUpdate;
 try{
  for(const m of surfaces)m.visible=false;
  renderer.shadowMap.autoUpdate=false;
  museumEye.position.set(302.5,21.6,-151.4);
  sky.position.copy(museumEye.position);
  museumEye.update(renderer,scene);
  museumMood=tod;
 }finally{
  for(const m of surfaces)m.visible=true;
  renderer.shadowMap.autoUpdate=auto;
  sky.position.copy(camera.position);
 }
}
function addMuseumShader(s){
 s.uniforms.museumTexture={value:museumMap.texture};
 s.fragmentShader='uniform samplerCube museumTexture;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 dv=normalize(wp-cameraPosition);
   vec3 ns=normalize(cross(dFdx(wp),dFdy(wp)));
   vec3 dir=reflect(dv,ns);
   dir.y+=.13+.006*sin(wp.y*8.4+wp.x)+.004*cos(wp.z*2.);
   vec3 ext=textureCube(museumTexture,dir,1.15).rgb;
   float edge=1.-abs(dot(ns,dv));
   float tint=.93+.09*sin(floor(wp.y/1.63)*11.1+floor((wp.x+wp.z)*.44)*14.);
   outgoingLight=outgoingLight*.55+ext*vec3(.55,.93,.79)*(.48+.19*edge)*tint;
   #include <opaque_fragment>`);
}

const waterView=new T.PerspectiveCamera();
const surfaceBuffer=new T.WebGLRenderTarget(1408,792,{depthBuffer:true});
const bank6=new T.DataTexture(Uint8Array.from(atob(rawPixels("bank")),c=>c.charCodeAt(0)),384,512,T.RedFormat);
 bank6.minFilter=bank6.magFilter=T.LinearFilter;bank6.needsUpdate=true;
 const lakeUniforms={bank6:{value:bank6},
 shoreMap:{value:surfaceBuffer.texture},
 shoreMatrix:{value:new T.Matrix4()},
 shoreActive:{value:0}
};
const pondAreas=D.lakes.map((ring,i)=>{
 const bounds=new T.Box3();
 for(const [x,z] of ring)bounds.expandByPoint(new V(x,i?12.01:11.91,z));
 return bounds
});
let lastLake=-1,lastLight=-1,lastEye=new V(),lastRotation=new T.Quaternion(),lastLens=-1;
function reflectShore(){
 if(!mat.lake)return;
 camera.updateMatrixWorld();
 const clip=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 const i=pondAreas.findIndex(b=>b.distanceToPoint(camera.position)<375&&camera.position.y>b.min.y+.24&&clip.intersectsBox(b));
 lakeUniforms.shoreActive.value=i<0?0:1;
 if(i<0)return;
 const cam=waterView,y=pondAreas[i].min.y;
 if(lastLake===i&&lastLight===tod&&lastEye.distanceTo(camera.position)<.045&&lastRotation.angleTo(camera.quaternion)<.0009&&lastLens===camera.fov*camera.aspect)return;
 lastLake=i;lastLight=tod;lastEye.copy(camera.position);lastRotation.copy(camera.quaternion);lastLens=camera.fov*camera.aspect;
 const dir=camera.getWorldDirection(new V());dir.y*=-1;
 cam.position.copy(camera.position);cam.position.y=2*y-cam.position.y;
 cam.up.set(0,1,0).applyQuaternion(camera.quaternion);cam.up.y*=-1;
 cam.lookAt(cam.position.clone().add(dir));cam.updateMatrixWorld();
 cam.projectionMatrix.copy(camera.projectionMatrix);
 // Render beyond the visible water by 6% to leave room for filtering at the screen edge.
 cam.projectionMatrix.elements[0]*=.89;cam.projectionMatrix.elements[5]*=.89;
 lakeUniforms.shoreMatrix.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 // Oblique near plane discards the terrain below the surface.
 const plane=new T.Plane(new V(0,1,0),-y+.025).applyMatrix4(cam.matrixWorldInverse);
 const n=new T.Vector4(...plane.normal.toArray(),plane.constant),a=cam.projectionMatrix.elements;
 const farCorner=new T.Vector4((Math.sign(n.x)+a[8])/a[0],(Math.sign(n.y)+a[9])/a[5],-1,(1+a[10])/a[14]);
 n.multiplyScalar(2/n.dot(farCorner));
 a[2]=n.x;a[6]=n.y;a[10]=n.z+1;a[14]=n.w;
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
 const target=renderer.getRenderTarget(),auto=renderer.shadowMap.autoUpdate;
 try{
  mat.lake.visible=false;renderer.shadowMap.autoUpdate=false;
  sky.position.copy(cam.position);renderer.setRenderTarget(surfaceBuffer);renderer.render(scene,cam)
 }finally{
  renderer.setRenderTarget(target);renderer.shadowMap.autoUpdate=auto;
  mat.lake.visible=true;sky.position.copy(camera.position)
 }
}
// Tileable slope field. rg and ba are two independent, band-limited gradients.
const waterSlope10=new T.DataTexture(Uint8Array.from(atob(rawPixels("water")),ch=>ch.charCodeAt(0)),256,256,T.RGBAFormat);
waterSlope10.wrapS=waterSlope10.wrapT=T.RepeatWrapping;
waterSlope10.generateMipmaps=true;waterSlope10.minFilter=T.LinearMipmapLinearFilter;
waterSlope10.magFilter=T.LinearFilter;waterSlope10.anisotropy=4;waterSlope10.needsUpdate=true;
const day10={value:new V(.64,1,.72).normalize()},power10={value:1.};
function addWaterShader(s){
 Object.assign(s.uniforms,lakeUniforms,{slope10:{value:waterSlope10},sun10:day10,power10});
 s.fragmentShader='uniform sampler2D bank6,shoreMap,slope10;uniform vec3 sun10;uniform mat4 shoreMatrix;uniform float shoreActive,power10;\n'+s.fragmentShader;
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
 if(shoreActive>.5){
  vec4 q=shoreMatrix*vec4(wp,1.);
  vec2 uv=q.xy/q.w*.5+.5;
  vec2 border=min(uv,1.-uv);
  float edge=smoothstep(.001,.033,min(border.x,border.y));
  vec3 E=normalize(cameraPosition-wp);
  float range=length(cameraPosition-wp);
  float t=clock;
  float depth10=texture2D(bank6,(wp.xz+vec2(12.,780.))/vec2(384.,512.)).r;
  float open10=smoothstep(.02,.92,depth10);
  vec2 r10=mat2(.891,.454,-.454,.891)*wp.xz;
  float shelter=texture2D(pattern,r10*.0019+vec2(.00021*t,-.00061*t)).r;
  float arc11=texture2D(pattern,vec2(r10.x*.00059-t*.000062,r10.y*.0021+.00035*t)).r;
  float pocket11=texture2D(pattern,r10*.00033+vec2(.00014,-.00024)*t).r;
  float windy=smoothstep(.18,.79,shelter*.35+arc11*.43+pocket11*.22);
  float damp=(.53+.47*open10)*(.45+.68*windy);
  vec2 a10=texture2D(slope10,r10/16.+vec2(.012,-.045)*t).rg-.5;
  vec2 b10=texture2D(slope10,r10/11.6+vec2(-.011,-.041)*t).ba-.5;
  vec2 c10=texture2D(slope10,r10/4.28+vec2(-.018,.057)*t+.024*a10).ba-.5;
  vec2 d10=texture2D(slope10,r10/2.61+vec2(.025,-.096)*t+.011*b10).rg-.5;
  vec2 grad10=(a10*vec2(.066,.096)+b10*vec2(.088,.152)+c10*vec2(.089,.139)+d10*.076)*damp;
  vec2 cap11=texture2D(slope10,r10/1.64+vec2(.023*t,-.151*t)).rg-.5;
  grad10+=cap11*.044*damp*(1.-smoothstep(8.,54.,range));
  grad10*=.69+.33*pocket11;
  vec2 heading12=mat2(.904,-.427,.427,.904)*r10;
  float train12=sin(dot(heading12,vec2(1.25,2.64))+.78*sin(heading12.x*.51)+t*2.28);
  float swell12=cos(heading12.y*5.3+.59*cos(heading12.x*.86)-t*3.19);
  float glint12=texture2D(slope10,heading12*vec2(.097,.29)+vec2(t*.013,-t*.058)).a-.5;
  vec2 wind12=vec2(.0049*train12+.0021*swell12,.008*train12+.011*swell12+.023*glint12);
  grad10+=wind12*damp*(1.-smoothstep(28.,134.,range));
  vec2 gustUV13=mat2(.968,-.25,.25,.968)*r10;
  float fetch13=texture2D(pattern,vec2(.000163,.00046)*gustUV13-t*vec2(.00034,.00004)).r;
  vec2 cap13=texture2D(slope10,vec2(.34,.177)*gustUV13+t*vec2(-.088,.018)).ra-.5;
  float fade13=1.-smoothstep(.31,1.16,length(fwidth(r10)));
  grad10=(grad10+cap13*vec2(.032,.039)*fade13*damp)*(.646+.575*fetch13);
  vec3 N=normalize(vec3(grad10.x,1.,grad10.y));
  float glancing=1.-clamp(dot(E,N),.001,1.);
  float fresnel=.0204+.9796*pow(glancing,5.);
  // Reflect the slope in camera coordinates. Suppress disocclusion along the viewport edge.
  vec2 slopeCam=(viewMatrix*vec4(grad10.x,0.,grad10.y,0.)).xy;
  vec2 bend=vec2(.068*slopeCam.x,.249*grad10.y+.11*slopeCam.y);
  bend*=edge*(1.+1.32*exp(-range*.055));
  vec2 coord=clamp(uv+bend,vec2(.003),vec2(.997));
  vec2 spread=vec2(.00043,.00146)*(.4+1.36*windy);
  vec3 reflection10=texture2D(shoreMap,coord).rgb*.54+.23*(texture2D(shoreMap,coord+spread).rgb+texture2D(shoreMap,coord-spread).rgb);
  float scatter=texture2D(pattern,wp.xz*.00061).r;
  vec3 volume=mix(vec3(.061,.078,.032),vec3(.047,.094,.072),open10);
  volume*=.71+.42*scatter+.151*shelter;
  vec3 silt11=mix(vec3(.106,.103,.047),vec3(.138,.127,.078),shelter);
  volume=mix(volume,silt11,.45*(1.-open10)*pocket11);
  float light10=clamp(dot(outgoingLight,vec3(.29,.49,.22)),.0,1.);
  volume*=.64+.66*light10;
  volume=mix(volume,vec3(.12,.112,.057)*(.57+scatter*.68),.63*(1.-open10));
  vec3 H=normalize(E+sun10);
  float spec=max(0.,dot(N,H));
  float flare=(pow(spec,864.)*2.3+.061*pow(spec,54.))*power10;
  float ratio=clamp(.085+.91*fresnel+.13*glancing,.0,.96);
  vec3 mirror=reflection10*vec3(.928,.992,.971);
  float haze13=smoothstep(36.,126.,range);
  mirror=mix(mirror,vec3(.219,.266,.267),haze13*.084);
  volume*=mix(vec3(.98,1.,1.04),vec3(.88,.928,.91),fetch13);
  float patch12=texture2D(pattern,r10*vec2(.00071,.00039)).r;
  volume=mix(volume,vec3(.045,.088,.082),.46*open10*patch12);
  volume*=.842+.182*patch12;
  ratio=clamp(.041+.921*fresnel+.178*glancing,.04,.986);
  outgoingLight=mix(volume*power10,mirror,ratio*edge);
  outgoingLight+=vec3(1.,.91,.72)*flare*min(.97,reflection10.r+.068);
  outgoingLight*=.49+.51*smoothstep(.0,.268,depth10);
  outgoingLight+=vec3(.067,.075,.049)*smoothstep(.49,.76,glint12+.21)*exp(-range*.066)*damp;
  outgoingLight*=mix(vec3(.84,.885,.826),vec3(1.,1.,1.),smoothstep(.025,.55,depth10));
 }
 #include <opaque_fragment>`);
}

// One cached survey of roof, canopy and ground heights. Pixel pitch 1 m.
const topMap=new T.WebGLRenderTarget(2048,2048,{depthBuffer:true});
function captureHeights(){
 const ortho=new T.OrthographicCamera(-1024,1024,1024,-1024,1,390);
 ortho.position.set(176,240,-304);ortho.up.set(0,0,-1);ortho.lookAt(176,0,-304);
 const pass=new T.ShaderMaterial({
  side:T.DoubleSide,
  vertexShader:`varying vec2 info;
  void main(){
   vec4 v=vec4(position,1.);
   float tree=0.;
   #ifdef USE_INSTANCING
    v=instanceMatrix*v;
    tree=1.;
   #endif
   v=modelMatrix*v;
   info=vec2((v.y+16.)/144.,tree);
   gl_Position=projectionMatrix*viewMatrix*v;
  }`,
  fragmentShader:`varying vec2 info;void main(){gl_FragColor=vec4(info,0.,1.);}`
 });
 const oldTarget=renderer.getRenderTarget(),shadow=renderer.shadowMap.enabled,prev=scene.overrideMaterial;
 try {
  renderer.shadowMap.enabled=false;scene.overrideMaterial=pass;
  renderer.setRenderTarget(topMap);renderer.render(scene,ortho)
 }finally{
  renderer.setRenderTarget(oldTarget);renderer.shadowMap.enabled=shadow;
  scene.overrideMaterial=prev;pass.dispose();
  // Height samples stay resident. The depth attachment is no longer used.
 }
}
function topUniforms(s){
 s.uniforms.topMap={value:topMap.texture};
 s.fragmentShader=`uniform sampler2D topMap;
 vec2 topSample(vec2 p){
   return texture2D(topMap,(vec2(848.,720.)+p*vec2(1.,-1.))/2048.).rg*vec2(144.,1.)-vec2(16.,0.);
 }
 `+s.fragmentShader
}
function groundHeights(s){
 topUniforms(s);
 s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
  vec2 above=topSample(wp.xz);
  float under=smoothstep(.6,3.2,above.x-wp.y);
  float edgeX=topSample(wp.xz+vec2(1.5,0.)).x+topSample(wp.xz-vec2(1.5,0.)).x;
  float edgeZ=topSample(wp.xz+vec2(0.,1.5)).x+topSample(wp.xz-vec2(0.,1.5)).x;
  float side=smoothstep(1.2,8.,max(edgeX,edgeZ)-2.*wp.y);
  diffuseColor.rgb*=1.-(.30*under+.18*side)*(1.-above.y*.40);`)
}
function reflectHeights(s,k){
 topUniforms(s);
 s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  // Layer distant silhouettes behind nearby foliage, allowing a soft
  // transition on the treetops and the roofline. Cost is limited to glazing.
  vec3 skyline=clouds(normalize(r+vec3(0.,.05,0.)))*.30;
  float detail=texture2D(pattern,wp.xz*.015+wp.y*.04).r;
  vec3 bounced=skyline*mix(.19,1.,smoothstep(-.11,.11,r.y));
  float weight=0.;
  for(int stepNo=0;stepNo<12;stepNo++){
   float t=1.+float(stepNo);
   float reach=4.+t*1.5+t*t*.48;
   vec3 q=wp+r*reach;
   vec2 silhouette=topSample(q.xz);
   float solid=smoothstep(-1.,1.3,silhouette.x-q.y+silhouette.y*(detail-.5)*3.);
   float opacity=solid*(1.-weight);
   vec3 colour=mix(vec3(.114,.137,.152),vec3(.038,.067,.034),silhouette.y);
   colour*=skyTint*(.76+.45*detail);
   bounced+=(colour-skyline*mix(.19,1.,smoothstep(-.11,.11,r.y)))*opacity;
   weight+=opacity;
  }
  vec2 localPane10=vec2(wp.x+.69*wp.z,wp.y);
  float room10=texture2D(pattern,(floor(localPane10*vec2(.321,.277))+.5)/512.).r;
  float blind10=smoothstep(.59,.72,room10)*smoothstep(.7,.77,fract(wp.y*.271+room10*.19));
  outgoingLight=mix(outgoingLight,outgoingLight*.51+vec3(.14,.132,.11),.37*blind10);
  float gleam=1.-abs(dot(I,normalize(cross(dFdx(wp),dFdy(wp)))));
  outgoingLight=outgoingLight*(1.-.31*weight)+bounced*(.23+.38*gleam)*${k==='libpane'?'.46':'1.'};
  #include <opaque_fragment>`);
}

// The three outer bays are coplanar. Render their actual surroundings once per camera update.
const gymCam7=new T.PerspectiveCamera(),gymRT7=new T.WebGLRenderTarget(896,504,{depthBuffer:true});
const gm7={gymImage7:{value:gymRT7.texture},gymMatrix7:{value:new T.Matrix4()},gymSide7:{value:0}};
let lastSide7=0,lastGymEye7=new V(),lastGymQuat7=new T.Quaternion(),lastGymLight7=-1,lastGymF7=-1;
function gymPass7(){
 const [x,z,h,a]=D.gym7,n=new V(-Math.sin(a),0,Math.cos(a)),eye=camera.position;
 const offset=new V(eye.x-x,0,eye.z-z).dot(n),side=Math.sign(offset);
 gm7.gymSide7.value=0;
 if(!mat.gymMirror||Math.abs(offset)<45.59||Math.hypot(eye.x-x,eye.z-z)>187||eye.y>89)return;
 const c=new V(x,h+8,z).addScaledVector(n,side*45.46);
 camera.updateMatrixWorld();
 const fr=new T.Frustum().setFromProjectionMatrix(new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse));
 if(!fr.intersectsSphere(new T.Sphere(c,23)))return;
 gm7.gymSide7.value=side;
 if(lastSide7===side&&lastGymEye7.distanceTo(eye)<.055&&lastGymQuat7.angleTo(camera.quaternion)<.001&&lastGymLight7===tod&&lastGymF7===camera.fov*camera.aspect)return;
 lastSide7=side;lastGymEye7.copy(eye);lastGymQuat7.copy(camera.quaternion);lastGymLight7=tod;lastGymF7=camera.fov*camera.aspect;
 n.multiplyScalar(side);
 const cam=gymCam7,dir=camera.getWorldDirection(new V()).reflect(n);
 cam.position.copy(eye).addScaledVector(n,-2*(Math.abs(offset)-45.46));
 cam.up.set(0,1,0).applyQuaternion(camera.quaternion).reflect(n);
 cam.lookAt(cam.position.clone().add(dir));cam.updateMatrixWorld();cam.projectionMatrix.copy(camera.projectionMatrix);
 gm7.gymMatrix7.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);
 const plane=new T.Plane().setFromNormalAndCoplanarPoint(n,c.clone().addScaledVector(n,.29)).applyMatrix4(cam.matrixWorldInverse);
 const q=new T.Vector4(...plane.normal.toArray(),plane.constant),e=cam.projectionMatrix.elements;
 const far=new T.Vector4((Math.sign(q.x)+e[8])/e[0],(Math.sign(q.y)+e[9])/e[5],-1,(1+e[10])/e[14]);
 if(q.dot(far)<.00001){gm7.gymSide7.value=0;lastSide7=0;return}
 q.multiplyScalar(2/q.dot(far));e[2]=q.x;e[6]=q.y;e[10]=q.z+1;e[14]=q.w;
 cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
 const prev=renderer.getRenderTarget(),shadow=renderer.shadowMap.autoUpdate;
 try{mat.gymMirror.visible=false;renderer.shadowMap.autoUpdate=false;sky.position.copy(cam.position);
  renderer.setRenderTarget(gymRT7);renderer.render(scene,cam)}
 finally{mat.gymMirror.visible=true;renderer.shadowMap.autoUpdate=shadow;sky.position.copy(camera.position);renderer.setRenderTarget(prev)}
}
function gymMaterial7(s,k){
 if(k==='gymMirror'){
  Object.assign(s.uniforms,gm7);
  s.fragmentShader='uniform sampler2D gymImage7; uniform mat4 gymMatrix7; uniform float gymSide7;\n'+s.fragmentShader;
  s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
  vec2 panel7=vec2(dot(wp.xz-vec2(447.643,131.763),vec2(.998896,-.046983))/1.169,(wp.y-9.)/1.49);
  vec2 jitter7=texture2D(pattern,(floor(panel7)+.5)/512.).rg-.5;
  vec2 warp7=(fract(panel7)-.5)*.0017+jitter7*.009;
  vec4 q7=gymMatrix7*vec4(wp,1.);
  vec2 uv7=q7.xy/max(.001,q7.w)*.5+.5+warp7;
  float visible7=step(.1,(wp.z-131.76)*gymSide7)*step(.001,q7.w);
  vec2 e7=min(uv7,1.-uv7);
  float mix7=smoothstep(.0,.032,min(e7.x,e7.y))*visible7;
  vec3 mirror7=texture2D(gymImage7,uv7).rgb;
  vec3 tint7=vec3(.68,.94,.88)*(.98+.14*jitter7.r);
  outgoingLight=mix(outgoingLight*.66,mirror7*tint7*.75+outgoingLight*.19,mix7);
  #include <opaque_fragment>`);
 }
 if(['gymGreen','gymTile','gymYellow','gymSoil','gymSeam','gymLED'].includes(k)){
  s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
  vec2 dir7=mat2(.998896,.046983,-.046983,.998896)*(wp.xz-vec2(447.643,131.763));
  vec2 cell7=${k==='gymLED'?'vec2(dir7.x,wp.y)*36.':k==='gymSoil'||k==='gymSeam'?'dir7*.51':'dir7*3.74'};
  vec2 aa7=max(vec2(.0001),fwidth(cell7)),ed7=abs(fract(cell7+.5)-.5);
  vec2 joint7=1.-smoothstep(vec2(.013),vec2(.013)+aa7,ed7);
  float dist7=1.-smoothstep(.03,.32,length(aa7));
  float rand7=texture2D(pattern,(floor(cell7+.5)+.5)/512.).r;
  float tone7=texture2D(pattern,wp.xz*.016).r;
  diffuseColor.rgb*=(.85+.16*rand7+.18*tone7)*(1.-.46*max(joint7.x,joint7.y)*dist7);
  diffuseColor.rgb*=.70+.3*smoothstep(44.,56.,abs(dir7.y));
  `);
 }
}


const crown11=new T.DataTexture(Uint8Array.from(atob(rawPixels("crown")),a=>a.charCodeAt(0)),1024,1024,T.RedFormat);
crown11.minFilter=crown11.magFilter=T.LinearFilter;crown11.needsUpdate=true;
function material(k){
 if(!D.palette[k])throw Error('未定义材质 '+k);const glass=['glass','skyglass','dark','distant','lake','reflectglass','reflectpane','libpane','mglass','mglass2','mglass3','aqua','solar','lyglass','mlwindow','ct9Glass','w10Aqua','w10Smoky','w11Blue','w11Pane','tjbGlaze','d7Tint','sc9Aqua','sc9Green','sc9Cloud','sc9Ash','sc9Pool','sc9Glass','m8Blue','m8Sky','m8Shade','m8Clear','t8Glaze'].includes(k),land=['grass','hills','turf','lawn','m8Turf'].includes(k);
 let m=new T.MeshStandardMaterial({color:D.palette[k],side:T.DoubleSide,roughness:glass?.22:.79,metalness:glass?.14:.016});
 if(k==='t13Light'){m.emissive.setHex(0xfffff7);m.emissiveIntensity=1.65}
 if(k==='t13Tile'){m.roughness=.46}
 if(k==='rail8'){m.metalness=.45;m.roughness=.24;m.color.setHex(0xb6b9b4)}
 if(k==='yxLamp8'){m.emissive.set(0xffc571);m.emissiveIntensity=.28}
 if(k==='bridgepane'||k==='tnglass'){m.transparent=true;m.depthWrite=false;m.opacity=k==='tnglass'?.61:.38;m.roughness=.18;m.metalness=.11}
 if(glass||k==='glow'||k==='sun'){m.emissive.set(D.palette[k]);m.emissiveIntensity=.23}
 m.onBeforeCompile=s=>{
  
  s.uniforms.pattern={value:noise};s.uniforms.clock=clock;s.uniforms.crown11={value:crown11};
  Object.assign(s.uniforms,skyUniforms);
  let surface=land?'grass':['street','road','streettop','m8Walk'].includes(k)?'road':['s12Deck','s12Zinc','s12Rake','ct9Roof','d7Roof','d7Patch','roof','curb','pave','tjbRoof','tjbCoping','riser','stonebase'].includes(k)?'roof':['t13Tile','t13Stone','m8Clay','stone','tread','footpath','sidewalk','edging','gwalk','tnpave','tnsole','fhdeck'].includes(k)?'stone':['sc9Blue','sc9Moss','sc9White','sc9Graphite','s12Clay','v8Rust','v8Render','w10Sill','w10Screen','w10Deck','w10Tint','w10Cut','ct9Red','ct9Cream','t8Stone','t8Shade','t8Beam','t8Tile','d7Honey','d7Frost','d7Base','d7Azure','d7Pink','d7Mint','d7Cream','sand','rose','ivory','column','ecru','dorm','city','plaster','mint','clay','xbrick','xtile','xcream','liyuan','xhall','limewash','gstone','gash','gwall','gsock','lytile','lyslab','mltile','mlgranite','tjbPearl','tjbButter','tjbGrey','tjbLink'].includes(k)?'wall':null;
  if(surface){
    s.uniforms.tileMap={value:tiles[surface]};
    s.uniforms.soilMap={value:soilMap};s.uniforms.baseHeight={value:baseHeight}
   }
  const relief=land||surface==='wall';
  if(relief)s.uniforms.fineNormal={value:land?tiles.lawnN:tiles.plasterN};
  if(land){
   s.uniforms.soilMap={value:soilMap};
   s.uniforms.lawnDetail={value:tiles.lawnDetail}
  }
  let wind=k.startsWith('wi10')&&k!=='wi10wood'?`
    float b10=wp.y*0.68+wp.x*.29+wp.z*.32;
    transformed.xz+=vec2(.043,.026)*sin(b10+clock*1.23)+.013*cos(wp.y*3.17+clock*2.8);` : ['flag','flag2','star'].includes(k)?`
    float u=max(0.,-dot(position.xz-vec2(384.5,-627.6),vec2(.99169,-.12864))-${k==='flag2'?'2.5':'0.'});
    transformed.z+=u*.11*sin(clock*4.8-u*2.5+position.y*.17);
    transformed.y+=u*.038*cos(clock*4.8-u*1.72);`:k==='foam'?`
    transformed.y+=max(0.,position.y-9.69)*.1*sin(clock*2.5+position.x*.9-position.z*.47);`:'';

  s.vertexShader='uniform float clock;varying vec3 wp;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n wp = position;'+wind);
  s.fragmentShader='uniform sampler2D crown11;\n'+(relief?'uniform sampler2D fineNormal;':'')+(land?'uniform sampler2D lawnDetail;':'')+(glass?skyGLSL:'')+(surface?'uniform sampler2D tileMap,soilMap,baseHeight;':'')+'uniform float clock;uniform sampler2D pattern;varying vec3 wp;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
  vec2 uvp=wp.xz+wp.y*vec2(.31,.87);
  ${(!land&&!glass&&k!=='lake')?`
   vec2 face12=vec2(wp.x+.817*wp.z,wp.y);
   float wash12=texture2D(pattern,face12*vec2(.00941,.0012)).r;
   float grain12=texture2D(pattern,face12*.034).r;
   float rain13=texture2D(pattern,face12*vec2(.0164,.000481)).r;
   float run13=smoothstep(.55,.88,.64*rain13+.36*wash12);
   diffuseColor.rgb*=.935+.083*wash12+.047*grain12;
   diffuseColor.rgb*=1.-.094*run13;
  `:''}
  ${['t13Wall','t13Ceil','t13Tile','t13Stone','tjbPearl','tjbSill','t8Shade','tj12Mud','tj12Dust','tj12Frame','tj12Bone','t8Beam'].includes(k)?`
   vec2 d13=wp.xz-vec2(309.881004,104.373018);
   vec2 room13=vec2(dot(d13,vec2(.7731985,-.6341641)),dot(d13,vec2(.6341641,.7731985)));
   if(room13.x>22.39&&room13.x<33.19&&room13.y>11.5&&room13.y<18.14&&wp.y>17.72&&wp.y<21.28){
    float reach13=smoothstep(11.7,18.13,room13.y);
    float edge13=min(min(abs(room13.x-22.49),abs(room13.x-32.92)),abs(room13.y-11.77));
    float contact13=min(abs(wp.y-17.79),abs(wp.y-21.12));
    float grad13=smoothstep(.005,.63,edge13+contact13);
    vec2 fixtures13=(room13-vec2(24.36,13.08))/vec2(3.41,2.63);
    vec2 lamp13=(fract(fixtures13+.5)-.5)*vec2(3.41,2.63);
    float glow13=exp(-dot(lamp13,lamp13)*1.38)*(.33+.66*smoothstep(19.,21.,wp.y));
    diffuseColor.rgb*=vec3(.98,.992,1.)*(.812+.188*reach13+.24*glow13)*(.78+.22*grad13);
   }
  `:''}
  float tex=texture2D(pattern,uvp*.003).r+texture2D(pattern,uvp*.032).r*.55+texture2D(pattern,uvp*.137).r*.35;
  diffuseColor.rgb *= 1.+(tex-.95)*${land?'.59':'.19'};

  ${surface?`
   vec3 norm=abs(normalize(cross(dFdx(wp),dFdy(wp))));
   vec2 tileUV=norm.y>.56?wp.xz:(norm.x>norm.z?wp.zy:wp.xy);
   vec2 panelPos=tileUV;tileUV*=${land?'.034':surface==='roof'?'.16':'.24'};
   vec2 gridPos=(wp.xz+vec2(1002.,1402.))/vec2(2404.,2204.);
   float elevation=dot(texture2D(baseHeight,gridPos).rg,vec2(652.8,2.55))-327.68;
   float clearance=abs(wp.y-elevation);
   float contact=texture2D(soilMap,(wp.xz+vec2(1000.,1400.))/2400.).r;
   diffuseColor.rgb*=1.-(1.-contact)*(1.-smoothstep(.35,3.9,clearance))*.81;
   float variation=smoothstep(.225,.745,texture2D(pattern,panelPos*.00035).r);
   vec2 secondary=tileUV*1.419+vec2(.41,.58);
   vec3 tone=mix(texture2D(tileMap,tileUV).rgb,texture2D(tileMap,secondary).rgb,variation);
   
   diffuseColor.rgb*=mix(vec3(1.),tone*1.52,${land?'.64':'.46'});
   ${land?`
    vec2 patchUV=mat2(.747,.665,-.665,.747)*wp.xz*.179;
    vec3 weeds=mix(texture2D(lawnDetail,wp.xz*.227).rgb,texture2D(lawnDetail,patchUV).rgb,variation);
    float dry=texture2D(pattern,wp.xz*.000154).r;
    float soil7=texture2D(pattern,wp.xz*vec2(.0013,.0021)).r;
    float straw7=smoothstep(.56,.85,.40*dry+.35*soil7+.25*tex*.55);
    float rain7=smoothstep(.21,.88,.55*variation+.45*soil7);
    diffuseColor.rgb*=mix(vec3(.80,.80,.73),vec3(.92,.94,.86),rain7);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.172,.146,.061)*(.41+.71*contact),straw7*.66);
    diffuseColor.rgb*=.93+.18*smoothstep(.26,.76,contact);
    float grain7=texture2D(pattern,wp.xz*vec2(.087,.126)).r;
    diffuseColor.rgb*=.79+.42*grain7;
    float gust8=texture2D(pattern,wp.xz*vec2(.011,.007)).r;
    float ochre8=smoothstep(.51,.83,.63*gust8+.37*soil7);
    diffuseColor.rgb*=mix(vec3(.94,1.,.93),vec3(1.22,.94,.81),ochre8);
    diffuseColor.rgb*=.85+.25*rain7+.085*grain7;
    float tuft9=texture2D(pattern,wp.xz*vec2(.31,.23)+.21*gust8).r;
    float patch9=smoothstep(.45,.78,mix(tuft9,soil7,.6));
    diffuseColor.rgb*=mix(vec3(.9,.95,.89),vec3(1.26,1.08,.94),patch9);
    float lichen10=texture2D(pattern,wp.xz*.023+gust8*.002).r;
    float dry10=smoothstep(.46,.69,.36*dry+.24*lichen10+.25*gust8+.15*soil7);
    diffuseColor.rgb*=mix(vec3(.76,.85,.89),vec3(1.18,.94,.83),dry10);
    vec2 lawnVec11=mat2(.81,.586,-.586,.81)*wp.xz;
    float furrow11=.5+.5*sin(lawnVec11.x*1.664+.18*sin(lawnVec11.y*.49));
    float ochre11=smoothstep(.08,.92,texture2D(pattern,lawnVec11*.00049).r);
    float tufts11=texture2D(pattern,lawnVec11*.043).r;
    diffuseColor.rgb*=.84+.17*lichen10+.042*furrow11;
    diffuseColor.rgb*=mix(vec3(.816,.96,.877),vec3(1.13,1.,.993),ochre11);
    vec2 sodUV12=wp.xz+vec2(.229*sin(wp.z*1.33),.31*sin(wp.x*1.64));
    float track12=texture2D(pattern,sodUV12*.00246).r;
    float sod12=texture2D(pattern,sodUV12*.01682).r;
    float ground12=texture2D(pattern,sodUV12*.073).r;
    float wear12=smoothstep(.54,.791,.54*track12+.27*sod12+.19*ground12);
    vec2 turf13=mat2(.768,.64,-.64,.768)*sodUV12;
    float damp13=texture2D(pattern,turf13*.000672).r;
    float straw13=texture2D(pattern,turf13*vec2(.062,.017)+.003*sod12).r;
    diffuseColor.rgb*=mix(vec3(.83,.91,.976),vec3(1.07,1.01,.94),damp13);
    diffuseColor.rgb+=vec3(.033,.021,.006)*smoothstep(.61,.94,straw13)*wear12;
    diffuseColor.rgb*=.843+.152*tufts11+.146*ground12;
    diffuseColor.rgb=mix(diffuseColor.rgb,diffuseColor.rgb*vec3(1.47,1.029,.803),wear12*.8);
    diffuseColor.rgb*=mix(vec3(.84,.916,.98),vec3(1.05,.99,.924),sod12);
    diffuseColor.rgb*=mix(vec3(1.),vec3(.91,.89,.77),smoothstep(.0,.65,1.-contact));
    diffuseColor.rgb*=mix(vec3(.56,.76,.79),vec3(1.15,.98,.90),dry);
    diffuseColor.rgb*=mix(vec3(.95),weeds*2.15,.64)*(.87+.23*variation);
   `:surface==='wall'?`
    float drip=texture2D(pattern,panelPos*vec2(.006,.00031)).r;
    float wear=texture2D(pattern,panelPos*.00082).r;
    diffuseColor.rgb*=.82+.18*drip+.16*wear;
    diffuseColor.rgb*=1.-(.12+.19*drip)*(1.-smoothstep(.09,1.25,clearance))*(1.-norm.y);
    vec2 f=panelPos*vec2(3.2,5.8);
    vec2 seam=abs(fract(f)-.5);
    float joint=smoothstep(.44,.49,max(seam.x,seam.y))*(1.-smoothstep(.07,.44,fwidth(f.y)));
    diffuseColor.rgb*=1.-.21*joint;
    float depth7=length(cameraPosition-wp);
    float boundary7=1.-smoothstep(.04,.45,fwidth(f.x)+fwidth(f.y));
    vec2 index7=floor(f+.5);
    float ceramic7=texture2D(pattern,(index7+.5)/512.).r;
    float pleat7=texture2D(pattern,panelPos*vec2(.024,.00037)).r;
    float damp7=1.-smoothstep(.14,2.+2.31*wear,clearance);
    float shadow7=(1.-norm.y)*(1.-smoothstep(110.,290.,depth7));
    float stripe7=smoothstep(.54,.87,.39*wear+.34*pleat7+.27*drip);
    diffuseColor.rgb*=1.+shadow7*((ceramic7-.5)*.115*boundary7-.13*stripe7-.14*damp7);
    diffuseColor.rgb*=mix(vec3(1.),vec3(.84,.86,.78),damp7*stripe7*shadow7);
    diffuseColor.rgb*=1.-shadow7*.097*(1.-clamp(wear,.0,1.));
    vec2 streak8=panelPos*vec2(.053,.0032);
    float mottling10=texture2D(pattern,panelPos*.0043).r;
    float runner10=texture2D(pattern,vec2(panelPos.x*.03,panelPos.y*.00041)+.00017*mottling10).r;
    float damp10=smoothstep(.49,.77,.48*mottling10+.52*runner10);
    diffuseColor.rgb*=mix(vec3(1.),vec3(.77,.78,.727),damp10*shadow7*(.5+damp7*.55));
    float wallGroup11=texture2D(pattern,(floor(vec2(panelPos.x*.022,wp.y*.047))+.5)/512.).r;
    float warm11=texture2D(pattern,(floor(panelPos*vec2(.092,.086))+.5)/512.).r;
    float stain11=texture2D(pattern,vec2(panelPos.x*.021,wp.y*.0014)).r;
    float mineral11=smoothstep(.53,.79,(stain11*.55+drip*.28+wallGroup11*.17))*shadow7;
    diffuseColor.rgb*=mix(vec3(.864,.899,.932),vec3(1.061,1.015,.948),.64*wallGroup11+.36*warm11);
    diffuseColor.rgb*=1.-.24*mineral11*(.37+.63*damp7);
    float seam9=texture2D(pattern,panelPos*vec2(.31,.081)).r;
    diffuseColor.rgb*=1.+.124*(seam9-.5)*shadow7;
    float porous8=texture2D(pattern,streak8).r;
    float lanes8=texture2D(pattern,panelPos*vec2(.15,.047)).r;
    float rainmark8=smoothstep(.51,.87,.53*porous8+.27*pleat7+.20*wear);
    diffuseColor.rgb*=1.+shadow7*(.08*(lanes8-.5)-.143*rainmark8*(.63+damp7));
   `:''}
  `:''}
  ${glass?`vec3 I=normalize(wp-cameraPosition);vec3 r=reflect(I,normalize(cross(dFdx(wp),dFdy(wp))));
  
  ${k==='lake'?`
   float h=texture2D(pattern,wp.xz*.003+clock*vec2(.0009,.0004)).r-.5;
   float j=texture2D(pattern,wp.xz*.016+clock*vec2(-.001,.001)).r-.5;
   r=normalize(r+vec3(h*.08,h*.11+j*.12,j*.08));`:''}
  ${['glass','skyglass','reflectpane','reflectglass','lyglass','mlwindow','ct9Glass','w10Aqua','w10Smoky','w11Blue','w11Pane','tjbGlaze','d7Tint','sc9Aqua','sc9Green','sc9Cloud','sc9Ash','sc9Pool','sc9Glass'].includes(k)?`
   float tint=texture2D(pattern,(floor(wp.xz*.45)+floor(wp.y*.265)*vec2(31.,97.)+.5)/512.).r;
   float fresnel=pow(1.-clamp(dot(r-I,r-I)*.25,0.,1.),3.);
   float interior=texture2D(pattern,(floor(wp.xz*.18)+floor(wp.y*.265)*vec2(7.,41.)+.5)/512.).r;
   vec3 side11=normalize(cross(dFdx(wp),dFdy(wp)));
   vec3 slide11=normalize(vec3(side11.z,.00001,-side11.x));
   vec2 roomUV11=vec2(dot(wp,slide11),wp.y)/vec2(3.32,3.53);
   vec2 key11=floor(roomUV11);
   float pane11=texture2D(pattern,(key11+vec2(27.5,83.5))/512.).r;
   float linen11=texture2D(pattern,(key11+vec2(37.5,32.5))/512.).r;
   vec2 par11=fract(roomUV11-vec2(dot(I,slide11),I.y)*.18/(.38+abs(dot(I,side11))));
   float hem11=smoothstep(.09,.91,linen11)*.84;
   float shade11=1.-smoothstep(hem11,hem11+.012,1.-par11.y);
   float curtain11=smoothstep(.54,.8,pane11)*(1.-smoothstep(.02+.36*linen11,.047+.36*linen11,min(par11.x,1.-par11.x)));
   float fold13=1.-smoothstep(.01,.069,fwidth(par11.x));
   float curtainTex11=.808+(.137*cos(88.*par11.x)+.064*sin(127.*par11.x))*fold13;
   float visible11=(1.-smoothstep(22.,90.,distance(wp,cameraPosition)))*(1.-abs(side11.y))*(1.-fresnel);
   diffuseColor.rgb*=(.35+.39*tint+.46*interior+.17*pane11);
   diffuseColor.rgb+=visible11*(vec3(.081,.073,.056)*curtain11*curtainTex11+vec3(.035,.037,.033)*shade11*smoothstep(.49,.71,linen11));
   float room12=smoothstep(.29,.716,.6*linen11+.4*pane11);
   diffuseColor.rgb*=.808+.223*room12;
   float blinds13=1.-smoothstep(.007,.034,fwidth(par11.y));
   float ven13=smoothstep(.56,.73,linen11)*shade11*visible11;
   diffuseColor.rgb+=vec3(.051,.055,.053)*ven13*(.9+.37*blinds13*cos(par11.y*192.));
   diffuseColor.rgb+=vec3(.012,.019,.024)*(1.-room12);
   diffuseColor.rgb+=vec3(.068,.051,.032)*visible11*curtainTex11*smoothstep(.77,.9,pane11);
   diffuseColor.rgb*=1.-.27*visible11*(1.-smoothstep(.019,.149,min(par11.x,1.-par11.x)));
   diffuseColor.rgb+=vec3(.016,.023,.031)*(.6+fresnel)*smoothstep(-.18,.06,r.y);
   diffuseColor.rgb+=clouds(normalize(r+vec3(0.,.095,0.)))*(.021+.057*fresnel)*smoothstep(-.16,.05,r.y);
   r.y+=.015*(tint-.5);`:''}
  float mask=smoothstep(-.045,.19,r.y);
  vec3 reflection=clouds(r);
  diffuseColor.rgb=mix(diffuseColor.rgb,reflection,mask*${k==='lake'?'.48':k==='libpane'?'.063':'.27'});

  diffuseColor.rgb*=.68+.35*smoothstep(-.1,.04,r.y);`:''}
  ${k==='stone'||k==='tread'?'vec2 p=abs(fract(uvp*.67)-.5);diffuseColor.rgb*=1.-.19*smoothstep(.47,.5,max(p.x,p.y));':''}`)
  if(relief)s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
   vec2 grain=texture2D(fineNormal,panelPos*${land?'.227':'.37'}).xy*2.-1.;
   ${land?`
   vec2 secondGrain=texture2D(fineNormal,patchUV).xy*2.-1.;
   grain=mix(grain,mat2(.747,-.665,.665,.747)*secondGrain,variation);`:`
   grain=mix(grain,texture2D(fineNormal,panelPos*.52503+vec2(.41,.58)).xy*2.-1.,variation);`}
   vec3 du=norm.y>.56?vec3(grain.x,0.,grain.y):norm.x>norm.z?vec3(0.,grain.y,grain.x):vec3(grain.x,grain.y,0.);
   normal=normalize(normal+(mat3(viewMatrix)*du)*${land?'.51':'.23'});
  `);
  if(['gwalk','sidewalk','footpath'].includes(k)){
    s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
     vec2 flagstone=wp.xz*vec2(1.23,1.91);
     vec2 margin=abs(fract(flagstone)-.5);
     vec2 footprint=max(fwidth(flagstone),vec2(.0005));
     vec2 grout=1.-smoothstep(vec2(.005),vec2(.005)+footprint,margin);
     float seam=max(grout.x,grout.y)*(1.-smoothstep(.03,.21,max(footprint.x,footprint.y)));
     float value=texture2D(pattern,(floor(flagstone)+.5)/512.).r;
     diffuseColor.rgb*=(.89+.14*value)*(1.-.29*seam);
     if(wp.x>479.&&wp.x<550.&&wp.z>134.&&wp.z<219.&&wp.y<10.32){
       vec2 local11=mat2(.677,.736,-.736,.677)*(wp.xz-vec2(511.,194.));
       vec2 bricks11=local11*vec2(3.27,6.38);
       bricks11.x+=.5*mod(floor(bricks11.y),2.);
       vec2 edge11=abs(fract(bricks11)-.5);
       vec2 footprint11=fwidth(bricks11);
       vec2 gap11=smoothstep(vec2(.478)-footprint11*.64,vec2(.49)+footprint11*.32,edge11);
       float mix11=texture2D(pattern,(floor(bricks11)+.5)/512.).r;
       float bright11=abs(local11.y+.365);
       vec3 tint11=mix(vec3(.694,.461,.418),vec3(.84,.799,.74),smoothstep(.12,.94,mix11));
       if(bright11<.198&&abs(local11.x)<10.&&wp.x>504.)tint11=vec3(1.18,.829,.427)*(.94+.071*cos(local11.y*149.));
       diffuseColor.rgb*=mix(vec3(1.),tint11,.86)*(1.-.42*max(gap11.x,gap11.y)*(1.-smoothstep(.05,.59,length(footprint11))));
     }`);
   }
   if(k==='stone')s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    if(wp.x>170. && wp.x<214. && wp.z< -412. && wp.z> -451. && wp.y<12.43){
      vec2 local8=mat2(.789,-.614,.614,.789)*(wp.xz-vec2(185.,-430.));
      vec2 tc=local8*6.35;
      if(abs(local8.y)<.56&&abs(local8.x)<6.4){tc=local8*1.45;diffuseColor.rgb*=vec3(.76,.73,.71);}
      vec2 pad=abs(fract(tc)-.5);
      vec2 aa=max(fwidth(tc),vec2(.002));
      vec2 grout6=1.-smoothstep(vec2(.019),vec2(.019)+aa,pad);
      float d6=texture2D(pattern,(floor(tc)+.5)/512.).r;
      diffuseColor.rgb*=(.77+.42*d6)*(1.-.82*max(grout6.x,grout6.y)*(1.-smoothstep(.1,.6,length(aa))));
    }`);
   if(k==='street')s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
    if(wp.z>173. && wp.z<353. && wp.x>267. && wp.x<522. && length(wp.xz-vec2(444.,132.))>77.){
        vec2 pt8=wp.xz-vec2(444.,132.);
        float dist8=length(pt8);
        vec2 lane8=vec2(dist8,atan(pt8.x,pt8.y)*132.);
        if(wp.x>445. && wp.x<467. && wp.z>214. && (wp.z<258.7 || wp.z>264.))lane8=vec2(wp.x-.065*wp.z,wp.z+.065*wp.x);
        vec2 t8=lane8/vec2(3.14,4.78);
        vec2 dd8=max(fwidth(t8),vec2(.00001));
        vec2 joints8=1.-smoothstep(vec2(.0012),vec2(.0012)+dd8,abs(fract(t8+.5)-.5));
        float tile8=texture2D(pattern,(floor(t8)+.5)/512.).r;
        float broad8=texture2D(pattern,wp.xz*.0049).r;
        float marks8=texture2D(pattern,lane8*vec2(.046,.0031)).r;
        float groove8=sin(lane8.y*238.)*(1.-smoothstep(.003,.019,fwidth(lane8.y)));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.146,.145,.14),.38)*vec3(2.05,2.012,1.978)*(.748+.17*tile8+.178*broad8+.128*marks8+.044*groove8);
        float fleck11=texture2D(pattern,wp.xz*.221).r;
        float repair11=texture2D(pattern,wp.xz*.0011).r;
        float scuff11=texture2D(pattern,lane8*vec2(.0081,.0004)).r;
        diffuseColor.rgb*=.7+.235*repair11+.22*scuff11+.127*fleck11;
        float wear8=smoothstep(.22,.75,texture2D(pattern,wp.xz*.016).r);
        float road8=abs(129.6-dist8);
        float shoulder8=(1.-smoothstep(0.,.76,abs(road8-2.27)))*smoothstep(455.,464.,wp.x)*(1.-smoothstep(486.,496.,wp.x));
        diffuseColor.rgb*=1.-.33*max(joints8.x,joints8.y)*(1.-smoothstep(.008,.065,length(dd8)))-.27*wear8*shoulder8;
      }else if(wp.z>-190. && wp.z<315. && wp.x>50. && wp.x<571.){
      vec2 cut6=wp.xz;
      if (wp.x>354. && wp.z>45.) {
       vec2 radial=wp.xz-vec2(442.,132.);
       cut6=vec2(length(radial),atan(radial.y,radial.x)*82.);
      } else cut6=wp.z>.389*wp.x-38.?mat2(.932,-.362,.362,.932)*wp.xz:mat2(.63,-.777,.777,.63)*wp.xz;
      vec2 tiling=cut6/vec2(4.1,5.32);
      float grime7=texture2D(pattern,cut6*vec2(.002,.034)).r;
      float pavement7=sin(153.*cut6.x)*.03*(1.-smoothstep(.007,.03,fwidth(cut6.x)));
      float track7=smoothstep(.48,.68,grime7)*smoothstep(.11,.38,abs(fract(tiling.y)-.5));
      diffuseColor.rgb*=1.+pavement7-.12*track7;
      vec2 margin=abs(fract(tiling+.5)-.5);
      vec2 dd=max(fwidth(tiling),vec2(.00001));
      vec2 seams=1.-smoothstep(vec2(.0013),vec2(.0013)+dd,margin);
      float patch6=texture2D(pattern,(floor(tiling+.5)+.5)/512.).r;
      float wear6=texture2D(pattern,wp.xz*.0081).r;
      diffuseColor.rgb*=vec3(1.13,1.113,1.092)*(.82+.22*patch6+.18*wear6)*(1.-.21*max(seams.x,seams.y)*(1.-smoothstep(.01,.06,length(dd))));
    }`);
   if(['grass','street','footpath','gwalk','sidewalk','road','lawn','stone','stonebase','hills','pave','tread','edging','curb'].includes(k)){
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 grid11=(wp.xz+vec2(570.,625.))/1200.;
     float cc11=texture2D(crown11,grid11).r*step(.0,min(min(grid11.x,grid11.y),1.-max(grid11.x,grid11.y)));
     float hi11=texture2D(pattern,wp.xz*.012+.000071*sin(clock*1.14+wp.z)).r;
     float med11=texture2D(pattern,wp.xz*.0035).r;
     float branch11=texture2D(pattern,wp.xz*.037+sin(clock*.79+wp.z*.63)*.00015).r;
     float patch11=smoothstep(.2,.79,hi11*.39+med11*.42+branch11*.19);
     outgoingLight*=1.-cc11*(.215+.42*patch11);
     outgoingLight+=vec3(.003,.006,.008)*cc11;
     outgoingLight*=mix(vec3(1.),vec3(.87,.957,1.03),cc11);
     #include <opaque_fragment>`);
   }
   if(k.startsWith('gym'))gymMaterial7(s,k);if(k==='lake')addWaterShader(s);
 if(['tnwall','tnlight','tnmetal','tnsign','tnrail','tnpave','tnsole','tnglass'].includes(k)){
    s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    float local5=smoothstep(8.95,7.66,wp.y);
    float pools=pow(.5+.5*cos(6.283185*(wp.z+295.5)/4.8333),1.55);
    float ao5=1.-.46*exp(-abs(wp.y-4.12)*3.)-.36*smoothstep(3.28,3.92,abs(wp.x-352.));
    vec3 room=diffuseColor.rgb*(.33+.24*pools+.16*smoothstep(4.2,7.5,wp.y))*max(.38,ao5)*vec3(1.04,1.02,.97);
    outgoingLight=mix(outgoingLight,room+.07*outgoingLight,local5);
    ${k==='tnlight'?'outgoingLight=vec3(2.4,2.3,2.1);':''}
    #include <opaque_fragment>`.replace('smoothstep(8.95,7.66,wp.y)','(1.-smoothstep(7.66,8.95,wp.y))'));
 }
 if(k.startsWith('wi10')&&k!=='wi10wood'){
  s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`
    float scatter10=.42+.58*texture2D(pattern,wp.xz*.07+wp.y*.16).r;
    outgoingLight=outgoingLight*(.62+.41*scatter10)+diffuseColor.rgb*.18*scatter10;
    #include <opaque_fragment>`);
 }
 if(['hedge5','hedge6','mlLeaf','mlLeaf2','mlLeaf3'].includes(k)){
    s.fragmentShader=s.fragmentShader.replace('#include <roughnessmap_fragment>',`#include <roughnessmap_fragment>
     vec2 hedgeUV=wp.xz+wp.y*vec2(.73,.39);
     float twig7=texture2D(pattern,hedgeUV*vec2(.137,.164)).r;
     float branch7=texture2D(pattern,hedgeUV*.013).r;
     diffuseColor.rgb*=vec3(.91,.96,.93)*(.31+.62*twig7+.48*branch7);
     diffuseColor.rgb*=.81+.33*smoothstep(.0,.9,abs(normalize(cross(dFdx(wp),dFdy(wp))).y));`);
   }
   if(k.startsWith('mglass'))addMuseumShader(s);
  if(['glass','skyglass','reflectpane','reflectglass','libpane','aqua','lyglass','mlwindow','ct9Glass','w10Aqua','w10Smoky','w11Blue','w11Pane','tjbGlaze','d7Tint','sc9Aqua','sc9Green','sc9Cloud','sc9Ash','sc9Pool','sc9Glass'].includes(k))reflectHeights(s,k);
  if(surface&&surface!=='wall'&&surface!=='roof')groundHeights(s);
 };
 m.customProgramCacheKey=()=>k;mat[k]=m;return m
}
function skyDome(){
 const uniforms={...skyUniforms,zen:{value:new T.Color()},hz:{value:new T.Color()},light:{value:new V()},pattern:{value:noise}};
 let m=new T.ShaderMaterial({uniforms,side:T.BackSide,depthWrite:false,vertexShader:'varying vec3 v;void main(){v=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:skyGLSL+`varying vec3 v;uniform vec3 zen,hz,light;uniform sampler2D pattern;
 void main(){vec3 d=normalize(v);float y=max(d.y,0.);vec2 p=d.xz/(y+.055)*vec2(.008,.017);
 float n=texture2D(pattern,p).r*.58+texture2D(pattern,p*2.37).r*.28+texture2D(pattern,p*6.22).r*.14;
 vec3 c=mix(hz,zen,1.-exp(-y*3.2));
 c=mix(c,hz*1.05,smoothstep(.48,.79,n)*smoothstep(.025,.26,y)*.57);
 float f=max(dot(light,d),0.);c+=hz*(pow(f,18.)*.62+pow(f,114.)*.57+pow(f,3000.)*3.);
 c=mix(hz,clouds(d),smoothstep(-.035,.13,d.y));gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
 sky=new T.Mesh(new T.SphereGeometry(5500,48,28),m);sky.renderOrder=3;scene.add(sky)
}
let seed=281;function rnd(){return(seed=seed*16807%2147483647)/2147483647}
// Irregular layered crowns, local-coordinate limbs and clustered foliage.
// All dimensions are relative to the stored tree height.
function crownMap(k){
 const canvas=document.createElement('canvas'),g=canvas.getContext('2d');
 canvas.width=canvas.height=768;
 let input=7735530+k*83;
 const rn=()=>((input=Math.imul(1664525,input)+1013904223>>>0)/4294967296);
 const pine=k===1,hue=[88,108,77,30,352][k];
 g.scale(1.5,1.5);
 function leaf(x,y,t,w,len,light,base){
   const a=Math.cos(t),b=Math.sin(t),ex=x+len*a,ey=y+len*b;
   const dx=w*b,dy=-w*a;
   g.fillStyle='hsl('+base+','+(pine?29:39)+'%,'+light+'%)';
   g.beginPath();g.moveTo(x,y);
   g.bezierCurveTo(x+dx+a*2,y+dy+b*2,ex+dx-.36*len*a,ey+dy-.36*len*b,ex,ey);
   g.quadraticCurveTo(x-dx*1.45+len*a*.55,y-dy*1.45+len*b*.55,x,y);g.fill();
   if(!pine){g.strokeStyle='rgba(232,224,134,.3)';g.lineWidth=.45;g.beginPath();g.moveTo(x,y);g.lineTo(ex,ey);g.stroke()}
 }
 const clusters=[];
 for(let i=0;i<37;i++){
  const th=i*2.39996+rn()*.32;
  const d=Math.sqrt(rn())*(173+18*Math.sin(th*5+k)+17*Math.cos(3*th));
  const x=253+Math.cos(th)*d,y=243+Math.sin(th)*d;
  g.beginPath();g.moveTo(254,329);g.quadraticCurveTo(218+rn()*72,275,x,y);
  g.strokeStyle='rgba(55,46,31,.85)';g.lineWidth=.91+rn()*2.42;g.stroke();
  clusters.push([x,y,th,30+rn()*36,hue+rn()*16-8,19+rn()*15+(260-y)*.029]);
 }
 clusters.sort((a,b)=>b[1]-a[1]);
 for(const [x,y,t,l,h,light] of clusters){
  for(let i=0;i<9;i++){
   let angle=t+2.4*i+.2*rn(),a=Math.cos(angle),b=Math.sin(angle),d=l*(.44+.59*rn());
   const ex=x+a*d,ey=y+b*d;
   g.strokeStyle='rgba(62,62,31,.95)';g.lineWidth=1.23;g.beginPath();g.moveTo(x,y);g.lineTo(ex,ey);g.stroke();
   for(let f=1;f<=12;f++){
    let r=f/12,sign=f%2?1:-1;
    let u=x+r*a*d,v=y+r*b*d;
    if(u<20||u>490||v<20||v>488)continue;
    const len=(pine?13:9)+rn()*10;
    leaf(u,v,angle+sign*(.35+rn()*.99),pine?1.64:2.57+2.21*rn(),len,light+9*r+rn()*12-5,h+rn()*12-6);
   }
  }
 }
 const tex=new T.CanvasTexture(canvas);tex.colorSpace=T.SRGBColorSpace;tex.anisotropy=6;return tex;
}
function crownGeometry(k){
 const p=[],normal=[],uv=[],branch=[],pine=k===1,shrub=k===4;
 function spray(x,y,z,a,w,h,tilt){
  const sin=Math.sin(a),cos=Math.cos(a),v=Math.sin(tilt),f=Math.cos(tilt);
  for(let [i,j] of [[-1,-1],[1,-1],[0,0],[1,-1],[1,1],[0,0],[1,1],[-1,1],[0,0],[-1,1],[-1,-1],[0,0]]){
   const tx=x+w*i*cos-h*j*v*sin,tz=z+w*i*sin+h*j*v*cos,ty=y+j*h*f;
   const rise=i===0?.45*Math.min(w,h):0;
   p.push(tx+rise*f*sin,ty+rise*v,tz-rise*f*cos);uv.push((i+1)/2,(j+1)/2);
   const n=new V(tx*.83,.094+(ty-.50)*.63,tz*.83).normalize();
   normal.push(n.x,n.y,n.z)
  }
 }
 function limb(a,b,r,t,sides){
   const axis=b.clone().sub(a).normalize(),x=new V().crossVectors(axis,new V(0,0,1)).normalize(),y=new V().crossVectors(axis,x);
   function end(c,r,j){let th=j*6.2832/sides;return c.clone().addScaledVector(x,r*Math.cos(th)).addScaledVector(y,r*Math.sin(th)).toArray()}
   for(let j=0;j<sides;j++)branch.push(...end(a,r,j),...end(a,r,j+1),...end(b,t,j),...end(b,t,j),...end(a,r,j+1),...end(b,t,j+1))
 }
 limb(new V(0,-.07,0),new V(0,pine?.96:.76,0),.017,.005,7);
 let count=pine?26:24;
 for(let i=0;i<count;i++){
   let l=i/(count-1),a=i*2.39996+k+(rnd()-.5)*.38;
   let y=(pine?.32:shrub?.14:.43)+l*(pine?.6:shrub?.72:.43)+rnd()*.044;
   let w=(pine?.203-.144*l:.153+rnd()*.082),h=(pine?.117:.163)+rnd()*.045;
   let d=(pine?.131*(1-l):.112+.086*Math.sin(l*3.14))*(.73+rnd()*.52);
   if(i%4===0)d*=.4;
   const x=d*Math.cos(a),z=d*Math.sin(a);
   spray(x,y,z,a+1.42+(rnd()-.5)*1.04,w,h,(i%3===0?.63:.10)+rnd()*.40);
   if(!shrub&&i%2===1)limb(new V(0,Math.max(.235,y-(pine?.065:.22)),0),new V(x,y,z),pine?.006:.010,.0018,3)
 }
 for(let j=0;j<3;j++)spray(0,.85+rnd()*.046,0,j*1.95,pine?.078:.193,pine?.145:.153,j===2?.75:.21);
 let geo=new T.BufferGeometry(),wood=new T.BufferGeometry();
 geo.setAttribute('position',new T.Float32BufferAttribute(p,3));geo.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 geo.setAttribute('normal',new T.Float32BufferAttribute(normal,3));
 wood.setAttribute('position',new T.Float32BufferAttribute(branch,3));wood.computeVertexNormals();
 return [geo,wood]
}
// Detail layers for nearby stands. Parent matrices come from the original grove,
// including its thinning pass, so the new branches never plant additional trees.
const woody7=[],lastStand7=new V(1e6,1e6,1e6);
let meadow7,meadowKey7='';
function twigTexture7(k,rand){
 const canvas=document.createElement('canvas');canvas.width=canvas.height=384;
 const c=canvas.getContext('2d'),hue=[88,106,73,27,337][k];
 function stalk(x,y,u,v,w){
  c.strokeStyle='#503f29';c.lineWidth=w;c.beginPath();c.moveTo(x,y);c.lineTo(u,v);c.stroke()
 }
 function leaf(x,y,a,w,l){
  c.save();c.translate(x,y);c.rotate(a);const light=24+rand()*21;
  const h=hue+rand()*24-12,s=25+rand()*28;
  const gradient=c.createLinearGradient(-w,0,w,0);
  gradient.addColorStop(0,'hsl('+h+','+s+'%,'+(light-7)+'%)');
  gradient.addColorStop(.52,'hsl('+h+','+s+'%,'+(light-2)+'%)');
  gradient.addColorStop(.56,'hsl('+h+','+s+'%,'+(light+8)+'%)');
  gradient.addColorStop(1,'hsl('+h+','+s+'%,'+light+'%)');
  c.fillStyle=gradient;c.beginPath();c.moveTo(0,0);
  c.bezierCurveTo(-w,-l*.24,-w*.72,-l*.67,0,-l);
  c.bezierCurveTo(w*.78,-l*.58,w*.93,-l*.29,0,0);c.fill();c.restore()
 }
 stalk(191,371,196,84,3.25);
 for(let i=0;i<10;i++){
  const dir=i%2===0?1:-1,x=192+i*.41,y=334-i*24;
  const u=x+(89+rand()*48)*dir*(1-i*.032),v=y-39-rand()*38;
  stalk(x,y,u,v,1.96);
  for(let j=1;j<=8;j++){
   const a=j*.121,b=a*(u-x)+x,d=y+a*(v-y);
   leaf(b,d,dir*(j%2?.25:1.75)+rand()*.58,k===1?3:6+rand()*6,20+rand()*25)
  }
  leaf(u,v,.74*dir,12,38)
 }
 for(let i=0;i<7;i++)leaf(194,88-i*3,(i-3)*.43,9,29+rand()*22);
 const t=new T.CanvasTexture(canvas);t.colorSpace=T.SRGBColorSpace;t.anisotropy=2;return t
}
function standDetail7(k,rows,m,wm){
 let state=729+17*k;
 function rand(){state=(Math.imul(1664525,state)+1013904223)>>>0;return state/4294967296}
 const a=[],uv=[],n=[],wood=[];
 function tapered(x,y,r,t,s=5){
  const d=y.clone().sub(x).normalize(),i=d.clone().cross(new V(0,0,1)).normalize(),j=i.clone().cross(d);
  function rim(p,w,q){return p.clone().addScaledVector(i,w*Math.cos(q*6.283185/s)).addScaledVector(j,w*Math.sin(q*6.283185/s)).toArray()}
  for(let f=0;f<s;f++){
   const A=rim(x,r,f),B=rim(x,r,f+1),C=rim(y,t,f+1),D=rim(y,t,f);
   wood.push(...A,...B,...C,...A,...C,...D)
  }
 }
 function fan(P,ang,sz,tilt){
  const F=new V(Math.cos(ang),0,Math.sin(ang)),Q=new V(-F.z,0,F.x);
  const up=F.clone().multiplyScalar(Math.cos(tilt));up.y=Math.sin(tilt);
  const N=F.clone().multiplyScalar(.64);N.y=.77;
  for(const [u,v] of [[-1,0],[1,0],[0,.5],[1,0],[1,1],[0,.5],[1,1],[-1,1],[0,.5],[-1,1],[-1,0],[0,.5]]){
   const p=P.clone().addScaledVector(up,v*sz).addScaledVector(Q,u*sz*.43);
   p.y+=sz*v*(.14-.127*u*u-.13*v);
   const lean13=N.clone().addScaledVector(Q,u*.45).addScaledVector(F,.39*(v-.42)).normalize();
   a.push(...p.toArray());uv.push(.5+.5*u,v);n.push(...lean13.toArray())
  }
 }
 const pine=k===1;
 for(let i=0;i<13;i++){
  const angle=i*2.4+rand()*.9;
  const height=(pine?.245:.224)+i*.045;
  const arm=new V(Math.cos(angle),0,Math.sin(angle));
  const pivot=new V(0,height,0);
  const knot=pivot.clone().addScaledVector(arm,.044+rand()*.029);knot.y+=.074;
  const tip=knot.clone().addScaledVector(arm,pine?.033:.050+rand()*.043);tip.y+=.051+rand()*.059;
  tapered(pivot,knot,.0087,.0058,6);tapered(knot,tip,.0058,.0033,5);
  for(let j=0;j<3;j++){
   const theta=angle+(j-1)*.77+(rand()-.5)*.34;
   const shoot=new V(Math.cos(theta),0,Math.sin(theta));
   const base=j===1?knot:tip;
   const end=base.clone().addScaledVector(shoot,.048+rand()*.048);end.y+=.034+rand()*.057;
   tapered(base,end,.0035,.0011,4);
   for(let z=0;z<4;z++){
    const tip10=end.clone().addScaledVector(new V(Math.cos(theta+z*1.48),rand()-.27,Math.sin(theta+z*1.48)),.019+.066*rand());
    tapered(end,tip10,.00184,.00039,3);
    fan(tip10,theta+z*1.49,.056+rand()*.058,-.79+rand()*2.19)
   }
  }
 }
 for(let i=0;i<6;i++){
  const a=i*1.047+rand()*.5;
  tapered(new V(0,.017+rand()*.014,0),new V(.026*Math.cos(a),.001,.026*Math.sin(a)),.0137,.005,7)
 }
 const leaves=new T.BufferGeometry(),limbs=new T.BufferGeometry();
 leaves.setAttribute('position',new T.Float32BufferAttribute(a,3));
 leaves.setAttribute('normal',new T.Float32BufferAttribute(n,3));
 leaves.setAttribute('uv',new T.Float32BufferAttribute(uv,2));
 limbs.setAttribute('position',new T.Float32BufferAttribute(wood,3));limbs.computeVertexNormals();
 const paint=m.clone();paint.map=twigTexture7(k,rand);paint.alphaTest=.26;
 paint.customProgramCacheKey=()=>"twig-detail-v10";
 paint.onBeforeCompile=s=>{
   s.uniforms.clock=clock;
   s.vertexShader='uniform float clock;\n'+s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
    float phase10=dot(instanceMatrix[3].xz,vec2(.26,.091));
    transformed.x+=uv.y*.0124*sin(clock*1.64+phase10+position.y*7.);
    transformed.z+=uv.y*.0058*sin(clock*2.2+phase10+position.x*8.);`);
   s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal*=faceDirection;');
 };
 const twigs=new T.InstancedMesh(leaves,paint,220),branches=new T.InstancedMesh(limbs,wm,220);
 for(const obj of [twigs,branches]){
  obj.receiveShadow=true;obj.castShadow=false;obj.frustumCulled=false;obj.count=0;obj.visible=false;
  obj.instanceMatrix.setUsage(T.DynamicDrawUsage);scene.add(obj)
 }
 woody7.push({twigs,branches,rows})
}
function blades7(){
 const g=new T.BufferGeometry(),v=[],c=[];
 for(let i=0;i<16;i++){
  const a=6.283*i*.38197,w=.0024+.0009*(i%4),l=.043+Math.abs(Math.sin(i*2.35))*.056;
  const x=Math.cos(a),z=Math.sin(a),r=.024+.038*(.5+.5*Math.sin(i*4.1));
  const slant13=.39+.21*Math.sin(i*1.72);
   const root=[x*r,-.004,z*r],tip=[x*(r+l*slant13),l*(.91+Math.cos(i*4.3)*.1),z*(r+l*slant13)],mid=[x*(r+l*.117),l*.61,z*(r+l*.117)];
  function side(p,k){return [p[0]+z*k,p[1],p[2]-x*k]}
  const A=side(root,w),B=side(root,-w),C=side(mid,-w*.72),F=side(mid,w*.72);
  v.push(...A,...B,...C,...A,...C,...F,...F,...C,...tip);
  const low=[.24,.28,.18],upper=[.81,.94,.69],peak=[1.16+(i%4)*.135,1.29,.87];
  c.push(...low,...low,...upper,...low,...upper,...upper,...upper,...upper,...peak)
 }
 g.setAttribute('position',new T.Float32BufferAttribute(v,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.computeVertexNormals();
 const m=new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true,color:0x929653,emissive:0x1d250d,emissiveIntensity:.39});
 m.onBeforeCompile=s=>{
  s.uniforms.windTime7=clock;
  s.fragmentShader=s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\nnormal*=faceDirection;');
  s.vertexShader='uniform float windTime7;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   vec3 field7=instanceMatrix[3].xyz;
   float t7=sin(windTime7*1.6+field7.x*.9+field7.z*1.72);
   float gust13=sin(dot(field7.xz,vec2(.47,.251))-windTime7*1.919+sin(.39*field7.z+.62*windTime7));
   transformed.x+=position.y*position.y*2.55*(.63*t7+.5*gust13+.19*sin(windTime7*2.5+field7.x*2.4));
   transformed.z+=position.y*position.y*1.46*(.74*gust13-.42*t7);
   transformed.y*=1.-smoothstep(6.,13.,distance(field7.xz,cameraPosition.xz));`);
  s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>',`#include <beginnormal_vertex>
   objectNormal=normalize(vec3(position.x*4.,1.,position.z*4.));`)
 };
 meadow7=new T.InstancedMesh(g,m,13600);meadow7.frustumCulled=false;
 meadow7.instanceMatrix.setUsage(T.DynamicDrawUsage);meadow7.receiveShadow=true;meadow7.count=0;
 scene.add(meadow7)
}
function updateBlades7(){
 const x0=Math.round(pos.x/3)*3,z0=Math.round(pos.z/3)*3;
 const active=pos.y-level(pos.x,pos.z)<8&&x0>-940&&x0<1350&&z0>-1350&&z0<740;
 if(!active){if(meadow7)meadow7.visible=false;return}
 if(!meadow7)blades7();
 meadow7.visible=true;
 const key=x0+':'+z0;
 if(meadowKey7===key)return;
 meadowKey7=key;
 const mat=new T.Matrix4(),c=new T.Color();
 let total=0;
 // All blades root in the same pair of triangles used for the relief mesh.
 const avoid10=[];
 for(let [points,width] of D.roads){
  for(let j=1;j<points.length;j++){
   const [a,b]=points[j-1],[c,d]=points[j],r=.5*width+.12;
   if(x0<Math.min(a,c)-r-14||x0>Math.max(a,c)+r+14||z0<Math.min(b,d)-r-14||z0>Math.max(b,d)+r+14)continue;
   avoid10.push([a,b,c-a,d-b,Math.max(.0001,(c-a)**2+(d-b)**2),r*r])
  }
 }
 for(let a=-66;a<=66;a++)for(let b=-66;b<=66;b++){
  if(a*a+b*b>4230)continue;
  const X=x0*5+a,Z=z0*5+b;
  let seed=Math.imul(X,31245323)^Math.imul(Z,92837291);
  seed=Math.imul(seed^(seed>>>15),2246822507);seed^=seed>>>13;
  if((seed&7)<1)continue;
  const x=X*.2+(seed&255)*.00076,z=Z*.2+((seed>>>8)&255)*.00076;
  if(avoid10.some(([a,b,m,n,l,r])=>{let t=clamp(((x-a)*m+(z-b)*n)/l,0,1);return (x-a-m*t)**2+(z-b-n*t)**2<r}))continue;
  const u=(x+1000)/4,v=(z+1400)/4,i=Math.floor(u),j=Math.floor(v),fx=u-i,fz=v-j,id=j*601+i;
  const h=((1-fx-fz)*grid[id]+fx*grid[id+1]+fz*grid[id+601]+Math.min(fx,fz)*(grid[id]+grid[id+602]-grid[id+1]-grid[id+601]))*.01;
  if(x>-8&&x<182&&z>-480&&z< -302&&inPoly(x,z,D.lakes[0]))continue;
  const mult=(.52+((seed>>>16)&255)*.002)*(.93+.13*Math.sin(x*1.71+z*.5));
  mat.makeRotationY(seed*.00015);mat.elements[5]=mult*(.78+.65*Math.abs(Math.sin(x*.92+.3*Math.cos(1.3*z)+z*.55)));mat.setPosition(x,h-.003,z);
  meadow7.setMatrixAt(total,mat);
  const l=.62+.104*Math.sin(x*.42+z*.31)+.12*Math.cos(x*.785-z*.359)+.33*((seed>>>24)&255)*.00392;
  meadow7.setColorAt(total++,c.setRGB(l*(.78+.29*((seed>>>13)&31)/31),l*.963,l*(.86+.26*((seed>>>19)&31)/31)))
 }
 meadow7.count=total;meadow7.instanceMatrix.needsUpdate=true;
 if(meadow7.instanceColor)meadow7.instanceColor.needsUpdate=true
}
function updateNature7(){
 updateBlades7();
 if(pos.distanceToSquared(lastStand7)<49)return;
 lastStand7.copy(pos);
 const tmp=new T.Matrix4(),tint=new T.Color();
 for(const {twigs,branches,rows} of woody7){
  let n=0;
  const near=rows.filter(q=>(q.dist=(q.x-pos.x)**2+(q.y-pos.y)**2+(q.z-pos.z)**2)<54**2).sort((a,b)=>a.dist-b.dist);
  for(const {source,i,dist} of near){
   if(n>=220)break;
   source.getMatrixAt(i,tmp);source.getColorAt(i,tint);
   twigs.setMatrixAt(n,tmp);branches.setMatrixAt(n,tmp);
   twigs.setColorAt(n,tint.multiplyScalar(.86));n++
  }
  for(const m of [twigs,branches]){
   m.visible=n>0;m.count=n;m.instanceMatrix.needsUpdate=true;
   if(m.instanceColor)m.instanceColor.needsUpdate=true
  }
 }
}

function grove(){
 const tmp=new T.Object3D(),color=new T.Color();
 
 const paintedIndices7=[...new Set(D.washed)];
 const already7=new Set(paintedIndices7);
 D.trees.forEach(([x,y,z,h,kind],i)=>{
  if(kind===0&&h>5&&z>-19&&z<125&&x>183&&x<382&&!already7.has(i))paintedIndices7.push(i)
 });
 const paint=new T.InstancedMesh(new T.CylinderGeometry(.0177,.0196,1,11),new T.MeshLambertMaterial({color:0xd0cfc1}),paintedIndices7.length)
 paintedIndices7.forEach((index,i)=>{
  const [x,y,z,h,,r]=D.trees[index];
  tmp.rotation.y=r;tmp.scale.set(h,1.22+.11*Math.sin(i*7),h);tmp.position.set(x,y+.52,z);tmp.updateMatrix();paint.setMatrixAt(i,tmp.matrix)
 })
 paint.receiveShadow=true;
 paint.material.onBeforeCompile=s=>{
  s.uniforms.noise7={value:noise};
  s.vertexShader='varying vec3 paintP7;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\npaintP7=(instanceMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader='uniform sampler2D noise7;varying vec3 paintP7;\n'+s.fragmentShader.replace('#include <color_fragment>',`#include <color_fragment>
    float dust7=texture2D(noise7,vec2(paintP7.x+paintP7.z,paintP7.y*.24)*.35).r;
    diffuseColor.rgb*=.54+.73*dust7;`)
 };
 scene.add(paint);
 for(let k=0;k<5;k++){
  const list=D.trees.filter(t=>t[4]===k);
  if(!list.length)continue;
  const [geo,bark]=crownGeometry(k);
  const m=new T.MeshLambertMaterial({map:crownMap(k),side:T.DoubleSide,alphaTest:.32});
  const wm=new T.MeshLambertMaterial({color:0x665641,side:T.DoubleSide});
  m.onBeforeCompile=s=>{
   s.uniforms.clock=clock;
   s.vertexShader='uniform float clock;varying float vHeight;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
     vHeight=position.y;
     float phase=instanceMatrix[3].x*.26+instanceMatrix[3].z*.091;
     float spread8=smoothstep(.23,.84,position.y);
     transformed.x+=spread8*(.048*cos(phase*.72)+.045*sin(phase*3.3+position.z*11.));
     transformed.z+=spread8*.058*sin(phase*.84+position.x*6.);
     transformed.y+=spread8*.063*sin(phase*2.27+position.x*5.+position.z*7.);
     float deform7=smoothstep(.025,.183,length(position.xz));
     transformed.xz*=1.+deform7*(.081*sin(position.y*14.+phase)+.090*cos(position.z*9.+phase*.74));
     transformed.y+=deform7*.024*sin(position.x*14.+phase*1.81);
     transformed.x+=.011*position.y*position.y*sin(1.8*clock+phase+position.y*2.2)+.002*sin(3.7*clock+phase+position.z*11.);
     transformed.z+=.0035*position.y*sin(clock+phase+position.x*6.);`);
   s.fragmentShader='varying float vHeight;\n'+s.fragmentShader.replace('#include <normal_fragment_begin>','#include <normal_fragment_begin>\n normal*=faceDirection;')
    .replace('#include <color_fragment>','#include <color_fragment>\n diffuseColor.rgb*=mix(vec3(.29,.36,.405),vec3(1.18,1.1,.997),smoothstep(.21,.98,vHeight));')
  };
  const leafCompile=m.onBeforeCompile;
  m.onBeforeCompile=s=>{
   leafCompile(s);
   s.uniforms.back10=day10;
   s.fragmentShader='uniform vec3 back10;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
    vec3 front10=normalize((vec4(-vViewPosition,0.)*viewMatrix).xyz);
    float trans10=smoothstep(-.1,.98,dot(back10,front10));
    float rim13=pow(max(0.,dot(back10,front10)),6.);
    outgoingLight+=diffuseColor.rgb*vec3(.76,.72,.31)*(.115+.68*trans10+.45*rim13)*smoothstep(.24,.81,vHeight);
    #include <opaque_fragment>`);
   s.vertexShader=s.vertexShader.replace('vHeight=position.y;',`
    float shoot10=sin(instanceMatrix[3].x*.738+instanceMatrix[3].z*1.431);
    vHeight=position.y+.071*shoot10;
    float limb10=length(position.xz);
    float leafTip10=smoothstep(.09,.317,limb10)*smoothstep(.22,.4,position.y);
    transformed.y+=leafTip10*(.095*shoot10+.047*cos(position.z*18.+position.x*16.));
    transformed.xz+=leafTip10*vec2(.031,.009)*sin(position.x*23.+position.y*17.+clock*1.4+shoot10*4.);
   `);
   s.fragmentShader=s.fragmentShader.replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
    vec3 faceVec=normalize(cross(dFdx(vViewPosition),dFdy(vViewPosition)));
    float facing=abs(dot(faceVec,normalize(vViewPosition)));
    float edge9=pow(1.-facing,2.);
    diffuseColor.rgb*=mix(vec3(.94,1.,.93),vec3(1.29,1.17,.81),edge9);
    float vein12=smoothstep(.14,.918,diffuseColor.g*3.);
    diffuseColor.rgb+=vec3(.011,.016,.005)*edge9;
    diffuseColor.rgb*=mix(vec3(.78,.84,.9),vec3(1.13,1.03,.956),vein12);
    diffuseColor.rgb=mix(diffuseColor.rgb,vec3(dot(diffuseColor.rgb,vec3(.24,.653,.107))),.117);
    if(facing<.148*(1.-smoothstep(36.,79.,length(vViewPosition)))) discard;
    float cool13=1.-smoothstep(.43,.92,vHeight);
    diffuseColor.rgb*=mix(vec3(.97,.988,1.02),vec3(.8,.853,.99),cool13);
    diffuseColor.rgb+=vec3(.007,.011,.004)*cool13;`);
  };
  wm.onBeforeCompile=s=>{
   s.uniforms.pattern={value:noise};
   s.vertexShader='varying vec3 treeP;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n treeP=position;');
   s.fragmentShader='uniform sampler2D pattern;varying vec3 treeP;\n'+s.fragmentShader.replace('#include <color_fragment>','#include <color_fragment>\n vec2 bark10=vec2(treeP.x*5.7+treeP.z*3.3,treeP.y*.37);float pore10=texture2D(pattern,bark10).r;float flake10=texture2D(pattern,bark10*.31).r;diffuseColor.rgb*=mix(vec3(.31,.28,.26),vec3(1.74,1.73,1.68),smoothstep(.23,.76,.64*pore10+.36*flake10));diffuseColor.rgb*=.54+.46*smoothstep(.0,.15,treeP.y);');
  };
  // Cull whole local stands instead of submitting the entire campus to every pass.
  const near7=[],stands=new Map();
  for(const tree of list){
   const id=Math.floor(tree[0]/320)+':'+Math.floor(tree[2]/320);
   if(!stands.has(id))stands.set(id,[]);
   stands.get(id).push(tree)
  }
  for(const list of stands.values()){
   const a=new T.InstancedMesh(geo,m,list.length),wood=new T.InstancedMesh(bark,wm,list.length);
  list.forEach(([x,y,z,h,kind,r],i)=>{
    const w=.77+rnd()*.41;
    tmp.rotation.y=r;tmp.position.set(x,y-.075,z);tmp.scale.set(h*w*(.93+.16*Math.sin(x*.131+z*.1)),h*(.973+.032*Math.cos(x)),h*(.814+rnd()*.356));tmp.updateMatrix();a.setMatrixAt(i,tmp.matrix);if(h>4.5)near7.push({x,y,z,source:a,i,dist:0});
    tmp.updateMatrix();wood.setMatrixAt(i,tmp.matrix);
    const b=.566+rnd()*.452,t=rnd()-.448+.186*Math.cos(x*.16+z*.21);
    const grove12=.5+.5*Math.sin(x*.081+.57*Math.sin(z*.19)+z*.047);
    a.setColorAt(i,color.setRGB(b*(.91+t*.396+grove12*.18),b*(.89+.087*grove12),b*(1.068-t*.275)));
  });
  a.castShadow=a.receiveShadow=wood.receiveShadow=wood.castShadow=true;scene.add(a,wood)
  }
  if(near7.length)standDetail7(k,near7,m,wm);foliage.push(m);
 }
}
function soilOcclusion(){
 const c=document.createElement('canvas');c.width=c.height=2048;
 const g=c.getContext('2d');
 g.fillStyle='white';g.fillRect(0,0,2048,2048);
 g.setTransform(2048/2400,0,0,-2048/2400,1000*2048/2400,1000*2048/2400);
 g.fillStyle='#858585';g.strokeStyle='#bcbcbc';g.lineWidth=3;
 for(const pg of D.blocks){
   g.beginPath();for(const [x,z]of pg)g.lineTo(x,z);g.closePath();
   for(const [w,col] of [[10,'#eeeeee'],[5,'#d7d7d7'],[2,'#b1b1b1']]){
    g.lineWidth=w;g.strokeStyle=col;g.stroke()
   }
   g.fill();
 }
 const stamp=document.createElement('canvas');stamp.width=stamp.height=48;
 const ctx=stamp.getContext('2d'),fade=ctx.createRadialGradient(24,24,0,24,24,24);
 fade.addColorStop(0,'rgba(0,0,0,.65)');fade.addColorStop(.25,'rgba(0,0,0,.39)');fade.addColorStop(1,'rgba(0,0,0,0)');
 ctx.fillStyle=fade;ctx.fillRect(0,0,48,48);
 for(const [x,y,z,h,k] of D.trees){let r=h*(k===1?.35:.49);g.drawImage(stamp,x-r,z-r,2*r,2*r);
   const root=Math.min(1.95,h*.19);g.drawImage(stamp,x-root,z-root,2*root,2*root)}
 const map=new T.CanvasTexture(c);return map
}

const moods=[
 ['夕照',0x4582b2,0xffe4be,0xffdfae,3.38,1.75,[-.87,.48,.58],.00097],
 ['晴昼',0x397fbd,0xe4ecf1,0xfff6dd,2.92,1.96,[.64,1,.72],.00094],
 ['蓝调',0x14284f,0x947479,0xff9567,.42,.74,[-.82,.17,-.63],.00118]
];
function light(i){
 tod=i;let [label,z,h,c,b,e,dir,density]=moods[i],u=sky.material.uniforms;
 day10.value.fromArray(dir).normalize();power10.value=[.64,1,.14][i];
 skyTex.value=i===1?tiles.day:tiles.evening;
 skyTurn.value=(i===1?1218:1249)/2048-Math.atan2(dir[2],dir[0])/(2*Math.PI);
 skyTint.value.fromArray([[.49,.42,.35],[1.08,1.1,1.11],[.065,.083,.151]][i]);
 $('time').textContent=label;u.zen.value.setHex(z);u.hz.value.setHex(h);u.light.value.fromArray(dir).normalize();scene.fog.color.setHex(h);scene.fog.density=density*(i===1?1.11:1.04);
 hemi.groundColor.setHex(i===1?0xb4a68d:0x807365);hemi.intensity=e*(i===1?.872:.948);hemi.color.setHex(i===2?0x849ccb:0xe1eeff);sun.color.setHex(c);sun.intensity=b;
 if(mat.yxLamp8)mat.yxLamp8.emissiveIntensity=i===2?2.77:i===0?1.18:.22;
 for(let k of ['glass','dark','skyglass','glow','sun','distant']){
  if(!mat[k])continue;mat[k].emissive.set(i===2?0xffbc69:D.palette[k]);mat[k].emissiveIntensity=i===2?({glow:4,glass:.44,sun:1.35,skyglass:.24,distant:.18,dark:.02}[k]):k==='glow'?.81:.16
 }
 lastShadow.x=1e6
}
const [autos11,cycles11,walkers11]=embeddedJSON("layout");
let run11;
function trafficStop11(x,z){
 if(mode==='fly')return false;
 for(const list of [autos11,cycles11]){
   let a=list===autos11;
   for(const [X,Y,Z,t] of list){
    let i=x-X,j=z-Z;if(Math.abs(i)>4||Math.abs(j)>4)continue;
    let c=Math.cos(t),s=Math.sin(t),ext=mode==='drive'?.78:.09;
    if(Math.abs(i*c+j*s)<(a?2.22:.86)+ext&&Math.abs(j*c-i*s)<(a?.97:.32)+ext)return true;
   }
 }return false
}
function street11(){
 const tau=Math.PI*2,Q=T.Quaternion,M=T.Matrix4,C=T.Color,Y=new V(0,1,0),Z=new V(0,0,1);
 const base=new M(),mx=new M(),a=new V(),b=new V(),c=new V(),tint=new C(),rot=new Q(),sc=new V();
 const matte=new T.MeshStandardMaterial({roughness:.78}),metal=new T.MeshStandardMaterial({roughness:.29,metalness:.26}),
 lacquer=new T.MeshStandardMaterial({roughness:.19,metalness:.19}),pane=new T.MeshStandardMaterial({roughness:.17,metalness:.22});
 for(const [m,f]of [[lacquer,.21],[pane,.58]]){
  m.customProgramCacheKey=()=>String(f);
  m.onBeforeCompile=s=>{
   Object.assign(s.uniforms,skyUniforms);
   s.fragmentShader=skyGLSL+s.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 wR=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float kr=1.-abs(dot(normalize(vViewPosition),normal));
   vec3 refl=mix(vec3(.047,.079,.041),clouds(wR),smoothstep(.03,.25,wR.y));
   outgoingLight=mix(outgoingLight,refl,${f}*(.23+.73*pow(kr,2.)+.22*smoothstep(.05,.53,wR.y)));
   #include <opaque_fragment>`);
  }
 }
 let cv=document.createElement('canvas');cv.width=cv.height=96;
 let ctx=cv.getContext('2d'),gn=ctx.createRadialGradient(48,48,0,48,48,48);
 gn.addColorStop(0,'rgba(20,16,13,.77)');gn.addColorStop(.62,'rgba(16,11,9,.58)');gn.addColorStop(1,'rgba(12,11,9,0)');ctx.fillStyle=gn;ctx.fillRect(0,0,96,96);
 const dark=new T.MeshBasicMaterial({transparent:true,depthWrite:false,side:T.DoubleSide,map:new T.CanvasTexture(cv),polygonOffset:true,polygonOffsetFactor:-1,polygonOffsetUnits:-3});
 const shadow=new T.PlaneGeometry(1,1).rotateX(-Math.PI/2);
 const ball=new T.SphereGeometry(.5,10,8),block=new T.BoxGeometry(1,1,1),pipe=new T.CylinderGeometry(.5,.5,1,8),rim=new T.CylinderGeometry(.5,.5,1,24).rotateX(Math.PI*.5),
 tire=new T.TorusGeometry(.29,.055,8,24),wheel=new T.TorusGeometry(.31,.021,6,24),hub=new T.TorusGeometry(.278,.012,5,20);
 let bank=new Map(),moving=false;
 function item(g,mat,col,p,q,scale){
  const key=g.id+':'+mat.id;
  let set=bank.get(key);if(!set){set={g,mat,n:0,queue:[]};bank.set(key,set)}
  mx.compose(p,q,scale).premultiply(base);
  if(!set.o)set.queue.push([mx.clone(),col]);
  else{set.o.setMatrixAt(set.n,mx);set.o.setColorAt(set.n,tint.setHex(col));set.n++}
 }
 function seal(){
  for(let v of bank.values()){
   if(!v.o){
    const m=v.o=new T.InstancedMesh(v.g,v.mat,moving?Math.max(256,v.queue.length+4):v.queue.length);m.frustumCulled=false;
    if(moving)m.instanceMatrix.setUsage(T.DynamicDrawUsage);
    m.castShadow=v.mat!==dark;m.receiveShadow=v.mat!==dark;
    v.queue.forEach(([mat,col],j)=>{m.setMatrixAt(j,mat);m.setColorAt(j,tint.setHex(col))});
    m.count=v.queue.length;v.queue.length=0;scene.add(m)
   }else{v.o.count=v.n;v.n=0;v.o.instanceMatrix.needsUpdate=true;if(v.o.instanceColor)v.o.instanceColor.needsUpdate=true}
  }
 }
 function piece(g,col,x,y,z,w,h,d,m=matte,r=0){
  item(g,m,col,a.set(x,y,z),rot.setFromAxisAngle(Z,r),sc.set(w,h,d))
 }
 function rod(col,A,B,w,m=matte,g=pipe){
  a.fromArray(A);b.fromArray(B);c.subVectors(b,a);
  const length=c.length();rot.setFromUnitVectors(Y,c.normalize());
  item(g,m,col,a.lerp(b,.5),rot,sc.set(w,length,w))
 }
 function at(x,y,z,t,slope,k=1){
  base.makeRotationY(-t).multiply(mx.makeRotationZ(Math.atan(slope))).scale(sc.set(k,k,k)).setPosition(x,y,z)
 }
 function shell(profile){
  const vs=[],is=[];
  for(let [x,y,w,top]of profile)for(let [r,h]of [[-1,0],[-.996,.46],[-.928,.81],[-.815,.976],[-.56,1],[.56,1],[.815,.976],[.928,.81],[.996,.46],[1,0]])vs.push(x,y+top*h,w*r);
  for(let j=0;j<profile.length-1;j++)for(let i=0;i<9;i++){let n=j*10+i;is.push(n,n+1,n+10,n+1,n+11,n+10)}
  for(let k=1;k<9;k++){let n=10*(profile.length-1);is.push(0,k+1,k,n,n+k,n+k+1)}
  let g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(vs,3));g.setIndex(is);g.computeVertexNormals();return g
 }
 const body=shell([[-2.18,.32,.75,.44],[-2.08,.26,.864,.663],[-1.74,.23,.92,.718],[-.38,.2,.91,.72],[1.21,.225,.91,.654],[1.95,.245,.875,.53],[2.17,.285,.78,.396],[2.21,.34,.693,.255]]);
 const canopy=shell([[-1.67,.89,.72,.05],[-.97,.88,.795,.535],[-.56,.86,.803,.603],[.34,.835,.811,.615],[.68,.82,.797,.49],[1.36,.80,.774,.045]]);
 const top=shell([[-1.04,1.37,.64,.038],[-.6,1.424,.681,.05],[.41,1.408,.663,.046],[.66,1.32,.63,.044]]);
 const paints=[0xebece9,0xbcc1c7,0xffffff,0x252930,0x465462,0xf2f1ef,0x24252c,0x697b89,0x8d2825,0xd9ddd9];
 const black=0x1a1c20,silver=0xa0a5a6;
 for(const [x,y,z,t,m,k,wheelY]of autos11){
  at(x,y,z,t,m,.91+k*.082);
  const col=paints[Math.floor(k*paints.length)%paints.length];
  piece(shadow,0x555451,0,.014,0,6.26,3.16,1,dark);
  piece(block,0x15171b,0,.237,0,3.93,.213,1.611);
  piece(block,0x1f2123,0,.216,0,4.246,.106,1.636);
  piece(block,0x181a1f,2.188,.375,0,.055,.15,1.39);
  piece(block,0x161b20,-2.114,.28,0,.042,.11,1.485);
  piece(block,0x3e3c3a,-2.13,.333,0,.025,.075,1.489);
  piece(block,0xcc1d0d,-2.167,.738,0,.027,.035,1.302);
  piece(body,col,0,0,0,1,1,1,lacquer);
  piece(canopy,0x25333e,0,0,0,1,1,1,pane);
  piece(top,col,0,0,0,1,1,1,lacquer);
  piece(block,black,2.191,.48,0,.056,.195,1.15);
  for(let s of [-1,1]){
   piece(block,0x316193,s*2.211-(s<0?-.03:0),.486,0,.033,.127,.396);
   piece(ball,0xe5e7ce,2.141,.64,.552*s,.104,.106,.48,metal);
   piece(ball,0xa5130f,-2.141,.735,.53*s,.101,.152,.486,lacquer);
   piece(ball,col,.89,1.041,.926*s,.264,.146,.227,lacquer);
   piece(block,black,0,.275,.898*s,2.41,.105,.042);
   rod(silver,[-1.62,.93,.84*s],[1.27,.858,.81*s],.026,metal);
   rod(col,[.465,1.411,.58*s],[1.29,.848,.81*s],.066,lacquer);
   rod(col,[-1.61,.92,.81*s],[-.856,1.383,.636*s],.102,lacquer);
   rod(black,[-.29,.89,.81*s],[-.282,1.432,.626*s],.083);
   for(let u of [-1.08,-.075]){
    piece(ball,silver,u,.787,s*.875,.19,.043,.046,metal);
    rod(0x494b4d,[u-.171,.828,.879*s],[u-.1,.29,.918*s],.011)
   }
   for(let u of [-1.413,1.397]){
    const j=.893*s,gg=wheelY[(s===1?2:0)+(u>0?1:0)];
    piece(shadow,0x171719,u,gg+.015,j,.91,.564,1,dark);
    piece(shadow,0x222221,u,gg+.009,j,.56,.37,1,dark);
    piece(rim,0x141414,u,gg+.354,j-.052*s,.744,.738,.198);
    piece(block,black,u,gg+.13,j-.213*s,.525,.193,.333);
    piece(rim,black,u,gg+.326,j,.68,.68,.168);
    piece(tire,black,u,gg+.333,j+.085*s,1,1,1);
    piece(rim,silver,u,gg+.333,j+.099*s,.45,.45,.027,metal);
    piece(rim,0x32353a,u,gg+.333,j+.124*s,.389,.389,.021);
    piece(rim,0xaeb2b5,u,gg+.333,j+.144*s,.128,.128,.023,metal);
    for(let d=0;d<5;d++)piece(block,silver,u,gg+.333,j+.144*s,.388,.027,.022,metal,d*Math.PI*.2)
   }
  }
 }
 for(const [x,y,z,t,m,k,wheelY]of cycles11){
  at(x,y,z,t,m,.92+.075*k);
  const col=[0x385970,0xedb638,0xdfac32,0xe3ae21,0xeeb52d,0x498e96][Math.floor(k*6)%6];
  piece(shadow,0xffffff,0,.021,0,2.17,.71,1,dark);
  if(x<0&&k>.16){
   const paint=[0x404750,0xe8dfd3,0x262c37,0xcdd4d7,0x8ab9b8,0x9c3332,0x658fb2,0xe4ddd7,0x1f252a][Math.floor(k*19)%9];
   for(let u of [-.535,.535]){
    let gg=wheelY[u>0?1:0];
    piece(shadow,0x383431,u,gg+.016,0,.50,.21,1,dark);
    piece(tire,black,u,gg+.221,0,.64,.64,1.32);
    piece(rim,silver,u,gg+.221,0,.30,.30,.112,metal);
    piece(rim,0x393739,u,gg+.221,0,.25,.25,.139);
    for(let side of [-1,1])rod(silver,[u,.22,.085*side],[u-.10,.50,.085*side],.036,metal);
   }
   piece(block,black,0,.226,0,.72,.119,.381);
   piece(ball,paint,-.372,.493,0,.836,.414,.423,lacquer);
   piece(ball,black,-.355,.704,0,.734,.144,.435);
   piece(block,0x373738,-.32,.642,0,.55,.076,.311);
   piece(ball,0xca2514,-.755,.54,0,.081,.077,.22);
   piece(block,0x456553,-.762,.415,0,.025,.124,.23);
   rod(paint,[.272,.256,0],[.42,.94,0],.10,lacquer);
   piece(ball,paint,.437,.553,0,.26,.634,.408,lacquer,-.27);
   piece(ball,paint,.534,.445,0,.451,.099,.228,lacquer);
   rod(black,[.335,1.01,-.30],[.335,1.01,.30],.038);
   piece(ball,paint,.415,.954,0,.233,.196,.386,lacquer);
   piece(ball,0xf5e7c2,.512,.968,0,.077,.126,.197,pane);
   for(let s of [-1,1]){
    rod(silver,[.349,1,.125*s],[.395,1.187,.24*s],.014,metal);
    piece(ball,black,.398,1.188,.243*s,.059,.085,.141);
   }
   if(k>.56){
    piece(block,paint,-.639,.903,0,.306,.259,.398,lacquer);
    piece(ball,black,-.644,1.026,0,.396,.104,.449);
   }
   if(k>.85){
    piece(ball,0x77aaba,.26,.71,0,.38,.475,.593);
    piece(ball,0x6190b1,.33,.924,0,.39,.241,.613);
   }
   continue;
  }
  for(let u of [-.535,.535]){
   let gg=wheelY[u>0?1:0];piece(shadow,0x444444,u,gg+.018,0,.48,.196,1,dark);
   piece(wheel,black,u,gg+.326,0,1,1,1);piece(hub,silver,u,gg+.326,0,1,1,1,metal);
   for(let i=0;i<7;i++)piece(block,silver,u,gg+.326,0,.565,.004,.005,metal,i*Math.PI/7)
  }
  let A=[-.535,.33,0],B=[-.19,.695,0],D=[-.07,.268,0],E=[.372,.72,0],F=[.535,.33,0];
  for(let [i,j]of [[A,B],[A,D],[B,D],[D,E],[E,F],[B,E]])rod(col,i,j,.039,metal);
  rod(black,[.365,.688,0],[.327,1.01,0],.034);rod(black,[.331,1,-.26],[.331,1,.26],.029);
  piece(ball,black,-.208,.793,0,.289,.07,.189);rod(silver,B,[-.216,.79,0],.04,metal);
  piece(rim,0x4d5451,-.07,.268,0,.187,.187,.045,metal);
  rod(black,[.03,.274,0],[-.163,.152,0],.032);rod(black,[-.163,.152,0],[-.163,.152,.15],.031);
  rod(black,[-.125,.29,0],[-.19,.018,.196],.024);
  if(k<.84){
   piece(ball,col,-.462,.487,0,.512,.432,.122,metal);
   piece(block,col,.103,.476,0,.426,.196,.115,metal,-.345);
   piece(ball,col,.476,.698,0,.543,.119,.116,lacquer);
   piece(ball,0xece7d7,.416,.891,0,.072,.093,.095);
  }
  if(k>.18){for(let i=0;i<=3;i++){
    let w=.123+i*.011,yy=.722+.052*i;
    for(let s of [-1,1]){
     rod(black,[.42,yy,s*w],[.697,yy,s*w],.011);rod(black,[.557+s*.137,yy,-w],[.557+s*.137,yy,w],.009)
    }}
   for(let s of [-1,1])for(let v of [-1,1])rod(black,[.557+s*.137,.722,v*.124],[.557+s*.137,.88,v*.155],.012)
  }
 }
 seal();bank=new Map();moving=true;
 // Tapered clothing profiles. All instances are animated in local skeletal coordinates.
 function cloth12(profile,n=16,wr=.02){
  const v=[],ix=[];
  for(let [y,w,d,x=0]of profile){
   for(let i=0;i<n;i++){
    let th=i/n*tau,f=1+wr*(.7*Math.sin(th*5+y*2.35)+.54*Math.sin(th*7-y*8)+.26*Math.sin(th*3+y*21));
    v.push(x+Math.cos(th)*w*f,y,Math.sin(th)*d*f);
   }
  }
  for(let j=1;j<profile.length;j++)for(let i=0;i<n;i++){
   let a=(j-1)*n+i,b=(j-1)*n+(i+1)%n;ix.push(a,a+n,b,b,a+n,b+n)
  }
  const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(v,3));geo.setIndex(ix);geo.computeVertexNormals();return geo
 }
 const trunk12=cloth12([[-.016,.018,.05],[-.015,.147,.188],[.028,.155,.195],[.053,.142,.197],[.073,.154,.191],[.105,.147,.18],[.212,.132,.169,.007],[.304,.139,.185,.011],[.396,.133,.198,.008],[.459,.113,.21],[.493,.091,.178],[.518,.08,.107,.012],[.534,.056,.071,.02]],24,.04);
 const denim12=cloth12([[-.546,.36,.35],[-.454,.433,.4],[-.19,.486,.477],[.078,.538,.505],[.354,.569,.54],[.51,.522,.454],[.55,.12,.21]],14,.037);
 const calf12=cloth12([[-.527,.32,.37],[-.48,.42,.424],[-.42,.376,.39],[-.358,.418,.43],[-.286,.355,.38],[-.04,.41,.432],[.26,.445,.457],[.445,.421,.493],[.535,.455,.429]],14,.052);
 const sleeve12=cloth12([[-.547,.397,.413],[-.303,.443,.453],[-.23,.42,.448],[.175,.53,.487],[.444,.533,.528],[.589,.46,.44],[.699,.221,.199]],14,.042);
 const jaw12=cloth12([[-.117,.033,.042,.051],[-.105,.057,.066,.031],[-.066,.085,.081,.014],[-.028,.098,.088,.006],[.016,.097,.086,.002],[.063,.093,.082],[.099,.069,.062],[.111,.011,.014]],24,0);
 const fringe12=cloth12([[-.048,.074,.078,-.028],[-.014,.104,.096,-.011],[.025,.109,.098,-.011],[.064,.092,.081,-.019],[.099,.042,.04,-.017],[.106,.012,.011,-.016]],20,.035);
 const bag12=cloth12([[-.216,.018,.056],[-.204,.087,.136],[-.181,.094,.158],[-.028,.105,.154],[.131,.091,.137],[.184,.064,.116],[.204,.014,.083]],16,.019);
 const foot12=cloth12([[-.046,.113,.045],[-.027,.132,.052],[.005,.127,.049],[.023,.095,.048,-.023],[.062,.062,.045,-.05]],14,.025);


 const sk=[0xd29970,0xe4af8b,0xba8260,0xedbc99],cloth=[0xe6e2d7,0x3e495c,0xf3eae4,0x223449,0x2f383b,0x8f4336,0x648797,0xede6d3,0xcbaf91,0x455b46,0xb9cada],pants=[0x24303b,0x29282c,0x617993,0x434144,0xaca599,0x303c50];
 function person(k,pts,tm,i){
  let f=k*1494,j=Math.floor(f);
  const height=.919+.118*k, stride=.67*height,v=(1.03+.39*(f-j)),L=pts.length-1;
  let ds=(k*37+Math.max(0,tm)*v)%(L*2),rev=ds>L,dist=rev?2*L-ds:ds;
  let id=Math.min(L-1,Math.floor(dist)),w=dist-id;
  a.fromArray(pts[id]);b.fromArray(pts[id+1]);c.subVectors(b,a);a.lerp(b,w);
  let yaw=Math.atan2(c.z,c.x)+(rev?Math.PI:0);
  if(!moving||tm===-1||pos.distanceToSquared(a)<24500){
   const g=Math.PI*ds/stride,s=Math.sin(g),co=Math.cos(g);
   let sx=a.x,sy=a.y,sz=a.z,sw=.019*s;
   at(sx,sy+.008,sz,yaw,0,height);
   const face=sk[j%4],shirt=cloth[(j+2)%cloth.length],tr=pants[(j*5+1)%pants.length],hair=j%3?0x231c1a:0x3b2820;
   let waist=.868+.03*co*co+.003*Math.sin(4*g);
   const roll13=.015*Math.sin(g+.23);
   piece(shadow,0x9d9a95,0,.019,0,.79,.44,1,dark);
   const light11=day10.value,relativeX11=light11.x*Math.cos(yaw)+light11.z*Math.sin(yaw),relativeZ11=-light11.x*Math.sin(yaw)+light11.z*Math.cos(yaw);
   
   let girth=.878+.16*(j%7)/6,swivel=.018*s;
   piece(ball,tr,0,waist+.027,sw,.259,.179,.311);
   piece(trunk12,shirt,.012,waist,sw,girth,1,girth,matte,-.028-.039*co);
   piece(pipe,face,.052,waist+.55,sw,.105,.139,.12);
   piece(pipe,shirt,.047,waist+.516,sw,.146,.042,.161);
   let hy=waist+.679+.004*co,hx=.063+.007*co+.013*Math.sin(.18*g+j);
   piece(jaw12,face,hx,hy,sw,1,1,1,matte,-.03-.072*co);
   for(let v of [-1,1]){
    piece(ball,face,hx-.012,hy-.018,sw+v*.085,.034,.054,.024);
    piece(ball,0x48332b,hx+.093,hy+.002,sw+v*.034,.011,.007,.015);
    piece(ball,hair,hx+.091,hy+.021,sw+v*.036,.009,.006,.033);
   }
   piece(ball,0x854739,hx+.095,hy-.066,sw,.01,.006,.039);
   piece(ball,face,hx+.102,hy-.025,sw,.035,.051,.029);
   piece(fringe12,hair,hx,hy+.057,sw,1,1,1.016,matte,.21);
   piece(ball,hair,hx-.059,hy+.001,sw,.112,.196,.183);
   if(j%3===0){
    piece(ball,hair,hx-.133,hy-.05,sw,.085,.23,.113,matte,-.26);
    piece(ball,hair,hx-.095,hy+.011,sw,.103,.105,.115)
   }
   if(j%5===0)piece(ball,tr,hx+.094,hy+.076,sw,.216,.028,.202);
   if(j%4!==2){
    const bc=cloth[(j+5)%cloth.length];
    piece(bag12,bc,-.151,waist+.304,sw,.913,.963,.931,matte,-.048);
    piece(ball,bc,-.224,waist+.242,sw,.099,.203,.276);
    piece(block,0x554a42,-.263,waist+.318,sw,.019,.016,.197);
    piece(block,0xddd8c8,-.244,waist+.415,sw,.009,.038,.071);
   }
   for(let sign of [-1,1]){
    const z=sign*.091,phase=g+(sign<0?Math.PI:0),step=Math.sin(phase),lifter=Math.max(0,Math.cos(phase)),fx=Math.cos(phase)<0?.335*(1.-2.*Math.acos(step)/Math.PI):step*.335;
    const foot=[fx,.083+.125*lifter*lifter,z],hip=[0,waist,z+sw];
    const dy=waist-foot[1],bent=Math.sqrt(Math.max(0,.433*.433-(dy*dy+fx*fx)*.25));
    const knee=[fx*.5+bent,(waist+foot[1])*.5+bent*fx/dy,z+sw*.37];
    rod(tr,knee,hip,.165*girth,matte,denim12);rod(tr,foot,knee,.149*girth,matte,calf12);
    piece(ball,tr,knee[0],knee[1],knee[2],.132,.142,.132);
    piece(pipe,j%4===1?0x293038:0xedeae2,foot[0],foot[1]+.043,z,.093,.091,.092);
    
    piece(foot12,j%4?0xe9e6d9:0x312d29,fx+.046,foot[1]-.031,z,1,1,1,matte,-lifter*.29);
    piece(ball,0x89877e,fx+.046,foot[1]-.069,z,.241,.022,.097,matte,-lifter*.29);
    const arc13=Math.sin(phase-.143),fore13=Math.sin(phase-.31),bias13=.9+.17*Math.sin(j*7.63);
    const shoulder=[.028-arc13*.026,waist+.443+roll13*sign,sign*.193+sw],elbow=[-.022-arc13*.125*bias13,waist+.17+roll13*sign,sign*.221+sw],hand=[.064-fore13*.229*bias13,waist-.046+.072*fore13*fore13-.034*fore13,sign*.209+sw];
    rod(shirt,elbow,shoulder,.122,matte,sleeve12);if(j%3!==0)piece(pipe,shirt,elbow[0],elbow[1]+.018,elbow[2],.117,.032,.117);
    rod(j%3?face:shirt,hand,elbow,j%3?.077:.102,matte,sleeve12);piece(ball,face,...hand,.073,.111,.081);
    if(j%4!==2){
     const str=cloth[(j+5)%cloth.length];
     rod(str,[-.121,waist+.436,sign*.128+sw],[.059,waist+.502,sign*.145+sw],.036);
     rod(str,[.059,waist+.502,sign*.145+sw],[.119,waist+.327,sign*.133+sw],.034);
     rod(str,[.119,waist+.327,sign*.133+sw],[-.079,waist+.171,sign*.161+sw],.033)
    }
    if(j%6===1&&sign===1)piece(block,0xb99b71,hand[0],hand[1]-.152,hand[2],.219,.235,.095)
   }
  }
 }
 run11=tm=>{walkers11.forEach(([rd,pts,k],i)=>person(k,pts,tm,i));seal()};
 run11(-1)
}



function vehicle(){
 car=new T.Group();
 function part(x,y,z,w,h,d,c){let o=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color:c,roughness:.32}));o.position.set(x,y,z);o.castShadow=true;car.add(o)}
 part(0,.69,0,1.82,.65,4.35,0xc4ced1);part(0,1.23,.14,1.63,.52,2.47,0x29393f);part(0,1.53,.14,1.67,.1,2.5,0xd8dbd8);
 for(let x of [-.81,.81]){
  for(let z of [-1.38,1.38]){let o=new T.Mesh(new T.CylinderGeometry(.35,.35,.24,20),new T.MeshStandardMaterial({color:0x202326}));o.rotation.z=Math.PI/2;o.position.set(x,.35,z);car.add(o)}
  for(let z of [-1,.22,1.3])part(x,1.22,z,.08,.62,.085,0xd8dbd8);
  part(x*.82,.83,2.19,.44,.17,.055,0xb7261c)
 }
 part(0,.66,2.2,.49,.15,.035,0x244c83);car.visible=false;scene.add(car)
}
function aim(p,t,fov){
 pos.copy(p);let v=t.clone().sub(p).normalize();yaw=Math.atan2(-v.x,-v.z);pitch=Math.asin(v.y);
 camera.fov=fov;camera.updateProjectionMatrix()
}
function info(n){
 idx=n;$('dest').value=n;$('title').textContent=shots[n][0];$('chapter').textContent='机位 '+String(n).padStart(2,'0')+'   /   '+(n===10?'HUAFENG':(n<7||[12,13,18,19,21,25,29].includes(n))?'XIHE   西河片区':'XISHAN   西山片区')
}
function jump(n){feature=null;
 stop();mode='fly';info(n);let [,p,t,,,a,f]=shots[n];aim(vec(p),vec(t),f);updateMode();lastShadow.x=1e5
}
function updateMode(){
 car.visible=mode==='drive';
 for(let m of ['walk','fly','drive'])$(m).classList.toggle('on',m===mode&&!playing);
 $('film').textContent=playing?'Ⅱ 结束巡游':'▶ 电影巡游';
 $('note').textContent=playing?'自动运镜 · 按方向键接管镜头 · H 隐藏界面':mode==='drive'?'W / S 油门与倒车 · A / D 转向 · 空格刹车':mode==='walk'?'拖动环视 · WASD 行走 · Shift 快走 · H 隐藏界面':'拖动环视 · WASD 移动 · Q / E 升降 · Shift 加速 · H 隐藏界面'
}
function stop(){if(trail)leaveRoute();playing=false;speed=0;updateMode()}
function setMode(m){
 stop();mode=m;
 if(m!=='fly'){
  let sh=feature||shots[idx],[x,z]=sh[m==='walk'?3:4];pos.set(x,level(x,z,idx===28?'road':idx===30?'tunnel':'auto')+(m==='drive'?.22:1.94),z);pitch=.015;yaw=sh[5];camera.fov=64;camera.updateProjectionMatrix()
 }
 updateMode()
}
function tour(t){if(trail){followRoute(t);return}
 let v=t/6.0,i=Math.floor(v)%path.length,s=v%1,[n,p,q,a,b,f]=path[i];if(n!==idx||feature){feature=null;info(n)};
 aim(vec(p).lerp(vec(q),s),vec(a).lerp(vec(b),s),f)
}
function frame(dt){
 let key=(...keys)=>keys.some(k=>!!pressed[k])?1:0,forward=key('KeyW','ArrowUp')-key('KeyS','ArrowDown'),turn=key('KeyD','ArrowRight')-key('KeyA','ArrowLeft'),dy=key('KeyE')-key('KeyQ');
 if(playing&&(forward||turn||dy))stop();
 if(playing)tour((performance.now()-filmStart)/1000);
 let move=(key('ShiftLeft','ShiftRight')?3.7:1)*dt*(mode==='walk'?2.3:26);
 if(mode==='drive'){
  speed=clamp(speed+forward*dt*7,-8,18)*Math.pow(key('Space')?.005:forward?.95:.52,dt);
  yaw-=turn*dt*1.26*clamp(speed*.43,-1,1);move=speed*dt;forward=1;turn=0
 }
 let x=clamp(pos.x+move*(-forward*Math.sin(yaw)+turn*Math.cos(yaw)),-840,1150);
 let z=clamp(pos.z+move*(-forward*Math.cos(yaw)-turn*Math.sin(yaw)),-1240,690);
 if(mode==='fly'||(canTravel(x,z))){pos.x=x;pos.z=z}else{speed=0;x=pos.x;z=pos.z}
 let y=level(x,z,trail?.id===4?'road':trail?.id===5?'tunnel':'auto');
 if(mode==='fly')pos.y=clamp(pos.y+dy*move,y+1.25,1450);else pos.y=y+(mode==='walk'?1.94:.22);
 camera.position.copy(pos);camera.rotation.set(pitch,yaw,0,'YXZ');
 if(mode==='drive'){
  car.position.copy(pos);car.rotation.y=yaw;
  camera.position.add(new V(Math.sin(yaw)*7,3.5,Math.cos(yaw)*7));camera.rotation.x=-.275
 }
 render()
}
function render(){
 updateNature7();
 clock.value=performance.now()*.001;run11(clock.value);sky.position.copy(camera.position);
 if(lastShadow.distanceTo(pos)>18){
  let span=clamp(pos.y*1.68,57,800),d=sky.material.uniforms.light.value;
  sun.target.position.set(pos.x-Math.sin(yaw)*span*.49,10,pos.z-Math.cos(yaw)*span*.49);
  sun.position.copy(sun.target.position).addScaledVector(d,1500);Object.assign(sun.shadow.camera,{left:-span,right:span,top:span,bottom:-span,near:1,far:3200});sun.shadow.camera.updateProjectionMatrix();sun.shadow.needsUpdate=true;lastShadow.copy(pos)
 }
 scene.fog.density=moods[tod][7]/(1+pos.y*.0025);updateMuseum();reflectShore();gymPass7();renderer.render(scene,camera);
 if(!$('ui').classList.contains('gone')){map();$('badge').textContent=trail?Math.round(trail.at)+' / '+Math.round(trail.length)+' m':mode==='drive'?Math.round(Math.abs(speed)*3.6)+' km/h':'离地 '+Math.max(0,Math.round(pos.y-level(pos.x,pos.z)))+' m'}
}
const scale=.261;
function mapXY(x,z){return [220+(x-175)*scale,220+(z+304)*scale]}
function map(){
 let c=$('map').getContext('2d');c.clearRect(0,0,440,440);
 function trace(p){c.beginPath();for(let [x,z]of p)c.lineTo(...mapXY(x,z))}
 for(let p of D.bounds){trace(p);c.fillStyle='#69827c';c.fill();c.lineWidth=2;c.strokeStyle='#efe6cc';c.stroke()}
 c.strokeStyle='#b4c3ad';c.lineWidth=1.7;for(let [p,w]of D.roads){c.strokeStyle=w<4?'#98b3a5':'#c3cbbd';c.lineWidth=w<4?.85:1.8;trace(p);c.stroke()}
 for(let p of D.blocks){trace(p);c.fillStyle='#e6e4d5';c.fill()}
 for(let p of [...D.lakes,D.river]){trace(p);c.fillStyle='#50aac7';c.fill()}
 if(trail){trace(trail.points);c.lineWidth=4;c.strokeStyle='#ffbc53';c.stroke()}
 c.fillStyle='white';c.font='bold 25px Arial';c.fillText('N',212,33);
 let [x,z]=mapXY(pos.x,pos.z);c.save();c.translate(x,z);c.rotate(-yaw);c.fillStyle='#ffbb57';c.strokeStyle='#52331d';c.lineWidth=2;traceArrow(c);c.restore()
}
function traceArrow(c){c.beginPath();c.moveTo(0,-20);c.lineTo(13,14);c.lineTo(0,9);c.lineTo(-13,14);c.closePath();c.fill();c.stroke()}
const reviewRows=embeddedJSON("buildings");
function inspectStreet6(i){
 const item=D.roads[i]; if(!item)return;
 const [pts,w,label]=item;
 const arc=[0];
 for(let j=1;j<pts.length;j++)arc.push(arc[j-1]+Math.hypot(pts[j][0]-pts[j-1][0],pts[j][1]-pts[j-1][1]));
 const len=arc[arc.length-1];
 function along(t){
  let k=1;while(k<arc.length-1&&arc[k]<t*len)k++;
  const f=clamp((t*len-arc[k-1])/Math.max(.0001,arc[k]-arc[k-1]),0,1);
  return pts[k].map((v,a)=>v*f+pts[k-1][a]*(1-f))
 }
 let [x,z]=along(.5);
 for(let t of [.42,.57,.35,.71,.22,.85,.12,.92]){
  if(!blocked(x,z))break;
  [x,z]=along(t)
 }
 const [u,v]=along(.48),[a,b]=along(.52);
 const yaw6=Math.atan2(u-a,v-b);
 stop();mode='fly';idx=label.includes('地下通道')?30:label==='西华路四段'?28:10;
 const height=level(x,z,idx===30?'tunnel':idx===28?'road':label.endsWith('桥')?'deck':'auto');
 const dist6=clamp(len*.38,57,240);
 const name=label||'未标名道路';
 feature=[name,null,null,[x,z],[x,z],yaw6,52];feature.street6=i;
 aim(new V(x+Math.sin(yaw6+.32)*dist6*.57,height+dist6*.92,z+Math.cos(yaw6+.32)*dist6*.57),new V(x,height,z),51);
 $('dest').value='';$('title').textContent=name;
 $('chapter').textContent='R'+String(i+1).padStart(3,'0')+'　 /　'+Math.round(len)+' 米 · 中段定位';
 updateMode();lastShadow.x=1e5;
}


function focusFeature(i){
 const id=D.names[i][4], presets={'551178499':4,'1350866719':7,'228941785':8,'19323339':11,'19323481':15,'1349741928':16,'551178470':22,'1412377390':37,'1350180899':35}
 if(presets[id]!==undefined&&D.names[i].length>6){
  const k=presets[id];jump(k);feature=shots[k];$('dest').value='a'+i
  $('chapter').textContent=D.names[i][7]+'  /  OSM '+id;return
 }
 const selected=D.names[i];
 let [nm,x,z,n]=selected;setMode('fly');feature=null;
 n=n||4;
 let target=new V(x,level(x,z)+n*1.7,z);
 aim(new V(x+45,target.y+66,z+94),target,45);
 $('title').textContent=nm;$('chapter').textContent=(inPoly(x,z,D.bounds[0])?'西河片区':'西山片区')+'  /  地标定位';
 if(selected.length>6){
   const [,xx,zz,floors,key,span,label,region]=selected
   const dist=Math.min(415,Math.max(54,span*1.53,n*6.5))
   aim(new V(xx+dist*.32,target.y+dist*.92,zz+dist*.73),target,45)
   $('chapter').textContent=region+'  /  OSM '+key+'  /  '+(floors?floors+' 层（地图标注）':'层数待核')
   if(nm==='未命名轮廓')$('title').textContent=nm+' '+key
 }
 $('badge').textContent=nm;
 let nearest=null,distance=Infinity;
 for(let [line,w]of D.roads){
  if(w<5)continue;
  for(let j=1;j<line.length;j++){
   let [a,b]=line[j-1],[c,d]=line[j],L=(c-a)**2+(d-b)**2;
   let t=clamp(((x-a)*(c-a)+(z-b)*(d-b))/L,0,1),X=a+(c-a)*t,Z=b+(d-b)*t,dist=Math.hypot(x-X,z-Z);
   if(dist<distance&&!blocked(X,Z)){distance=dist;nearest=[X,Z]}
  }
 }
 if(nearest)feature=[nm,null,null,nearest,nearest,Math.atan2(nearest[0]-x,nearest[1]-z),45];
}
let feature=null;
let trail=null, routeSeek, routes=[];
function setupRoutes(){
 const group=document.createElement('optgroup');group.label='沿路漫游 · 可拖动进度';
 const lines=name=>D.roads.filter(r=>r[2]===name).map(r=>r[0].slice());
 const reverse=name=>lines(name)[0].reverse();
 const tx=lines('通贤路').sort((a,b)=>a[0][1]-b[0][1]);
 const data=[
  ['迎曦湖环线',5,lines('迎曦湖步道')[0]],
  ['通贤路 · 经通贤桥',12,[...tx[0].reverse(),...reverse('通贤桥'),...tx[1].reverse()]],
  ['彩虹大道 · 经飞虹桥',13,[...reverse('彩虹大道一段'),...reverse('飞虹桥'),...reverse('彩虹大道二段')]],
  ['五环大道环线',8,lines('五环大道')[0]],
  ['西华路四段 · 连穿两座天桥',28,[[-155,-220.07],[268,-259.76]]],
  ['朝阳门旁地下通道 · 推定',29,lines('朝阳门旁地下通道（推定）')[0]],
  ['田家炳 · 两条跨路连廊',38,[[314.06,-27],[244.58,26.07],[264.09,44.85],[311.48,89.31],[370.67,41.99]]],
  ['灯塔路 · 第三食堂台阶（推定）',41,[[-419.18,-53.65],[-426.43,-30.77],[-433.68,-7.89],[-432.19,-7.43],[-428.35,-6.21],[-425.1,-5.17],[-420.34,-3.66]]],
  ['李园 · 从临街步道上二楼',43,[...lines('李园扶梯前步道')[0],...D.liStairs[0],...D.liLanding13]],
 ['五环大道 · 纵穿三排公寓（部分推估）',48,D.roads.filter(r=>r[2].startsWith('公寓纵向通道')).flatMap(r=>r[0])]];
 routes=data.map(([name,shot,line],id)=>{
  const points=[],dist=[];let length=0;
  for(const p of line){
   if(points.length){
    const q=points[points.length-1],delta=Math.hypot(p[0]-q[0],p[1]-q[1]);
    if(delta<.01)continue;
    length+=delta
   }
   points.push(p);dist.push(length)
  }
  group.append(new Option(name,'r'+id));
  return {id,name,shot,points,dist,length,at:0}
 });
 $('dest').append(group);
 routeSeek=document.createElement('input');
 Object.assign(routeSeek,{type:'range',min:0,step:.1,hidden:true});
 routeSeek.setAttribute('aria-label','沿路漫游进度');
 routeSeek.style.cssText='pointer-events:auto;width:min(330px,55vw);accent-color:#ffd18c;cursor:pointer;margin:0 0 10px';
 $('title').after(routeSeek);
 routeSeek.oninput=()=>{if(trail)filmStart=performance.now()-routeSeek.value/routeSpeed*1000};
 routeSeek.onchange=()=>routeSeek.blur()
}
let routeSpeed=5.2;
function beginRoute(id){
 const r=routes[id];jump(r.shot);trail=r;routeSpeed=id===9?1.96:id===8?1.17:id===7?1.65:id===6?2.35:5.2;playing=true;
 routeSeek.hidden=false;routeSeek.max=r.length;routeSeek.value=0;
 $('dest').value='r'+id;$('chapter').textContent='沿路漫游　/　'+Math.round(r.length)+' 米';
 $('title').textContent=r.name;filmStart=performance.now();updateMode();
 $('note').textContent='拖动进度条定位 · 按方向键或拖动画面接管步行';
 followRoute(0)
}
function leaveRoute(){
 trail=null;routeSeek.hidden=true;mode='walk';info(idx)
}
function routeSample(r,d){
 const {points,dist,length}=r;
 d=clamp(d,0,length);
 let i=1;while(i<dist.length-1&&dist[i]<d)i++;
 const t=(d-dist[i-1])/(dist[i]-dist[i-1]);
 const x=points[i-1][0]*(1-t)+points[i][0]*t,z=points[i-1][1]*(1-t)+points[i][1]*t;
 return new V(x,level(x,z,r.id===8?'li13':r.id===4?'road':r.id===5?'tunnel':r.id===1||r.id===2?'deck':'auto')+1.94,z)
}
function followRoute(t){
 const r=trail,d=r.at=clamp(t*routeSpeed,0,r.length);
 routeSeek.value=d;
 const p=routeSample(r,d),dir=routeSample(r,d+8).sub(routeSample(r,d-4));
 dir.y=clamp(dir.y,r.id===5?-4:-.8,r.id===8?5.7:r.id===5?4:.8)-.23;
 aim(p,p.clone().add(dir),65);
 if(d>=r.length)stop()
}

function setup(){
 setupRoutes();
 const canvas=$('world');
 for(let i=0;i<shots.length;i++)$('dest').add(new Option(shots[i][0],i));
 let more=document.createElement('optgroup');more.label='更多楼宇';
 D.names.forEach(([nm],i)=>{if(!['朝阳楼','体育中心','图书馆','钟鼓楼','实训楼'].includes(nm))more.append(new Option(nm,'a'+i))});$('dest').append(more);
 for(const region of ['西河','西山']){
   const catalog=document.createElement('optgroup');catalog.label=region+' · 按核对表序号定位'
   for(const row of reviewRows.filter(r=>r[7]===region)){
     const at=D.names.push(row)-1
     catalog.append(new Option(row[6]+' · '+row[4],'a'+at))
   }
   $('dest').append(catalog)
 }
 $('dest').onchange=e=>{let v=e.target.value;if(v.startsWith('r'))beginRoute(+v.slice(1));else if(v.startsWith('a'))focusFeature(+v.slice(1));else jump(+v);e.target.blur()};
 $('back').onclick=()=>trail?beginRoute(trail.id):feature?.street6!==undefined?inspectStreet6(feature.street6):feature?focusFeature(+$('dest').value.slice(1)):jump(idx);$('time').onclick=()=>light((tod+1)%3);
 $('help').onclick=()=>$('about').showModal();
 $('pic').onclick=()=>{render();let a=document.createElement('a');a.download=$('title').textContent+'.png';a.href=canvas.toDataURL();a.click()};
 $('film').onclick=()=>{if(trail){stop();return}playing=!playing;mode='fly';speed=0;filmStart=performance.now();updateMode()};
 for(let m of ['fly','walk','drive'])$(m).onclick=()=>setMode(m);
 canvas.onpointerdown=e=>{if(playing)stop();drag=e;canvas.setPointerCapture(e.pointerId)};
 canvas.onpointermove=e=>{
  if(!drag||mode==='drive')return;
  yaw-=(e.clientX-drag.clientX)*.0034;pitch=clamp(pitch-(e.clientY-drag.clientY)*.0034,-1.54,1.54);drag=e
 };
 canvas.onlostpointercapture=canvas.onpointerup=()=>drag=null;
 canvas.onwheel=e=>{camera.fov=clamp(camera.fov+e.deltaY*.035,20,88);camera.updateProjectionMatrix()};
 $('map').onclick=e=>{
  let r=$('map').getBoundingClientRect(),x=((e.clientX-r.left)*440/r.width-220)/scale+175,z=((e.clientY-r.top)*440/r.height-220)/scale-304;
  setMode('fly');feature=null;pos.set(x,level(x,z)+109,z);pitch=-1.14;info(10)
 };
 window.onkeydown=e=>{
  if($('about').open||e.target.tagName==='SELECT')return;
  if(e.code==='KeyH'&&!e.repeat)$('ui').classList.toggle('gone');
  if(e.code==='KeyM'&&!e.repeat)$('map').classList.toggle('gone');
  if(e.code==='Escape'){setMode('fly');$('ui').classList.remove('gone')}
  if(e.code==='Space')e.preventDefault();pressed[e.code]=true
 };
 window.onkeyup=e=>pressed[e.code]=false;window.onblur=()=>{pressed={};drag=null}
}
async function start(){
 let bytes=Uint8Array.from(atob(PACK),c=>c.charCodeAt(0));
 let ab=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
 grid=new Int16Array(ab,0,551*601);baseHeight=surfaceHeight(grid);let view=new DataView(ab),offset=grid.byteLength;
 renderer=new T.WebGLRenderer({canvas:$('world'),antialias:true,powerPreference:'high-performance',preserveDrawingBuffer:true});
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=.99;
 scene=new T.Scene();scene.fog=new T.FogExp2(0xffe4be,.00097);
 camera=new T.PerspectiveCamera(46,1,.55,6800);window.onresize=()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setPixelRatio(Math.min(devicePixelRatio,1.45));renderer.setSize(innerWidth,innerHeight,false)
 };window.onresize();
 hemi=new T.HemisphereLight(0xdeeefe,0xaea89a,1.8);scene.add(hemi);
 sun=new T.DirectionalLight();scene.add(sun,sun.target);sun.castShadow=true;
 sun.shadow.mapSize.set(3072,3072);sun.shadow.radius=2.05;sun.shadow.normalBias=.015;sun.shadow.bias=-.000005;sun.shadow.autoUpdate=false;
 noise=noiseTexture();await loadImages();
 for(let [k,n] of D.chunks){
  const geom=new T.BufferGeometry(),ar=new Float32Array(n*3);
  for(let i=0;i<ar.length;i++,offset+=4)ar[i]=view.getInt32(offset,true)/1000;
  geom.setAttribute('position',new T.BufferAttribute(ar,3));geom.computeVertexNormals();
  let o=new T.Mesh(geom,material(k));o.castShadow=!['bridgepane','tnglass','grass','hills','stripe','chalk','road','glass','lake','skyglass'].includes(k);o.receiveShadow=true;scene.add(o)
 }
 if(offset!==ab.byteLength)throw Error('场景数据长度异常');grove();captureHeights();skyDome();vehicle();street11();setup();light(1);jump(37);
 function loop(t){if(!frozen){frame(Math.min(.08,(t-previous)/1000));previous=t}requestAnimationFrame(loop)}
 window.moveToShot=jump;window.testMood=light;
 window.captureFrame=t=>{frozen=true;setMode('fly');tour(t);render();return renderer.domElement.toDataURL('image/jpeg',.96)};
 const locate=()=>{if(/^#road-[0-9]+$/.test(location.hash)){inspectStreet6(+location.hash.slice(6)-1);return}
  if(/^#route-[0-9]$/.test(location.hash)){beginRoute(+location.hash.slice(-1));return}
  if(/^#view-\d+$/.test(location.hash)){
    let k=Number(location.hash.slice(6));if(shots[k])jump(k);return
  }
  const at=D.names.findIndex(row=>row.length>6&&'#osm-'+row[4]===location.hash)
  if(at>=0){$('dest').value='a'+at;focusFeature(at)}
 }
 locate();window.addEventListener('hashchange',locate)
 frame(0);$('load').remove();window.ready=true;requestAnimationFrame(loop)
}
start().catch(err=>{console.error(err);$('progress').textContent='请使用开启硬件加速的新版 Chrome 或 Edge。'+err.message})


