// Offline camera regression. Usage: node continuity.cjs build/index.html [report.json]
// Requires playwright-core and local Chromium. Only startup uses the real renderer.
'use strict';
const {openViewer}=require('./browser.cjs');
const fs=require('node:fs'), path=require('node:path'), {pathToFileURL}=require('node:url');

function installClock(){
  const request=window.requestAnimationFrame.bind(window);
  const cancel=window.cancelAnimationFrame.bind(window);
  const queue=new Map();
  let serial=0, t;
  // Allow every startup callback through. The ready branch schedules the main
  // loop after setting window.ready, so its very first timestamp is controlled.
  window.requestAnimationFrame=callback=>{
    if(!window.ready)return request(callback);
    queue.set(--serial,callback);
    return serial;
  };
  window.cancelAnimationFrame=id=>id<0?queue.delete(id):cancel(id);
  window.motionClock={
    start(){
      t=performance.now();
      Object.defineProperty(performance,'now',{configurable:true,value:()=>t});
    },
    elapse(seconds){t+=seconds*1000},
    tick(seconds){
      this.elapse(seconds);
      if(!queue.size)throw Error('No main rAF pending after window.ready');
      for(const [id,callback] of [...queue]){
        if(queue.delete(id))callback(t);
      }
    }
  };
}

