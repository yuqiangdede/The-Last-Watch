"""Run with ACE Python, FFmpeg on PATH. Render rounds 1..5 from unchanged long FLACs."""
from pathlib import Path
import subprocess as sp,json,sys
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfiltfilt
from concurrent.futures import ThreadPoolExecutor
root=Path(__file__).resolve().parents[1]
web=root.parent/'十二场试听站/dist'
tracks=json.loads((web/'tracks.js').read_text('utf8').split('=',1)[1])
tmp=root.parents[2]/'scratch/ostqcwork'
src=sorted((root/'FLAC').glob('*.flac'))
sr=48000
# Seconds, duration, bass / mid / high phrase dynamics in dB, attack, release.
arcs=[
[(20,7,-2,-3,-4,1,4),(42,9,0,-2,-3,1,4),(72,15,-1,-2,-5,2,6),(86,8,-5,-1,-1,4,1)],
[(25,7,-3,-4,-5,1,5),(45,15,1,0,0,4,3),(81,7,-10,-3,-1,1,4),(88,15,-1,-4,-7,4,6)],
[(39,22,-1,-3,-5,3,7),(78,18,0,1,1,6,5)],
[(54,13,0,-1,-2,3,5),(96,9,0,-2,-5,2,3),(105,11,-4,0,-1,3,4),(115,9,0,-2,-4,3,3)],
[(38,9,-2,0,0,2,3),(65,8,-6,-10,-13,1.5,3),(72,10,-10,-4,-1,2,3)],
[(0,21,1,1,0,1,6),(51,4,-7,-5,-6,.6,2),(84,15,-3,-1,-4,3,3),(99,15,-11,-6,-9,1,6),(113,23,-7,-2,-5,4,6)],
[(62,14,0,-5,-7,2,5),(90,10,0,1,1,3,3)],
[(22,16,0,-3,-4,4,4),(38,13,0,-8,-9,1,5),(50,20,-1,-4,-4,4,4),(90,8,-8,-4,-2,1,3),(98,22,0,-4,-6,4,5)],
[(35,11,-3,-8,-9,1,5),(77,9,-8,-10,-12,1.5,4),(85,21,-2,-4,-5,5,6),(107,12,-1,-5,-7,3,1)],
[(92,12,-1,-6,-9,1,5),(103,17,-1,-3,-4,3,6)],
[(38,17,-3,-1,-2,2,7),(63,21,-4,-2,-2,3,8),(117,22,1,0,0,5,6),(153,12,-1,-3,-4,4,4)],
[(49,19,-4,-1,-2,4,5),(72,12,-1,-2,-4,3,3),(84,18,-1,-6,-9,1,7),(101,15,-2,-4,-6,4,5)],
[(45,18,-6,0,-2,2,6),(89,7,-9,-4,-1,1,3)],
[(81,12,0,-4,-6,2,3),(93,10,-5,-1,0,2,3),(102,14,0,-3,-4,3,6)],
[(39,12,-7,-6,-9,1,6),(51,13,-4,-2,-5,4,5),(74,16,-10,-7,-9,1,6),(89,23,-4,-2,-5,4,6)],
[(72,12,-6,-1,-2,2,4),(84,11,-1,-3,-6,3,3),(95,16,-5,-1,-1,4,5),(125,10,-3,-2,-2,1,5),(135,27,-2,0,-2,6,7)]]
def shape(x,a,d,lo,mid,hi,attack,release):
 u=x[round(a*sr):round((a+d)*sr)]
 t=np.arange(len(u),dtype='float32')/sr
 w=np.sin(np.pi*.5*np.minimum(1,np.minimum(t/attack,(d-t)/release)))[:,None]**2
 def low(f):return sosfiltfilt(butter(2,f,fs=sr,output='sos').astype('f'),u,axis=0)
 b=low(235);h=u-low(1050)
 u+=w*((10**(mid/20)-1)*u+(10**(lo/20)-10**(mid/20))*b+(10**(hi/20)-10**(mid/20))*h)

