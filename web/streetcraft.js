// Turned steel, fixings and laminated glass for the existing lamp and bridge
// locations. Batch shapes by hardware type, with one transform per fitting.
function streetFixtures(){
 const alloy=new T.MeshStandardMaterial({roughness:.31,metalness:.48});
 alloy.onBeforeCompile=s=>{
  Object.assign(s.uniforms,skyUniforms);
  polishedEdges(s,false);
  receiveCampusShadow(s)
 };
 const box=new T.BoxGeometry(),rod=new T.CylinderGeometry(1,1,1,16),
  cap=new T.CylinderGeometry(.13,1,1,24),flange=new T.CylinderGeometry(.67,1,1,20),
  bolt=new T.CylinderGeometry(1,1,1,6);
 const tmp=new T.Object3D();
 const graphite=0x394047,metal=0xaeb7bd,rim=0xd2cebf,brass=0xb59a6c;
 function fittings(label){
  const batches=new Map();
  function add(shape,tint,x,y,z,w,h,d,yaw=0,turn=0,roll=0){
   if(!batches.has(shape))batches.set(shape,[]);
   tmp.position.set(x,y,z);tmp.scale.set(w,h,d);
   tmp.rotation.set(turn,yaw,roll,'YXZ');tmp.updateMatrix();
   batches.get(shape).push([tmp.matrix.clone(),new T.Color(tint)])
  }
  function mount(){
   for(const [shape,batch] of batches){
    const o=new T.InstancedMesh(shape,alloy,batch.length);
    batch.forEach(([m,c],i)=>{o.setMatrixAt(i,m);o.setColorAt(i,c)});
    o.name=label;o.receiveShadow=o.castShadow=true;scene.add(o)
   }
  }
  return {add,mount}
 }
 const lamp=fittings('Dingxin lanterns');
 for(const [x,h,z] of D.lamps){
  const u=(x-384.5)*.99169-(z+627.6)*.12864;
  const v=(x-384.5)*.12864+(z+627.6)*.99169;
  if(Math.abs(Math.abs(u)-9.9)>.03||v<73||v>237)continue;
  const y=h-5.6;
  const collar=(shape,tint,e,r,t)=>lamp.add(shape,tint,x,y+e,z,r,t,r);
  collar(rod,graphite,.001,.235,.157);
  collar(flange,metal,.114,.212,.088);
  collar(rod,graphite,.348,.137,.391);
  collar(rod,brass,.497,.142,.025);
  collar(flange,graphite,.588,.139,.093);
  collar(rod,graphite,2.951,.091,4.675);
  for(const e of [.73,5.17,5.236])collar(rod,metal,e,.101,.039);
  collar(rod,graphite,5.337,.126,.172);
  collar(flange,graphite,5.425,.202,.085);
  collar(rod,graphite,5.49,.349,.089);
  collar(rod,brass,5.536,.342,.019);
  for(const e of [5.621,5.86])collar(rod,graphite,e,.329,.012);
  collar(rod,brass,5.946,.34,.017);
  collar(rod,graphite,5.986,.365,.065);
  collar(cap,graphite,6.076,.383,.133);
  collar(flange,metal,6.151,.078,.071);
  for(let i=0;i<6;i++){
   const a=i*Math.PI/3,dx=Math.sin(a),dz=Math.cos(a);
   lamp.add(bolt,metal,x+.192*dx,y+.106,z+.192*dz,.02,.059,.02);
   lamp.add(rod,graphite,x+.322*dx,y+5.74,z+.322*dz,.014,.439,.014)
  }
 }
 lamp.mount();
 for(const [[x,z],[endX,endZ],h] of D.bridges){
  const length=Math.hypot(endX-x,endZ-z),angle=Math.atan2(endZ-z,endX-x);
  const dx=Math.cos(angle),dz=Math.sin(angle);
  const tx=h<15,half=tx?6.22:5.25,n=Math.round(length/1.65);
  const rail=fittings(tx?'Tongxian fittings':'Feihong fittings');
  for(const side of [-1,1]){
   const v=side*(half-.14);
   function fit(g,c,u,y,l,w,t,d,turn=0,roll=0){
    rail.add(g,c,x+dx*u-dz*(v+l),h+y,z+dz*u+dx*(v+l),w,t,d,-angle,turn,roll)
   }
   // Rolled handrail over the folded top rail, axis along local X.
   fit(rod,tx?metal:rim,length/2,1.407,0,.064,length,.064,0,Math.PI/2);
   for(let j=0;j<=n;j++){
    const u=j*length/n;
    fit(box,graphite,u,.232,0,.174,.028,.17);
    fit(box,metal,u,.263,0,.144,.046,.133);
    fit(box,metal,u,1.334,0,.137,.06,.117);
    for(const dir of [-1,1]){
     fit(bolt,graphite,u+.058*dir,.261,-.061*dir,.014,.033,.014);
     if(!tx||j<1||j>=n-1)continue;
     const a=u+length/(2*n)+dir*(length/(2*n)-.111);
     for(const y of [.436,.886]){
      fit(box,graphite,a,y,0,.117,.078,.049);
      fit(box,metal,a,y,0,.11,.063,.058);
      fit(bolt,graphite,a,y,-.031*side,.013,.009,.013,Math.PI/2)
     }
    }
   }
   if(tx)fit(box,graphite,length/2,.349,0,length-2*length/n,.015,.041)
  }
  rail.mount()
 }
}

function polishedEdges(s,glass){
 s.fragmentShader=skyGLSL+s.fragmentShader.replace('#include <opaque_fragment>',`
  vec3 sightLine=-normalize(vViewPosition);
  vec3 bounce=inverseTransformDirection(reflect(sightLine,normal),viewMatrix);
  float edge=pow(max(0.,1.-abs(dot(sightLine,normal))),4.);
  vec3 outdoors=clouds(normalize(bounce+vec3(0.,.085,0.)));
  outdoors=outdoors/(1.+outdoors*.83);
  outdoors=mix(vec3(.082,.084,.076),outdoors,smoothstep(-.21,.14,bounce.y));
  ${glass?`
   outgoingLight=mix(outgoingLight*.54,outdoors*vec3(.71,.95,1.),.43+.53*edge);
   diffuseColor.a=.19+.48*edge;`:`
   float lustre=dot(diffuseColor.rgb,vec3(.23,.66,.11));
   outgoingLight+=outdoors*(.06+.28*lustre+.43*edge);`}
  #include <opaque_fragment>`)
}
