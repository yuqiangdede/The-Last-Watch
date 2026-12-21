import numpy as np, json, subprocess as sp, pathlib,hashlib
from scipy.ndimage import median_filter,gaussian_filter1d,maximum_filter1d
from scipy.signal import find_peaks
from pathlib import Path
fps=24
root=Path('../十二场试听站/dist')
def read(f):return json.loads((root/f).read_text('utf8').split('=',1)[1].strip().rstrip(';'))
tracks=read('tracks.js')
picks=read('mixes.js')
Path('work').mkdir(exist_ok=True)
def norm(a,lo=6,hi=98):
 l,h=np.percentile(a,[lo,hi])
 return np.clip((a-l)/(h-l+1e-9),0,1)
def analyze(song,n):
 path=root/(song['id']+'-v'+str(picks[song['id']]['pick'])+'.mp3')
 samples=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-f','f32le','-ac','2','-ar','48000','-']),'<f4').reshape(-1,2)
 mono=samples.mean(1)[::2]
 # 24 kHz, 48 analysis hops per second, 85 ms Hann window
 a=np.lib.stride_tricks.sliding_window_view(np.pad(mono,1024),2048)[::500]
 mag=np.abs(np.fft.rfft(a*np.hanning(2048),axis=1)[:,:630]).astype('f')
 h=median_filter(mag,(15,1));p=median_filter(mag,(1,13))
 harmonic=mag*h**2/(h*h+p*p+1e-8)
 percussive=mag-harmonic
 def band(x,i,j,sigma):
  return norm(gaussian_filter1d(np.log1p(np.linalg.norm(x[:,i:j],axis=1)),sigma))
 energy=band(mag,3,570,16)
 bass=band(harmonic,3,17,6)
 strings=band(harmonic,17,85,10)
 air=band(harmonic,86,350,7)
 center=gaussian_filter1d(norm(np.argmax(harmonic[:,13:100],axis=1),8,90),17)
 flux=np.maximum(np.diff(np.log1p(mag[:,9:]),axis=0,prepend=0),0).mean(axis=1)
 pulse=norm(gaussian_filter1d(flux,1.5),35,99)
 onset=find_peaks(pulse,prominence=.21,distance=10,height=.39)[0]
 per=band(percussive,80,540,2)
 hit=np.zeros_like(pulse)
 hit[onset]=pulse[onset]
 hit=gaussian_filter1d(np.convolve(hit,np.exp(-np.arange(64)/12))[:len(hit)],1.6)
 section=gaussian_filter1d(energy,75)
 dur=len(samples)/48000
 data=np.stack([energy,bass,strings,air,center,hit,per,section],1)[::2]
 np.save('work/%02d.npy'%n,data)
 events=np.stack([onset/48,pulse[onset],np.argmax(mag[onset,15:180],axis=1),per[onset]],1)
 np.save('work/%02de.npy'%n,events)
 return samples,dict(title=song['title'],file=path.name,id=song['id'],seconds=dur,events=len(onset),peak=float(np.argmax(section)/48),sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
 timeline=[];total=0
 with open('work/audio.f32','wb') as audio:
  for n,s in enumerate(tracks):
   a,t=analyze(s,n)
   t['start']=round(total/2000);total+=len(a);t['end']=round(total/2000)
   timeline.append(t);a.tofile(audio)
   print(t['file'],t['title'],t['seconds'],t['events'],flush=True)
 Path('时间线.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),'utf8')
 print(total/48000)