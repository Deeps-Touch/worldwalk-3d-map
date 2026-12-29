// Perspective projection of an equirectangular photo. Yaw is relative to the image, not true north.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const rad=Math.PI/180
function sphere(canvas,image){
  const video=image instanceof HTMLVideoElement
  const gl=canvas.getContext('webgl2',{alpha:false,antialias:false})
  if(!gl)return null
  const program=gl.createProgram()
  function shader(type,source){
    const handle=gl.createShader(type)
    gl.shaderSource(handle,source);gl.compileShader(handle)
    if(!gl.getShaderParameter(handle,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(handle))
    gl.attachShader(program,handle);gl.deleteShader(handle)
  }
  shader(gl.VERTEX_SHADER,`#version 300 es
    out vec2 pt;
    void main(){pt=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.0-1.0; gl_Position=vec4(pt,0.,1.);}`)
  shader(gl.FRAGMENT_SHADER,`#version 300 es
    precision highp float;
    in vec2 pt;
    uniform sampler2D t;
    uniform vec4 view;
    out vec4 color;
    void main(){
      vec3 d=normalize(vec3(pt.x*view.x,pt.y,view.y));
      vec2 rot=vec2(cos(view.z),sin(view.z));
      d.yz=mat2(rot.x,-rot.y,rot.y,rot.x)*d.yz;
      vec2 uv=vec2(.5+(atan(d.x,d.z)+view.w)/6.2831853,.5-asin(clamp(d.y,-1.,1.))/3.14159265);
      color=texture(t,uv);
    }`)
  gl.linkProgram(program)
  if(!gl.getProgramParameter(program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(program))
  gl.useProgram(program)
  const view=gl.getUniformLocation(program,'view')
  const tex=gl.createTexture()
  gl.bindTexture(gl.TEXTURE_2D,tex)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE)
  gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR)
  const max=Math.min(gl.getParameter(gl.MAX_TEXTURE_SIZE),navigator.deviceMemory<=4?4096:8192)
  if(!video&&image.width>max){
    const tmp=document.createElement('canvas')
    tmp.width=max;tmp.height=Math.round(image.height*max/image.width)
    tmp.getContext('2d').drawImage(image,0,0,tmp.width,tmp.height);image=tmp
  }
  gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
  return {
    draw(yaw,pitch,fov){
      if(video&&image.readyState>=2)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image)
      gl.viewport(0,0,canvas.width,canvas.height)
      gl.uniform4f(view,canvas.width/canvas.height,1/Math.tan(fov*rad/2),pitch*rad,yaw*rad)
      gl.drawArrays(gl.TRIANGLES,0,3)
    },
    dispose(){gl.deleteTexture(tex);gl.deleteProgram(program);gl.getExtension('WEBGL_lose_context')?.loseContext()}
  }
}
// Canvas2D fallback on browsers with hardware acceleration disabled.
function cylinder(canvas,img){
  const ctx=canvas.getContext('2d')
  return {draw(yaw,pitch,fov){
    const {width:w,height:h}=canvas
    const sw=h*360/fov,sh=sw/2
    const left=w/2-sw*(.5+yaw/360)
    const top=clamp(h/2-sh*(.5-pitch/180),h-sh,0)
    for(let x=left-Math.ceil(left/sw)*sw;x<w;x+=sw)ctx.drawImage(img,x,top,sw+1,sh)
  },dispose(){}}
}
export async function viewImage(host,item,signal,onManual,rotateDial,toast,initial){
  const video=item.type==='video',pano=video||item.type==='pano'
  const img=video?document.createElement('video'):new Image()
  if(video){
    img.muted=true;img.playsInline=true;img.loop=true;img.controls=true
    img.className='videoControls'
    await new Promise((resolve,reject)=>{
      img.onloadeddata=resolve;img.onerror=reject
      signal.addEventListener('abort',()=>{img.pause();img.removeAttribute('src');img.load();resolve()},{once:true})
      img.src=item.src
    })
  }else{
    img.draggable=false;img.alt=item.title;img.src=item.src
    await img.decode()
  }
  if(signal.aborted)return
  let el=pano?document.createElement('canvas'):img
  let renderer
  if(pano){
    try{renderer=sphere(el,img)}catch{el=document.createElement('canvas')}
    if(!renderer){renderer=cylinder(el,img);toast('当前设备使用平面环视模式')}
  }
  host.replaceChildren(el)
  if(video){
    host.append(img)
    img.addEventListener('seeked',refresh,{signal})
    img.addEventListener('play',refresh,{signal})
    img.play().catch(()=>{})
  }
  let yaw,pitch,fov,scale,dx,dy,rotating=false,last=0,raf=0
  function reset(){
    yaw=item.heading||0;pitch=item.pitch||0;fov=item.fov||60
    scale=1;dx=dy=0;refresh()
  }
  function draw(now){
    raf=0
    if(signal.aborted)return
    if(rotating){yaw+=Math.min(now-last,60)*.0055;refresh()}
    last=now
    if(video&&!img.paused)refresh()
    if(pano){
      yaw=(yaw%360+540)%360-180;pitch=clamp(pitch,-84,84)
      renderer.draw(yaw,pitch,fov)
      rotateDial(yaw-(item.heading||0))
    }else{
      const fit=Math.min(el.width/img.naturalWidth,el.height/img.naturalHeight)
      const mx=Math.max(0,(img.naturalWidth*fit*scale-el.width)/2)
      const my=Math.max(0,(img.naturalHeight*fit*scale-el.height)/2)
      dx=clamp(dx,-mx,mx);dy=clamp(dy,-my,my)
      el.style.transform='translate('+dx+'px,'+dy+'px) scale('+scale+')'
    }
  }
  function refresh(){if(!raf)raf=requestAnimationFrame(draw)}
  reset()
  if(initial?.length===3&&initial.every(Number.isFinite)){
    yaw=initial[0];pitch=initial[1];fov=clamp(initial[2],22,100)
  }
  const obs=new ResizeObserver(()=>{
    if(pano){
      const w=host.clientWidth,h=host.clientHeight,d=Math.min(devicePixelRatio,2,Math.sqrt(5200000/Math.max(1,w*h)))
      el.width=Math.round(w*d);el.height=Math.round(h*d)
    }
    refresh()
  })
  obs.observe(host)
  function adjust(factor){
    if(pano)fov=clamp(fov*factor,22,100)
    else scale=clamp(scale/factor,1,7)
    refresh()
  }
  const fingers=new Map()
  const dist=()=>{const [a,b]=[...fingers.values()];return Math.hypot(a.x-b.x,a.y-b.y)}
  el.addEventListener('pointerdown',event=>{
    if(event.button>0)return
    onManual();el.setPointerCapture(event.pointerId);fingers.set(event.pointerId,event)
  },{signal})
  el.addEventListener('pointermove',e=>{
    const prev=fingers.get(e.pointerId)
    if(!prev)return
    const pinch=fingers.size===2?dist():0
    fingers.set(e.pointerId,e)
    if(pinch){adjust(pinch/Math.max(dist(),1));return}
    const x=e.x-prev.x,y=e.y-prev.y
    if(pano){
      yaw-=x*fov/host.clientHeight;pitch+=y*fov/host.clientHeight
    }else{dx+=x;dy+=y}
    refresh()
  },{signal})
  el.addEventListener('lostpointercapture',e=>fingers.delete(e.pointerId),{signal})
  el.addEventListener('wheel',e=>{e.preventDefault();onManual();adjust(Math.exp(clamp(e.deltaY*.0015,-.35,.35)))},{passive:false,signal})
  el.addEventListener('dblclick',()=>{onManual();reset()},{signal})
  signal.addEventListener('abort',()=>{cancelAnimationFrame(raf);obs.disconnect();renderer?.dispose();el.remove()},{once:true})
  return {adjust,view:reset,setMode(mode){rotating=pano&&mode==='turn';refresh()},pose:()=>[yaw,pitch,fov].map(x=>x.toFixed(1))}
}