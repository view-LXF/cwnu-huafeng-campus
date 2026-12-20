// Offline lake replay. Measure the same world rays across a turn. Keep
// the projected water below the ROI, and freeze wind/people for this pass.
// Run from the root with: node tools/foliage.cjs build/index.html 0
'use strict';
const {openViewer}=require('./browser.cjs');
const {pathToFileURL}=require('node:url'),assert=require('node:assert/strict');
function lakeReplay({qualityId,baseline,frames}){
 frozen=true;
 $('ui').classList.add('gone');
 if(quality!==qualityId)setQuality(qualityId);
 const gl=renderer.getContext(),ext=gl.getExtension('WEBGL_debug_renderer_info');
 const report={gpu:ext&&gl.getParameter(ext.UNMASKED_RENDERER_WEBGL),quality:qualityId,trees:groveRows.length};
 const requireState=(value,note)=>{if(!value)throw Error(note)};
 requireState(stands7.length===5&&report.trees===39911,'Vegetation inventory');
 if(!baseline){
  report.geometry=stands7.map(({tiers})=>{
   const full=tiers[0].leaf.geometry;
   const counts=tiers.map(({leaf,bark,lod})=>{
    const g=leaf.geometry,{position,uv,normal,shoot}=g.attributes;
    const end=g.drawRange.count;
    requireState(g.index===full.index&&end>0&&end<=g.index.count&&end%12===0,'Incomplete crown');
    requireState(leaf.instanceMatrix===bark.instanceMatrix&&leaf.customDepthMaterial.map===tiles.sprigs,'Missing stem or shadow map');
    requireState(uv.count===position.count&&normal.count===position.count&&shoot.count===position.count,'Mismatched attributes');
    for(let i=0;i<end;i++){
     const n=g.index.getX(i);
     requireState(n<position.count&&shoot.getW(n)<=3,'Bad index or tier');
     requireState(uv===full.attributes.uv&&position===full.attributes.position,'Inconsistent crown');
     if(lod===3)requireState(uv.getX(n)>1.5&&shoot.getW(n)===0,'Outer layer in core');
    }
    return end/12
   });
   requireState(counts[3]>=6&&counts.slice(1).every((n,i)=>n<counts[i]),'Missing detail layers');
   return counts
  });
  requireState(tiles.boughs?.image.width>=1024&&tiles.sprigs.premultiplyAlpha,'Missing grouped atlas');
  const willow=scene.getObjectByName('Yingxi willow fronds');
  const limbs=willow?.geometry.attributes.position.count/(18*3);
  requireState(limbs===D.willow10.length*10&&willow.customDepthMaterial.map===willow.material.map,'Unmatched willow limbs');
  const bark=scene.children.filter(o=>o.geometry?.attributes.willowAxis);
  let marked=0;
  for(const mesh of bark){
   const v=mesh.geometry.attributes.willowAxis;
   for(let i=0;i<v.count;i++)marked+=v.getZ(i)
  }
  requireState(marked>=D.willow10.length*17,'Missing willow trunks');
  report.willows={limbs,marked}
 }
 frozen=false;light(1);jump(5);tour(33);resizeView();
 const W=innerWidth,H=innerHeight,canvas=document.createElement('canvas');
 canvas.width=W;canvas.height=H;
 const ctx=canvas.getContext('2d',{willReadFrequently:true});
 const y0=yaw,step=2*Math.tan(camera.fov*Math.PI/360)/H;
 const frameMs=[];
 function draw(x,measure=true){
  clock.value=4.1;yaw=y0+x*step;
  const begin=performance.now();frame(0);
  ctx.drawImage(renderer.domElement,0,0,W,H);
  const pixels=ctx.getImageData(0,0,W,H).data;
  if(measure)frameMs.push(performance.now()-begin);
  requireState(!gl.isContextLost()&&!gl.getError(),'WebGL error');
  return pixels
 }
 for(let i=0;i<3;i++)draw(0,false);
 report.dimensions=[renderWidth,renderHeight,renderer.domElement.width,renderer.domElement.height];
 report.samples=stability.target.samples;
 if(!baseline){
  report.submitted=woodLots.reduce((n,lot)=>n+lot.front,0);
  requireState(woodLots.every(t=>t.leaf.count===t.total&&t.bark.count===t.total),'Incomplete pass restoration');
  requireState(report.submitted>0&&report.submitted<report.trees,'Unbounded or empty tree draw')
 }
 const view=new T.Matrix4().multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse);
 const inv=view.clone().invert(),map=new T.Matrix4();
 const box=[Math.floor(.34*W),Math.floor(.452*H),Math.floor(.699*W),Math.floor(.524*H)];
 report.roi=box;
 function aligned(src){
  const [left,top,right,bottom]=box;
  const out=new Float32Array((right-left)*(bottom-top));
  const m=map.multiplyMatrices(camera.projectionMatrix,camera.matrixWorldInverse).multiply(inv).elements;
  const luma=i=>.2126*src[i]+.7152*src[i+1]+.0722*src[i+2];
  let j=0;
  for(let y=top;y<bottom;y++)for(let x=left;x<right;x++){
   const a=(x+.5)*2/W-1,b=1-(y+.5)*2/H;
   const w=m[3]*a+m[7]*b+m[15];
   const u=.5*W*(1+(m[0]*a+m[4]*b+m[12])/w)-.5;
   const v=.5*H*(1-(m[1]*a+m[5]*b+m[13])/w)-.5;
   const i=Math.floor(u),k=Math.floor(v),du=u-i,dv=v-k;
   requireState(w>0&&i>=0&&k>=0&&i+1<W&&k+1<H,'Ray left the viewport');
   const off=4*(k*W+i),next=off+4*W;
   out[j++]=(1-dv)*((1-du)*luma(off)+du*luma(off+4))+dv*((1-du)*luma(next)+du*luma(next+4))
  }
  return out
 }
 function sample(start,dx,count=frames){
  let first,prev,diff=0,strong=0,reversals=0,items=0,triplets=0,edges=0,nEdges=0,max=0,min=255;
  for(let i=0;i<count;i++){
   const pixels=aligned(draw(start+i*dx)),width=box[2]-box[0];
   for(let j=0;j<pixels.length;j++){
    const value=pixels[j];min=Math.min(value,min);max=Math.max(value,max);
    if(j%width){edges+=Math.abs(pixels[j-1]-value);nEdges++}
    if(!prev)continue;
    const delta=value-prev[j];
    items++;diff+=Math.abs(delta);if(Math.abs(delta)>24)strong++;
    if(!first)continue;
    triplets++;
    const earlier=prev[j]-first[j];
    if(earlier*delta<0&&Math.min(Math.abs(earlier),Math.abs(delta))>12)reversals++
   }
   first=prev;prev=pixels
  }
  const round=x=>+x.toFixed(4);
  requireState(min<110&&max>120&&edges/nEdges>1.1&&triplets>0,'Missing/flat lake view');
  return {step:dx,frames:count,items,triplets,brightness:round(diff/items),strong:round(strong*10000/items),
   reversals:round(reversals*10000/triplets),edge:round(edges/nEdges)}
 }
 report.slow=sample(0,.31);
 report.turn=sample((frames-1)*.31,13.4);
 report.reverse=sample((frames-1)*13.71,-13.4);
 // 56 px at this focal length is 2.88 degrees per frame. A shorter
 // sweep keeps all four corners of the same ROI inside the source.
 report.sprint=sample((frames-1)*.31,56,6);
 report.snap=sample((frames-1)*.31+5*56,-56,6);
 frameMs.sort((a,b)=>a-b);
 report.drawAndReadMs={median:frameMs[Math.floor(frameMs.length*.5)],p95:frameMs[Math.ceil(frameMs.length*.95)-1]};
 report.final=[renderWidth,renderHeight,renderer.domElement.width,renderer.domElement.height];
 frozen=true;
 return report
}
async function main(){
 const [file='build/index.html',preset='0',duration='10']=process.argv.slice(2);
 assert(['0','1','2'].includes(preset)&&Number.isInteger(+duration)&&+duration>=4&&+duration<=18);
 const browser=await openViewer({discrete:process.env.DGPU!=='0'}),issues=[];
 try{
  const p=await browser.newPage({viewport:{width:1440,height:810}});
  p.setDefaultTimeout(300000);await p.context().setOffline(true);
  p.on('pageerror',e=>issues.push(e.message));
  p.on('request',r=>{if(/^https?:/.test(r.url()))issues.push('External request')});
  p.on('console',m=>{if(m.type()==='error')issues.push(m.text().slice(0,1100))});
  await p.goto(pathToFileURL(file).href+'?quality='+preset+'#view-5-1',{waitUntil:'domcontentloaded'});
  await p.waitForFunction(()=>window.ready||document.getElementById('progress')?.textContent.includes('Chrome'));
  assert(await p.evaluate(()=>window.ready),issues.join('\n')||'Viewer failed');
  const result=await p.evaluate(lakeReplay,{qualityId:+preset,baseline:process.argv.includes('--baseline'),frames:+duration});
  console.log('YINGXI '+JSON.stringify(result));
  assert.deepEqual(issues,[]);assert.deepEqual(result.dimensions,result.final);
  assert.deepEqual(result.dimensions.slice(2),[1440,810].map(n=>Math.floor(n*(+preset===2?1.34:1))));
 }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1});
