// Optional driving itineraries follow four existing roads. The help line is
// projected onto surveyed/local pavement. It never moves the car by itself.
const journeys=[
 ['通贤桥南行',1,'西河 → 西山'],
 ['彩虹大道',2,'飞虹桥 · 穿行两片区'],
 ['五环大道环线',3,'西山体育中心'],
 ['西华路双桥',4,'从两座桥下穿过']
];
let guide=null,chevrons=null,shotInProgress=false;
function lanePoint(r,t){
 const p=routeSample(r,t),a=routeSample(r,t-5),b=routeSample(r,t+5);
 const dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz)||1;
 p.x-=1.76*dz/l;p.z+=1.76*dx/l;
 const y=level(p.x,p.z,r.id===4?'road':'deck');
 p.y=hfWheelHeight(p.x,p.z,y);
 return p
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
 const p=lanePoint(r,3),q=lanePoint(r,8);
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
 for(let i=1;i<r.dist.length;i++){
  const a=r.dist[i-1],b=r.dist[i];if(b<left||a>right)continue;
  const [x,z]=r.points[i-1],dx=r.points[i][0]-x,dz=r.points[i][1]-z,h=b-a;
  const u=clamp(((pos.x-x)*dx+(pos.z-z)*dz)/h+a,Math.max(a,left),Math.min(b,right));
  const d=Math.hypot(x+dx*(u-a)/h-pos.x,z+dz*(u-a)/h-pos.z);
  if(d<best){best=d;at=u}
 }
 const p=lanePoint(r,at);
 g.offset=Math.hypot(p.x-pos.x,p.z-pos.z,p.y-pos.y);
 if(g.offset<8.4)g.at=at;
 if(r.length-g.at<3.6&&g.offset<4.5&&!g.done){
  const auto=g.cruise;g.done=true;g.cruise=false;
  if(auto)speed=0;
  announce('已抵达 · '+journeys[g.k][0])
 }
}
function laneHeading(r,t,span=4){
 const a=lanePoint(r,t-span),b=lanePoint(r,t+span);
 return Math.atan2(a.x-b.x,a.z-b.z)
}
function angleDiff(a,b){return Math.atan2(Math.sin(a-b),Math.cos(a-b))}
function setCruise(){
 if(!guide)return;
 if(guide.done){startJourney(guide.k,true);return}
 if(guide.offset>5||Math.abs(angleDiff(laneHeading(guide.r,guide.at),yaw))>1.16){
  announce('先沿箭头回到车道，或按 R 回起点');return
 }
 guide.cruise=!guide.cruise;guide.stuck=0;updateGuide();
 announce(guide.cruise?'已开启巡航，按方向键接管':'已切换至手动驾驶')
}
function laneControl(dt,forward,turn,brake){
 const g=guide;
 if(!g)return [forward,turn,brake];
 nearestLane();
 if(forward||turn||brake||g.offset>5||document.querySelector('dialog[open]')||document.hidden)g.cruise=false;
 if(!g.cruise)return [forward,turn,brake];
 const r=g.r,d=g.at,rest=r.length-d;
 const goal=lanePoint(r,Math.min(r.length-1,d+Math.min(9,3.25+.46*Math.max(0,speed))));
 const dx=goal.x-pos.x,dz=goal.z-pos.z;
 const lateral=dx*Math.cos(yaw)-dz*Math.sin(yaw);
 const curvature=2*lateral/Math.max(2,dx*dx+dz*dz);
 const lock=Math.min(.47,Math.atan(2.76*8*(1-weatherUniform.value.x*.143)/(1+speed*speed)));
 const wheel=clamp(Math.atan(curvature*2.76)/lock,-1,1);
 const ahead=laneHeading(r,d+11);
 const bend=Math.max(Math.abs(angleDiff(ahead,laneHeading(r,d+1))),Math.abs(angleDiff(laneHeading(r,d+24),ahead))*.78);
 const target=Math.min(12.4,Math.max(4,12.4-11*bend),Math.sqrt(Math.max(0,5.3*(rest-3))));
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
function updateGuide(){
 if(!guide||mode!=='drive')return;
 const g=guide,r=g.r,t=g.at,remain=Math.max(0,Math.round(r.length-t));
 const q=lanePoint(r,t+(g.offset>8?0:Math.min(remain,11))),angle=angleDiff(yaw,Math.atan2(pos.x-q.x,pos.z-q.z));
 const hint=g.done?'已抵达':g.offset>8?'回到路线':Math.abs(angle)>1.87?'前方掉头':Math.abs(angle)>.18?(angle<0?'向左行驶':'向右行驶'):'沿路前行';
 const text=g.done?'自驾完成 · '+Math.round(r.length)+' 米':'自驾　/　还剩 '+remain+' 米';
 if($('chapter').textContent!==text)$('chapter').textContent=text;
 const tag=$('nextTurn');if(tag.textContent!==hint)tag.textContent=hint;
 $('direction').style.transform='rotate('+(g.done?0:angle)+'rad)';
 const toggle=$('cruise'),label=g.done?'再出发':g.cruise?'接管':'巡航';
 if(toggle.textContent!==label)toggle.textContent=label;
 toggle.setAttribute('aria-pressed',!!g.cruise);
 if(!chevrons)chevrons=guideMesh();
 chevrons.visible=!g.done&&!shotInProgress&&!$('ui').classList.contains('gone');
 if(!chevrons.visible)return;
 const geo=chevrons.geometry,b=geo.attributes.position,s=geo.attributes.strength;
 let n=0;
 for(let at=Math.ceil((t+2)/4.4)*4.4;at<Math.min(t+68,r.length-1);at+=4.4){
  const p=lanePoint(r,at),q=lanePoint(r,at+.9),a=laneHeading(r,at,2),dx=Math.cos(a),dz=-Math.sin(a);
  const weight=.85*clamp((at-t-2)/5,0,1)*clamp((68-at+t)/28,0,1);
  const y=.078,up=(q.y-p.y)/.9;
  for(const side of [-1,1]){
   for(const [u,v] of [[0,.72],[.87,.03],[.87,-.37],[0,.72],[.87,-.37],[0,.31]]){
    const x=p.x+u*side*dx+v*dz,z=p.z+u*side*dz-v*dx;
    b.setXYZ(n,x,p.y+y+up*v,z);s.setX(n++,weight)
   }
  }
 }
 b.needsUpdate=s.needsUpdate=true;geo.setDrawRange(0,n)
}
