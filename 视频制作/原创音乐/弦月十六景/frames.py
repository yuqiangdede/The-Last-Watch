from PIL import Image,ImageDraw
import subprocess as sp,json
from pathlib import Path
tl=json.loads(Path('时间线.json').read_text('utf8'))
proof=Image.new('RGB',(1920,1080))
for k in range(4):
 panel=Image.new('RGB',(1440,810))
 for j,a in enumerate(tl[k*4:k*4+4]):
  for p,t in enumerate([3.6,a['seconds']*.25,a['peak'] if a['peak']>7 else 8,a['seconds']*.84]):
   buf=sp.check_output(['ffmpeg','-v','error','-ss',str(a['start']/24+t),'-i','弦月十六景.mp4','-frames:v','1','-vf','scale=480:270','-pix_fmt','rgb24','-f','rawvideo','-'])
   im=Image.frombytes('RGB',(480,270),buf)
   panel.paste(im.resize((360,202),Image.Resampling.LANCZOS),(p*360,j*202))
   if p==2:proof.paste(im,(j*480,k*270))
 panel.save('work/final%d.jpg'%k,quality=91)
proof.save('十六景.jpg',quality=93)