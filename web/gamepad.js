// Standard Gamepad mapping only. A deliberate press on the south button
// selects one controller. No device identifiers are stored.
const hand={watch:true,index:-1,buttons:0,locked:true,turn:0,pedal:0,brake:false,looking:false,rear:false,
            holdReverse:false,holdForward:false,focus:true};
function zeroHand(){
 hand.pedal=hand.turn=0;
 hand.brake=hand.looking=hand.rear=false
}
function lockHand(){
 zeroHand();hand.locked=true;hand.holdReverse=hand.holdForward=false
}
function handOff(){
 const owned=hand.index>=0;
 hand.index=-1;hand.buttons=0;lockHand();
 if(owned){
  if(guide)guide.cruise=false;
  speed=0;pressed={};clearStick();
  announce(mode==='drive'?'手柄已断开，车辆已停稳':'手柄已断开')
 }
}
function initHand(){
 if(typeof navigator.getGamepads!=='function'){hand.watch=false;return}
 hand.focus=document.hasFocus();
 addEventListener('blur',()=>{hand.focus=false;lockHand()});
 addEventListener('focus',()=>{hand.focus=true;lockHand()});
 addEventListener('gamepadconnected',e=>{
  if(e.gamepad.mapping!=='standard')return;
  hand.watch=true;
  if(hand.index<0&&hand.focus&&!document.hidden&&!studioOpen)announce('手柄已连接 · 按 A 驾车')
 });
 addEventListener('gamepaddisconnected',e=>{
  if(e.gamepad.index===hand.index)handOff()
 });
 $('about').addEventListener('close',()=>{
  $('about').classList.remove('controllerOnly');
  $('about').querySelector('h2').textContent='漫游指南';
  $('handGuide').open=false
 })
}
function handAxis(v,dead){
 if(!Number.isFinite(v))return 0;
 const n=clamp((Math.abs(v)-dead)/(1-dead),0,1);
 return Math.sign(v)*n*(.58+.42*n)
}
function handTrigger(b){
 const v=b?.value;
 return Number.isFinite(v)?clamp((v-.055)/.945,0,1):0
}
function sampleHand(dt){
 zeroHand();
 if(!hand.watch||!hand.focus||document.hidden||dt<=0)return;
 let pads;
 try{pads=navigator.getGamepads()}catch{handOff();hand.watch=false;return}
 let pad=null,any=false;
 for(let i=0;i<pads.length;i++){
  const p=pads[i];
  if(!p?.connected||p.mapping!=='standard'||p.buttons.length<16||p.axes.length<4)continue;
  any=true;
  if(hand.index===p.index||(hand.index<0&&p.buttons[0].pressed)){pad=p;break}
 }
 hand.watch=any;
 if(!pad){if(hand.index>=0)handOff();else hand.buttons=0;return}
 const launch=hand.index<0,dialog=document.querySelector('dialog[open]');
 let bits=0;
 for(let i=0;i<16;i++)if(i!==6&&i!==7&&pad.buttons[i].pressed)bits|=1<<i;
 const down=bits&~hand.buttons,hit=i=>(down&(1<<i))!==0;
 hand.buttons=bits;
 const turn=handAxis(pad.axes[0],.145),look=handAxis(pad.axes[2],.165),lift=handAxis(pad.axes[3],.165);
 const lt=handTrigger(pad.buttons[6]),rt=handTrigger(pad.buttons[7]);
 if(dialog||studioOpen||document.activeElement===routeSeek){
  lockHand();
  if(!launch&&dialog&&(hit(1)||hit(9)))dialog.close();
  return
 }
 if(launch){
  if(!hit(0))return;
  hand.index=pad.index;lockHand();
  if(mode!=='drive')setMode('drive');
  announce('RT 加速 · LT 制动 · 菜单键查看指南');
  return
 }
 // Resume only after neutral. This also prevents held triggers from
 // launching the car after focus returns or a destination is changed.
 if(hand.locked){
  if(!(bits||turn||lt||rt||look||lift))hand.locked=false;
  return
 }
 if(hit(9)){
  $('about').classList.add('controllerOnly');
  $('about').querySelector('h2').textContent='手柄驾驶';
  $('handGuide').open=true;panel('about');$('about').scrollTop=0;return
 }
 if(hit(1)&&mode==='drive'){
  pos.copy(camera.position);setMode('fly');lockHand();announce('已退出驾驶 · 按 A 返回');return
 }
 if(hit(4)!==hit(5)){
  const n=journeys.length,dir=hit(5)?1:-1;
  const k=guide?guide.k:(dir>0?-1:0);
  startJourney((k+dir+n)%n);lockHand();return
 }
 if(hit(0)){
  if(mode!=='drive'){setMode('drive');lockHand();return}
  if(guide)setCruise();else announce('LB / RB 选择自驾路线')
 }
 if(hit(12))light(tod+1);
 if(hit(14))toggleQuiet();
 if(hit(15))$('map').classList.toggle('gone');
 if(mode!=='drive')return;
 if(hit(8)){
  if(guide||isSceneActive())$('back').click();
  else setMode('drive');
  lockHand();return
 }
 if(hit(3))changeRig();
 if(hit(13))setPaint(paintIndex+1);
 if(hit(11)){cameraOrbit=cameraLift=driveZoom=0}
 hand.rear=!!(bits&(1<<10));
 if(!hand.rear&&!drag&&(look||lift)){
  hand.looking=true;
  cameraOrbit=angleDiff(cameraOrbit-look*dt*2.92,0);
  cameraLift=clamp(cameraLift+lift*dt*3.7,-.74,4.3)
 }
 hand.turn=turn;
 // Brake to zero before selecting the opposite direction. A second press
 // selects reverse, so a stop with LT held can never turn into backing up.
 if(!lt)hand.holdReverse=false;
 if(!rt)hand.holdForward=false;
 if(lt&&speed>0)hand.holdReverse=true;
 if(rt&&speed<0)hand.holdForward=true;
 hand.brake=!!(bits&4)||!!(rt&&lt)||(hand.holdReverse&&speed<=0)||(hand.holdForward&&speed>=0);
 if(hand.brake)return;
 hand.pedal=rt-lt
}
