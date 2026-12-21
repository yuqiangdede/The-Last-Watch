const $=id=>document.getElementById(id), a=document.querySelector('audio')
const paths={play:'M6 3L21 12 6 21Z',pause:'M5 4h5v16H5zm9 0h5v16h-5z',prev:'M4 4h3v16H4zm16 0L7 12l13 8z',next:'M17 4h3v16h-3zM4 4l13 8-13 8z',book:'M2 5Q7 3 12 6Q17 3 22 5V20Q17 18 12 21Q7 18 2 20ZM12 6V21',mode:'M3 6H21M3 12H14M3 18H14M18 11L22 15L18 19Z',loop:'M19 7H6Q2 7 2 12M16 4l3 3-3 3M5 17h13q4 0 4-5M8 14l-3 3 3 3M11 10l1-1v5',sound:'M2 9H6L11 5V19L6 15H2ZM15 9Q18 12 15 15M18 5Q25 12 18 19',silent:'M2 9H6L11 5V19L6 15H2ZM15 9L21 15M21 9L15 15',down:'M12 3V15M7 10L12 15L17 10M3 16V21H21V16'}
const icon=n=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path '+(['play','pause','prev','next'].includes(n)?'':'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"')+' d="'+paths[n]+'"/></svg>'
const clock=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0')
const key='watch-favorites', cacheName='watch-long-v6'
const memory=new Map(), rows=[]
const notices={
 "BGM01-v2": "1:29–1:42 有近似人声的长音。",
 "BGM02-v3": "2:26 末句收得较急。",
 "BGM03-v5": "1:29–1:58 含无词合唱。",
 "BGM07-v4": "1:31 和 2:05 有近似合唱的高音，尾声有细碎杂响。",
 "V11-v3": "0:52 起有摩擦声，尾段杂响明显。",
 "BGM09-v4": "1:33 后擦响和高频敲击较突出。",
 "BGM11-v5": "1:11 后有明显刮擦和金属碰撞声。",
 "BGM12-v3": "0:12 和 1:21 附近有轻微气声。"
}
const versions=tracks.map(t=>mixes[t.id].pick)
const label=v=>v?'V'+v:'原版'
const length=i=>versions[i]?mixes[tracks[i].id].seconds[versions[i]-1]:tracks[i].longTime
let saved=new Map(), only=false, index=0, request=0, objectURL, loading=false, controller
function storageError(){$('storage').textContent='浏览器未允许保存收藏，本次收藏仅在当前页面有效。'}
function readSaved(){
 try{
  const data=JSON.parse(localStorage.getItem(key)||'[]')
  saved=new Map()
  tracks.forEach(({id},i)=>{
   const v=Array.isArray(data)?(data.includes(id)?0:null):data?.[id]
   if(Number.isInteger(v)&&v>=0&&v<=5){saved.set(id,v);versions[i]=v}
  })
 }catch{storageError()}
}
readSaved()
const queue=()=>tracks.map((_,i)=>i).filter(i=>!only||saved.has(tracks[i].id))
const url=i=>versions[i]?tracks[i].id+'-v'+versions[i]+'.mp3':tracks[i].id+'-long.mp3?v='+(tracks[i].id==='V11'?8:6)
function refresh(){
 const q=queue()
 $('saved').textContent='我的收藏 · '+saved.size
 $('library').setAttribute('aria-pressed',!only)
 $('saved').setAttribute('aria-pressed',only)
 $('total').textContent=q.length+' 首 · '+clock(Math.round(q.reduce((s,i)=>s+length(i),0)))
 $('empty').hidden=!!q.length
 for(const id of ['all','prev','next','toggle','progress','mode'])$(id).disabled=!q.length
 $('parts').hidden=!q.length
 $('download').hidden=!q.length
 rows.forEach(({row,note,heart,story,bar,notice},i)=>{
  const t=tracks[i], liked=saved.get(t.id)===versions[i]
  bar.hidden=only
  note.querySelector('.guide').hidden=note.querySelector('.chapters').hidden=!!versions[i]
  row.querySelector('time').textContent=clock(Math.round(length(i)))
  row.querySelector('small').textContent=only?label(versions[i])+' · '+t.ch:t.ch
  Array.from(bar.children).forEach((btn,v)=>{
   btn.setAttribute('aria-pressed',versions[i]===v)
   btn.classList.toggle('chosen',saved.get(t.id)===v)
   btn.setAttribute('aria-label',btn.title+(saved.get(t.id)===v?' · 已收藏':''))
  })
  row.hidden=!q.includes(i)
  notice.textContent=notices[t.id+'-v'+versions[i]]||''
  notice.hidden=row.hidden||!notice.textContent
  note.hidden=row.hidden||story.getAttribute('aria-expanded')!=='true'
  heart.setAttribute('aria-pressed',liked)
  heart.title=(liked?'取消收藏':'收藏')+'《'+t.title+'》'+label(versions[i])
  heart.setAttribute('aria-label',heart.title)
 })
 if(!q.length){
  stop()
  $('title').textContent='暂无收藏'
  $('chapter').textContent='请选择歌曲'
  $('elapsed').textContent=$('duration').textContent='0:00'
  $('progress').value=0
  $('hint').textContent=''
 }else if(currentPath!==url(index)||!q.includes(index)||$('title').textContent==='暂无收藏')select(q.includes(index)?index:q[0],!a.paused||loading)
 sync()
}
let currentPath
window.addEventListener('storage',e=>{if(e.key===key||e.key===null){readSaved();refresh()}})
$('library').onclick=()=>{only=false;refresh()}
$('saved').onclick=()=>{only=true;tracks.forEach(({id},i)=>{if(saved.has(id))versions[i]=saved.get(id)});refresh()}
function partButton(i,p,full){
 const b=document.createElement('button')
 b.textContent=full?clock(p.at)+'　'+p.name+' · '+p.action:p.name
 b.title=clock(p.at)+' '+p.action
 b.onclick=()=>seek(i,p.at,true)
 return b
}
function highlight(){
 if(!queue().length)return
 if(versions[index]){
  $('chapter').textContent=tracks[index].ch
  return
 }
 const parts=tracks[index].parts
 const j=parts.reduce((best,p,k)=>p.at<=a.currentTime?k:best,0)
 Array.from($('parts').children).forEach((b,k)=>b.classList.toggle('on',j===k))
 $('chapter').textContent=parts[j].name+' · '+parts[j].action
}
tracks.forEach((t,i)=>{
 const row=document.createElement('div');row.className='row'
 row.innerHTML='<button class="pick"><span></span><b>'+t.title+'<small>'+t.ch+'</small></b></button><time>'+clock(Math.round(length(i)))+'</time><button class="heart"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 21 3.8 13C-3 5.6 6.8-.9 12 6.2 17.2-.9 27 5.6 20.2 13Z"/></svg></button><button class="story" title="情节解说（含剧透）" aria-expanded="false">'+icon('book')+'</button>'
 const note=document.createElement('div');note.hidden=true;note.className='note'
 note.innerHTML='<p>'+t.plot+'</p><span class="guide">原版 · '+t.note+'</span>'
 const box=document.createElement('div');box.className='chapters'
 t.parts.forEach(p=>box.append(partButton(i,p,true)))
 note.append(box)
 const bar=document.createElement('div')
 bar.className='mix'
 for(let v=0;v<=5;v++){
  const btn=document.createElement('button')
  btn.textContent=label(v)
  btn.classList.toggle('preferred',mixes[t.id].pick===v)
  btn.title=t.title+' · '+label(v)+(v===mixes[t.id].pick?' · 试听推荐':'')
  btn.setAttribute('aria-label',btn.title)
  btn.onclick=()=>{
   if(index===i&&versions[i]===v)return toggle()
   versions[i]=v
   select(i,true)
   refresh()
  }
  bar.append(btn)
 }
 const heart=row.querySelector('.heart'),story=row.lastChild
 heart.onclick=()=>{
  if(saved.get(t.id)===versions[i])saved.delete(t.id)
  else saved.set(t.id,versions[i])
  try{localStorage.setItem(key,JSON.stringify(Object.fromEntries(saved)))}catch{storageError()}
  refresh()
 }
 row.firstChild.onclick=()=>index===i?toggle():select(i,true)
 story.onclick=()=>{note.hidden=!note.hidden;story.setAttribute('aria-expanded',!note.hidden)}
 const notice=document.createElement('small')
 notice.className='mixNote'
 rows.push({row,note,heart,story,bar,notice})
 $('list').append(row,bar,notice,note)
})
function sync(){
 const active=loading||!a.paused,btn=active?'pause':'play'
 $('toggle').innerHTML=icon(btn);$('toggle').title=loading?'取消加载':active?'暂停':'播放'
 $('all').innerHTML=icon(btn)+(active?'暂停播放':only?'播放收藏':'播放全部')
 rows.forEach(({row},i)=>{
  row.classList.toggle('active',i===index)
  row.querySelector('span').innerHTML=i===index?icon(btn):String(i+1).padStart(2,'0')
 })
}
function stop(){
 request++;controller?.abort();loading=false
 a.pause();a.removeAttribute('src');a.load()
 if(objectURL)URL.revokeObjectURL(objectURL)
 objectURL=null
}
function select(i,start){
 stop();index=i;currentPath=url(i)
 const t=tracks[i]
 $('error').textContent=''
 $('title').textContent=t.title+' · '+label(versions[i]);$('chapter').textContent=t.ch
 $('duration').textContent=clock(Math.round(length(i)));$('elapsed').textContent='0:00';$('progress').value=0
 $('download').href=url(i);$('download').download=t.title+'_'+label(versions[i])+'.mp3'
 $('parts').replaceChildren(...(versions[i]?[]:t.parts).map(p=>partButton(i,p,false)))
 $('hint').textContent=versions[i]?'点击版本切换试听':'点段落可跳转试听'
 highlight();sync();if(start)seek(i,0,true)
}
async function source(path,signal){
 if(location.protocol==='file:')return [null,'本地文件']
 if(memory.has(path))return [memory.get(path),'正在使用缓存']
 let cache,blob
 try{
  cache=await caches.open(cacheName)
  const hit=await cache.match(path)
  if(hit)blob=await hit.blob()
 }catch{}
 if(blob?.size)return [blob,'正在使用缓存']
 const r=await fetch(path,{signal})
 if(r.status!==200||r.headers.get('content-type')?.includes('text/html'))throw Error()
 blob=await r.blob()
 if(!blob.size)throw Error()
 if(memory.size>=6)memory.delete(memory.keys().next().value)
 memory.set(path,blob)
 if(cache){
  try{
   await cache.put(path,new Response(blob,{headers:{'Content-Type':'audio/mpeg'}}))
   memory.delete(path)
   return [blob,'已缓存到本机']
  }catch{}
 }
 return [blob,'已缓存到当前页面']
}
async function seek(i,seconds,resume){
 if(i!==index)select(i,false)
 const id=++request
 controller?.abort()
 controller=new AbortController()
 $('error').textContent=''
 try{
  if(!a.hasAttribute('src')||a.error){
   loading=true;sync();$('hint').textContent='正在加载…'
   const [blob,label]=await source(url(i),controller.signal)
   if(id!==request)return
   if(objectURL)URL.revokeObjectURL(objectURL)
   objectURL=blob?URL.createObjectURL(blob):null
   a.src=objectURL||url(i)
   $('hint').textContent=label
  }
  loading=false
  a.currentTime=seconds
  if(resume)await a.play()
 }catch(e){
  if(id===request&&e.name!=='AbortError'){
   $('hint').textContent='点播放重试'
   $('error').textContent='播放未启动，请重试或下载当前 MP3。'
  }
 }finally{if(id===request){loading=false;sync()}}
}
function toggle(){
 if(!queue().length)return
 if(loading){stop();$('hint').textContent='已取消加载';sync()}
 else if(a.paused)seek(index,a.ended?0:a.currentTime,true)
 else a.pause()
}
a.onplay=a.onpause=sync
function move(step,auto=false){
 const q=queue()
 if(!q.length)return
 const j=q.indexOf(index)+step
 select(q[(j+q.length)%q.length],!auto||j<q.length)
}
a.onended=()=>move(1,true)
a.ontimeupdate=()=>{
 if(!queue().length)return
 highlight();$('elapsed').textContent=clock(a.currentTime)
 $('progress').value=1000*a.currentTime/length(index)
}
$('progress').onchange=e=>seek(index,e.target.value*length(index)/1000,!a.paused||loading)
$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);$('toggle').onclick=toggle
$('all').onclick=()=>{if(!a.paused||loading)toggle();else {a.loop=false;mode();select(queue()[0],true)}}
function mode(){$('mode').innerHTML=icon(a.loop?'loop':'mode');$('mode').classList.toggle('on',a.loop);$('mode').title=a.loop?'单曲循环，点击改为顺序播放':'顺序播放，点击单曲循环'}
$('mode').onclick=()=>{a.loop=!a.loop;mode()}
$('volume').oninput=e=>{a.volume=+e.target.value;a.muted=false}
$('mute').onclick=()=>{if(!a.volume){a.volume=1;a.muted=false}else a.muted=!a.muted}
a.onvolumechange=()=>{$('mute').innerHTML=icon(a.muted||!a.volume?'silent':'sound');$('mute').title=a.muted||!a.volume?'取消静音':'静音';$('volume').value=a.muted?0:a.volume}
for(let n of ['prev','next'])$(n).innerHTML=icon(n)
$('download').innerHTML=icon('down');a.onvolumechange();mode();refresh();select(0,false)
document.onkeydown=e=>{if(e.code==='Space'&&e.target===document.body){e.preventDefault();toggle()}}
