"""Render continuous stereo masters. Run after arrange.py with ACE Python."""
from pathlib import Path
import json, subprocess as sp
import numpy as np
import soundfile as sf
from scipy.signal import iirpeak,lfilter
from scipy.interpolate import PchipInterpolator
P=Path(__file__).resolve().parents[1]
web=P.parent/'十二场试听站/dist'
base=P.parent/'崖边戍卒_十二场'
out=P/'主题版'
out.mkdir(exist_ok=True)
tracks=json.loads((web/'tracks.js').read_text('utf8').split('=',1)[1])
# Phrase entries, seconds held, presence lift, dramatic level anchors in dB
score=[
(15.04,21.95,3.58,2.1,'0/-2 12/0 19/-2 26/0 35/1 41/-3','拨弦先落下，再绕回来。第二次穿过绳孔，手比人先认出了旧物。'),
(26.94,47.74,4.42,2.6,'0/-1 16/0 25/1 35/2 42/2 48/0 56/-1','短音催车赶路，长音拖住车轮。雨最紧时才腾出喊停的空当。'),
(12.93,38.98,3.84,1.7,'0/-3 15/-1 27/-2 41/1 48/0 54/-2','吉他往下走两步，又挑回高处。窗边的人先辨灯，再看它举高。'),
(22.72,64.58,4.67,1.4,'0/-2 14/-1 27/0 46/1 58/-1 68/0 74/-2','听那句绕回来才往上走的旋律。分毡、分水，陈渡听完就去顶门。'),
(19.46,29.06,3.2,2.8,'0/1 12/0 22/0 27/-2 33/-3 42/-1','高音一次次挑起来，下面的声响却渐远。灯还在，路一直空着。'),
(5.06,68.93,5.25,1.5,'0/2 10/1 25/0 39/-2 51/1 62/-3 73/-2 81/-4','开头那句拖住再往上挪的呼喊，抱住她时又响起来。这次他在等她转眼。'),
(51.33,83.65,4.03,1.2,'0/-2 32/-1 55/0 71/-1 81/-2 89/1 104/0','木管连着往上迈，像有人把名字多叫了一声。乔木走出两步才肯回头。'),
(24.64,36.61,2.82,1.6,'0/-2 13/0 22/-2 28/-1 34/-3 42/1 54/2 64/0','跟住短短的跳音。第一下混在船抖里，再一下才让两个人往舱口挪。'),
(1.6,40.51,4.54,2.4,'0/0 16/1 30/-1 39/-3 46/-2 52/-3 63/-1','开头的碎音落回低处。终判之后，陈渡想问的只剩她怎么知道。'),
(19.07,67.2,4.86,1.6,'0/1 17/0 34/1 49/1 58/-1 66/-2 74/-1','低处停一停，才往上问。争完谁露了脚，父亲还惦记她冷不冷。'),
(14.08,50.3,3.14,1.0,'0/-1 15/0 26/-1 44/1 56/2 69/1 77/-2','短音向上顶，落下后又接住。两班人接上了，最后还得把追兵喊回来。'),
(23.68,31.36,4.22,.4,'0/1 14/0 25/1 31/-1 37/-3 44/-4 55/-2','听那句来回摆动的音型。湿鞋还惹人笑，问到今晚住哪儿，笑意便退了。'),
(6.59,98.43,4.99,2.0,'0/1 16/0 37/1 56/-2 75/0 91/-2 103/-1','开头拉长的音到临近结尾才回来。盐场停住了，屋里那句话还悬着。'),
(2.75,52.16,3.65,1.2,'0/-2 12/-1 28/0 39/-1 49/0 57/2 65/1','短促的高音落下来，回头又喊出去。确认长廊里的人过去了，才轮到下一船。'),
(24.26,47.81,4.1,1.3,'0/0 14/-1 27/0 35/-3 44/-2 53/-1 68/-3 80/-1','低音绕着几个音打转。时辰写得下，那只碗却不知道要抬多高。'),
(43.65,52.54,5.57,2.0,'0/-2 19/-1 34/-2 46/0 57/1 70/-2 84/0 94/-1','旋律上去又折下来，像是想起一句旧玩笑。屋里只剩一个人，门外还有人等她。')]
def band(x,hz,q,db):
 b,a=iirpeak(hz,q,fs=48000)
 x+=lfilter(b,a,x,axis=0)*(10**(db/20)-1)
