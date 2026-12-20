"""Run with ACE runtime Python and ffmpeg on PATH. Section times are source seconds."""
from pathlib import Path
import subprocess as sp, json,shutil,sys
import soundfile as sf,numpy as np
from scipy.signal import sosfilt,butter
P=Path(__file__).resolve().parents[1]
orig=P.parent/'崖边戍卒_十二场'
v=P.parents[1]/'小说配乐/第一卷'
web=P.parent/'十二场试听站/dist'
out=P/'FLAC';out.mkdir(exist_ok=True)
read=lambda f: f.read_text(encoding='utf-8-sig')
items={t['id']:t for t in json.loads(read(web/'tracks.js').split('=',1)[1])}
tracks=[];sections=['序曲','主题','桥段','高潮','间奏','高潮再现','尾声']
lines=['# 谁来接班 · 全书十六曲长版','每首按序曲、主题、桥段、高潮、间奏、高潮再现、尾声编排。段落时间从单曲开头算起。四首第一卷补曲从精选 FLAC 母带剪辑，原版 MP3 与作者附件逐字节一致。《头一声》用 ACE 重新生成木管素材后编排。其余十一首沿用首版录音。','两个高潮保留相同核心乐句。间奏回到较轻的动机，再现使用更宽的声像和单独的力度走向。没有改变源音高或速度。分段谱每行七对源秒数，end 代表原录音结尾。可编辑后用 ACE 环境运行 scripts/arrange.py 重新渲染，须安装 FFmpeg。重新渲染会覆盖长版和网站曲目数据。REAPER 内是各曲立体声成品和定位标记，分段剪辑源在分段谱。','[打开试听站](../十二场试听站/dist/index.html) · [长版列表](全书长版.m3u8) · [原版列表](全书原版.m3u8) · [REAPER](谁来接班长版.rpp)']
pl=['#EXTM3U'];pl0=['#EXTM3U'];rpp=['<REAPER_PROJECT 0.1 "7.0" 0','  SAMPLERATE 48000 0 0','  TIMEMODE 1 5 -1 30 0 0 -1'];pos=0;tr=[]
for n,line in enumerate(read(P/'分段谱.txt').splitlines(),1):
 k,pairs,story,*more=line.split('|')
 if more:
  ch,plot,note=more
  src=next((v/'第一卷配乐精选').glob(k[1:]+'_*.flac'))
  mp=web/(k+'.mp3')
  if not mp.exists():shutil.copyfile(v/'第一卷配乐精选_MP3'/(src.stem+'.mp3'),mp)
  t=dict(id=k,ch=ch,title=src.stem.split('_')[-1],time=sf.info(src).duration,plot=plot,note=note)
 else:
  t=items[k];src=next((P if k=='BGM03' else orig).glob(k+'*/BGM/*.flac'))
 title=t['title'];s=48000;end=sf.info(src).frames
 parts=[[round(float(a)*s),end if b=='end' else round(float(b)*s)] for a,b in [x.split('-') for x in pairs.split()]]
 assert len(parts)==len(story.split())==7 and all(0<=a<b<=end for a,b in parts)
 cue=[];length=0
 for i,((a,b),act) in enumerate(zip(parts,story.split())):
  cue.append(dict(at=round(length/s,3),name=sections[i],action=act))
  length+=b-a
 dest=out/f'{n:02}_{title}.flac'
 if len(sys.argv)==1 or k in sys.argv[1:]:
  x,rate=sf.read(src,dtype='float32');assert rate==s and x.shape[1]==2
  y=np.empty((length,2),dtype='float32')
  at=0
  for i,(a,b) in enumerate(parts):
   y[at:at+b-a]=x[a:b]
   if k=='V06' and i==4:
    # Let the last harp pluck ring through the rest before the next pickup.
    prev=parts[i-1][1]
    size=min(round(2.28*s),end-prev,b-a)
    elapsed=np.arange(size)[:,None]/s
    ramp=lambda u: .5-.5*np.cos(np.pi*np.clip(u,0,1))
    y[at:at+size]=x[prev:prev+size]*(1-ramp((elapsed-.38)/1.90))+x[a:a+size]*ramp((elapsed-.28)/.96)
   elif i and a!=parts[i-1][1]:
    # Crossfade around the boundary, keeping downbeat positions intact.
    prev=parts[i-1][1]
    w=int((.18 if k in ['V11','V18','BGM06','BGM05','BGM11','BGM12'] else .075)*s)
    pre=min(a,w);post=min(end-prev,w)
    phase=np.linspace(0,np.pi/2,pre+post)[:,None]
    y[at-pre:at+post]=x[prev-pre:prev+post]*np.cos(phase)**2+x[a-pre:a+post]*np.sin(phase)**2
   at+=b-a
  quiet=k in ['BGM05','BGM06','BGM11','BGM12','V18','BGM08']
  gain=[-6,-2,-4,-.5,-6,.5,-3] if quiet else [-5,-2,-3,0,-5,1,-2]
  width=[.66,.86,.72,.94,.6,1.13,.8]
  cut=[.27,.06,.23,0,.42,0,.14]
  points=[];values=[]
  for i,(a,b) in enumerate(parts):
   st=cue[i]['at'];dur=(b-a)/s
   points.extend([st+min(1,dur*.15),st+dur-min(1,dur*.15)])
   values.extend([(gain[i]-(1.6 if i in [0,2,5] else 0),width[i],cut[i]),(gain[i]+(1.8 if i==2 else -2 if i==6 else 0),width[i],cut[i])])
  if k=='V06':
   # Hold the original stereo image and tone through the decay.
   points.insert(7,cue[4]['at']+.17)
   values.insert(7,values[6])
  for start in range(0,length,s*8):
   u=y[start:start+s*8];time=(np.arange(len(u))+start)/s
   db,wd,ct=[np.interp(time,points,z).astype('float32')[:,None] for z in zip(*values)]
   back=min(start,4096)
   low=sosfilt(butter(2,2100,fs=s,output='sos'),y[start-back:start+len(u)],axis=0)[back:]
   u+=ct*(low-u);u+=(wd-1)*(u-u.mean(1,keepdims=True));u*=10**(db/20)
  y[:960]*=np.linspace(0,1,960)[:,None]
  tail=int(s*min((parts[-1][1]-parts[-1][0])/s*.8,5 if quiet else 2.4))
  y[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None]**2
  y*=.86/np.max(abs(y))
  tmp=dest.with_suffix('.render.flac')
  sf.write(tmp,y,s,subtype='PCM_24')
  tmp.replace(dest)
  sp.run(['ffmpeg','-loglevel','error','-y','-i',str(dest),'-metadata','title='+title+'（长版）','-metadata','album=崖边戍卒 · 谁来接班','-metadata',f'track={n}/16','-b:a','192k',str(web/(k+'-long.mp3'))],check=True)
  del x,y,u
 assert sf.info(dest).frames==length
 t.update(longTime=round(length/s,3),parts=cue);tracks.append(t)
 path=dest.relative_to(P).as_posix()
 pl.append(path);pl0.append('../十二场试听站/dist/'+k+'.mp3')
 def fmt(z):return '%02d:%02d'%(z//60,z%60)
 lines.extend([f"## {n:02} [{title}]({path}) · {fmt(length/s)}",t['ch']+'　'+t['plot'],t['note'],' | '.join(fmt(z['at'])+' '+z['name']+' · '+z['action'] for z in cue)])
 for j,z in enumerate(cue):rpp.append(f'  MARKER {(n-1)*7+j+1} {pos+z["at"]:.4f} "{title} · {z["name"]} · {z["action"]}" 0 0 1 B')
 tr.append(f'  <TRACK\n    NAME "{title}"\n    <ITEM\n      POSITION {pos:.6f}\n      LENGTH {length/s:.6f}\n      LOOP 0\n      NAME "{title}"\n      <SOURCE FLAC\n        FILE "{path}"\n      >\n    >\n  >')
 pos+=length/s+2
 print(n,k,title,length/s,flush=True)
(P/'全书长版.m3u8').write_text('\n'.join(pl)+'\n',encoding='utf8')
(P/'全书原版.m3u8').write_text('\n'.join(pl0)+'\n',encoding='utf8')
(P/'谁来接班长版.rpp').write_text('\n'.join(rpp+tr+['>','']),encoding='utf8')
(P/'README.md').write_text('\n\n'.join(lines)+'\n',encoding='utf8')
(web/'tracks.js').write_text('const tracks='+json.dumps(tracks,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
