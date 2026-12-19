// Headless verification for steering, traffic tests and elevation transitions.
const {chromium}=require('playwright-core'),fs=require('fs'),{pathToFileURL}=require('url'),path=require('path'),assert=require('assert/strict');
(async()=>{
 const [src='build/index.html',tag='trip',rates='30,60,120']=process.argv.slice(2);
 const executablePath=process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe';
 fs.mkdirSync('tests',{recursive:true});
 const b=await chromium.launch({executablePath,headless:true,args:['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu','--disable-extensions','--disable-background-networking']});
 const errors=[],requests=[];
 try{
 const p=await b.newPage({viewport:{width:1366,height:768}});
 await p.context().setOffline(true);
 p.on('request',r=>{if(r.url().startsWith('http'))requests.push(r.url())});
 p.on('pageerror',e=>{errors.push(e.message);console.log('ERROR',e.message)});
 p.on('console',m=>{if(m.type()==='error'){errors.push(m.text());console.log('ERROR',m.text().slice(0,500))}});
 await p.goto(pathToFileURL(path.resolve(src)).href+'#drive-0',{waitUntil:'domcontentloaded'});
 await p.waitForFunction(()=>window.ready||document.querySelector('#progress')?.textContent.includes('Chrome'),null,{timeout:105000});
 const e=f=>p.evaluate(f);
 assert.ok(await e(()=>window.ready&&guide.k===0&&mode==='drive'));
 await e(()=>{frozen=true;frame(.016)});
 const shot=async name=>{await e(()=>frame(.016));await p.screenshot({path:'tests/'+tag+'_'+name+'.jpg',quality:92})};
 await shot('start');
 await p.keyboard.press('g');assert.ok(await e(()=>guide.cruise));
 await e(()=>{for(let i=0;i<90;i++)driveFrame(.04,...laneControl(.04,0,0,0))});
 await p.keyboard.down('a');await e(()=>frame(.016));await p.keyboard.up('a');assert.ok(await e(()=>!guide.cruise));
 await p.keyboard.press('r');assert.ok(await e(()=>guide.k===0&&speed===0&&guide.at<5));
 await p.keyboard.press('n');
 assert.deepEqual(await e(()=>[$('places').open,$('query').value,section,$('results').childElementCount]),[true,'',3,14]);
 await p.locator('#results button:nth-child(3)').click();await p.locator('#cruise').click();
 assert.ok(await e(()=>guide.k===2&&guide.cruise));await shot('turn');
 await p.keyboard.press('h');await e(()=>frame(0));assert.ok(await e(()=>!chevrons.visible));await p.keyboard.press('h');
 const results=[];
 for(const fps of rates.split(',').map(Number)){
  for(let k=0;k<4;k++){
   const result=await p.evaluate(({fps,k})=>{
    light(fps===60?3:fps===120?4:1);startJourney(k,true);
    let n=0,farthest=0,largestY=0,maxSpeed=0,blocked=0,savedAt=-1,worst=null;
    const dt=1/fps;
    while(guide.cruise&&n<fps*235){
     const y=pos.y,old=guide.at,v=speed,x=pos.x,z=pos.z,a=laneControl(dt,0,0,0);
     driveFrame(dt,...a);
     if(speed===0&&v>1&&!guide.done&&guide.cruise)blocked++;
     if(guide.offset>farthest){farthest=guide.offset;worst=[+x.toFixed(2),+z.toFixed(2),+old.toFixed(2)]}
     largestY=Math.max(largestY,Math.abs(pos.y-y));maxSpeed=Math.max(maxSpeed,speed);n++
    }
    return {fps,k,weather:tod,done:guide.done,at:+guide.at.toFixed(2),total:Math.round(guide.r.length),seconds:+(n/fps).toFixed(1),offset:+farthest.toFixed(2),jump:+largestY.toFixed(3),blocked,worst}
   },{fps,k});results.push(result);console.log(JSON.stringify(result))
  }
 }
 await shot('finish');
 await e(()=>{light(3);startJourney(3,true);for(let i=0;i<365;i++)driveFrame(1/60,...laneControl(1/60,0,0,false));frame(.016)});
 assert.ok(await e(()=>mist.mesh.visible&&speed>9));await shot('mist');
 await e(()=>{light(4);startJourney(0,true);for(let i=0;i<525;i++)driveFrame(.04,...laneControl(.04,0,0,false));frame(.016)});
 await shot('bridge');
 for(const [w,h] of [[390,844],[844,390],[360,640],[1024,768]]){
  await p.setViewportSize({width:w,height:h});
  await e(()=>{document.body.classList.add('touch');startJourney(2,true);light(4);frame(.016)});await shot('mobile'+w)
 }
 await p.keyboard.press('Escape');assert.ok(await e(()=>mode==='fly'&&!guide&&!chevrons.visible&&$('guidance').hidden));
 fs.writeFileSync('tests/'+tag+'.json',JSON.stringify({results,errors,requests},null,2));
 assert.ok(results.every(r=>r.done&&r.offset<2.5&&r.jump<.32&&!r.blocked));
 assert.ok(!errors.length&&!requests.length);
 console.log('All journeys completed with clean input handoff, no remote calls or WebGL errors.');
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