meta=[]
for n,(t,(a,b,w,lift,shape,note)) in enumerate(zip(tracks,score),1):
 k=t['id']
 src=next((P.parents[1]/'小说配乐/第一卷/第一卷配乐精选').glob(k[1:]+'_*.flac')) if k.startswith('V') else next((P if k=='BGM03' else base).glob(k+'*/BGM/*.flac'))
 x,s=sf.read(src,dtype='float32')
 assert s==48000 and x.shape[1]==2
 length=len(x)/s
 # Broad gentle corrections; keep the original phase relationship between channels.
 band(x,335,.86,-.52*lift)
 band(x,2950,.77,lift)
 anchors=np.array([z.split('/') for z in shape.split()],float)
 env=PchipInterpolator(*anchors.T)
 for i in range(0,len(x),s*5):
  u=x[i:i+s*5]
  sec=(np.arange(len(u))+i)/s
  db=env(np.minimum(sec,anchors[-1,0]))
  for start in (a,b):
   db+=1.15*np.sin(np.pi*np.clip((sec-start+1)/(w+2),0,1))**2
  u*=10**(db[:,None]/20)
 # Bring stable melodic partials forward only inside the two phrases.
 from scipy.signal import stft,istft
 from scipy.ndimage import gaussian_filter
 for start in (a,b):
  u=x[int((start-1)*s):int((start+w+1)*s)]
  f,tm,h=stft(u.T,s,nperseg=4096,noverlap=3584)
  mag=gaussian_filter(abs(h.mean(0)),(.8,5))
  mask=np.clip((mag/(gaussian_filter(mag,(6,2))+1e-7)-1)/2,0,1)
  mask*=np.interp(f,[0,170,260,1300,2400],[0,0,1,1,0])[:,None]
  mask*=np.minimum(1,np.minimum(tm,tm[-1]-tm)/.85)
  u+=.24*istft(h*mask,s,nperseg=4096,noverlap=3584)[1].T[:len(u)]
 # Two sparse pedal-point cues need a pitched reply. Soft struck string / glass.
 if n in (6,13):
  phrases = ([(a,[64,67,64,59],[0,.76,1.15,2.28],.043),
              (39.2,[64,67,64],[0,.75,1.13],.052),
              (b,[64,67,64,59],[0,.76,1.15,2.65],.036)] if n==6 else
             [(a,[67,74,76,74],[0,1.03,1.53,3.04],.039),
              (38.4,[67,74,76],[0,1,1.5],.048),
              (b,[67,74,76,74],[0,1.03,1.53,3.58],.043)])
  for at,notes,times,level in phrases:
   for j,(pitch,delay) in enumerate(zip(notes,times)):
    start=round((at+delay)*s)
    sec=np.arange(3*s)/s
    phase=2*np.pi*440*2**((pitch-69)/12)*sec
    ring=np.sin(phase)+.28*np.sin(phase*2.001)*np.exp(-3*sec)+.13*np.sin(phase*(3.005 if n==6 else 4.012))*np.exp(-5*sec)
    ring*=level*[1,.8,.9,.71][j]*(1-np.exp(-150*sec))*np.exp(-(2.8 if n==6 else 1.8)*sec)*np.clip((3-sec)*5,0,1)
    x[start:start+len(sec)]+=ring[:,None]
 x[:960]*=np.linspace(0,1,960)[:,None]
 x[-s:]*=np.cos(np.linspace(0,np.pi/2,s))[:,None]**2
 rms=np.sqrt(np.mean(x*x))
 x*=min(.81/np.max(abs(x)),.112/rms)
 dest=out/f"{n:02}_{t['title']}.flac"
 sf.write(dest,x,s,subtype='PCM_24')
 mp=web/(k+'-theme.mp3')
 sp.run(['ffmpeg','-v','error','-y','-i',str(dest),'-metadata','title='+t['title']+'（主题版）','-b:a','256k',str(mp)],check=True)
 decoded,sr=sf.read(mp,dtype='float32')
 assert sr==s and decoded.shape==x.shape and np.max(abs(decoded))<.95
 meta.append(dict(id=k,time=length,note=note,parts=[dict(at=0,name='起句',action=t['parts'][0]['action']),dict(at=a,name='主题',action=t['parts'][1 if a<18 else 2]['action']),dict(at=b,name='呼应',action=t['parts'][5]['action']),dict(at=round(max(b+w,length-7),2),name='尾声',action=t['parts'][-1]['action'])]))
 print(n,round(length,2),round(20*np.log10(np.max(abs(decoded))),2),flush=True)
(web/'themes.js').write_text('const themes='+json.dumps(meta,ensure_ascii=False,indent=2),'utf8')
