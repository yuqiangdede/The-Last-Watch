from pathlib import Path
import numpy as np,moderngl as gl
from PIL import Image,ImageDraw,ImageFont
import json,time,subprocess as sp,sys
from scipy.ndimage import gaussian_filter
timeline=json.loads(Path('时间线.json').read_text('utf8'))
W,H=1920,1080
fps=24
# Ground, wash, gold, silk; location and radius in picture heights
art=[
('070e1d','24525a','ffb16c','87e0d7',-.23,.098,.21),
('070d20','344878','ffe59e','86caff',.24,.14,.115),
('07131c','1c5256','ffac53','94dcd3',.32,.17,.087),
('1d0f1a','823337','ffd68c','ef957f',.045,.02,.143),
('070d16','284152','ffe3ae','87c1d9',-.15,.09,.151),
('19091a','862133','ff7650','fcbfaf',.045,.04,.268),
('0e1022','5f3e64','ffb476','efb9e6',-.12,.105,.103),
('01151e','125465','ffd58e','89e4e5',.25,.125,.143),
('090d23','343d69','ffcfbe','a3bdff',-.04,.05,.13),
('1c101c','753745','ffd294','fc95a5',.15,.05,.168),
('160b14','9b3524','ffb353','ffe0a2',-.23,.12,.165),
('051828','286273','eab78a','afe5fa',.023,.145,.107),
('0d0b20','3f2864','f697c6','84cef9',.0,.015,.117),
('031720','196662','ff974e','afebd6',-.29,.114,.145),
('101029','54465e','f8c398','b3bbf8',.17,.036,.184),
('130e1b','703236','ffd68d','ffc2ae',.01,.031,.125)]
def rgb(s):return tuple(int(s[i:i+2],16)/255 for i in [0,2,4])
def title(n):
 im=Image.new('RGBA',(W,H))
 d=ImageDraw.Draw(im)
 def line(txt,y,sz,sp,col,font='STSONG.TTF'):
  f=ImageFont.truetype('C:/Windows/Fonts/'+font,sz)
  for i,ch in enumerate(txt):d.text((W//2+(i-(len(txt)-1)/2)*sp,y),ch,font=f,anchor='mm',fill=col)
 line('弦 月 十 六 景'.replace(' ',''),393,30,54,'#edd8b1')
 line(timeline[n]['title'],524,106,135,'#fff4db','STKAITI.TTF')
 line('%02d'%(n+1),677,29,25,'#ffdeb0','georgia.ttf')
 for sign in [-1,1]:d.line((960+sign*65,678,960+sign*156,678),'#d4aa79',2)
 return im
ctx=gl.create_standalone_context(require=430)
tri='''#version 430
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(2.*uv-1.,0.,1.);}'''
common=Path('common.glsl').read_text()
def src(name):return common+Path(name+'.glsl').read_text()
def program(v,f):
 p=ctx.program(vertex_shader=v,fragment_shader=f)
 return p,ctx.vertex_array(p,[])
sky=program(tri,src('sky'))
silk=program(src('threads'),'''#version 430
in vec4 color; out vec4 frag;
void main(){frag=color;}''')
petals=program(src('petals'),'''#version 430
in vec4 color;in vec2 local;flat in float shape;out vec4 frag;
void main(){
 float x=local.x,y=local.y;float v=exp(-4.*dot(local,local));
 if(shape==1.)v=(1.-abs(y))*(1.-abs(x));
 if(shape==2.){float a=1.-abs(x);float b=y-.31*x*x;v=smoothstep(-.05,.12,a-abs(b*1.3))*(.44+.55*abs(b)+.51*exp(-abs(b)*15.));}
 frag=color*v;
}''')
finish=program(tri,src('finish'))
tex=ctx.texture((W,H),4,dtype='f2')
fb=ctx.framebuffer([tex])
dst=ctx.texture((W,H),4)
out=ctx.framebuffer([dst])
canvas=ctx.texture((W,H),4)
rng=np.random.default_rng(37)
field=np.zeros((1024,1024))
for size,amount in [(3,.43),(8,.35),(19,.21),(43,.135),(94,.095),(206,.065),(512,.035),(1024,.021)]:
 a=rng.standard_normal((size,size)).astype('f')
 from scipy.ndimage import zoom
 field+=amount*zoom(a,1024/size,order=3,grid_mode=True,mode='grid-wrap')
paper=ctx.texture((1024,1024),1,np.uint8(np.clip(127+field*80,0,255)).tobytes())
paper.use(0)
for p,_ in [sky,silk,petals,finish]:
 for k,i in [('paper',0),('scene',1),('letters',2)]:
  if k in p:p[k].value=i
ctx.blend_func=gl.ONE,gl.ONE
def choose(n):
 global data,notes,ev,total,track
 track=n;item=timeline[n];total=item['end']-item['start']
 data=np.load('work/%02d.npy'%n);ev=np.load('work/%02de.npy'%n)
 rand=np.random.default_rng(512+n)
 ev[:,2]=(.35*np.clip(np.log2(np.maximum(ev[:,2],1)/18),-1,1)+rand.uniform(-.38,.38,len(ev)))
 ev[:,3]=rand.uniform(-.27,.25,len(ev))+.07*ev[:,3]
 notes=np.zeros((16,4),'f')
 notes[:,0]=-10
 canvas.write(title(n).tobytes())
 for p,_ in [sky,silk,petals,finish]:
  for k,v in zip(('ink','dye','fire','ice','moon','s','seed'),[*map(rgb,art[n][:4]),art[n][4:],n,1.4*n+.7]):
   if k in p:p[k].value=v
def smooth(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def paint(i):
 t=i/fps;q=i/total
 fade=smooth((i+2)/24)*smooth((total-i)/29)
 heading=smooth((t-.35)/1.2)*smooth((6.9-t)/1.6)
 a=data[min(i,len(data)-1)]
 j=np.searchsorted(ev[:,0],t,side='right')
 if j:
  ids=np.arange(max(0,j-16),j);notes[ids%16]=ev[ids]
 for p,_ in (sky,silk,petals,finish):
  for k,v in [('t',t),('q',q),('a',tuple(a[:4])),('b',tuple(a[4:])),('fade',fade),('heading',heading)]:
   if k in p:p[k].value=v
  if 'notes' in p:p['notes'].write(notes)
 fb.use()
 ctx.disable(gl.BLEND)
 sky[1].render(vertices=3)
 ctx.enable(gl.BLEND)
 silk[0]['kind'].value=0
 silk[1].render(gl.TRIANGLE_STRIP,vertices=800,instances=195)
 silk[0]['kind'].value=1
 silk[1].render(gl.TRIANGLE_STRIP,vertices=800,instances=48)
 petals[1].render(gl.TRIANGLE_STRIP,vertices=4,instances=3776)
 ctx.disable(gl.BLEND)
 tex.use(1);tex.build_mipmaps(0,6);canvas.use(2)
 out.use()
 finish[1].render(vertices=3)
def proof():
 sheet=Image.new('RGB',(4*448,4*252))
 for n,item in enumerate(timeline):
  choose(n);paint(int(max(9,item['peak'])*24))
  im=Image.frombytes('RGB',(W,H),out.read(components=3))
  sheet.paste(im.resize((448,252),Image.Resampling.LANCZOS),(n%4*448,n//4*252))
  if n==0:
   im.save('work/test.jpg',quality=94);paint(72);Image.frombytes('RGB',(W,H),out.read(components=3)).resize((800,450)).save('work/title.jpg',quality=93)
 sheet.save('work/sheet.jpg',quality=94)
if __name__=='__main__':proof()
