// Exercise the real input, physics and UI paths with standard-mapped samples.
// Virtual devices are confined to this page, never registered with the OS.
const {chromium}=require('playwright-core'),path=require('path'),{pathToFileURL}=require('url'),fs=require('fs'),assert=require('assert/strict');
(async()=>{
 const [file='build/index.html',tag='pad']=process.argv.slice(2);
 fs.mkdirSync('tests',{recursive:true});
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu','--disable-extensions','--disable-background-networking']});
 const errors=[],remote=[];
 try{
  const p=await b.newPage({viewport:{width:1366,height:768}});
  p.on('pageerror',e=>errors.push(e.message));
  p.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,400))});
  p.on('request',r=>{if(r.url().startsWith('http'))remote.push(r.url())});
  await p.context().setOffline(true);
  await p.addInitScript(()=>{
   window.pads=[];
   Object.defineProperty(navigator,'getGamepads',{configurable:true,value:()=>pads});
  });
  await p.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'domcontentloaded',timeout:120000});
  await p.waitForFunction(()=>window.ready,null,{timeout:120000});
  const run=await p.evaluate(()=>{
   frozen=true;const pass=[],samples=[];
   const ok=(a,m)=>{if(!a)throw Error('FAIL '+m+' '+JSON.stringify({index:hand.index,focus:hand.focus,locked:hand.locked,mode,speed,press:hand.buttons,steer:chase.steer,orbit:cameraOrbit,cruise:guide?.cruise}));pass.push(m)};
   const pad={index:2,connected:true,mapping:'standard',buttons:Array.from({length:17},()=>({pressed:false,value:0})),axes:[0,0,0,0]};
   const fire=(type,gamepad=pad)=>window.dispatchEvent(Object.assign(new Event(type),{gamepad}));
   const set=(b,t)=>{pad.buttons[b].pressed=t>=.5;pad.buttons[b].value=t};
   const tap=b=>{set(b,1);frame(1/60);set(b,0);frame(1/60)};
   const step=(n=1,hz=60)=>{for(let i=0;i<n;i++)frame(1/hz)};
   const orig=render,driveUpdate=car.userData.updateDrive;
   let braking=false;
   car.userData.updateDrive=(d,s,b)=>{braking=b;driveUpdate(d,s,b)};
   try{
    render=()=>{};step();ok(mode==='fly'&&!hand.watch,'Without a gamepad the polling path shuts down');
    pads[2]=pad;pad.mapping='';fire('gamepadconnected');tap(0);ok(hand.index<0&&mode==='fly','Unknown mappings ignored');
    pad.mapping='standard';fire('gamepadconnected');step();ok(hand.index<0,'No unsolicited takeover');
    set(7,1);tap(0);step(8);ok(hand.index===2&&mode==='drive'&&speed===0,'A selects the controller, held trigger needs neutral');
    set(7,0);step();tap(5);ok(guide.k===0,'RB starts first route');
    tap(4);ok(guide.k===3,'LB wraps to fourth route');
    tap(0);step(12);ok(guide.cruise&&speed>1,'A enables cruise');
    const lens=new T.Vector3(),onAxis=()=>{camera.getWorldDirection(lens);return lens.x*Math.sin(yaw)+lens.z*Math.cos(yaw)};
    for(let rig=0;rig<3;rig++){
     if(cameraRig!==rig)changeRig();
     set(10,1);step(2);ok(guide.cruise&&chase.behind&&onAxis()>.82,'L3 look back preserves cruise '+rig);
     set(10,0);step(2);ok(guide.cruise&&!chase.behind&&onAxis()<-.82,'L3 returns to the previous rig '+rig);
    }
    changeRig();
    pad.axes=[.111,0,-.114,.14];set(6,.038);step(8);ok(guide.cruise&&hand.turn===0&&!hand.looking,'Joystick and trigger drift filtered');
    pad.axes[2]=.82;step(30);ok(guide.cruise&&Math.abs(cameraOrbit)>.8,'Look around without interrupting cruise');
    pad.axes[2]=0;step(55);ok(Math.abs(cameraOrbit)<.035,'Automatic camera recovery while driving');
    pad.axes[0]=.61;step(6);
    const target=Math.atan(2.76*8*(1-weatherUniform.value.x*.143)/(1+speed*speed));
    ok(!guide.cruise&&hand.turn>.35&&chase.steer>Math.min(.47,target)*hand.turn*.48,'Analogue steering takes over');
    const steer=chase.steer,bank=suspension.bank;
    changeRig();ok(chase.steer===steer&&suspension.bank===bank,'Camera change preserves steering and suspension');
    pad.axes.fill(0);set(6,0);tap(8);ok(!guide.cruise&&speed===0&&guide.k===3,'View resets selected route');
    let rig=cameraRig;set(3,1);step(22);set(3,0);step();ok(cameraRig===(rig+1)%3,'Held Y advances camera once');
    let paint=paintIndex;tap(13);ok(paintIndex===(paint+1)%5,'Paint');
    let weather=tod;tap(12);ok(tod===(weather+1)%5,'Light');
    tap(14);ok($('ui').classList.contains('gone'),'HUD hide');tap(14);
    const hidden=$('map').classList.contains('gone');tap(15);ok(hidden!==$('map').classList.contains('gone'),'Map toggle');tap(15);
    light(1);
    for(const hz of [30,60,120]){
     startJourney(3);step(1,hz);
     set(7,.43);step(hz,hz);let low=speed;
     set(7,0);startJourney(3);step(1,hz);set(7,1);step(hz,hz);let full=speed;
     ok(low>1&&low<4&&Math.abs(full-6.2)<1e-5,'Variable throttle '+hz);
     set(7,0);set(6,.45);step(hz/2,hz);let slight=speed;
     ok(braking,'Brake lamps on under deceleration '+hz);
     set(6,1);step(hz,hz);
     ok(slight>2&&slight<5&&speed===0,'LT brakes proportionally and stays stopped '+hz);
     set(6,0);step(1,hz);set(6,.81);step(hz/2,hz);let reverse=speed;
     ok(!braking,'Reverse acceleration does not illuminate brakes '+hz);
     ok(car.getObjectByName('Reversing lights').visible&&hfSignal.value.y===1&&hfSignal.value.x===0,'White reverse lamps '+hz);
     ok(reverse<-.5,'Repress LT to reverse '+hz);
     set(6,0);set(7,1);step(hz,hz);ok(speed===0,'RT stops reverse without jumping forward '+hz);
     set(7,0);step(1,hz);set(7,1);step(hz/2,hz);set(2,1);step(hz/2,hz);
     ok(speed===0,'X has priority over accelerator '+hz);
     ok(!car.getObjectByName('Reversing lights').visible&&hfSignal.value.x===1&&hfSignal.value.y===0,'Reverse off, stop lights on '+hz);
     set(2,0);set(7,0);step(1,hz);
     samples.push({hz,low,full,slight,reverse})
    }
    for(const key of ['low','full','slight','reverse'])ok(samples.every(o=>Math.abs(o[key]-samples[0][key])<1e-5),'Refresh-rate consistency '+key);
    tap(0);step(20);window.dispatchEvent(new Event('blur'));set(7,1);step(20);
    ok(speed===0&&!guide.cruise,'Blur cancels speed and cruise');
    window.dispatchEvent(new Event('focus'));step(10);ok(!speed,'No launch after refocus');
    set(7,0);step();set(7,1);step(20);ok(speed>1,'Returns to drive after neutral');
    set(9,1);step();set(9,0);step(5);ok($('about').open&&$('handGuide').open&&speed===0,'Menu opens controller help');
    tap(1);step(8);ok(!$('about').open&&speed===0,'B closes without throttle leak');
    set(7,0);step();setStudio(true);set(7,1);step(5);setStudio(false);step(8);ok(speed===0,'Photo studio blocks gamepad input');
    set(7,0);step();tap(1);ok(mode==='fly','B exits drive');tap(0);ok(mode==='drive','A re-enters drive');
    tap(5);tap(0);step(14);pads[2]=null;fire('gamepaddisconnected');step(4);ok(speed===0&&!guide.cruise&&hand.index<0,'Disconnect cancels cruise');
    pads[2]=pad;fire('gamepadconnected');tap(0);set(7,1);step(12);pads[2]=null;step(4);ok(hand.index<0&&speed===0,'Lost controller without disconnect event');
    pressed.KeyW=true;step(18);pressed={};ok(speed>1,'Keyboard still usable');
    Object.defineProperty(navigator,'getGamepads',{value:()=>{throw new Error('Unavailable')}});
    fire('gamepadconnected');step();ok(!hand.watch&&speed>0,'Unavailable API does not break keyboard driving');
   }finally{render=orig;car.userData.updateDrive=driveUpdate}
   frame(.016);
   ok(renderer.getContext().getError()===0,'Rendered handoff');
   window.mockPad=pad;
   return {pass,samples}
  });
  await p.evaluate(async()=>{
   await new Promise(resolve=>requestAnimationFrame(resolve));
   Object.defineProperty(navigator,'getGamepads',{value:()=>pads});
   pads[2]=mockPad;
   window.dispatchEvent(Object.assign(new Event('gamepadconnected'),{gamepad:mockPad}));
   const btn=(k,s)=>{mockPad.buttons[k]={value:+s,pressed:s};frame(.016)};
   btn(7,false);btn(0,true);btn(0,false);btn(9,true);btn(9,false)
  });
  assert.ok(await p.evaluate(()=>$('about').open&&$('about').classList.contains('controllerOnly')&&$('about').querySelector('.close').getBoundingClientRect().top>=0));
  await p.screenshot({path:'tests/'+tag+'-help.jpg',quality:86});
  await p.keyboard.press('Escape');
  await p.waitForFunction(()=>!$('about').open&&!$('about').classList.contains('controllerOnly'));
  await p.keyboard.press('Slash');
  assert.ok(await p.evaluate(()=>$('about').open&&$('about').querySelector('h2').textContent==='漫游指南'&&!$('handGuide').open));
  fs.writeFileSync('tests/'+tag+'.json',JSON.stringify({...run,errors,remote},null,2));
  console.log('Virtual pad tests',run.pass.length,run.samples);
  assert.deepEqual(errors,[]);assert.deepEqual(remote,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
