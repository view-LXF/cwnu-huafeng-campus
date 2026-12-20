// Replay identical paths at 120 simulation steps/s. Count actual render passes,
// not elapsed time. Use motion.cjs and touring.cjs for real-time measurements.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
const {openViewer}=require('./browser.cjs');

async function replay(wet){
 const hz=120,dt=1/hz;
 if(quality!==1)setQuality(1);
 setAutoResolution(false);
 light(wet?4:1);
 startJourney(wet?0:1,true);
 const start=wet?80:374;
 for(let i=0;i<5000&&guide.at<start;i++)driveFrame(1/60,...laneControl(1/60,0,0,false));
 if(guide.at<start)throw Error('Could not enter the test section');
 const draw=frame,pass=secondaryPass;
 let cube=0,mirrors=0,inside=0,previous=-1;
 const s={route:guide.r.length,steps:0,from:0,to:0,cubes:0,mirrors:0,overlap:0,maxGap:0,complete:0};
 secondaryPass=type=>{
  if(type){
   cube++;
   if(wetUniforms.roadFactor.value!==-1)throw Error('Chase mirror leaked into the car probe');
  }else mirrors++;
  return pass(type)
 };
 try{
  await new Promise((resolve,reject)=>{
   // Extend the deadline only on progress. Slow adapters need more than
   // one minute to render the whole sequence at a fixed simulation step.
   let i=0,timer;
   function extend(){
    clearTimeout(timer);
    timer=setTimeout(()=>reject(Error('Replay stalled')),60000)
   }
   extend();
   frame=()=>{
    try{
     cube=mirrors=0;
     draw(dt);
     if(!guide.cruise||cube>1)throw Error('Unexpected handoff or multiple cube faces');
     if(wet&&wetUniforms.roadFactor.value!==1)throw Error('Wet pavement lost its reflection');
     if(i>=hz){
      if(s.steps===0)s.from=guide.at;
      s.steps++;s.cubes+=cube;s.mirrors+=mirrors;
      if(cube&&mirrors)s.overlap++;
      if(cube){
       // A stationary car need not start a new cycle. Enforce the deadline
       // only between consecutive faces of the same cubemap.
       if(inside&&previous>=0)s.maxGap=Math.max(s.maxGap,i-previous);
       previous=i;inside=cabinProbe.face;
       if(!inside)s.complete++
      }
      if(cabinProbe.weight.value!==1)throw Error('Lost the last complete cubemap')
     }
     if(++i%60===0)extend();
     if(i===9*hz){s.to=guide.at;clearTimeout(timer);resolve()}
    }catch(e){clearTimeout(timer);reject(e)}
   }
  });
 }finally{frame=draw;secondaryPass=pass;guide.cruise=false}
 s.gl=renderer.getContext().getError();
 return s
}

async function main(){
 const browser=await openViewer();
 const errors=[],remote=[],samples=[];
 try{
  const page=await browser.newPage({viewport:{width:2560,height:1600}});
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,400))});
  page.on('request',r=>{if(/^https?:/.test(r.url()))remote.push(r.url())});
  page.setDefaultTimeout(120000);
  await page.context().setOffline(true);
  const file=process.argv[2]||'build/index.html';
  await page.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.ready||document.querySelector('#progress')?.textContent.includes('Chrome'));
  assert(await page.evaluate(()=>window.ready),errors[0]||'Startup failed');
  for(const wet of [false,true]){
   const s=await page.evaluate(replay,wet);
   console.log(wet?'Wet pavement':'Lake',JSON.stringify(s));
   samples.push(s);
   assert.equal(s.gl,0);
   assert.equal(s.steps,960);
   assert(s.to-s.from>95&&s.mirrors>0&&s.complete>24);
   assert(s.maxGap>0&&s.maxGap<=4);
   assert(s.overlap<s.cubes*.35,'Too many coincident environment passes')
  }
  assert.deepEqual(errors,[]);assert.deepEqual(remote,[])
 }finally{
  await browser.close();
  fs.mkdirSync('tests',{recursive:true});
  fs.writeFileSync('tests/reflections.json',JSON.stringify({samples,errors,remote},null,2)+'\n')
 }
}
main().catch(e=>{console.error(e);process.exitCode=1});