# Pitched answers relative to reprise. Pitches follow the long recording.
# delay, MIDI note, decay time, amplitude. A negative delay anticipates the reprise.
answers={
 1:[(.66,59,1.2,.045),(1.62,66,1.4,.031)],
 2:[(.15,46,.36,.068),(1.13,43,.38,.05),(2.15,50,.62,.046)],
 3:[(.12,66,1.3,.05),(1.1,74,2.25,.066),(3.2,69,1.7,.04)],
 4:[(.42,54,.42,.058),(1.1,57,.6,.055),(2.12,74,.52,.037),(2.74,71,.56,.03)],
 5:[(4.65,74,2.6,.029)],
 6:[(.16,64,1.8,.069),(1.21,67,2.2,.058),(2.57,64,2.75,.05),(6.22,52,2.3,.065)],
 7:[(1.98,70,.32,.05),(2.52,69,.27,.052),(3.02,70,.32,.06),(3.52,72,.5,.055)],
 8:[(.17,62,.19,.085),(.71,57,.23,.069),(1.63,62,.3,.046)],
 9:[(.56,69,1.7,.04),(2.25,76,2.9,.032)],
 10:[(.09,55,.94,.061),(1.12,60,.92,.053),(2.58,62,1.22,.044)],
 11:[(.02,50,.58,.092),(1,52,.6,.078),(2,57,.77,.088),(3.14,50,.8,.081)],
 12:[(.12,55,1.25,.063),(.92,48,1.8,.057),(2.17,46,1.6,.05),(3.41,48,2.3,.042)],
 13:[(.05,72,1,.046),(1.1,74,1.6,.043),(3.63,69,2.2,.036)],
 14:[(.08,65,.8,.052),(.96,67,1.4,.073),(2.41,76,1.5,.055),(4.38,60,.78,.055)],
 15:[(.14,53,1.5,.044),(2.14,55,2.1,.04),(4.17,50,2.1,.033)],
 16:[(.61,64,1.43,.039),(1.51,69,1.84,.038),(3.05,62,1.96,.029)]}
def note(x,start,p,tau,amp,soft=False):
 u=x[round(start*sr):round((start+min(tau*5,7))*sr)]
 t=np.arange(len(u),dtype='float32')/sr
 phase=2*np.pi*440*2**((p-69)/12)*t
 v=np.sin(phase)+.29*np.sin(phase*2.001)*np.exp(-2*t)+.13*np.sin(phase*3.003)*np.exp(-4*t)
 v*=amp*(1-np.exp(-(10 if soft else 190)*t))*np.exp(-t/tau)*np.clip((len(t)/sr-t)*6,0,1)
 u+=v[:,None]
 for delay,g,side in [(.047,.105,0),(.082,.084,1),(.131,.061,0),(.19,.045,1)]:
  j=round(sr*delay)
  u[j:,side]+=v[:-j]*g
def reply(x,i,t):
 a=t['parts'][5]['at']
 if i in (1,5,6,7,9,10,13,15,16):
  shape(x,a-.34,6,-10 if i in (7,9,16) else -4,-7 if i in (5,6,10,15) else -2,-6 if i in (1,5,10) else -2,.38,2.4)
 if i==8:
  shape(x,38.86,4.25,-6,-7,-7,.43,1.6)
  for d,p,tau,amp in answers[i]:note(x,39.27+d,p,tau,amp*.75)
 for d,p,tau,amp in answers[i]:note(x,a+d,p,tau,amp,i in (3,6,11,12,14,15))


# Keep the rests in the first version wherever the extra answer crowded them.
phrasing={
 1:[(7,6,0,-2,-6,2,2),(13,5,-4,0,-1,2,2)],
 2:[(-.45,2,0,-2,-4,.4,.95),(9,8,-4,-2,0,3,3)],
 3:[(6,5,0,-1,-3,2,2),(11,8,-2,1,1,4,3)],
 4:[(3,5,-3,0,0,2,2),(10,7,0,-2,-4,3,3)],
 5:[(6,6,-6,-2,0,2,2)],
 6:[(6,7,-6,-2,-4,2,3),(13,7,-4,0,-4,3,3)],
 7:[(4,3,-4,0,0,1,1),(9,5,0,1,1,2,2)],
 8:[(7,5,-6,-1,0,1.5,2),(13,6,-3,-2,-3,2,3)],
 9:[(7,7,-6,-3,-2,3,3),(15,5,-3,0,-1,2,2)],
 10:[(5,6,0,-2,-5,2,2),(11,7,-2,0,-3,3,3)],
 11:[(7,7,1,-1,-2,3,3),(14,6,0,1,1,2,3)],
 12:[(7,10,-1,-4,-6,3,5)],
 13:[(1,4,-6,-3,-1,1,1.5),(10,9,-3,-1,0,3,4)],
 14:[(-.82,1.25,-7,-5,-4,.48,.38),(8,9,-2,1,0,4,4)],
 15:[(7,9,-4,-2,-4,3,4)],
 16:[(6,11,-5,0,-1,4,5)]}
def contour(x,i,t):
 for d,*q in phrasing[i]:shape(x,t['parts'][5]['at']+d,*q)


