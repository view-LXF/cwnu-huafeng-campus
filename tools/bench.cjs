// Offline smoke/throughput test of the local WebGL build. Use a fresh Chromium profile.
const {chromium}=require('playwright-core'),fs=require('fs'),{pathToFileURL}=require('url'),path=require('path');
(async()=>{
 const [src='build/index.html',tag='sample',preset='1',width=1280,height=720,span=90]=process.argv.slice(2);
 fs.mkdirSync('tests',{recursive:true});
 const browser=await chromium.launch({executablePath:process.env.CHROME_PATH||'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-gpu','--use-angle=d3d11','--force_high_performance_gpu','--disable-background-timer-throttling','--disable-backgrounding-occluded-windows','--disable-extensions','--no-first-run','--disable-background-networking']});
 const errors=[],report={tag,viewport:[+width,+height],quality:preset,errors,results:[]};
 try{
  const page=await browser.newPage({viewport:{width:+width,height:+height}});
  page.on('pageerror',e=>{console.log('error',e.message);errors.push(e.message)});page.on('crash',()=>console.log('page crashed'));page.on('console',m=>{if(m.type()==='error')console.log(m.text().slice(0,210));if(m.type()==='error')errors.push(m.text().slice(0,230))});
  await page.context().setOffline(true);
  const start=Date.now();page.setDefaultTimeout(120000);
  await page.goto(pathToFileURL(path.resolve(src)).href,{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.ready||document.querySelector('#progress')?.textContent.includes('Chrome'),null,{timeout:70000});if(!await page.evaluate(()=>window.ready))throw Error(await page.locator('#progress').textContent());
  report.started=Date.now()-start;
  report.meta=await page.evaluate(()=>{frozen=true;let gl=renderer.getContext();return {gpu:gl.getParameter(gl.getExtension('WEBGL_debug_renderer_info').UNMASKED_RENDERER_WEBGL),programs:renderer.info.programs.length}});
  console.log(report.meta,report.started);
  for(let q of preset.split(',')){
   await page.evaluate(q=>{if(typeof setQuality==='function'&&quality!==+q)setQuality(+q)},q);
   for(let [view,drive,mood] of [[5,false,1],[28,true,1],[1,true,1],[12,true,4],[6,false,1]]){
    if(process.env.ONLY_VIEW&&+process.env.ONLY_VIEW!==view)continue;
    if(preset==='base'&&mood>2)continue;
    const res=await page.evaluate(async({view,drive,mood,span})=>{
     light(mood);jump(view);if(drive)setMode('drive');pressed={};
     const gl=renderer.getContext(),w=gl.drawingBufferWidth,h=gl.drawingBufferHeight;
     const wait=()=>new Promise(requestAnimationFrame);
     function moment(k){if(!drive)yaw+=.0007;else pressed.KeyW=k>0;frame(1/48)}
     const warmup=18;
     for(let j=0;j<warmup;j++){await wait();moment(-1)}
     const pixel=new Uint8Array(4),flush=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
     const series=[];await wait();flush();let t=performance.now();const ref=t;
     renderer.info.autoReset=false;const draw=[],tris=[];
     for(let j=0;j<span;j++){
      renderer.info.reset();moment(j);draw.push(renderer.info.render.calls);tris.push(renderer.info.render.triangles);
      if(j%8===7||j===span-1)flush();await wait();const time=performance.now();series.push(time-t);t=time
     }
     pressed={};renderer.info.autoReset=true;
     const x=series.slice().sort((a,b)=>a-b),median=x[Math.floor(span/2)],p95=x[Math.floor(span*.95)];
     let avg=arr=>Math.round(arr.reduce((x,y)=>x+y)/span);
     return {view,drive,mood,w,h,span,validation:[...pixel],glError:gl.getError(),ms:Math.round(t-ref),fps:+(1000*span/(t-ref)).toFixed(2),median:+median.toFixed(1),p95:+p95.toFixed(1),calls:avg(draw),triangles:avg(tris),speed:+speed.toFixed(2),samples:typeof quality==='number'?quality:-1}
    },{view,drive,mood,span:+span});
    report.results.push({...res,profile:q});console.log(q,JSON.stringify(res));fs.writeFileSync('tests/'+tag+'.json',JSON.stringify(report,null,2))
   }
  }
  if(errors.length){console.log(errors.slice(0,5));process.exitCode=1}
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
