// Exercise the real HUD on the three renderer paths. Run with a browser
// that supports WebGL 2, EXT_color_buffer_float and WebGL 1.
'use strict';
const assert=require('node:assert/strict'),{pathToFileURL}=require('node:url');
const {openViewer}=require('./browser.cjs');
async function check(browser,backend){
 const page=await browser.newPage({viewport:{width:800,height:450}}),errors=[];
 try{
  page.setDefaultTimeout(240000);
  await page.context().setOffline(true);
  page.on('pageerror',e=>errors.push(e.message));
  page.on('console',m=>{if(m.type()==='error')errors.push(m.text().slice(0,480))});
  page.on('request',r=>{if(/^https?:/.test(r.url()))errors.push(r.url())});
  await page.addInitScript(kind=>{
   // Let Three.js negotiate the context instead of changing its capability flags.
   if(kind==='webgl1'){
    const get=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(name,...args){
     return name==='webgl2'?null:get.call(this,name,...args)
    }
   }
   if(kind==='webgl2-ldr'){
    const proto=WebGL2RenderingContext.prototype,get=proto.getExtension;
    proto.getExtension=function(name){
     return name==='EXT_color_buffer_float'?null:get.call(this,name)
    }
   }
  },backend);
  await page.goto(pathToFileURL(process.argv[2]||'build/index.html').href+'?quality=1#view-5-1',{waitUntil:'domcontentloaded'});
  await page.waitForFunction(()=>window.ready||document.getElementById('progress')?.textContent.includes('Chrome'));
  assert(await page.evaluate(()=>window.ready),errors.join('\n')||'Viewer failed');
  const rows=await page.evaluate(()=>{
   frozen=true;
   const gl=renderer.getContext(),gl2=renderer.capabilities.isWebGL2;
   const first=gl.getError();
   if(first!==gl.NO_ERROR)throw Error('Startup GL error '+first);
   if([bank6,crown11,noise].some(tex=>tex.format!==(gl2?T.RedFormat:T.LuminanceFormat))||
      baseHeight.format!==(gl2?T.RGFormat:T.LuminanceAlphaFormat))throw Error('Unsupported texture format');
   return [1,0,2,1].map((level,i)=>{
    if(i)setQuality(level);
    frame(0);
    const error=gl.getError();
    if(gl.isContextLost()||error!==gl.NO_ERROR)throw Error('Level '+level+', GL error '+error);
    return {level,gl2,stable:!!stability,hdr:!!filmFX,text:$('spec').textContent}
   })
  });
  console.log('QUALITY',backend,JSON.stringify(rows));
  for(const {level,gl2,stable,hdr,text} of rows){
   assert.equal(gl2,backend!=='webgl1');
   assert.equal(stable,gl2);
   assert.equal(hdr,backend==='webgl2'&&level!==0);
   assert.equal(text.includes('远景防闪已开启'),stable);
   assert.equal(text.includes('远景防闪未启用，需要 WebGL 2'),!stable);
   assert.equal(text.includes('基础光照'),!hdr&&level!==0);
   assert.equal(text.includes('环境光遮蔽'),hdr)
  }
  assert.deepEqual(errors,[])
 }catch(e){console.error(backend,errors.slice(0,3));throw e}
 finally{await page.close()}
}
(async()=>{
 const browser=await openViewer();
 try{for(const mode of ['webgl1','webgl2-ldr','webgl2'])await check(browser,mode)}
 finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