// Runs synchronously in a disposable page. Input is delivered to the viewer’s
// DOM handlers. Only the native capture bookkeeping for a synthetic id is faked.
function measure(){
  const timer=window.motionClock,canvas=document.querySelector('#world'),deg=180/Math.PI;
  let hidden=false, captured=null, draws=0, checks=0;
  Object.defineProperties(document,{
    hidden:{configurable:true,get:()=>hidden},
    visibilityState:{configurable:true,get:()=>hidden?'hidden':'visible'}
  });
  Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>[]});
  canvas.setPointerCapture=id=>{captured=id};
  canvas.hasPointerCapture=id=>captured===id;
  canvas.releasePointerCapture=id=>{if(id===captured)captured=null};
  // Exercise the actual rAF -> frame -> controller -> camera path. Omitting
  // the draw call avoids thousands of GPU submissions during simulated time.
  render=()=>{draws++};
  frozen=false;
  timer.start();
  const failures=[],rows=[],comparisons=[],interruptions=[];
  const check=(test,name,details={})=>{checks++;if(!test)failures.push({name,...details})};
  function limit(name,actual,maximum,details={}){
    check(Number.isFinite(actual)&&actual<=maximum+1e-7,name,{actual,maximum,...details});
  }
  function send(target,e){
    Object.defineProperty(e,'timeStamp',{value:performance.now()});
    target.dispatchEvent(e);
  }
  function key(code,down){
    send(document.body,new KeyboardEvent(down?'keydown':'keyup',{
      bubbles:true,cancelable:true,code,key:code.replace('Key','').toLowerCase()
    }));
  }
  function pointer(type,x=0,y=0){
    send(canvas,new PointerEvent('pointer'+type,{pointerId:86,pointerType:'mouse',
      isPrimary:true,bubbles:true,cancelable:true,clientX:320+x,clientY:220+y,
      button:type==='move'?-1:0,buttons:type==='up'?0:1}));
    if(type==='up')captured=null;
  }
  function visibility(value){
    hidden=value;
    document.dispatchEvent(new Event('visibilitychange'));
  }
  function pose(){
    const c=camera.position.clone(),q=camera.quaternion.clone(),p=pos.clone();
    const coordinates=[...c.toArray(),...q.toArray(),...p.toArray(),camera.fov,yaw,pitch,speed,trail?.at??0];
    if(!coordinates.every(Number.isFinite)||Math.abs(q.lengthSq()-1)>1e-5)throw Error('Invalid pose at '+performance.now()+' ms');
    return {c,q,p,fov:camera.fov,at:trail?.at};
  }
  function tick(dt){
    const n=draws;
    timer.tick(dt);
    if(draws!==n+1)throw Error('Expected one camera update per visible rAF, observed '+(draws-n));
    return pose();
  }
  const flat=(a,b)=>Math.hypot(a.x-b.x,a.z-b.z);
  const angle=(a,b)=>a.q.angleTo(b.q)*deg; // shortest 3D turn, including wrap at +/-pi
  const diff=(a,b)=>({planar:flat(a.c,b.c),height:Math.abs(a.c.y-b.c.y),turn:angle(a,b),
    fov:Math.abs(a.fov-b.fov),body:flat(a.p,b.p),metres:a.at==null?0:b.at-a.at});
  const maximum=xs=>Math.max(...xs);
  const p95=xs=>[...xs].sort((a,b)=>a-b)[Math.ceil(.95*xs.length)-1];
  const intervals={'60Hz':[2,2,2,2,2,2],'30Hz':[4,4,4],'120Hz':Array(12).fill(1),mixed:[1,3,2,2,4]};
  // All patterns sum to twelve 1/120 s ticks. Record exact common checkpoints
  // every 100 ms, plus a normalized velocity for each individual visible frame.
  function segment(pattern,tenths,before=()=>{}){
    let units=0,last=pose(),older=null,previousStep=0;
    const anchors=[last],samples=[];
    for(let k=0;k<tenths;k++){
      for(const step of pattern){
        units+=step;
        const t=units/120,dt=step/120;
        before(t);
        const next=tick(dt),change=diff(last,next);
        for(const field in change)change[field]/=dt;
        const sample={...change,t,dt,at:next.at};
        if(older){
          // Compare the middle pose with constant velocity interpolation.
          // Scaling by the actual two intervals catches alternating head
          // motion even when its unsigned first differences look uniform.
          const u=previousStep/(previousStep+dt),k=2/(previousStep*dt);
          const middleY=older.c.y+(next.c.y-older.c.y)*u;
          const middleQ=older.q.clone().slerp(next.q,u);
          sample.headAccel=Math.abs(last.c.y-middleY)*k;
          sample.turnAccel=middleQ.angleTo(last.q)*deg*k;
        }
        samples.push(sample);
        older=last;previousStep=dt;
        last=next;
      }
      anchors.push(last);
    }
    return {anchors,samples};
  }
  function setup(which){
    key('KeyW',false);key('KeyD',false);key('KeyA',false);
    if(which==='walk'){jump(1);setMode('walk')}
    else if(which==='fly'||which==='drag'){jump(6);if(which==='drag')yaw=-Math.PI+.21}
    else if(which==='road'){beginRoute(4)}
    else if(which==='stairs'){beginRoute(8)}
    else if(which==='bend'){beginRoute(7)}
    else if(which==='film'){jump(6);document.querySelector('#film').click()}
    else {startJourney(3,which==='cruise');if(which==='cabin'){cameraRig=2;resetChase()}}
    tick(0); // settle the deliberate cut before measuring
  }
  timer.tick(0);
  const refs=new Map();
  function record(which,cadence,trace,limits,expected={}){
    const {anchors,samples}=trace, label=which+'/'+cadence;
    const row={which,cadence,frames:samples.length,seconds:samples.at(-1).t,peaks:{},p95:{}};
    for(const field of ['planar','height','turn','fov','body','metres']){
      const worst=samples.reduce((a,b)=>a[field]>=b[field]?a:b);
      row.peaks[field]={value:worst[field],atSec:worst.t,atMetres:worst.at};
      row.p95[field]=p95(samples.map(s=>s[field]));
      if(field in limits)limit(label+' '+field,worst[field],limits[field],{atSec:worst.t,atMetres:worst.at});
    }
    row.maxStep={};
    for(const field of ['planar','height','turn','fov'])row.maxStep[field]=maximum(samples.map(s=>s[field]*s.dt));
    row.acceleration={};
    for(const field of ['headAccel','turnAccel']){
      const values=samples.slice(1).map(s=>s[field]);
      const peak=maximum(values),atSec=samples[values.indexOf(peak)].t;
      row.acceleration[field]={peak,p95:p95(values),atSec};
      if(which==='walk'||which==='fly')limit(label+' '+field,peak,field==='headAccel' ? .3 : 1,{atSec});
    }
    row.errors={};
    for(const [field,[target,tolerance]] of Object.entries(expected)){
      const err=maximum(samples.map(s=>Math.abs(s[field]-target)));
      row.errors[field]=err;
      limit(label+' uniform '+field,err,tolerance,{target});
    }
    rows.push(row);
    if(!refs.has(which)){refs.set(which,anchors);return}
    const ref=refs.get(which);
    const offsets=anchors.map((a,i)=>({eye:a.c.distanceTo(ref[i].c),angle:angle(a,ref[i]),fov:Math.abs(a.fov-ref[i].fov)}));
    const driving=['cruise','steer','cabin'].includes(which);
    const thresholds=driving?{eye:.14,angle:.75,fov:.15}:{eye:.045,angle:.25,fov:.04};
    if(which==='cruise'){
      // The throttle ramp can move the start of steady cruise by up to one
      // 30 Hz sample. Once settled, compare travel from the first checkpoint.
      thresholds.eye=12.4/30;
      thresholds.travel=.035;
      offsets.forEach((o,i)=>{
        o.travel=Math.abs(flat(anchors[0].c,anchors[i].c)-flat(ref[0].c,ref[i].c));
      });
    }
    const comparison={which,cadence,reference:'60Hz'};
    for(const [field,bound] of Object.entries(thresholds)){
      const values=offsets.map(o=>o[field]),max=maximum(values);
      comparison[field]=max;
      limit(label+' vs 60Hz '+field,max,bound,{atSec:values.indexOf(max)/10});
    }
    comparisons.push(comparison);
  }
  for(const [cadence,pattern] of Object.entries(intervals)){
    for(const [which,rate] of [['walk',2.3],['fly',26]]){
      setup(which);key('KeyW',true);
      segment(pattern,8); // leave the acceleration ramp out of constant speed
      const trace=segment(pattern,20);
      key('KeyW',false);
      record(which,cadence,trace,{height:.16,turn:.05,fov:.01},{planar:[rate,rate*.01],body:[rate,rate*.01]});
      const first=trace.anchors[0],last=trace.anchors.at(-1);
      const forward=-(last.c.x-first.c.x)*Math.sin(yaw)-(last.c.z-first.c.z)*Math.cos(yaw);
      limit(which+'/'+cadence+' signed displacement',Math.abs(forward-2*rate),.02*rate);
    }
    setup('cruise');
    segment(pattern,60); // allow a 2.9 m/s² cruise ramp to reach 12.4 m/s
    record('cruise',cadence,segment(pattern,20),{turn:40,height:4,fov:1},{body:[12.4,.15],planar:[12.4,.4]});
    check(guide?.cruise,'cruise/'+cadence+' remained active');
    for(const which of ['steer','cabin']){
      setup(which);key('KeyW',true);
      const trace=segment(pattern,24,t=>{
        if(t>1&&t<=1.1&&!pressed.KeyD)key('KeyD',true);
        if(t>1.2&&pressed.KeyD){key('KeyD',false);key('KeyA',true)}
        if(t>1.4&&pressed.KeyA)key('KeyA',false);
      });
      key('KeyW',false);
      // 18 m/s car plus a 7.4 m arm rotating at the bicycle steering limit.
      record(which,cadence,trace,{planar:29,body:18.1,height:4.5,turn:100,fov:3.5});
      check(speed>10&&maximum(trace.samples.map(s=>s.turn))>5,which+'/'+cadence+' acceleration and steering exercised');
    }
    for(const [which,metres] of [['road',0],['stairs',null],['bend',42]]){
      setup(which);
      const start=metres??Math.max(0,trail.length-15);
      if(start){routeSeek.value=start;routeSeek.dispatchEvent(new Event('input'));tick(0)}
      const duration=Math.min(which==='stairs'?115:60,Math.floor(10*(trail.length-trail.at-.3)/routeSpeed));
      if(duration<10)throw Error('Insufficient route window for '+which);
      const distanceRate=routeSpeed;
      const trace=segment(pattern,duration);
      check(playing&&!!trail,which+'/'+cadence+' stayed on route');
      record(which,cadence,trace,{planar:distanceRate*1.45,height:which==='stairs'?1.65:2.5,turn:85,fov:.01},{metres:[distanceRate,.015]});
      check(maximum(trace.samples.map(s=>s.planar))>.6*distanceRate,which+'/'+cadence+' actual camera moved');
    }
    for(const which of ['drag','orbit']){
      setup(which);
      const fly=which==='drag',dx=fly?240:120,dy=fly?120:0,gain=fly ? .0034 : .0058;
      const expectedTurn=Math.hypot(dx,dy)*gain*deg,initialYaw=yaw,initialPitch=pitch;
      pointer('down');
      const trace=segment(pattern,10,t=>pointer('move',dx*t,dy*t));
      pointer('up',dx,dy);
      record(which,cadence,trace,{planar:fly ? .01 : 6,height:fly ? .01 : 2,fov:.01},{turn:[expectedTurn,fly ? .08 : 2]});
      const desired=new T.Quaternion().setFromEuler(new T.Euler(initialPitch-dy*gain,initialYaw-dx*gain,0,'YXZ'));
      const error=fly?camera.quaternion.angleTo(desired):Math.abs(cameraOrbit+dx*gain);
      limit(which+'/'+cadence+' signed rotation',error*deg,.05);
      const released=pose();
      pointer('move',dx+40,dy+10);
      limit(which+'/'+cadence+' released pointer',angle(released,tick(1/60)),.1);
    }
  }

  const normal=intervals['60Hz'];
  // A 200 ms gap may advance the viewer by at most its 80 ms physics cap.
  // A second or delayed catch-up spike is also a failure. For the film the
  // script stays within its first linear shot, far from an intentional cut.
  const filmStartPoint=new T.Vector3(...path[0][1]),filmEndPoint=new T.Vector3(...path[0][2]);
  const filmRate=flat(filmStartPoint,filmEndPoint)/6;
  function warmRate(which,nominal){
    const warm=segment(normal,which==='cruise'?60:8);
    if(which!=='film')return nominal;
    // Optional easing at each end of the shot changes its central slope.
    // Measure that slope in the preceding 100 ms and bound it by shot length.
    const rate=10*flat(warm.anchors.at(-1).c,warm.anchors.at(-2).c);
    limit('film steady speed',Math.abs(nominal-rate),nominal*.2);
    return rate;
  }
  function verticalLimit(which,rate){
    if(which==='film')return rate*Math.abs(filmStartPoint.y-filmEndPoint.y)/(6*filmRate)+.03;
    return which==='cruise'?4:2.5;
  }
  for(const [which,nominal] of [['walk',2.3],['fly',26],['cruise',12.4],['road',5.2],['film',filmRate]]){
    setup(which);
    if(which==='walk'||which==='fly')key('KeyW',true);
    const rate=warmRate(which,nominal);
    const a=pose(),b=tick(.2),jump=diff(a,b),after=segment(normal,3);
    const peakError=maximum(after.samples.map(s=>Math.abs(s.planar-rate)));
    const name='stall/'+which;
    interruptions.push({name,rate,jump,peakError,recovered:diff(b,after.anchors.at(-1))});
    limit(name+' distance',jump.planar,.08*rate+.005);
    limit(name+' turn',jump.turn,which==='cruise'?3.2:1.5);
    limit(name+' height',jump.height,.08*verticalLimit(which,rate));
    limit(name+' no delayed jump',peakError,which==='cruise' ? .35 : rate*.02);
    if(which==='road')limit(name+' route time',jump.metres/5.2,.0801);
    key('KeyW',false);
  }
  for(const which of ['walk','fly','steer','cruise']){
    setup(which);
    if(which!=='cruise')key('KeyW',true);
    segment(normal,12);
    if(which==='fly'){pointer('down');pointer('move',40,0);tick(1/60)}
    const a=pose(),name='blur/'+which;
    check(flat(a.p,segment(normal,1).anchors.at(-1).p)>.1,name+' precondition moving');
    const before=pose();
    window.dispatchEvent(new Event('blur'));
    check(!pressed.KeyW&&!drag&&!captured&&!guide?.cruise&&Math.abs(speed)<.001,name+' input and speed cleared');
    window.dispatchEvent(new Event('focus'));
    if(which==='fly')pointer('move',130,30);
    const first=tick(1/60),rest=segment(normal,5),stopped=rest.anchors.at(-1);
    const jump=diff(before,first),drift=diff(before,stopped);
    interruptions.push({name,jump,drift});
    limit(name+' body drift',drift.body,.015);
    // A moving boom can ease back toward its nominal length after braking.
    limit(name+' camera drift',drift.planar,(which==='steer'||which==='cruise') ? .48 : .02);
    limit(name+' first frame angle',jump.turn,.75);
    limit(name+' recovered angle',drift.turn,1.5);
    limit(name+' first frame height',jump.height,.08);
    key('KeyW',false);key('KeyW',true);
    const resumed=segment(normal,4).anchors.at(-1);
    check(flat(stopped.p,resumed.p)>.1,name+' fresh key accepted');
    key('KeyW',false);
  }
  for(const [which,nominal] of [['road',5.2],['film',filmRate]]){
    setup(which);
    const rate=warmRate(which,nominal);
    const before=pose(),name='hidden/'+which;
    visibility(true);timer.elapse(4);visibility(false);
    const first=tick(1/60),jump=diff(before,first);
    const recovery=segment(normal,3),drift=diff(first,recovery.anchors.at(-1));
    interruptions.push({name,rate,jump,drift});
    limit(name+' skipped background duration',jump.planar,rate/60+.002);
    limit(name+' first frame angle',jump.turn,.35);
    limit(name+' first frame height',jump.height,verticalLimit(which,rate)/60);
    limit(name+' resumed rate',Math.abs(drift.planar/.3-rate),rate*.02);
    check(playing,name+' playback remained active');
  }
  return {checks,draws,failures,rows,comparisons,interruptions};
}

