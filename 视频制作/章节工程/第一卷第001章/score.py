import numpy as np,subprocess as sp,wave,json
from pathlib import Path
sr=24000
def save(file,x):
 with wave.open(file,'wb') as f:
  f.setparams((1,2,sr,0,'NONE','NONE'));f.writeframes((np.clip(x,-.99,.99)*32767).astype('<i2').tobytes())
def read(file,af='anull'):
 return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(file),'-af',af,'-ar',str(sr),'-ac','1','-f','f32le','-']),'<f4')
def cue(length,fast):
 v=np.zeros(round(length*sr));beat=60/(102 if fast else 78)
 def note(at,p,d,amp,kind):
  a=int(sr*at);x=v[a:a+int(sr*d)];t=np.arange(len(x))/sr
  w=2*np.pi*440*2**((p-69)/12)*t
  if kind==0:
   wave0=np.sin(w+.12*np.sin(t*27))+.37*np.sin(w*1.004)+.22*np.sin(2*w)+.12*np.sin(3*w)
   env=np.sin(np.pi*t/d)**1.4
  else:
   wave0=np.sin(w)+.38*np.sin(2.001*w)+.09*np.sin(4.01*w)
   env=(1-np.exp(-180*t))*np.exp(-t*5/d)*np.minimum(1,(d-t)*15)
  x+=wave0*env*amp
 chords=[(38,45,53,64),(34,41,50,65),(36,43,52,62),(33,40,49,58),(38,45,53,60),(31,38,46,57),(34,41,50,64),(33,40,52,61)]
 for j in range(int(length/beat/4)+1):
  a=j*4*beat;q=a/length;ch=chords[(j+fast*4)%8]
  for h,p in enumerate(ch):note(a+h*.09,p,beat*6,.095-h*.016,0)
  for h in range(8 if fast else 4):
   if fast or j%5!=1:note(a+h*beat/(1+fast),ch[[0,2,1,2,0,3,1,2][h]]+(12 if h%2 else 0),beat*1.9,.08*(.6+q),1)
  if j%3==0:
   for h,p in enumerate([ch[3]+12,ch[2]+12,ch[1]+12]):note(a+beat*[0,1.5,3][h],p,3,.13,1)
 for dt in [.17,.39,.63]:
  s=int(dt*sr);v[s:]+=.17*v[:-s]
 return v
def norm(x,level):return x*level/(np.mean(x*x)**.5+.00001)
def score(tl):
 T=tl[-1][3];a=tl[26][2];b=tl[52][2]
 v=np.zeros(round(T*sr))
 for name,start,end,fast in [('盐霜',0,min(a+2,113.8),-1),('背坡',min(a-2,110),b+2,0),('石牙',b-2,T,1)]:
  part=v[round(sr*start):round(sr*end)]
  x=cue(len(part)/sr,fast) if fast>=0 else read(next(Path('ost').glob('*.flac')))[:len(part)]
  u=np.arange(len(part))/sr;fade=np.clip(np.minimum(u,len(part)/sr-u)/2,0,1)
  part[:len(x)]+=norm(x,.105)*fade[:len(x)]
  if fast>=0:save('ost/'+name+'.wav',norm(x,.14))
 save('music.wav',v)
if __name__=='__main__':score(json.loads(Path('timeline.json').read_text('utf8')))