# Bridge and interlude. Reveal the tune in stages, yielding to the character's gesture.
lead=[
(-2,-4,-6,-3,-2,-5),(0,-2,-4,-3,0,-3),(0,-3,-6,-1,-2,-4),
(-1,-2,-4,-4,-1,0),(-3,-1,0,-6,-3,-1),(0,0,1,-7,-4,-5),
(0,-2,-4,0,-3,-5),(0,-4,-6,-4,-5,-7),(-1,-2,-4,-5,-3,-1),
(-2,0,-2,-1,-2,-4),(-2,0,-2,-1,-3,-4),(0,0,-2,-2,-4,-7),
(0,-1,-3,-4,-1,-2),(0,-3,-5,-1,-3,-5),(-5,-1,-2,-4,-3,-3),
(-1,-2,-3,-3,-1,-4)]
def prepare(x,i,t):
 a,b,c,d,e,f,g=[p['at'] for p in t['parts']]
 l,m,h,u,v,w=lead[i-1]
 shape(x,0,b,l,m,h,.22,b*.45)
 shape(x,c-1,min(12,d-c),l,m,h,1,4)
 shape(x,e-1,min(12,f-e),u,v,w,1,4)
 if i in (1,5,6,8,9,12,13,15,16):
  shape(x,f-3.3,3.7,-6,-5,-7,2.8,.65)
 if i==6:shape(x,d-.35,1.65,-13,-9,-13,.35,.9)
 if i==9:shape(x,d+.48,2.35,-9,-7,-6,.4,1.45)
 if i==15:shape(x,d+.44,3.3,-9,-6,-7,.53,1.75)
 if i==13:shape(x,c+3.6,2.7,-8,-7,-4,.68,1.6)
 if i==12:shape(x,e+5,3,-2,-7,-9,1,1.5)


# Final listening edits. Softened attacks are timed to the pictured gesture.
final={
1:[(28,9,-1,-5,-13,2,2.5)],
2:[(82.65,5,-16,-8,-5,.26,2.3),(88,12,-1,-4,-7,2,5)],
3:[(80,10,-7,0,0,1,4)],
4:[(110,12,-3,-1,-8,2,4)],
6:[(116,17,-12,-3,-5,3,4)],
7:[(58.8,5,0,-5,-9,.48,1.8)],
8:[(99,7,-3,-8,-10,1,3),(109,7,-2,-7,-11,2,2)],
9:[(97,11,-2,-7,-13,4,1.8)],
10:[(101,17,-1,-5,-12,4,6)],
11:[(118,10,-6,0,-1,1,3),(128,10,0,-3,-6,3,3),(139,13,1,1,0,3,5)],
12:[(88,18,-1,-5,-12,3,5)],
13:[(96,4,-9,-4,-8,.65,2),(104,6,-7,-3,-8,1,3)],
14:[(93.45,3,-10,1,-3,.3,1.4)],
15:[(83,10,-8,-8,-12,2,4)],
16:[(125.8,10,-5,-3,-7,.6,4),(138,17,-2,-3,-6,4,7)]}
def finish(x,i,t):
 for q in final.get(i,[]):shape(x,*q)
 if i==3:note(x,81.24,74,2.94,.048,True)
 if i==5:
  # Recover the natural ring from the later uninterrupted take of this same bar.
  a,b=[round(t['parts'][j]['at']*sr) for j in (4,6)]
  y=sf.read(src[4],start=b-sr,frames=2*sr,dtype='float32')[0]
  ratio=np.linalg.norm(x[a-sr:a-sr//4])/np.linalg.norm(y[:sr*3//4])
  v=np.arange(-sr,sr)/sr
  w=np.interp(v,[-1,-.24,-.16,.05,.76,1],[0,0,1,1,0,0])[:,None]
  x[a-sr:a+sr]=x[a-sr:a+sr]*(1-w)+y*w*ratio
 if i==14:note(x,94.65,67,1.04,.055,True)


def render(i):
 t=tracks[i-1]
 out=tmp/f'e{n}'/(t['id']+'-long.mp3')
 out.parent.mkdir(exist_ok=True,parents=True)
 x,s=sf.read(src[i-1],dtype='float32')
 assert s==sr and abs(len(x)/s-t['longTime'])<.01
 for q in arcs[i-1]:shape(x,*q)
 if n==2 or (n>=3 and i in (2,3,6,8,10,12,14,15,16)):reply(x,i,t)
 if n==3 or (n>=4 and i in (2,4,7,10,11,12,15)):contour(x,i,t)
 if n>=4:prepare(x,i,t)
 if n>=5:finish(x,i,t)
 # iterations
 x*=min(1.12,.82/np.max(np.abs(x)))
 sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-metadata','title='+t['title']+'（长版）','-metadata','album=崖边戍卒 · 谁来接班','-metadata',f'track={i}/16','-b:a','320k',str(out)],input=x.tobytes(),check=True)
 y,s=sf.read(out,dtype='float32')
 assert y.shape==x.shape and np.max(abs(y))<.97
if __name__=='__main__':
 n=int(sys.argv[1])
 with ThreadPoolExecutor(5) as pool:list(pool.map(render,range(1,17)))
