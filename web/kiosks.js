// Shop anchors match services10() and tea10() in model/26_shops.py.
// All small objects are illustrative. Preserve the shutters and the original
// sign geometry. No prices, photographs or remote fonts are loaded.
function shopProps(name,x,y,z,angle){
 const g=new T.Group();g.name=name;g.position.set(x,y,z);g.rotation.y=-angle;
 const paint=new T.MeshStandardMaterial({roughness:.49,metalness:.089});
 const batches=new Map(),o=new T.Object3D();
 const cube=new T.BoxGeometry(),cylinder=new T.CylinderGeometry(1,1,1,16);
 const sphere=new T.SphereGeometry(1,12,8);
 function add(geometry,c,u,h,v,w,d,t,turn=0,roll=0){
  o.position.set(u,h,v);o.scale.set(w,d,t);o.rotation.set(turn,0,roll);o.updateMatrix();
  if(!batches.has(geometry))batches.set(geometry,[]);
  batches.get(geometry).push([o.matrix.clone(),new T.Color(c)])
 }
 function box(...args){add(cube,...args)}
 function round(c,u,h,v,r,t,lean=0){add(cylinder,c,u,h,v,r,t,r,0,lean)}
 function oval(...args){add(sphere,...args)}
 function mount(distance){
  for(const [mesh,list] of batches){
   const instances=new T.InstancedMesh(mesh,paint,list.length);
   for(const [i,[matrix,color]] of list.entries()){
    instances.setMatrixAt(i,matrix);instances.setColorAt(i,color)
   }
   instances.receiveShadow=instances.castShadow=true;
   g.add(instances)
  }
  localDetail(g,distance)
 }
 return {g,box,round,oval,mount}
}
function teaBoard(i){
 const c=document.createElement('canvas');c.width=768;c.height=840;
 const ctx=c.getContext('2d'),ink='#392c22',line='#a38d69';
 const bg=ctx.createLinearGradient(0,0,0,c.height);
 bg.addColorStop(0,'#fffaed');bg.addColorStop(1,'#e8dfcd');
 ctx.fillStyle=bg;ctx.fillRect(0,0,c.width,c.height);
 const items=i?['茉莉青柠','桂花乌龙','蜜桃红茶','金桔柠檬','青梅冰茶']:['红豆烧仙草','芋圆奶茶','黑糖珍珠','椰香仙草','原味奶茶'];
 const tones=i?['#91ac59','#cc9443','#e9937c','#f0ab35','#a3ab64']:['#af745a','#be8e74','#8d5d46','#d7bb87','#d6a568'];
 ctx.fillStyle=i?'#344e40':'#80352d';ctx.fillRect(0,0,768,148);
 ctx.fillStyle='#fff4dc';ctx.font='600 56px "Microsoft YaHei", sans-serif';
 ctx.fillText(i?'鲜果茶':'烧仙草',48,92);
 ctx.font='24px Arial, sans-serif';ctx.textAlign='right';
 ctx.fillText(i?'FRUIT  TEA':'HERBAL  JELLY',722,92);
 ctx.textAlign='left';
 for(let j=0;j<items.length;j++){
  const y=212+125*j;
  ctx.fillStyle=line;ctx.fillRect(49,y+61,665,2);
  ctx.fillStyle=tones[j];ctx.beginPath();ctx.moveTo(66,y-35);ctx.lineTo(132,y-35);
  ctx.lineTo(124,y+41);ctx.lineTo(74,y+41);ctx.fill();
  ctx.fillStyle=ink;ctx.fillRect(61,y-39,76,6);
  for(let k=0;k<7;k++){
   ctx.beginPath();ctx.arc(82+k*5.8,y+23+7*(k%2),4,0,2*Math.PI);ctx.fill()
  }
  ctx.font='500 40px "Microsoft YaHei", sans-serif';ctx.fillText(items[j],185,y+16);
  ctx.fillStyle='#755d3b';ctx.font='28px "Microsoft YaHei", sans-serif';ctx.fillText(i?'冷饮':'冷热',601,y+11)
 }
 const tx=new T.CanvasTexture(c);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=4;
 const m=new T.MeshStandardMaterial({map:tx,roughness:.25,emissiveMap:tx,emissive:0xffffff,emissiveIntensity:.49});
 const screen=new T.Mesh(new T.PlaneGeometry(.972,1.073),m);
 screen.position.set(i?4.364:2.07,2.035,1.032);return screen
}
function teaCounter(){
 const axis=2.5770443325;
 const {g,box,round,mount}=shopProps('Tea counter',534.63902539+21.8*Math.cos(axis),D.liBase,
  211.45115753+21.8*Math.sin(axis),axis-Math.PI);
 const ivory=0xe4dfcc,bronze=0x9e7842,wood=0x603c2c,graphite=0x222328;
 g.add(teaBoard(0),teaBoard(1));
 for(const x of [2.07,4.364]){
  for(const d of [-1,1]){
   box(bronze,x+d*.502,2.035,1.027,.026,1.12,.047);
   box(bronze,x,2.035+d*.546,1.027,.984,.024,.047)
  }
 }
 for(let i=0;i<3;i++){
  const x=2.808+i*.261;
  box(wood,x,1.806,1.083,.229,.056,.262);
  box(bronze,x,1.784,1.083,.225,.013,.261);
  round(bronze,x,1.845,1.076,.024,.036);
  for(let j=0;j<3;j++)box(wood,x,1.566-.023*j,1.205,.087-j*.017,.006,.003)
 }
 for(let i=0;i<4;i++){
  const x=5.48+i*.228;
  round(0xf7f2e6,x,1.556,1.233,.084,.01);
  round(0xb82b24,x,1.562,1.233,.076,.007);
  round(ivory,x,1.588,1.233,.004,.06);
  round(0xa02723,x,1.348,1.233,.083,.012)
 }
 box(graphite,5.043,1.341,1.223,.328,.036,.238);
 box(graphite,5.033,1.434,1.206,.105,.176,.051);
 box(0x35373a,5.053,1.563,1.236,.363,.226,.034,-.218);
 box(0x283843,5.053,1.568,1.254,.34,.198,.008,-.218);
 round(wood,3.717,1.422,1.193,.082,.19);
 for(let j=0;j<13;j++){
  const a=j*2.41,dx=Math.sin(a);
  round(j%4===0?0xb94638:ivory,3.717+.059*dx,1.51+.018*Math.sin(j*5),1.193+.047*Math.cos(a),.0071,.225,-.185*dx)
 }
 box(0xb7b3a6,4.061,1.316,1.396,5.38,.024,.016);
 box(0x381d19,4.061,.353,1.31,5.31,.036,.033);
 mount(48)
}
function produceDisplay(){
 const {box,round,oval,mount}=shopProps('Market display',372.7,9.662,335.23,Math.atan2(10.17,33.43));
 const random=seeded(714),steel=0x9e9a8c,ink=0x34312e;
 const fruit=[0x982c26,0xc34127,0xb7bb4e,0x849039,0xf2a22c,0xcd7115];
 for(let j=0;j<3;j++){
  const x=18.126+j*.874;
  box(ink,x,.815,2.907,.859,.035,.518);
  for(const s of [-1,1]){
   box(steel,x,.856,2.907+s*.25,.858,.071,.019);
   box(steel,x+s*.419,.853,2.907,.021,.067,.481)
  }
  for(let layer=0;layer<2;layer++)for(let k=0;k<7-layer;k++)for(let i=0;i<4-layer;i++){
   const u=x+(k-3+.5*layer)*.113+(random()-.5)*.011;
   const v=2.91+(i-1.5+.5*layer)*.114+(random()-.5)*.013;
   const h=.888+layer*.085+random()*.012,r=.053+random()*.008;
   oval(fruit[2*j+(random()<.5?0:1)],u,h,v,r,r*(j===1?1.07:.89),r,0,random()*.42-.21);
   if(layer&&j<2)round(ink,u,h+r,v,.004,.021,.43*(random()-.5))
  }
 }
 for(const x of [17.67,19,20.33]){
  box(ink,x,1.055,2.649,.018,.547,.047);
  box(steel,x,1.31,2.918,.044,.039,.568)
 }
 for(const x of [13.838,14.892,15.946]){
  for(const s of [-1,1]){
   box(steel,x,.747,2.971+s*.325,1.011,.052,.027);
   box(steel,x+s*.497,.744,2.971,.023,.054,.668)
  }
  for(let j=0;j<12;j++)box(ink,x-.407+j*.074,.089,2.632,.033,.007,.014)
 }
 box(steel,19,.783,2.581,2.798,.042,.029);
 box(ink,19,1.308,2.578,2.787,.034,.021);
 mount(62)
}
