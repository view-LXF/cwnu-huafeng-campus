// Cross sections of the parked saloon, metres along X. Keep the belt line
// and a narrow return at the bottom so light wraps around all four corners.
function vehicleSection(profile,contour){
 function loft(profile,ring){
  const p=[],ix=[],n=ring.length;
  for(const [x,y,w,h] of profile)for(const [z,t] of ring)p.push(x,y+h*t,w*z);
  for(let j=0;j<profile.length-1;j++)for(let i=0;i<n-1;i++){
   const a=j*n+i;ix.push(a,a+1,a+n,a+1,a+n+1,a+n)
  }
  // Flat end faces use separate normals from the leading edge.
  const side=p.length/3;
  p.push(...p.slice(0,n*3),...p.slice(-n*3));
  for(let i=1;i<n-1;i++)ix.push(side,side+i+1,side+i,side+n,side+n+i,side+n+i+1);
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setIndex(ix);g.computeVertexNormals();
  return g
 }
 return loft(profile,contour.concat(contour.slice().reverse().map(([z,y])=>[-z,y])))
}
function saloonSections(){
 const arch=vehicleSection;
 const body=arch([[-2.178,.315,.702,.473],[-2.164,.262,.779,.557],[-2.125,.215,.836,.664],
  [-2.04,.213,.882,.691],[-1.823,.216,.915,.708],[-1.482,.216,.932,.733],[-1.205,.219,.922,.705],
  [-.693,.224,.926,.69],[-.165,.228,.924,.678],[.566,.225,.913,.66],[1.041,.212,.917,.676],
  [1.421,.208,.929,.654],[1.791,.206,.908,.593],[2.017,.218,.874,.503],[2.116,.235,.829,.457],
  [2.164,.268,.768,.392],[2.177,.298,.727,.337]],
  [[-.916,0],[-.962,.066],[-.981,.187],[-.982,.258],[-.966,.305],[-.984,.56],[-1,.788],
   [-1,.847],[-.989,.882],[-.975,.92],[-.927,.958],[-.891,.979],[-.769,.985],[-.468,1]]);
 const canopy=arch([[-1.665,.909,.793,.062],[-1.537,.901,.801,.133],[-1.139,.888,.817,.396],
  [-.932,.883,.819,.506],[-.75,.882,.82,.561],[-.463,.873,.824,.586],[.201,.864,.823,.585],
  [.37,.856,.82,.551],[.511,.852,.82,.498],[.632,.848,.812,.439],[1.28,.822,.777,.049]],
  [[-1,0],[-.996,.054],[-.965,.275],[-.863,.824],[-.829,.923],[-.803,.963],[-.758,.994],[-.515,1]]);
 const top=arch([[-.989,1.358,.624,.031],[-.902,1.397,.659,.019],[-.741,1.414,.664,.041],
  [-.527,1.424,.675,.046],[-.199,1.432,.68,.042],[.233,1.414,.677,.045],[.398,1.38,.664,.041],[.576,1.307,.635,.021]],
  [[-1,0],[-.977,.643],[-.89,.882],[-.578,1]]);
 return {body,canopy,top}
}
function roadsideFinish(m,glass){
 m.customProgramCacheKey=()=>glass?'saloon-glass':'saloon-paint';
 m.onBeforeCompile=s=>{
  topUniforms(s);receiveCampusShadow(s);
  Object.assign(s.uniforms,skyUniforms,{ambientDay:power10,weather:weatherUniform});
  s.vertexShader='varying vec3 carLocal,carWorld;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
   carLocal=position;carWorld=(instanceMatrix*vec4(position,1.)).xyz;`);
  s.fragmentShader=skyGLSL+'varying vec3 carLocal,carWorld;uniform vec4 weather;uniform float ambientDay;\n'+s.fragmentShader.replace('#include <opaque_fragment>',`
   vec3 wR=inverseTransformDirection(reflect(-normalize(vViewPosition),normal),viewMatrix);
   float edge=clamp(1.-abs(dot(normalize(vViewPosition),normal)),0.,1.);
   vec3 refl=mix(vec3(.076,.072,.07)*ambientDay,clouds(wR),smoothstep(-.051,.23,wR.y));
   if(length(vViewPosition)<61.){
    for(int i=0;i<7;i++){
     float u=float(i);
     vec3 p=carWorld+wR*(2.5+.91*u+1.31*u*u);
     vec2 cover=topSample(p.xz);
     if(cover.x>p.y){
      float facing=step(.2,wR.y);
      vec3 city=mix(vec3(.182,.194,.201),vec3(.052,.084,.036),cover.y);
      refl=mix(refl,city*ambientDay*(.62+.38*facing),.91);break;
     }
    }
   }
   refl/=1.+.33*refl;
   ${glass?`
    float side=abs(carLocal.z);
    float rise=carLocal.y-.89;
    float border=smoothstep(.653,.743,side+.153*rise);
    float post=abs(carLocal.x+.228-.071*rise);
    float gasket=min(post-.051,min(.546-rise,rise+.037+carLocal.x*.024));
    vec3 cabin=vec3(.012,.018,.023)*ambientDay;
    vec3 tint=cabin+refl*vec3(.63,.78,.867)*(.251+.68*edge*edge)+outgoingLight*.047;
    float heat=.5+.5*cos(157.*carLocal.y);
    tint+=step(carLocal.x,-.92)*(1.-border)*vec3(.016,.009,.006)*pow(heat,8.);
    outgoingLight=mix(tint,cabin*.49+refl*.074,border*(1.-smoothstep(-.009,.002,gasket)));
   `:`
    float base=.064+.091*max(wR.y,0.)+.054*weather.x;
    outgoingLight=outgoingLight*.87+refl*(base+.47*pow(edge,4.)+.18*diffuseColor.rgb);
    outgoingLight*=.72+.28*smoothstep(.132,.826,carLocal.y);
   `}
   #include <opaque_fragment>`)
 }
}

function fleetPlates(){
 const card=document.createElement('canvas');card.width=512;card.height=144;
 const ctx=card.getContext('2d');
 ctx.fillStyle='#144578';ctx.fillRect(0,0,512,144);
 ctx.strokeStyle='#c4d1e2';ctx.lineWidth=4;ctx.strokeRect(9,9,494,126);
 ctx.fillStyle='#ebf0f1';ctx.font='bold 85px "Microsoft YaHei",sans-serif';ctx.textAlign='center';
 ctx.fillText('华 凤 校 园',256,100,436);
 const map=new T.CanvasTexture(card);map.colorSpace=T.SRGBColorSpace;map.anisotropy=4;
 const surface=new T.MeshStandardMaterial({roughness:.37,map});
 return {front:new T.PlaneGeometry().rotateY(Math.PI/2),rear:new T.PlaneGeometry().rotateY(-Math.PI/2),surface}
}
