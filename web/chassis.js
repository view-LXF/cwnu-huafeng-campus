// The rendered cabin floats on two damped angular springs. The contact
// solver stays independent, so the wheel hubs never inherit body roll.
const suspension={shell:null,bank:0,pitch:0,bankSpeed:0,pitchSpeed:0};
const mist={mesh:null,data:null,size:320,cursor:0,clock:0,next:0,rng:seeded(4688)};
function installSuspension(){
 const shell=new T.Group(),wheels=car.userData.hfWheels;
 shell.position.y=.48;shell.name='Sprung mass';
 for(const o of [...car.children]){
  if(wheels.includes(o)||o.name==='Contact shade')continue;
  o.position.y-=.48;shell.add(o)
 }
 car.add(shell);suspension.shell=shell;
 const g=new T.BufferGeometry(),n=mist.size;
 const pos=new T.BufferAttribute(new Float32Array(n*3),3);
 const vel=new T.BufferAttribute(new Float32Array(n*4),4);
 for(let i=0;i<n;i++)vel.setW(i,-8);
 g.setAttribute('position',pos.setUsage(T.DynamicDrawUsage));g.setAttribute('impulse',vel.setUsage(T.DynamicDrawUsage));
 const material=new T.ShaderMaterial({transparent:true,depthWrite:false,
  uniforms:{waterTime:{value:0},viewport:{value:800},wet:weatherUniform},
  vertexShader:`attribute vec4 impulse;uniform float waterTime,viewport;uniform vec4 wet;
   varying float fade;
   void main(){
    float t=clamp(waterTime-impulse.w,0.,.8);
    vec3 p=position+impulse.xyz*t;p.y-=2.34*t*t;
    vec4 eye=modelViewMatrix*vec4(p,1.);
    fade=wet.x*smoothstep(.0,.056,t)*(1.-smoothstep(.067,.53,t));
    gl_PointSize=clamp(viewport*(.084+t*.62)/max(1.,-eye.z),1.,65.);
    gl_Position=projectionMatrix*eye;
   }`,
  fragmentShader:`varying float fade;
   void main(){
    vec2 d=gl_PointCoord*2.-1.;float a=max(0.,1.-dot(d,d));
    gl_FragColor=vec4(.58,.686,.71,a*a*fade*.071);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
   }`
 });
 mist.mesh=new T.Points(g,material);mist.mesh.layers.set(4);camera.layers.enable(4);mist.mesh.frustumCulled=false;
 mist.mesh.renderOrder=5;mist.data={pos,vel};mist.mesh.visible=false;scene.add(mist.mesh)
}
function resetSuspension(){
 const s=suspension;
 s.bank=s.pitch=s.bankSpeed=s.pitchSpeed=0;
 if(s.shell)s.shell.rotation.set(0,0,0);
 mist.clock+=1;mist.next=0
}
function suspensionStep(dt,oldSpeed,travel){
 if(dt<=0)return;
 const s=suspension;
 const accel=clamp((speed-oldSpeed)/dt,-11,7);
 const lean=clamp(speed*speed*Math.tan(chase.steer)/2.76,-9,9)*.003;
 const n=Math.ceil(dt*120),h=dt/n;
 for(let i=0;i<n;i++){
  s.bankSpeed+=((lean-s.bank)*162-s.bankSpeed*17)*h;
  s.pitchSpeed+=((accel*.00138-s.pitch)*164-s.pitchSpeed*16)*h;
  s.bank+=s.bankSpeed*h;s.pitch+=s.pitchSpeed*h
 }
 s.shell.rotation.set(s.pitch,0,s.bank,'YXZ');
 mist.clock+=dt;
 if(weatherUniform.value.x<.4||quality===0||Math.abs(speed)<3.9)return;
 const v=Math.abs(speed),dir=Math.sign(speed),u=Math.sin(yaw),c=Math.cos(yaw);
 const {pos:p,vel}=mist.data,r=mist.rng;
 mist.next+=Math.abs(travel)*(tod===3?8.5:5.9);
 for(;mist.next>=1;mist.next--){
  const j=mist.cursor++%mist.size,side=j%2?1:-1;
  const x=side*(.83+r()*.19),z=dir*(1.59+r()*.59);
  const sideV=side*(.33+r()*1.1),rearV=dir*(1.+r()*.073*v);
  p.setXYZ(j,car.position.x+c*x+u*z,car.position.y+.054,car.position.z-u*x+c*z);
  vel.setXYZW(j,c*sideV+u*rearV,.45+r()*.097*v,-u*sideV+c*rearV,mist.clock-r()*dt)
 }
 p.needsUpdate=vel.needsUpdate=true
}
function mistVisibility(){
 const m=mist.mesh;
 m.visible=car.visible&&quality>0&&weatherUniform.value.x>.4&&cameraRig!==2&&
   (Math.abs(speed)>3.9||mist.clock-mist.data.vel.getW((mist.cursor+mist.size-1)%mist.size)<.62);
 if(m.visible){
  m.material.uniforms.viewport.value=renderHeight;
  m.material.uniforms.waterTime.value=mist.clock
 }
}
