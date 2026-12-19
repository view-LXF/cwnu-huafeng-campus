// Optional driving itineraries follow four existing roads. The help line is
// projected onto surveyed/local pavement. It never moves the car by itself.
const journeys=[
 ['通贤桥南行',1,'西河 → 西山'],
 ['彩虹大道',2,'飞虹桥 · 穿行两片区'],
 ['五环大道环线',3,'西山体育中心'],
 ['西华路双桥',4,'从两座桥下穿过']
];
let guide=null,chevrons=null,shotInProgress=false;
// Cache the horizontal driving line separately from the terrain. Round each
// road vertex with a compact smoothstep tangent, then offset to the lane.
// Samples retain the original road distance so arrows and the finish agree.
function driveLine(r){
 if(r.driveLine)return r.driveLine;
 const n=Math.ceil(r.length*2),h=r.length/n,v=[],line=[];
 for(let j=1;j<r.points.length;j++){
  const a=r.points[j-1],b=r.points[j],s=r.dist[j]-r.dist[j-1];
  v.push([(b[0]-a[0])/s,(b[1]-a[1])/s])
 }
 for(let i=0,j=0;i<=n;i++){
  const t=i*h;
  while(j<v.length-1&&t>r.dist[j+1])j++;
  let [dx,dz]=v[j],x=r.points[j][0]+dx*(t-r.dist[j]),z=r.points[j][1]+dz*(t-r.dist[j]);
  // Compensate for the inward shift of rounded corners. Spread the
  // small offset across 20 m either side to keep wheels in their lane.
  let trim=0;
  for(let k=1;k<v.length;k++){
   const d=t-r.dist[k],w=8;
   if(Math.abs(d)<20){
    const bend=v[k-1][0]*v[k][1]-v[k-1][1]*v[k][0];
    trim+=Math.sign(bend)*clamp((Math.abs(bend)-.32)*1.9,0,.52)*(1-d*d/400)**3
   }
   if(Math.abs(d)>=w)continue;
   const u=.5+.5*d/w,a=v[k][0]-v[k-1][0],b=v[k][1]-v[k-1][1];
   const shift=w*u*u*u*(2-u)-Math.max(0,d),turn=u*u*(3-2*u)-(d>0?1:0);
   x+=a*shift;z+=b*shift;dx+=a*turn;dz+=b*turn
  }
  const s=(1.76-trim)/Math.hypot(dx,dz);
  line.push({x:x-dz*s,z:z+dx*s})
 }
 // v² = a / curvature. Forward and backward passes reserve room for
 // acceleration and braking before a bend. Blend speed in distance space.
 const q=new Float64Array(n+1);
 for(let i=0;i<=n;i++){
  const a=line[Math.max(0,i-14)],b=line[i],c=line[Math.min(n,i+14)];
  const k=2*Math.abs((b.x-a.x)*(c.z-b.z)-(b.z-a.z)*(c.x-b.x))/
   Math.max(.01,Math.hypot(b.x-a.x,b.z-a.z)*Math.hypot(c.x-b.x,c.z-b.z)*Math.hypot(c.x-a.x,c.z-a.z));
  q[i]=Math.min(12.4**2,2.45/Math.max(.001,k),5*(r.length-i*h-3.85))
 }
 for(let i=1;i<=n;i++)q[i]=Math.min(q[i],q[i-1]+4.6*h);
 for(let i=n-1;i>=0;i--)q[i]=Math.min(q[i],q[i+1]+5.1*h);
 for(let i=0;i<=n;i++){
  let sum=0;
  for(let j=-12;j<=12;j++)sum+=(13-Math.abs(j))*(i+j>n?q[n]-5*h*(i+j-n):q[Math.max(0,i+j)]);
  line[i].v2=sum/169
 }
 return r.driveLine={n,h,line}
}
const laneA=new V(),laneB=new V();
function lanePoint(r,t,out=new V(),planar=false){
 const {n,h,line}=driveLine(r),u=clamp(t/h,0,n),i=Math.min(n-1,Math.floor(u));
 const a=line[i],b=line[i+1],k=u-i,x=a.x+(b.x-a.x)*k,z=a.z+(b.z-a.z)*k;
 return out.set(x,planar?0:hfWheelHeight(x,z,level(x,z,r.id===4?'road':'deck')),z)
}
function laneSpeed2(r,t){
 const {n,h,line}=driveLine(r),u=clamp(t/h,0,n),i=Math.min(n-1,Math.floor(u));
 return line[i].v2+(line[i+1].v2-line[i].v2)*(u-i)
}
function leaveJourney(){
 if(!guide)return;
 guide=null;
 if(chevrons)chevrons.visible=false;
 $('guidance').hidden=true;
 info(idx)
}
function startJourney(k,cruise=false){
 const row=journeys[k];if(!row)return;
 clearTimeout(toastTimer);$('toast').classList.remove('on');
 pressed={};clearStick();drag=null;
 const [name,id]=row,r=routes[id];
 jump(r.shot);cameraRig=0;setMode('drive');
 const p=lanePoint(r,3),q=lanePoint(r,6.25);
 pos.copy(p);pos.y+=.15;yaw=Math.atan2(p.x-q.x,p.z-q.z);
 resetChase();driveFrame(0,0,0,false);
 guide={k,r,at:3,offset:0,cruise,done:false,stuck:0};
 camera.layers.enable(3);$('guidance').hidden=false;
 $('title').textContent=name;$('dest').value='';
 $('note').textContent='跟随金色箭头　 G 自动巡航　 R 从头出发　 Esc 退出';
 updateGuide();syncHUD()
}
function nearestLane(){
 const g=guide,r=g.r;
 // Restrict the search range. A loop cannot finish by mistaking its start
 // for its end or by taking a shortcut to a road on a different level.
 let best=Infinity,at=g.at;
 const left=Math.max(1,g.at-17),right=Math.min(r.length-1,g.at+17);
 const {h,line,n}=driveLine(r);
 for(let i=Math.floor(left/h);i<Math.min(n,Math.ceil(right/h));i++){
  const {x,z}=line[i],dx=line[i+1].x-x,dz=line[i+1].z-z;
  const u=clamp(((pos.x-x)*dx+(pos.z-z)*dz)/(dx*dx+dz*dz),Math.max(0,left/h-i),Math.min(1,right/h-i));
  const d=(x+dx*u-pos.x)**2+(z+dz*u-pos.z)**2;
  if(d<best){best=d;at=(i+u)*h}
 }
 const p=lanePoint(r,at,laneA);
 g.offset=Math.hypot(p.x-pos.x,p.z-pos.z,p.y-pos.y);
 if(g.offset<8.4)g.at=at;
 if(r.length-g.at<(g.cruise&&speed===0?3.63:3.6)&&g.offset<4.5&&!g.done){
  const auto=g.cruise;g.done=true;g.cruise=false;
  if(auto)speed=0;
  announce('已抵达 · '+journeys[g.k][0])
 }
}
function laneHeading(r,t,span=4){
 const a=lanePoint(r,t-span,laneA,true),b=lanePoint(r,t+span,laneB,true);
 return Math.atan2(a.x-b.x,a.z-b.z)
}
function angleDiff(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b))}
function setCruise(){
 if(!guide)return;
 if(guide.done){startJourney(guide.k,true);return}
 if(guide.offset>5||Math.abs(angleDiff(laneHeading(guide.r,guide.at),yaw))>1.16){
  announce('先沿箭头回到车道，或按 R 回起点');return
 }
 guide.cruise=!guide.cruise;guide.stuck=guide.accel=guide.lastDt=0;updateGuide();
 announce(guide.cruise?'已开启巡航，按方向键接管':'已切换至手动驾驶')
}
function laneControl(dt,forward,turn,brake){
 const g=guide;
 if(!g)return [forward,turn,brake];
 nearestLane();
 if(forward||turn||brake||g.offset>5||document.querySelector('dialog[open]')||document.hidden)g.cruise=false;
 if(!g.cruise)return [forward,turn,brake];
 const r=g.r,d=g.at;
 const goal=lanePoint(r,Math.min(r.length-1,d+Math.min(9,3.25+.46*Math.max(0,speed))),laneA,true);
 const dx=goal.x-pos.x,dz=goal.z-pos.z;
 const lateral=dx*Math.cos(yaw)-dz*Math.sin(yaw);
 const curvature=2*lateral/Math.max(2,dx*dx+dz*dz);
 const lock=Math.min(.47,Math.atan(2.76*8*(1-weatherUniform.value.x*.143)/(1+speed*speed)));
 const wheel=clamp(Math.atan(curvature*2.76)/lock,-1,1);
 // Ease the final metre to zero acceleration. Predict the next sample so
 // driveFrame can apply its existing traction, steering and collision limits.
 const d1=d+Math.max(0,speed)*dt*.5,remain=Math.max(.000001,r.length-d1-3.6);
 const desired=remain<1?Math.sqrt(3.75)*remain**(2/3):Math.sqrt(Math.max(0,laneSpeed2(r,d1)));
 const feed=remain<1?-2.5*Math.cbrt(remain):(laneSpeed2(r,d1+1)-laneSpeed2(r,d1-1))*.25;
 const prev=g.accel||0;
 const demand=feed*speed/Math.max(.001,desired)+(desired-speed)*3;
 // Respond promptly from rest, then ease back to the cruising limits.
 const launch=clamp(2-speed,0,1),step=.5*(dt+(g.lastDt||0));
 g.lastDt=dt;
 g.accel=clamp(clamp(demand,-4,2.9+2.4*launch),prev-8*step,prev+(8+64*launch)*step);
 const target=remain<.02&&speed<.17?Math.max(0,Math.sqrt(Math.max(0,speed))-.9*dt)**2:Math.max(speed<0?.001:0,speed+g.accel*dt);
 g.stuck=speed<.35?g.stuck+dt:0;
 if(g.stuck>2){g.cruise=false;announce('巡航已暂停，按 R 从头出发');return [0,0,true]}
 return [target/18,wheel,false]
}
function guideMesh(){
 const n=16,g=new T.BufferGeometry();
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*12*3),3).setUsage(T.DynamicDrawUsage));
 g.setAttribute('strength',new T.BufferAttribute(new Float32Array(n*12),1).setUsage(T.DynamicDrawUsage));
 const m=new T.ShaderMaterial({transparent:true,side:T.DoubleSide,depthTest:true,depthWrite:false,
  polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-3,
  vertexShader:'attribute float strength; varying float alpha;void main(){ alpha=strength; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader:`varying float alpha;void main(){
    gl_FragColor=vec4(1.62,.65,.075,alpha);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`
 });
 const mesh=new T.Mesh(g,m);mesh.frustumCulled=false;mesh.layers.set(3);mesh.renderOrder=7;
 scene.add(mesh);return mesh
}
const arrowShape=[0,.72,.87,.03,.87,-.37,0,.72,.87,-.37,0,.31];
function updateGuide(){
 if(!guide||mode!=='drive')return;
 const g=guide,r=g.r,t=g.at,remain=Math.max(0,Math.round(r.length-t));
 const q=lanePoint(r,t+(g.offset>8?0:Math.min(remain,11)),laneA,true),angle=angleDiff(yaw,Math.atan2(pos.x-q.x,pos.z-q.z));
 const hint=g.done?'已抵达':g.offset>8?'回到路线':Math.abs(angle)>1.87?'前方掉头':Math.abs(angle)>.18?(angle<0?'向左行驶':'向右行驶'):'沿路前行';
 const text=g.done?'自驾完成 · '+Math.round(r.length)+' 米':'自驾　/　还剩 '+remain+' 米';
 if($('chapter').textContent!==text)$('chapter').textContent=text;
 const tag=$('nextTurn');if(tag.textContent!==hint)tag.textContent=hint;
 const turn=g.done?0:angle;
 if(g.hudTurn!==turn){g.hudTurn=turn;$('direction').style.transform='rotate('+turn+'rad)'}
 const toggle=$('cruise'),label=g.done?'再出发':g.cruise?'接管':'巡航';
 if(toggle.textContent!==label)toggle.textContent=label;
 if(g.hudCruise!==g.cruise){g.hudCruise=g.cruise;toggle.setAttribute('aria-pressed',!!g.cruise)}
 if(!chevrons)chevrons=guideMesh();
 chevrons.visible=!g.done&&!shotInProgress&&!$('ui').classList.contains('gone');
 if(!chevrons.visible||g.arrowAt===t)return;
 const geo=chevrons.geometry,b=geo.attributes.position,s=geo.attributes.strength;
 // Arrow sites stay fixed every 4.4 m. Only their opacity varies in between.
 const start=Math.ceil((t+2)/4.4)*4.4,end=Math.min(t+68,r.length-1);
 let n=0,changed=start!==g.arrowStart;
 for(let at=start;at<end;at+=4.4){
  const weight=.85*clamp((at-t-2)/5,0,1)*clamp((68-at+t)/28,0,1);
  s.array.fill(weight,n,n+12);
  if(!changed&&n<g.arrowCount){n+=12;continue}
  changed=true;
  const a=laneHeading(r,at,2),dx=Math.cos(a),dz=-Math.sin(a);
  const p=lanePoint(r,at,laneA),q=lanePoint(r,at+.9,laneB),up=(q.y-p.y)/.9;
  for(let side=-1;side<=1;side+=2){
   for(let j=0;j<arrowShape.length;j+=2){
    const u=arrowShape[j],v=arrowShape[j+1];
    const x=p.x+u*side*dx+v*dz,z=p.z+u*side*dz-v*dx;
    b.setXYZ(n++,x,p.y+.078+up*v,z)
   }
  }
 }
 if(changed)b.needsUpdate=true;
 s.needsUpdate=true;geo.setDrawRange(0,n);
 g.arrowAt=t;g.arrowCount=n;g.arrowStart=start
}
