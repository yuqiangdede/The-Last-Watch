from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import subprocess as sp,json,time,sys
from PIL import Image
tl=json.loads(Path('时间线.json').read_text('utf8'))
def inspect(n):
 file=Path('work/%02d.mp4'%n)
 while not file.exists():time.sleep(2)
 a=tl[n]
 dur=(a['end']-a['start'])/24
 seq=[.65,3.4,9,dur*.21,dur*.35,dur*.45,dur*.56,dur*.66,dur*.76,dur*.91,dur-3,dur-.65]
 pic=Image.new('RGB',(1280,540))
 for k,t in enumerate(seq):
  buf=sp.check_output(['ffmpeg','-v','error','-ss',str(t),'-i',str(file),'-frames:v','1','-vf','scale=320:180','-pix_fmt','rgb24','-f','rawvideo','-'])
  pic.paste(Image.frombytes('RGB',(320,180),buf),(k%4*320,k//4*180))
 pic.save('work/rev%02d.jpg'%n,quality=91)
 print(n,flush=True)
with ThreadPoolExecutor(3) as pool:list(pool.map(inspect,range(16)))