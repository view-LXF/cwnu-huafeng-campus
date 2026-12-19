const {chromium}=require('playwright-core'),path=require('path'),{pathToFileURL}=require('url'),fs=require('fs'),assert=require('assert/strict');
(async()=>{
 const b=await chromium.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu','--disable-extensions','--disable-background-networking']});
 const [file='build/index.html',tag='sweep']=process.argv.slice(2);
 fs.mkdirSync('tests',{recursive:true});
 const report={errors:[],remote:[]};
 try{
  const p=await b.newPage({viewport:{width:390,height:844},isMobile:true,deviceScaleFactor:2,hasTouch:true});
  p.on('pageerror',e=>report.errors.push(e.message));p.on('console',m=>{if(m.type()==='error')report.errors.push(m.text().slice(0,500))});
  p.on('request',r=>{if(r.url().startsWith('http'))report.remote.push(r.url())});
  await p.context().setOffline(true);
  await p.goto(pathToFileURL(path.resolve(file)).href,{waitUntil:'domcontentloaded',timeout:100000});
  await p.waitForFunction(()=>window.ready,null,{timeout:120000});const e=f=>p.evaluate(f);
  assert.ok(await e(()=>{frozen=true;return quality===0&&document.body.classList.contains('touch')}));
  const tap=sel=>p.locator(sel).tap({timeout:12000});
  await tap('#find');await tap('#results button:first-child');
  assert.ok(await e(()=>{frame(.016);return mode==='drive'&&tod===4&&idx===12}));
  await tap('#rig');await tap('#paint');await tap('#navigator');await tap('#results button:nth-child(2)');await tap('#cruise');
  await e(()=>{for(let i=0;i<18;i++)driveFrame(.04,...laneControl(.04,0,0,0));frame(.016)});
  assert.ok(await e(()=>guide.k===1&&guide.cruise&&speed>2&&paintIndex===1));
  await p.screenshot({path:'tests/'+tag+'-portrait.jpg',quality:89});
  await p.setViewportSize({width:844,height:390});
  await e(()=>{resizeView();frame(.016)});await tap('#cruise');await tap('#time');await tap('#weatherOptions button:nth-child(3)');
  assert.ok(await e(()=>{frame(.016);return !guide.cruise&&tod===2&&camera.aspect>2}));
  await p.screenshot({path:'tests/'+tag+'-wide.jpg',quality:89});
  console.log('Mobile touch taps, automatic low tier, orientation, route, cruise, weather OK');
  report.starts=await e(()=>{
   const errors={},fail=(t,i,x,z)=>{(errors[t]??=[]).push([i,+x.toFixed(2),+z.toFixed(2)])};
   const test=(route,k)=>{
    setMode('drive');driveFrame(0,0,0,false);
    const {x,z}=pos,a=Math.sin(yaw),c=Math.cos(yaw);
    if(blocked(x,z))fail(route+'Block',k,x,z);
    if(sideImpact(x,z))fail(route+'Object',k,x,z);
    if(!canTravel(x-.49*a,z-.49*c)&&!canTravel(x+.49*a,z+.49*c))fail(route+'Trapped',k,x,z);
    if(!Number.isFinite(camera.position.length())||!Number.isFinite(pos.length()))fail(route+'NotFinite',k,x,z)
   };
   for(let i=0;i<shots.length;i++){jump(i);test('view',i);setMode('walk');if(blocked(pos.x,pos.z))fail('walk',i,pos.x,pos.z)}
   for(let i=0;i<D.roads.length;i++){inspectStreet6(i);test('street',i)}
   for(let i=0;i<D.names.length;i++){focusFeature(i);test('building',i)}
   return {errors,counts:[shots.length,D.roads.length,D.names.length],trees:groveRows.length,faces:omittedVergeTriangles}
  });
  fs.writeFileSync('tests/'+tag+'.json',JSON.stringify(report,null,2));
  console.log('Checked',report.starts.counts,report.starts.trees,report.starts.faces);
  for(let [key,bad] of Object.entries(report.starts.errors))console.log(key,bad.length,bad.slice(0,9));
  assert.deepEqual(report.starts.errors,{});assert.deepEqual(report.errors,[]);assert.deepEqual(report.remote,[])
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
