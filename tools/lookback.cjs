// Camera cut, level separation and reverse lighting regression for the local scene.
const {chromium}=require('playwright-core'),path=require('path'),{pathToFileURL}=require('url'),fs=require('fs'),assert=require('assert/strict');
(async()=>{
 const [file='build/index.html',tag='looking']=process.argv.slice(2);
 fs.mkdirSync('tests',{recursive:true});
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu','--disable-extensions','--disable-background-networking']});
 const errors=[],remote=[];
 try{
  const p=await b.newPage({viewport:{width:1280,height:720}});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,400))});
  p.on('request',r=>{if(r.url().startsWith('http'))remote.push(r.url())});
  await p.context().setOffline(true);p.setDefaultTimeout(120000);
  await p.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.ready);
  const report=await p.evaluate(()=>{
   frozen=true;pressed={};
   const report={samples:0,clipped:[],badReturn:[],behindWrong:[],low:[],limiting:null,clearance:999};
   const facing=new T.Vector3();
   for(let i=0;i<shots.length;i++)for(let r=0;r<3;r++){
    const k=[i,r];
    jump(i);cameraRig=r;setMode('drive');
    driveFrame(0,0,0,false);const center=camera.position.clone();
    pressed.KeyB=true;driveFrame(0,0,0,false);
    camera.getWorldDirection(facing);
    if(facing.x*Math.sin(yaw)+facing.z*Math.cos(yaw)<.25)report.behindWrong.push(k);
    const {x,y,z}=camera.position,clearance=y-level(x,z);
    if(blocked(x,z))report.clipped.push(k);
    if(!Number.isFinite(clearance)||clearance<.82)report.low.push(k);
    if(clearance<report.clearance){report.clearance=clearance;report.limiting=k}
    pressed.KeyB=false;driveFrame(0,0,0,false);
    if(camera.position.distanceTo(center)>.001)report.badReturn.push([i,r,camera.position.distanceTo(center)]);
    report.samples++
   }
   setQuality(2);startJourney(3);light(2);frame(0);
   return report
  });
  console.log('Camera sweep',JSON.stringify(report).slice(0,680));
  const shot=async name=>{
   await p.evaluate(()=>{frame(.016);if(renderer.getContext().getError())throw Error('Render error')});
   await p.screenshot({path:'tests/'+tag+'-'+name+'.jpg',quality:92})
  };
  await shot('stopped');
  await p.keyboard.down('s');await p.evaluate(()=>{for(let i=0;i<15;i++)driveFrame(1/60,-1,0,false)});
  await shot('reverse');
  assert.ok(await p.evaluate(()=>speed<-.045&&car.getObjectByName('Reversing lights').visible&&hfSignal.value.y===1));
  await p.keyboard.down('b');await shot('behind');
  assert.ok(await p.evaluate(()=>chase.behind&&speed<0));
  await p.keyboard.up('b');await p.keyboard.up('s');await p.keyboard.down('Space');
  await p.evaluate(()=>{for(let i=0;i<20;i++)driveFrame(1/60,0,0,true)});
  await shot('brake');assert.ok(await p.evaluate(()=>speed===0&&!chase.behind&&hfSignal.value.x===1&&!hfSignal.value.y));
  await p.keyboard.up('Space');
  await p.evaluate(()=>{jump(12);cameraRig=0;setMode('drive');light(3);frame(.016)});
  await p.keyboard.down('b');await shot('bridge');await p.keyboard.up('b');
  await p.evaluate(()=>{document.body.classList.add('touch');startJourney(0,true);setQuality(0)});
  report.layouts=[];
  for(const [width,height] of [[390,844],[360,640],[844,390],[667,375],[320,568],[720,540],[768,1024],[1134,702]]){
   await p.setViewportSize({width,height});
   const state=await p.evaluate(()=>{
    resizeView();frame(.016);
    const r=$('peek').getBoundingClientRect(),point={x:r.x+r.width/2,y:r.y+r.height/2};
    const overlapping=[];
    const shown=el=>el.offsetWidth&&el.offsetHeight&&el.getClientRects().length>0;
    for(const a of [$('carControls'),$('gear'),$('map'),$('brake'),$('stick')]){
     if(!shown(a))continue;
     const x=a.getBoundingClientRect();
     for(const b of document.querySelectorAll('#ui button,#map,#title,#stick,#nextTurn')){
      if(!shown(b)||a===b||a.contains(b))continue;
      const y=b.getBoundingClientRect();
      if(Math.min(y.right,x.right)-Math.max(x.left,y.left)>1&&Math.min(y.bottom,x.bottom)-Math.max(x.top,y.top)>1)overlapping.push([a.id,b.id]);
     }
    }
    return {point,visible:r.width>0&&document.elementFromPoint(point.x,point.y)===$('peek'),overlapping}
   });
   console.log(width,height,state.visible,state.overlapping);
   report.layouts.push({width,height,...state});
   if(state.visible){
    await p.mouse.move(state.point.x,state.point.y);await p.mouse.down();
    assert.ok(await p.evaluate(()=>{frame(.016);return chase.behind&&guide.cruise}));
    await p.mouse.up();assert.ok(await p.evaluate(()=>{frame(.016);return !chase.behind&&guide.cruise}));
   }
   await shot('touch'+width)
  }
  fs.writeFileSync('tests/'+tag+'.json',JSON.stringify({report,errors,remote},null,2));
  assert.deepEqual(errors,[]);assert.deepEqual(remote,[]);
  for(const list of ['clipped','low','behindWrong','badReturn'])assert.deepEqual(report[list],[]);
  assert.ok(report.layouts.every(r=>r.visible&&!r.overlapping.length))
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
