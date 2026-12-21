"""Revoice the muffled piano partials in V11. Run with ACE Python and FFmpeg."""
from emotion import root,tracks,sr,src,reply,shape
import numpy as np
import soundfile as sf
from scipy.signal import butter,sosfiltfilt,resample_poly,lfilter
from scipy.fft import rfft,irfft,ifft,rfftfreq
import subprocess as sp

out=root.parents[2]/'scratch/ostrain21'
out.mkdir(exist_ok=True,parents=True)
def band(x,lo,hi,s):
 return sosfiltfilt(butter(2,[lo,hi],fs=s,btype='bandpass',output='sos'),x,axis=0)
def envelope(x,ms):
 k=1-np.exp(-1/(ms*12))
 return lfilter([k],[1,k-1],x)
def piano(x):
 # Resolve fundamentals in overlapping log-frequency bands. Generate harmonic
 # partials per band, never distort the entire chord through one waveshaper.
 s=12000
 y=resample_poly(x.mean(1),1,4)
 result=np.zeros_like(y)
 for start in range(0,len(y),s*8):
  chunk=np.pad(y[max(0,start-s):start+s*9],(max(0,s-start),0))
  n=s*10
  spec=rfft(chunk,n)
  f=rfftfreq(n,1/s)
  acc=np.zeros(n)
  for pitch in range(46,83):
   hz=440*2**((pitch-69)/12)
   a,b=np.searchsorted(f,[hz*.77,hz*1.27])
   weight=np.exp(-.5*(12*np.log2(f[a:b]/hz)/.51)**2)
   buf=np.zeros(n,dtype=complex)
   buf[a:b]=spec[a:b]*weight*2
   z=ifft(buf)
   mag=abs(z)
   slow=envelope(mag,120)
   onset=np.clip((mag-slow)/(.005+mag),0,1)
   focus=(mag/(mag+.004))*(.105+1.38*onset)
   unit=z/(mag+1.e-8)
   harm=unit.copy()
   for j,level in enumerate([.28,.19,.115,.074,.042,.025],2):
    harm*=unit
    acc+=level*min(1,(j*hz/980)**2)*harm.real*mag*focus
  u=result[start:start+8*s]
  u[:]=acc[s:s+len(u)]
 return resample_poly(band(result,690,4800,s),4,1)[:len(x)]
def main():
 x,s=sf.read(src[1])
 assert s==sr and len(x)==round(116.49*s)
 # Preserve the two calls and the retreat under the stop signal without
 # low-passing the piano a second time.
 for v in [(25,7,-3,-2,-1,1,5),(45,15,1,0,0,4,3),(81,7,-10,-2,0,1,4),
           (88,15,-2,-3,-2,4,6),(82.65,5,-12,-5,-2,.26,2.3),(88,12,-1,-2,-1,2,5)]:
  shape(x,*v)
 reply(x,2,tracks[1])
 x*=np.array([.86,1.16])
 x=sosfiltfilt(butter(2,42,fs=s,btype='highpass',output='sos'),x,axis=0)
 partial=piano(x)
 x-=.33*band(x,145,430,s)
 x+=1.55*band(x,970,3700,s)
 x+=.4*band(x,3500,7000,s)
 x+=partial[:,None]
 # Tame isolated accents with a linked, look-ahead gain envelope.
 from scipy.ndimage import maximum_filter1d,gaussian_filter1d
 peak=abs(x).max(axis=1).reshape(-1,48).max(axis=1)
 gain=np.minimum(1,.71/np.maximum(1.e-6,maximum_filter1d(peak,55)))
 x*=np.interp(np.arange(len(x))/48,np.arange(len(gain)),gaussian_filter1d(gain,7))[:,None]
 x*=.8/abs(x).max()
 dest=out/'new.flac'
 sf.write(dest,x,s,subtype='PCM_24')
 sp.run(['ffmpeg','-v','error','-y','-i',str(dest),'-metadata','title=纸车遇雨（长版）','-metadata','album=崖边戍卒 · 谁来接班','-metadata','track=2/16','-b:a','320k',str(out/'new.mp3')],check=True)
if __name__=='__main__':main()
