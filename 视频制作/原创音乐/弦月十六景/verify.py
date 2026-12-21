import numpy as np, subprocess as sp, json,hashlib
from pathlib import Path
from PIL import Image
mp4=Path('弦月十六景.mp4')
tl=json.loads(Path('时间线.json').read_text('utf8'))
# Decode every video frame, checking timing and luminance at reduced resolution.
v=sp.Popen(['ffmpeg','-v','error','-xerror','-hwaccel','cuda','-i',mp4,'-an','-vf','scale=96:54:flags=fast_bilinear','-pix_fmt','gray','-f','rawvideo','-'],stdout=sp.PIPE)
base=np.memmap('work/audio.f32','<f4','r')
au=sp.Popen(['ffmpeg','-v','error','-xerror','-i',mp4,'-map','0:a','-f','f32le','-'],stdout=sp.PIPE)
pos=0
for a in tl:
 count=round(a['seconds']*48000)*2
 y=np.frombuffer(au.stdout.read(count*4),'<f4')
 x=base[pos:pos+len(y)]
 pos+=count
 corr=(x*y).sum()/np.sqrt((x*x).sum()*(y*y).sum())
 print(a['title'],round(float(corr),6),flush=True)
 assert corr>.99 and count-len(y)<2048
assert len(au.stdout.read())<8193 and au.wait()==0
print('audio verified',flush=True)
for a in tl:
 count=a['end']-a['start']
 x=np.frombuffer(v.stdout.read(96*54*count),np.uint8).reshape(count,-1)
 delta=np.abs(np.diff(x.astype(np.int16),axis=0)).mean(1)
 b=x[30:-36].mean(1)
 print(a['title'],count,round(b.min(),1),round(delta.max(),1),sum(delta<.01),flush=True)
 assert b.min()>3 and delta.max()<35 and sum(delta<.01)<10
assert not v.stdout.read() and v.wait()==0
with mp4.open('rb') as f:
 h=hashlib.sha256()
 for chunk in iter(lambda:f.read(4194304),b''):h.update(chunk)
print(h.hexdigest())