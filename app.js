import {viewImage} from './viewer.js'
const $=sel=>document.querySelector(sel)
const $$=sel=>Array.from(document.querySelectorAll(sel))
const icon=name=>'<svg class="ic" aria-hidden="true"><use href="icons.svg#'+name+'"/></svg>'
const escapeText=s=>String(s??'').replace(/[&<>"']/g,x=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[x]))
const typeNames={video:'全景视频',pano:'360° 全景',photo:'摄影',splat:'3DGS',model:'三维模型'}
const typeIcons={video:'play',pano:'pano',photo:'image',splat:'orbit',model:'box'}
const tags={video:'视频',pano:'360°',photo:'照片',splat:'3DGS',model:'3D'}
const get=async file=>{const r=await fetch('data/'+file+'.json');if(!r.ok)throw Error(file);return r.json()}
const city=s=>s.place.split(' · ')[0]
const area=s=>(['南昌','九江','上饶'].includes(city(s))?'江西 · ':'')+city(s)
const coordinates=s=>s.location.map((n,i)=>Math.abs(n).toFixed(5)+'° '+(i?n<0?'W':'E':n<0?'S':'N')).join('  ')
const compact=()=>matchMedia('(max-width:760px)').matches
const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
const popup=$('#popup'),host=$('#viewport'),strip=$('#strip'),body=document.body
let scenes,featured,current,selected,live,loader,geo,mapTicket=0,turn=false,timer,kind='all',savedOnly=false
let focusSearch=false
let saved=new Set()
try{saved=new Set(JSON.parse(localStorage.getItem('ww:saved')||'[]'))}catch{}
$$('[data-icon]').forEach(i=>i.outerHTML=icon(i.dataset.icon))
$$('button[title]').forEach(b=>b.setAttribute('aria-label',b.title))
const byID=id=>scenes.find(s=>s.id===id)
const family=s=>s.group?scenes.filter(x=>x.group===s.group):[s]
function toast(msg){clearTimeout(timer);$('#toast').textContent=msg;$('#toast').hidden=false;timer=setTimeout(()=>$('#toast').hidden=true,2450)}
function showDialog(title,html){
  $('.popHead h2').textContent=title;$('#details').innerHTML=html
  if(!popup.open)popup.showModal()
  popup.scrollTop=0
}
function card(s,rail=false){
  let tag=tags[s.type]
  if(rail&&s.type==='pano'&&family(s).some(m=>m.type==='splat'))tag+=' · 3DGS'
  const name=(!rail&&s.group==='699')?s.title+' · '+s.label:s.title
  return `<button class="card" data-scene="${s.id}">
    <img src="${escapeText(s.cover)}" alt="" draggable="false" loading="lazy">
    <span class="chip">${icon(typeIcons[s.type])}${tag}</span>
    <strong>${escapeText(name)}</strong>${rail?'':'<small>'+escapeText(city(s))+' · '+escapeText(s.date)+'</small>'}
  </button>`
}
function row(s,action='scene',label='',active=false){
  return `<button data-${action}="${s.id}" class="row ${active?'active':''}">
    <img src="${escapeText(s.cover)}" alt=""><span>${escapeText(action==='angle'?s.label||s.title:s.title)}
    <small>${escapeText(label||(city(s)+' · '+(s.label||typeNames[s.type])))}</small></span>${icon(active?'check':'chevron-right')}</button>`
}
function distance(a,b){
  const [x,y]=a.location,[u,v]=b.location,r=Math.PI/180
  return 12742000*Math.asin(Math.min(1,Math.sqrt(Math.sin((x-u)*r/2)**2+Math.cos(x*r)*Math.cos(u*r)*Math.sin((y-v)*r/2)**2)))
}
function details(){
  const s=current
  const nearest=featured.filter(x=>!family(s).includes(x)).sort((a,b)=>distance(s,a)-distance(s,b)).slice(0,3)
  showDialog(s.title,`<dl><dt>地点</dt><dd>${escapeText(s.place)}</dd><dt>拍摄记录</dt><dd>${escapeText(s.date)} ${escapeText(s.time)}</dd>
    <dt>GPS</dt><dd>${coordinates(s)}</dd><dt>类型</dt><dd>${typeNames[s.type]} ${s.width?s.width+' × '+s.height:''}</dd></dl>
    ${s.description?'<p>'+escapeText(s.description)+'</p>':''}
    <button class="pill glass" data-do="locate">${icon('map')}地图定位</button>
    ${s.custom?'':'<a href="https://deeps-touch.github.io/splat-atlas/#work/'+s.id+'" target="_blank" rel="noopener">Splat Atlas 原作 '+icon('arrow-up-right')+'</a>'}
    <h3>附近场景</h3>
    ${nearest.map(x=>{const d=distance(s,x);return row(x,'scene',typeNames[x.type]+' · 约 '+(d<1000?Math.round(d)+' 米':(d/1000).toFixed(1)+' 公里'))}).join('')}
    <p>直线距离根据素材坐标估算。环视指针表示相对初始视角的旋转量，不指示正北。</p>
    <p>底图 <a href="https://openfreemap.org/">OpenFreeMap</a> · <a href="https://www.openmaptiles.org/">© OpenMapTiles</a> · <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a></p>`)
}
function variants(){
  let html=family(current).map(s=>row(s,'angle',typeNames[s.type]+' · '+s.date,s===current)).join('')
  if(current.views?.length&&live){
    html+='<h3>预设机位</h3>'+current.views.map((v,i)=>`<button class="pill glass" data-view="${i}">${icon('camera')}${escapeText(v.name)}</button>`).join('')
  }
  if(live?.walk)html+='<h3>第一人称</h3><p>拖动环视，用 WASD 移动，按 Esc 退出。触屏可用摇杆。</p><button data-do="walk" class="pill lime">进入步行漫游 '+icon('arrow-right')+'</button>'
  showDialog('切换视角',html)
}
function showSaved(){
  const on=saved.has(current.id),b=$('[data-do=save]')
  b.classList.toggle('selected',on);b.setAttribute('aria-pressed',on)
  b.title=on?'取消收藏':'收藏此场景';b.setAttribute('aria-label',b.title)
}
function toggleSave(){
  if(saved.has(current.id))saved.delete(current.id);else saved.add(current.id)
  showSaved();toast(saved.has(current.id)?'已加入我的收藏':'已取消收藏')
  try{localStorage.setItem('ww:saved',JSON.stringify([...saved]))}catch{toast('仅在本次访问保存收藏')}
}
function auto(on=false){
  turn=on;live?.setMode(on?'turn':'orbit')
  $('#turn').innerHTML=icon(turn?'pause':'play')+(turn?'暂停环视':current.type==='photo'?'全屏看图':'自动环视')
  $('#turn').setAttribute('aria-pressed',turn)
}
function indexOf(s){return featured.indexOf(family(s)[0])}
function step(n){go(featured[(indexOf(current)+n+featured.length)%featured.length])}
function syncStrip(){
  const index=indexOf(current)
  $('#stepNum').textContent=String(index+1).padStart(2,'0')+' / '+featured.length
  Array.from(strip.children).forEach((el,i)=>el.classList.toggle('active',i===index))
  const el=strip.children[index]
  if(!el)return
  if(index===0)strip.scrollLeft=0
  else if(el.offsetLeft<strip.scrollLeft||el.offsetLeft+el.offsetWidth>strip.scrollLeft+strip.clientWidth-5)
    strip.scrollTo({left:el.offsetLeft-strip.clientWidth/2+el.offsetWidth/2,behavior:reduced?'instant':'smooth'})
}
function describe(s){
  document.title=s.title+' · WorldWalk'
  $('#place').innerHTML=icon('map-pin')+escapeText(area(s))+'<span>'+escapeText(s.date.replaceAll('-','.'))+'</span>'
  $('#title').textContent=s.title
  $('#type').innerHTML=icon(typeIcons[s.type])+typeNames[s.type]
  $('#miniImg').src=s.custom?'mark.svg':'media/maps/'+s.id+'.webp'
  $('.mini').classList.toggle('generic',!!s.custom)
  if(s.custom)$('#miniImg').alt='在地图上打开坐标'
  const multi=family(s).length>1||s.views?.length||s.walk
  const b=$('#variants')
  b.hidden=!multi;$('#walk').hidden=true
  b.innerHTML=icon('layers-3')+'切换视角'+icon('chevron-up')
  $('.dial span').style.transform='rotate(25deg)'
  showSaved();syncStrip()
}
function cleanup(){
  if(loader){loader.abort();loader=null}
  live=null;host.className='';host.replaceChildren()
  body.classList.remove('inwalk')
}
async function scene(s,pose){
  cleanup();current=s;describe(s);auto()
  const is3d=['splat','model'].includes(s.type)
  const status=$('#status'),poster=$('#poster'),btn=$('#turn')
  loader=new AbortController()
  const signal=loader.signal
  const start=s.id==='p-20250823-183423'
  btn.disabled=true
  poster.style.backgroundImage='url("'+encodeURI(start?'media/arrival.webp':s.cover)+'")'
  poster.classList.toggle('dim',s.type==='photo'||is3d)
  host.className=s.type
  status.hidden=true
  const progress=(n,t)=>{
    if(signal.aborted)return
    status.hidden=false;status.textContent='正在载入'+typeNames[s.type]+(t?' · '+Math.round(100*n/t)+'%':'…')
  }
  const slow=setTimeout(()=>progress(),500)
  const manual=()=>{if(turn)auto()}
  try{
    let viewer
    if(is3d){
      const {mount}=await import('./threeview.js?v=2')
      if(signal.aborted)return
      viewer=await mount(host,s,(n,t)=>{clearTimeout(slow);progress(n,t)},signal,manual)
    }else{
      viewer=await viewImage(host,s,signal,manual,angle=>$('.dial span').style.transform='rotate('+(25+angle)+'deg)',toast,pose)
    }
    if(signal.aborted)return
    live=viewer;status.hidden=true;btn.disabled=false;$('#walk').hidden=!live?.walk
  }catch(error){
    if(signal.aborted)return
    console.error(error)
    status.hidden=false;status.innerHTML=(is3d?'三维加载失败，请检查 WebGL 2 支持':'画面加载失败')+
      '<br><button data-do="retry">重新加载</button> '+(s.custom?'':'<a href="https://deeps-touch.github.io/splat-atlas/#work/'+s.id+'" target="_blank" rel="noopener">查看原作 ↗</a>')
    poster.classList.remove('dim')
  }finally{clearTimeout(slow)}
}
function gallery(){
  const q=$('#query').value.trim().toLowerCase(),place=$('#cities').value
  const matches=scenes.filter(s=>(kind==='all'||s.type===kind)&&(!savedOnly||saved.has(s.id))&&(!place||city(s)===place)&&
    [s.title,s.place,s.label,typeNames[s.type],s.date,s.id,area(s)].join(' ').toLowerCase().includes(q))
  $('#grid').innerHTML=matches.map(s=>card(s)).join('')||'<div class="empty">'+(savedOnly&&!saved.size?'还没有收藏，点击场景里的书签就能保存。':'没有匹配的场景。')+'<br><button class="pill lime" data-do="all">查看全部场景</button></div>'
  $('#count').textContent=matches.length
  $('#onlySaved').classList.toggle('active',savedOnly)
  $$('[data-kind]').forEach(b=>b.classList.toggle('active',b.dataset.kind===kind))
}
function filters(only=false){kind='all';savedOnly=only;$('#cities').value='';$('#query').value=''}
function mapOffline(err){
  console.warn('本地地图模式',err?.message)
  geo=null;$('#geo').classList.add('offline');$('#mapActions').hidden=true;$('#map .tools').hidden=true
  $('#geo').innerHTML='<div><span class="target"></span></div><p></p><small>已切到本地点位图 · 可从场景列表切换</small><small><a href="https://openfreemap.org">OpenFreeMap</a> · <a href="https://openmaptiles.org">© OpenMapTiles</a> · <a href="https://www.openstreetmap.org/copyright">© OpenStreetMap</a></small>'
  updateFocus()
}
function updateFocus(){
  $$('[data-point]').forEach(b=>b.classList.toggle('active',b.dataset.point===selected.id))
  $('#enter').innerHTML='进入 '+escapeText(selected.title)+icon('arrow-right')
  if($('#geo').classList.contains('offline')){
    $('#geo>div').style.backgroundImage=selected.custom?'none':'url("media/maps/'+selected.id+'.webp")'
    $('#geo p').textContent=selected.title+' · '+coordinates(selected)
  }
}
async function openMap(s,mode){
  const ticket=mapTicket
  selected=s;$('#mapList').hidden=compact()
  $('#points').innerHTML=scenes.map(x=>row(x,'point')).join('')
  $('#geo').className='';$('#geo').replaceChildren();$('#mapActions').hidden=false;$('#map .tools').hidden=false
  updateFocus()
  try{
    const {createMap}=await import('./geomap.js')
    if(ticket!==mapTicket)return
    const root=document.createElement('div')
    root.style.cssText='width:100%;height:100%';$('#geo').append(root)
    const map=await createMap(root,scenes,s,go,err=>{if(ticket===mapTicket)mapOffline(err)})
    if(ticket===mapTicket){
      geo=map
      if(geo&&['all','globe','city'].includes(mode))setTimeout(()=>{if(ticket===mapTicket&&geo&&location.hash.endsWith('mode='+mode))geo[mode]()},600)
    }else map?.dispose()
  }catch(e){if(ticket===mapTicket)mapOffline(e)}
}
function go(s){navigate('scene',s)}
function navigate(page,s=current){
  const hash='#'+page+'/'+s.id
  if(location.hash===hash)route()
  else location.hash=hash
}
function clean(on){
  body.classList.toggle('clean',on);$('#restore').hidden=!on
}
function route(){
  popup.close();clean(false)
  const [raw,query]=location.hash.slice(1).split('?')
  const [section,id]=raw.split('/')
  const page=['gallery','map'].includes(section)?section:'scene'
  const s=byID(id)||scenes[0]
  const pose=new URLSearchParams(query).get('view')?.split(',').map(Number)
  mapTicket++;geo?.dispose();geo=null
  body.dataset.page=page
  $$('main').forEach(el=>el.hidden=el.id!==page)
  $$('nav button').forEach(b=>b.dataset.tab===page?b.setAttribute('aria-current','page'):b.removeAttribute('aria-current'))
  if(page==='scene'){scene(s,pose);return}
  cleanup();current=s
  document.title=(page==='map'?'探索地图':'场景库')+' · WorldWalk'
  if(page==='gallery'){
    gallery()
    if(focusSearch)$('#query').focus()
    focusSearch=false
  }else openMap(s,new URLSearchParams(query).get('mode'))
}
async function fullscreen(){
  try{
    if(document.fullscreenElement)await document.exitFullscreen()
    else await document.documentElement.requestFullscreen()
  }catch{clean(!body.classList.contains('clean'))}
}
async function share(){
  const pose=['pano','video'].includes(current.type)?live?.pose?.():null
  const url=location.href.split('#')[0]+'#scene/'+current.id+(pose?'?view='+pose.join(','):'')
  try{await navigator.clipboard.writeText(url);toast(pose?'已复制当前视角的链接':'已复制场景链接')}
  catch{showDialog('分享链接','<input readonly aria-label="分享链接">');$('#details input').value=url;$('#details input').select()}
}
const actions={
  prev:()=>step(-1),next:()=>step(1),turn:()=>current.type==='photo'?clean(true):auto(!turn),
  plus:()=>live?.adjust(.81),minus:()=>live?.adjust(1/.81),
  reset:()=>{auto();live?.view(0,true)},fullscreen,
  clean:()=>clean(!body.classList.contains('clean')),info:details,save:toggleSave,share,variants,
  retry:()=>scene(current),close:()=>popup.close(),locate:()=>navigate('map'),
  walk:()=>{popup.close();auto();live?.walk?.toggle(true)},
  search:()=>{filters();focusSearch=true;navigate('gallery')},
  saved:()=>{filters(true);navigate('gallery')},all:()=>{filters();gallery()},
  only:()=>{savedOnly=!savedOnly;gallery()},
  toggleMap:()=>{$('#mapList').hidden=!$('#mapList').hidden},enter:()=>go(selected),
  collapse:()=>{body.classList.toggle('folded');$('[data-do=collapse]').title=body.classList.contains('folded')?'展开场景栏':'收起场景栏';syncStrip()}
}
function events(){
  matchMedia('(max-width:760px)').addEventListener('change',event=>{$('#mapList').hidden=event.matches})
  matchMedia('(max-height:560px)').addEventListener('change',event=>body.classList.toggle('folded',event.matches))
  document.addEventListener('click',e=>{
    const b=e.target.closest('button')
    if(!b)return
    const d=b.dataset
    if(d.do)return actions[d.do]?.()
    if(d.tab){if(d.tab==='gallery')filters();return navigate(d.tab,body.dataset.page==='map'?selected:current)}
    if(d.scene||d.angle)return go(byID(d.scene||d.angle))
    if(d.point){
      selected=byID(d.point);geo?.focus(selected);updateFocus();history.replaceState(null,'','#map/'+selected.id)
      if(compact())$('#mapList').hidden=true
    }
    if(d.kind){kind=d.kind;gallery()}
    if(d.view!==undefined){popup.close();auto();live?.view(Number(d.view))}
    if(d.map){
      if(compact())$('#mapList').hidden=true
      if(!geo){toast('地图加载中');return}
      if(d.map==='in'||d.map==='out')geo.zoom(d.map==='in'?1:-1)
      else{
        geo[d.map](selected)
        history.replaceState(null,'','#map/'+selected.id+(d.map==='focus'?'':'?mode='+d.map))
      }
    }
  })
  $('#query').addEventListener('input',gallery)
  $('#cities').addEventListener('change',gallery)
  host.addEventListener('walkchange',e=>body.classList.toggle('inwalk',e.detail.active))
  popup.addEventListener('click',e=>{if(e.target===popup)popup.close()})
  strip.addEventListener('wheel',e=>{if(Math.abs(e.deltaY)>Math.abs(e.deltaX)){e.preventDefault();strip.scrollLeft+=e.deltaY}},{passive:false})
  window.addEventListener('hashchange',route)
  document.addEventListener('fullscreenchange',()=>{
    const b=$('[data-do=fullscreen]');b.innerHTML=icon(document.fullscreenElement?'minimize':'maximize')
    b.title=document.fullscreenElement?'退出全屏 (F)':'进入全屏 (F)'
  })
  document.addEventListener('keydown',e=>{
    if(e.altKey||e.ctrlKey||e.metaKey||popup.open||body.classList.contains('inwalk'))return
    if(e.target.matches('input,select')){if(e.key==='Escape')e.target.blur();return}
    if(e.key==='/'){e.preventDefault();actions.search();return}
    if(body.dataset.page!=='scene')return
    if(e.key==='Escape')clean(false)
    const key={arrowright:'next',arrowleft:'prev','+':'plus','=':'plus','-':'minus',f:'fullscreen',h:'clean',r:'reset'}[e.key.toLowerCase()]
    if(key){e.preventDefault();actions[key]()}
  })
}
async function init(){
  const [catalog,models,local]=await Promise.all([get('scenes'),get('models'),get('custom')])
  scenes=[...catalog.map(i=>({...models[i.id],...i})),...local.map(i=>({...i,custom:true}))]
  featured=scenes.filter(s=>!s.group||family(s)[0]===s)
  current=scenes[0]
  strip.innerHTML=featured.map(s=>card(s,true)).join('')
  $('#kinds').innerHTML=Object.entries({all:'全部',...typeNames}).filter(([k])=>k==='all'||scenes.some(s=>s.type===k)).map(([k,v])=>`<button data-kind="${k}">${v}</button>`).join('')
  $('#cities').innerHTML='<option value="">全部地区</option>'+Array.from(new Set(scenes.map(city))).map(x=>'<option>'+escapeText(x)+'</option>').join('')
  if(innerHeight<561)body.classList.add('folded')
  events();route()
}
init().catch(err=>{console.error(err);$('#status').hidden=false;$('#status').textContent='场景清单未载入，请刷新重试。'})
