// Fit both wheels as a rigid pair, once at load time. The road survey gives
// an initial slope and fallback heights. The visible kerb can sit above one
// edge of a tyre, so sample a curved footprint instead of only its centre.
function tyreProfile(g,width,depth,radius){
 const points=[],a=g.attributes.position;
 for(let i=0;i<a.count;i++){
  const y=width*a.getY(i);
  if(y<.145-radius)points.push([width*a.getX(i),y,depth*a.getZ(i)])
 }
 return {points,radius}
}
function cyclePose(x,y,z,t,slope,scale,{points,radius},survey){
 const forward=Math.cos(t),side=Math.sin(t);
 function ground(u,w,ref){
  return hfWheelHeight(x+scale*(forward*u-side*w),z+scale*(side*u+forward*w),ref)
 }
 function support(u,ref,cs,sn){
  let h=-Infinity;
  for(const [dx,dy,w] of points){
   const r=sn*dx+cs*dy;
   if(r<.105-radius)h=Math.max(h,ground(u+cs*dx-sn*dy,w,ref)-scale*r)
  }
  return h
 }
 let pitch=Math.atan(slope),height=y;
 const rear=y+scale*(survey[0]-.535*Math.sin(pitch)),front=y+scale*(survey[1]+.535*Math.sin(pitch));
 for(let pass=0;pass<6;pass++){
  const cs=Math.cos(pitch),sn=Math.sin(pitch);
  const d=.535*cs,pull=radius*sn;
  const a=support(-d-pull,rear,cs,sn),b=support(d-pull,front,cs,sn);
  const next=Math.asin(clamp((b-a)/(1.07*scale),-.22,.22));
  height=.5*(a+b)-radius*scale*Math.cos(next);
  const change=Math.abs(pitch-next);pitch=next;
  if(change<.0001)break
 }
 function foot(u,w){
  const p=height+scale*u*Math.sin(pitch);
  return (ground(u*Math.cos(pitch),w,p)-p)/(scale*Math.cos(pitch))
 }
 return {height,slope:Math.tan(pitch),radius,foot}
}
function twoWheelers(parts,detail){
 const {piece,rod,ball,block,rim,wheel,hub,shadow,dark,metal,lacquer}=parts;
 const tire=new T.TorusGeometry(.29,.055,12,48);
 tire.name='Scooter tyres';wheel.name='Bicycle tyres';
 const scooterTyre=tyreProfile(tire,.64,1.27,.2208),bikeTyre=tyreProfile(wheel,1,1,.331);
 const ink=0x191c20,rubber=0x282a2b,steel=0x989fa3,rimGrey=0x535960;
 const shell=[[-.61,0],[-.83,.026],[-.962,.141],[-1,.49],[-.978,.779],[-.914,.92],[-.73,.985],[-.39,1]];
 const fairing=vehicleSection([[-.805,.559,.099,.092],[-.786,.521,.138,.149],[-.702,.483,.176,.195],
  [-.559,.461,.192,.213],[-.4,.421,.201,.242],[-.325,.332,.202,.326],[-.244,.239,.191,.411],
  [-.139,.208,.167,.414],[-.061,.217,.142,.321],[-.036,.256,.113,.183]],shell);
 fairing.name='Scooter side panels';
 const seat=vehicleSection([[-.771,.669,.108,.046],[-.733,.672,.167,.092],[-.604,.668,.2,.113],
  [-.452,.661,.203,.115],[-.283,.636,.192,.107],[-.15,.623,.166,.097],[-.071,.619,.129,.091],
  [-.038,.635,.089,.052]],shell);
 const fairingFront=vehicleSection([[-.104,-.312,.123,.535],[-.09,-.341,.182,.6],[-.047,-.343,.21,.633],
  [.007,-.306,.207,.62],[.068,-.086,.178,.398],[.126,-.052,.15,.328],[.139,.015,.085,.193]],shell);
 const caseBody=vehicleSection([[-.183,.016,.144,.187],[-.171,.007,.188,.208],[-.121,0,.211,.22],
  [.12,0,.203,.225],[.164,.009,.18,.211],[.179,.027,.14,.178]],shell);
 const saddle=vehicleSection([[-.15,-.029,.052,.071],[-.128,-.035,.088,.082],[-.074,-.032,.095,.075],
  [-.025,-.034,.078,.066],[.052,-.029,.044,.051],[.136,-.022,.032,.045],[.157,-.013,.022,.024]],shell);
 saddle.name='Bicycle saddle';
 // Hollow, round-shouldered mudguards. A single arc serves both wheels.
 const fender=(()=>{
  const p=[],ix=[],profile=[[-.71,-.022],[-1,0],[-.96,.008],[-.68,.023],[0,.029],
   [.68,.023],[.96,.008],[1,0],[.71,-.022],[.78,.003],[0,.014],[-.78,.003]],n=profile.length;
  for(let i=0;i<=30;i++){
   const a=Math.PI*i/30;
   for(let j=0;j<n;j++){
    const [offset,h]=profile[j],r=1+h;
    p.push(Math.cos(a)*r,Math.sin(a)*r,offset);
    if(!i)continue;
    const u=(i-1)*n+j,v=(i-1)*n+(j+1)%n;
    ix.push(u,u+n,v,v,u+n,v+n)
   }
  }
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));
  g.setIndex(ix);g.computeVertexNormals();return g
 })();
 const alloy=new T.TorusGeometry(.14,.013,6,36);
 const housing=new T.TorusGeometry(.098,.009,6,36).rotateY(Math.PI/2);
 const runningBoard=vehicleSection([[-.358,.178,.101,.094],[-.296,.154,.172,.129],
  [-.162,.141,.194,.153],[.147,.141,.192,.153],[.264,.154,.185,.161],[.326,.22,.151,.129]],shell);
 const springPath=[];
 for(let i=0;i<=70;i++){
  const a=i*Math.PI/5;springPath.push(new V(.025*Math.cos(a),i*.0023,.025*Math.sin(a)))
 }
 const spring=new T.TubeGeometry(new T.CatmullRomCurve3(springPath),84,.0055,5,false);
 function trace(col,w,points,m){
  for(let i=1;i<points.length;i++)rod(col,points[i-1],points[i],w,m)
 }
 function scooter(k,back,front,foot){
  const col=[0x404750,0xe8dfd3,0x262c37,0xcdd4d7,0x8ab9b8,0x9c3332,0x658fb2,0xe4ddd7,0x1f252a][Math.floor(k*19)%9];
  for(const [x,y] of [[-.535,back],[.535,front]]){
   piece(shadow,0x383431,x,y-.205,0,.52,.22,1,dark);
   piece(tire,ink,x,y,0,.64,.64,1.27);
   piece(alloy,rimGrey,x,y,0,1,1,2.93,metal);
   piece(rim,x<0?rubber:steel,x,y,0,x<0?.206:.106,x<0?.206:.106,.142,metal);
   for(let i=0;i<6;i++){
    const t=i*Math.PI/3;
    piece(block,rimGrey,x+.093*Math.cos(t),y+.093*Math.sin(t),0,.119,.027,.049,metal,t+.19)
   }
  }
  piece(runningBoard,ink,0,0,0,1,1,1);
  piece(fairing,col,0,0,0,1,1,1,lacquer);
  piece(seat,rubber,0,0,0,1,1,1);
  piece(fairingFront,col,.368,.548,0,1,1,1,lacquer,-.242);
  piece(fender,col,.535,front,0,.262,.262,.086,lacquer,.235);
  piece(ball,0xa81518,-.802,.614,0,.076,.068,.239,lacquer);
  piece(block,0x254e49,-.786,.469,0,.023,.116,.208,metal,-.143);
  rod(ink,[.417,.533,0],[.356,.977,0],.081);
  piece(ball,col,.386,.967,0,.257,.185,.384,lacquer);
  piece(ball,ink,.466,.963,0,.158,.176,.252,metal);
  piece(ball,0x71808a,.502,.963,0,.095,.147,.211,metal);
  piece(ball,0xd6e3e9,.529,.967,0,.061,.109,.164,metal);
  for(const s of [-1,1]){
   rod(steel,[.535,front,.087*s],[.433,.562,.087*s],.029,metal);
   rod(col,[.535,front,.087*s],[.483,.397,.087*s],.047,lacquer);
   rod(ink,[-.535,back,.082*s],[-.14,.281,.082*s],.071);
   trace(ink,.038,[[.355,.97,0],[.321,1.01,.178*s],[.28,1.012,.309*s]]);
   rod(steel,[.329,1.004,.144*s],[.378,1.19,.251*s],.013,metal);
   piece(ball,ink,.38,1.193,.251*s,.059,.101,.137);
   piece(ball,0x92a3b4,.36,1.196,.251*s,.027,.082,.117,metal);
   rod(steel,[-.54,.63,.172*s],[-.759,.744,.135*s],.024,metal)
  }
  if(k>.56){
   piece(caseBody,ink,-.672,.769,0,1,1,1);
   piece(caseBody,col,-.672,.888,0,1.032,.53,1.03,lacquer);
   piece(block,0x7b1413,-.856,.89,0,.017,.047,.318,lacquer)
  }
  detail();
  piece(housing,steel,.521,.963,0,1,.764,1.056,metal);
  piece(housing,rimGrey,.547,.966,0,.7,.585,.814,metal);
  rod(steel,[.561,.967,-.071],[.561,.967,.071],.007,metal);
  piece(ball,steel,.502,.741,0,.016,.056,.058,metal);
  piece(ball,ink,.507,.741,0,.015,.041,.042,metal);
  rod(steel,[.516,.731,-.014],[.516,.749,.014],.005,metal);
  for(let i=0;i<4;i++){
   const y=.604+i*.021;
   rod(ink,[.494+.003*i,y,-.054],[.494+.003*i,y,.054],.009)
  }
  trace(ink,.008,[[.326,.974,-.114],[.291,.951,-.101],[.316,.871,-.071],[.377,.797,-.058]]);
  piece(fender,rubber,-.535,back,0,.264,.264,.084,undefined,.19);
  for(const s of [-1,1]){
   // The spring encircles the strut under the two-piece saddle.
   const z=.105*s;
   rod(steel,[-.539,back,z],[-.438,.533,z],.024,metal);
   piece(spring,rimGrey,-.517,.29,z,1,1,1,metal,-.314);
   piece(rim,steel,.535,front,.067*s,.201,.201,.012,metal);
   for(let j=0;j<12;j++){
    const a=j*Math.PI/6;
    piece(rim,ink,.535+.086*Math.cos(a),front+.086*Math.sin(a),.074*s,.012,.012,.003)
   }
   piece(rim,rimGrey,.535,front,.076*s,.102,.102,.026,metal);
   piece(rim,steel,.535,front,.113*s,.037,.037,.018,metal);
   piece(rim,steel,-.535,back,.129*s,.036,.036,.027,metal);
   piece(block,0xa84d30,.455,front+.019,.077*s,.05,.085,.047,metal,-.12);
   piece(ball,0xf8a743,.492,.758,.142*s,.054,.043,.077,lacquer);
   piece(ball,0xfca239,-.767,.576,.129*s,.074,.037,.058,lacquer);
   trace(steel,.013,[[.32,1.008,.154*s],[.367,1.007,.201*s],[.339,1.001,.301*s]],metal);
   piece(ball,steel,.338,1,.298*s,.019,.019,.021,metal);
   rod(steel,[.295,1.01,.256*s],[.288,1.009,.266*s],.041,metal);
   rod(ink,[-.561,.646,.193*s],[-.134,.614,.164*s],.014);
   trace(steel,.009,[[-.134,.195,.192*s],[.166,.195,.191*s],[.257,.243,.181*s],[.303,.346,.191*s]],metal);
   trace(ink,.011,[[.201,.352,.177*s],[.247,.447,.205*s],[.305,.677,.207*s],[.347,.791,.17*s]]);
   trace(rimGrey,.005,[[-.685,.726,.174*s],[-.523,.739,.198*s],[-.396,.724,.196*s],
    [-.252,.69,.187*s],[-.114,.666,.149*s]]);
   rod(steel,[-.755,.699,.172*s],[-.608,.66,.185*s],.016,metal);
   trace(steel,.011,[[-.717,.556,.169*s],[-.507,.519,.197*s],[-.325,.456,.201*s],[-.171,.355,.178*s]],metal);
   const bottom=foot(-.184,.167*s)+.009;
   rod(ink,[-.13,.212,.125*s],[-.184,bottom,.167*s],.022);
   rod(ink,[-.206,bottom,.167*s],[-.144,bottom,.167*s],.019);
   piece(shadow,0x171614,-.184,bottom,.167*s,.134,.061,1,dark);
   rod(steel,[-.254,.31,.142*s],[-.238,.306,.236*s],.024,metal);
   rod(ink,[-.251,.31,.166*s],[-.24,.306,.236*s],.036)
  }
  for(let i=-3;i<=3;i++)piece(block,0x353836,.084,.293,i*.039,.338,.012,.019);
  piece(ball,ink,.288,.985,0,.073,.129,.274);
  piece(ball,0x556c78,.27,.999,0,.052,.099,.224,metal);
  piece(block,0x8fa79c,-.803,.459,0,.005,.007,.151,metal,-.143);
  if(k>.56){
   piece(block,ink,-.866,.928,0,.012,.064,.055);
   rod(steel,[-.862,.916,-.146],[-.862,.916,.146],.007,metal);
   piece(ball,steel,-.875,.923,0,.011,.021,.021,metal)
  }
 }
 function bicycle(k,back,front,foot){
  const col=[0x385970,0xedb638,0xdfac32,0xe3ae21,0xeeb52d,0x498e96][Math.floor(k*6)%6];
  const chain=[-.074,.268,0],seatPost=[-.19,.695,0],head=[.361,.761,0],fork=[.395,.638,0];
  const shared=k<.84,basket=k>.18,guard=shared?col:rimGrey;
  for(const [x,y] of [[-.535,back],[.535,front]]){
   piece(shadow,0x444444,x,y-.311,0,.446,.173,1,dark);
   piece(wheel,ink,x,y,0,1,1,1);
   piece(hub,steel,x,y,0,1.027,1.027,1,metal);
   piece(rim,rimGrey,x,y,0,.057,.057,.116,metal);
   piece(fender,guard,x,y,0,.35,.35,.036,lacquer,x<0?.208:.481)
  }
  rod(col,chain,seatPost,.049,metal);
  rod(col,chain,fork,shared?.076:.04,metal);
  rod(col,head,fork,.058,metal);
  if(!shared)rod(col,seatPost,head,.034,metal);
  rod(steel,seatPost,[-.22,.787,0],.031,metal);
  piece(saddle,ink,-.198,.799,0,1,1,1);
  rod(ink,head,[.323,.942,0],.031);
  trace(rimGrey,.025,[[.323,.929,0],[.378,.96,0],[.366,.984,0]],metal);
  piece(rim,ink,chain[0],chain[1],.058,.175,.175,.017,metal);
  const bottom=foot(-.232,-.186)+.011;
  rod(ink,[-.11,.273,-.039],[-.232,bottom,-.186],.017);
  piece(block,rubber,-.232,bottom,-.186,.064,.022,.043);
  piece(shadow,0x171614,-.232,bottom,-.186,.118,.081,1,dark);
  for(const s of [-1,1]){
   const axle=[-.535,back,.061*s];
   rod(col,axle,[-.172,.627,.014*s],.024,metal);
   rod(col,axle,[-.074,.268,.038*s],.029,metal);
   trace(col,.026,[[.535,front,.059*s],[.478,.401,.057*s],[.404,.618,.039*s],fork],metal);
   trace(ink,.025,[[.365,.984,0],[.362,.984,.112*s],[.317,1.021,.174*s],[.265,1.014,.279*s]],metal);
   rod(rubber,[.319,1.019,.173*s],[.268,1.014,.28*s],.036);
   if(basket){
    trace(ink,.013,[[.535,front,.067*s],[.602,.682,.102*s],[.566,.743,.12*s]]);
    trace(ink,.012,[[.396,.721,.123*s],[.693,.721,.123*s],[.726,.919,.164*s],[.391,.919,.164*s],[.396,.721,.123*s]]);
    for(const u of [0,1])rod(ink,[.391+.335*u,.919,0],[.391+.335*u,.919,.164*s],.012)
   }
  }
  if(basket)piece(block,rubber,.55,.725,0,.304,.012,.25);
  if(shared){
   piece(block,ink,-.5,.636,0,.147,.088,.105,metal);
   piece(block,col,-.503,.658,0,.151,.044,.107,lacquer);
   piece(block,0x971d16,-.586,.645,0,.018,.036,.064,lacquer);
   piece(ball,ink,.43,.704,0,.126,.079,.071);
   piece(ball,0xc9d2cb,.481,.708,0,.033,.064,.057,metal)
  }
  detail();
  for(const [x,y] of [[-.535,back],[.535,front]]){
   for(let j=0;j<28;j++){
    const a=j*Math.PI/14,twist=a+(j%4<2?-.41:.41),s=j%2?1:-1;
    rod(steel,[x+.278*Math.cos(a),y+.278*Math.sin(a),0],[x+.023*Math.cos(twist),y+.023*Math.sin(twist),.039*s],.0031,metal)
   }
   for(const s of [-1,1]){
    piece(rim,steel,x,y,.079*s,.032,.032,.019,metal);
    piece(rim,steel,x,y,.041*s,.069,.069,.008,metal);
    rod(rimGrey,[x,y,.057*s],[x-.319,y+.143,.028*s],.005,metal)
   }
   piece(block,0xd88c23,x+.104,y+.166,.005,.065,.021,.015,metal,-.53)
  }
  const phase=2*Math.PI*k;
  for(const side of [-1,1]){
   const u=chain[0]+.151*side*Math.cos(phase),v=chain[1]+.151*side*Math.sin(phase);
   rod(steel,[chain[0],chain[1],.081*side],[u,v,.093*side],.026,metal);
   rod(steel,[u,v,.093*side],[u,v,.174*side],.013,metal);
   piece(block,ink,u,v,.144*side,.088,.027,.082);
   piece(block,0xdd8e20,u+.045,v,.144*side,.004,.014,.058,metal);
   trace(steel,.011,[[.325,1.023,.168*side],[.377,1.019,.198*side],[.341,1.014,.268*side]],metal);
   trace(ink,.006,[[.366,1.018,.197*side],[.419,.967,.183*side],[.352,.832,.068*side],[.299,.714,.043*side],[-.032,.367,.021*side]]);
   if(basket){
    for(let j=1;j<=4;j++){
     const t=j/5,w=.123+.041*t,y=.721+.198*t,x=.396-.005*t,d=.297+.038*t;
     trace(ink,.006,[[x,y,0],[x,y,w*side],[x+d,y,w*side],[x+d,y,0]])
    }
    for(let j=1;j<8;j++)rod(ink,[.396+.297*j/8,.721,.123*side],[.391+.335*j/8,.919,.164*side],.006);
    for(let j=1;j<4;j++)for(const i of [0,1])rod(ink,[.396+.297*i,.721,.123*side*j/4],[.391+.335*i,.919,.164*side*j/4],.006)
   }
  }
  piece(rim,rimGrey,-.535,back,.061,.104,.104,.022,metal);
  piece(rim,steel,chain[0],chain[1],.069,.13,.13,.015,metal);
  for(const s of [-1,1])rod(ink,[-.535,back+s*.05,.063],[chain[0],chain[1]+s*.084,.063],.011,metal);
  piece(ball,steel,.315,1.038,.141,.055,.043,.054,metal);
  piece(ball,rubber,-.195,.711,0,.063,.032,.066);
  piece(rim,steel,-.195,.711,0,.021,.021,.073,metal);
  for(const s of [-1,1]){
   rod(steel,[-.311,.765,.043*s],[-.223,.746,.022*s],.009,metal);
   rod(steel,[-.122,.774,.033*s],[-.223,.746,.022*s],.009,metal);
   rod(rimGrey,[.317,1.023,.165*s],[.31,1.02,.18*s],.042,metal);
   piece(rim,steel,-.074,.268,.099*s,.031,.031,.007,metal)
  }
 }
 function build(motor,k,{radius,foot}){
  piece(shadow,0xffffff,0,.021,0,2.17,.71,1,dark);
  (motor?scooter:bicycle)(k,radius,radius,foot)
 }
 return {build,scooterTyre,bikeTyre}
}
