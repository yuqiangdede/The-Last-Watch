const $=id=>document.getElementById(id), a=document.querySelector('audio')
const paths={play:'M6 3L21 12 6 21Z',pause:'M5 4h5v16H5zm9 0h5v16h-5z',prev:'M4 4h3v16H4zm16 0L7 12l13 8z',next:'M17 4h3v16h-3zM4 4l13 8-13 8z',book:'M2 5Q7 3 12 6Q17 3 22 5V20Q17 18 12 21Q7 18 2 20ZM12 6V21',mode:'M3 6H21M3 12H14M3 18H14M18 11L22 15L18 19Z',loop:'M19 7H6Q2 7 2 12M16 4l3 3-3 3M5 17h13q4 0 4-5M8 14l-3 3 3 3M11 10l1-1v5',sound:'M2 9H6L11 5V19L6 15H2ZM15 9Q18 12 15 15M18 5Q25 12 18 19',silent:'M2 9H6L11 5V19L6 15H2ZM15 9L21 15M21 9L15 15',down:'M12 3V15M7 10L12 15L17 10M3 16V21H21V16'}
const icon=n=>'<svg aria-hidden="true" viewBox="0 0 24 24"><path '+(['play','pause','prev','next'].includes(n)?'':'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"')+' d="'+paths[n]+'"/></svg>'
const clock=x=>Math.floor(x/60)+':'+String(Math.floor(x%60)).padStart(2,'0')
let index=0,long=true,theme=new URLSearchParams(location.search).get('version')!=='long'
const lengthOf=t=>theme?t.theme.time:long?t.longTime:t.time
tracks.forEach((t,i)=>{t.theme=themes[i];t.legacy=t.parts})
function updateVersion(){
 for(let id of ['theme','extended','original'])$(id).setAttribute('aria-pressed',id===(theme?'theme':long?'extended':'original'))
 document.querySelectorAll('.note').forEach((note,i)=>{
  const t=tracks[i];t.parts=theme?t.theme.parts:t.legacy
  note.querySelector('.guide').textContent=theme?t.theme.note:t.note
  note.querySelector('.chapters').replaceChildren(...t.parts.map(p=>partButton(i,p,true)))
 })
 $('hint').textContent=theme?'点主题、呼应，对照听旋律':long?'长版 · 点段落可跳转试听':'含第一卷原始录音'
 $('total').textContent=tracks.length+' 首 · '+clock(Math.round(tracks.reduce((sum,t)=>sum+lengthOf(t),0)))
 document.querySelectorAll('.row time').forEach((el,i)=>el.textContent=clock(Math.round(lengthOf(tracks[i]))))
 document.querySelectorAll('.chapters').forEach(el=>el.hidden=!long)
}
function changeVersion(v,isTheme=false){if(long===v&&theme===isTheme)return;theme=isTheme;const resume=!a.paused;long=v;updateVersion();select(index,resume)}
$('original').onclick=()=>changeVersion(false)
$('theme').onclick=()=>changeVersion(true,true)
$('extended').onclick=()=>changeVersion(true)
let objectURL, fetchTrack, requestId=0
async function seek(seconds,resume){
 const id=++requestId
 const url=$('download').href
 try{
  if(location.protocol!=='file:'&&!objectURL&&seconds>0&&(!a.seekable.length||a.seekable.end(a.seekable.length-1)<seconds)){
   a.pause()
   fetchTrack??=fetch(url).then(r=>{if(!r.ok)throw Error();return r.blob()})
   const blob=await fetchTrack
   if(id!==requestId)return
   objectURL=URL.createObjectURL(blob)
   a.src=objectURL
  }
  if(a.readyState<1){
   a.preload='auto'
   await new Promise(resolve=>a.addEventListener('loadedmetadata',resolve,{once:true}))
  }
  if(id!==requestId)return
  a.currentTime=seconds
  if(resume)play()
 }catch{
  if(id===requestId){fetchTrack=null;$('error').textContent='跳转失败，请重试。'}
 }
}
function jump(i,p){
 if(i!==index)select(i,false)
 seek(p.at,true)
}
function partButton(i,p,full){
 let b=document.createElement('button')
 b.textContent=full?clock(p.at)+'　'+p.name+' · '+p.action:p.name
 b.title=clock(p.at)+' '+p.action;b.onclick=()=>jump(i,p)
 return b
}
function highlight(){
 let t=tracks[index]
 let j=t.parts.reduce((best,p,k)=>p.at<=a.currentTime?k:best,0)
 Array.from($('parts').children).forEach((b,k)=>b.classList.toggle('on',j===k))
 $('chapter').textContent=long?t.parts[j].name+' · '+t.parts[j].action:t.ch
}
tracks.forEach((t,i)=>{
 let row=document.createElement('div');row.className='row'
 row.innerHTML='<button class="pick"><span></span><b>'+t.title+'<small>'+t.ch+'</small></b></button><time>'+clock(Math.round(lengthOf(t)))+'</time><button class="story" title="情节解说（含剧透）" aria-expanded="false">'+icon('book')+'</button>'
 let note=document.createElement('div');note.hidden=true;note.className='note';note.innerHTML='<p>'+t.plot+'</p><span class="guide"></span>'
 let box=document.createElement('div');box.className='chapters'
 t.parts.forEach(p=>box.append(partButton(i,p,true)));note.append(box)
 row.firstChild.onclick=()=>index===i?toggle():select(i,true)
 row.lastChild.onclick=()=>{note.hidden=!note.hidden;row.lastChild.setAttribute('aria-expanded',!note.hidden)}
 $('list').append(row,note)
})
function sync(){
 let btn=a.paused?'play':'pause'
 $('toggle').innerHTML=icon(btn);$('toggle').title=a.paused?'播放':'暂停'
 $('all').innerHTML=icon(btn)+(a.paused?'播放全部':'暂停播放')
 document.querySelectorAll('.row').forEach((r,i)=>{r.classList.toggle('active',i===index);r.querySelector('span').innerHTML=i===index?icon(btn):String(i+1).padStart(2,'0')})
}
function select(i,start){
 requestId++;fetchTrack=null
 if(objectURL){URL.revokeObjectURL(objectURL);objectURL=null}
 index=(i+tracks.length)%tracks.length
 let t=tracks[index];$('error').textContent='';a.src=t.id+(theme?'-theme':long?'-long':'')+'.mp3'+(long&&!theme?'?v=6':'');$('title').textContent=t.title;$('chapter').textContent=t.ch
 $('duration').textContent=clock(Math.round(lengthOf(t)));$('elapsed').textContent='0:00';$('progress').value=0
 $('download').href=a.src;$('download').download=t.title+(theme?'_主题版':long?'_长版':'_原版')+'.mp3';$('parts').replaceChildren();if(long)t.parts.forEach(p=>$('parts').append(partButton(index,p,false)));highlight();sync();if(start)play()
}
async function play(){try{await a.play()}catch(e){if(e.name!=='AbortError')$('error').textContent='播放未启动，请重新点播放或下载 MP3。'}}
function toggle(){if(a.paused)play();else a.pause()}
a.onplay=a.onpause=sync
a.onended=()=>{if(index<tracks.length-1)select(index+1,true);else select(0,false)}
a.ontimeupdate=()=>{highlight();$('elapsed').textContent=clock(a.currentTime);$('progress').value=1000*a.currentTime/(a.duration||lengthOf(tracks[index]))}
$('progress').onchange=e=>seek(e.target.value*(a.duration||lengthOf(tracks[index]))/1000,!a.paused)
$('prev').onclick=()=>select(index-1,true);$('next').onclick=()=>select(index+1,true);$('toggle').onclick=toggle
$('all').onclick=()=>{if(!a.paused)a.pause();else {a.loop=false;mode();select(0,true)}}
function mode(){$('mode').innerHTML=icon(a.loop?'loop':'mode');$('mode').classList.toggle('on',a.loop);$('mode').title=a.loop?'单曲循环，点击改为顺序播放':'顺序播放，点击单曲循环'}
$('mode').onclick=()=>{a.loop=!a.loop;mode()}
$('volume').oninput=e=>{a.volume=+e.target.value;a.muted=false}
$('mute').onclick=()=>{if(!a.volume){a.volume=1;a.muted=false}else a.muted=!a.muted}
a.onvolumechange=()=>{$('mute').innerHTML=icon(a.muted||!a.volume?'silent':'sound');$('mute').title=a.muted||!a.volume?'取消静音':'静音';$('volume').value=a.muted?0:a.volume}
for(let n of ['prev','next'])$(n).innerHTML=icon(n)
$('download').innerHTML=icon('down');a.onvolumechange();mode();updateVersion();select(0,false)
document.onkeydown=e=>{if(e.code==='Space'&&e.target===document.body){e.preventDefault();toggle()}}