async function main(){
  const [file='build/index.html',reportFile=path.join('tests','continuity.json')]=process.argv.slice(2);
  if(!fs.statSync(file).isFile())throw Error('Expected local HTML file');
  if(!/\.json$/i.test(reportFile))throw Error('Expected .json report path');
  const browser=await openViewer();
  const errors=[],requests=[],report={
    file:path.basename(file),browser:browser.version(),errors,requests,
    units:{peaks:'m/s and deg/s',p95:'m/s and deg/s',maxStep:'m and deg',acceleration:'m/s² and deg/s²',
      comparisons:'m and deg at matched 100 ms checkpoints',interruptions:'m and deg, peakError in m/s'},
    note:'Synthetic rAF time, normal startup, draw calls omitted during replay. Does not measure physical frame rate.'
  };
  try{
    const page=await browser.newPage({viewport:{width:1152,height:648}});
    await page.context().setOffline(true);
    page.setDefaultTimeout(120000);
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',e=>{if(e.type()==='error')errors.push(e.text().slice(0,400))});
    page.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url())});
    await page.addInitScript(installClock);
    await page.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'domcontentloaded'});
    // Poll without rAF. The simulated frame queue is idle until measure starts.
    await page.waitForFunction(()=>window.ready||document.querySelector('#progress')?.textContent.includes('Chrome'),null,{polling:50});
    if(!await page.evaluate(()=>window.ready))throw Error(await page.locator('#progress').textContent());
    Object.assign(report,await page.evaluate(measure));
    for(const row of report.rows.filter(r=>r.cadence==='60Hz')){
      const {planar,height,turn,fov}=row.peaks;
      console.log(row.which,'peak m/s',planar.value.toFixed(3),'vertical',height.value.toFixed(3),
        'turn deg/s',turn.value.toFixed(3),'FOV deg/s',fov.value.toFixed(3));
    }
    const bad=[...report.failures,...errors,...requests];
    if(bad.length){console.error('FAILED',bad.length,JSON.stringify(bad.slice(0,10)));process.exitCode=1}
    else console.log('PASSED',report.checks,'checks,',report.draws,'simulated camera frames');
  }catch(e){
    report.exception=e.stack;throw e;
  }finally{
    await browser.close();
    fs.mkdirSync(path.dirname(reportFile),{recursive:true});
    fs.writeFileSync(reportFile,JSON.stringify(report,(k,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n');
    console.log(path.resolve(reportFile));
  }
}
main().catch(e=>{console.error(e);process.exitCode=1});
