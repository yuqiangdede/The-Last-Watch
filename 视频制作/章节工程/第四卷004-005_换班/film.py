"""Render the illustrated score. Python 3.11+, Pillow, numpy, ffmpeg with libx264."""
from PIL import Image as I, ImageDraw as D, ImageFont as F, ImageFilter as B, ImageChops as C
from pathlib import Path
from math import sin,cos,pi,exp
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
import random,sys,hashlib,subprocess as sp,os,tempfile,json
import numpy as np
root=Path(__file__).resolve().parent
audio=root.parents[1]/'原创音乐/换班_林霰牺牲主题曲_配乐/换班.mp3'
W,H=1280,720
FPS=24
out=root/'versions/v01'
cache=Path(tempfile.gettempdir())/'LinXian374'
cache.mkdir(exist_ok=True)
out.mkdir(parents=True,exist_ok=True)
sc=[];caps=[]
for l in (root/'分镜.txt').read_text('utf8').splitlines():
 if not l or l.startswith('#'):continue
 a,b,c=l.split(' ',2)
 if b[0].isdigit():
  who,line=c.split(' ',1)
  caps.append((float(a),float(b),who,line.replace('/','\n')))
 else:sc.append((float(a),b,c))
shots=[(a,sc[i+1][0],k) for i,(a,k,_) in enumerate(sc[:-1])]
def timing(t):
 m,s=divmod(t,60)
 return '00:%02d:%02d,%03d'%(m,s,(s-int(s))*1000+.5)
def script():
 s=''
 for i,(a,b,who,line) in enumerate(caps):
  txt=('崖边戍卒 · '+line if who=='片名' else (who+'　' if who!='-' else '')+line)
  s+=f'{i+1}\n{timing(a)} --> {timing(b)}\n{txt}\n\n'
 (out/'sub.srt').write_text(s,encoding='utf8')
 (root/'时间线.json').write_text(json.dumps(dict(fps=FPS,renderer='film.py',music=os.path.relpath(audio,root).replace('\\','/'),shots=shots,titles=caps),ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def rgb(h):return tuple(bytes.fromhex(h))
def col(a,b,s):return tuple(round(x+(y-x)*s) for x,y in zip(rgb(a),rgb(b)))
def sat(t):return min(1,max(0,t))
def smooth(t):
 t=sat(t);return t*t*(3-2*t)
def poly(d,pts,h):d.polygon(pts,fill='#'+h)
def line(d,pts,h,w=1):d.line(pts,fill='#'+h,width=w,joint='curve')
def oval(d,box,h):d.ellipse(box,fill='#'+h)
def gradient(stops,w=W,h=H):
 yy=np.arange(h)
 return I.fromarray(np.array([np.interp(yy,[t for t,c in stops],[rgb(c)[j] for t,c in stops]) for j in range(3)]).T.astype('uint8')[:,None,:]).resize((w,h))
@lru_cache(128)
def halo(r):
 q=np.linspace(-1,1,r*2,dtype='float32')**2
 t=q[None,:]+q[:,None]
 return I.fromarray((255*np.maximum(0,1-t**.35)**2).astype('uint8'))
def light(im,x,y,r,color,opacity=1):
 mask=halo(r)
 if opacity<1:mask=mask.point([int(i*max(0,opacity)) for i in range(256)])
 im.paste('#'+color,(int(x)-r,int(y)-r,int(x)+r,int(y)+r),mask)
def spark(im,x,y,p=1,cold=False,r=6):
 if p<.02:return
 h='87ebff' if cold else 'ffa341'
 light(im,x,y,r*11,h,p*.72)
 light(im,x,y,r*4,'b0fbff' if cold else 'ffe392',p)
 r=max(1,int(r*p))
 oval(D.Draw(im),(x-r,y-r,x+r,y+r),'e7ffff' if cold else 'fff4ce')
def grain(im,seed):
 a=np.asarray(im).astype('int16')
 rng=np.random.default_rng(seed)
 for size,strength in [(1,3),(7,2),(55,4),(156,5)]:
  ns=rng.normal(127,strength,(H//size,W//size)).clip(0,255).astype('uint8')
  a+=np.asarray(I.fromarray(ns).resize((W,H),I.Resampling.BICUBIC)).astype('int16')[:,:,None]-127
 return I.fromarray(a.clip(0,255).astype('uint8'))
def crag(d,path,color,rng,rough=1):
 p=[]
 for (x,y),(v,w) in zip(path,path[1:]):
  n=max(2,int(abs(v-x)+abs(w-y))//5)
  p.extend([(x+(v-x)*i/n,y+(w-y)*i/n+rough*(rng.uniform(-2,2)+sin(i*.38)*2+sin(i*.13)*3)) for i in range(n)])
 p.append(path[-1]);poly(d,p+[(path[-1][0],725),(path[0][0],725)],color)
 return p
def pine(d,x,y,h,c,r):
 line(d,[(x,y),(x,y-h)],c,max(1,int(h/36)))
 for i in range(2,19):
  b=y-h+h*i/22
  for sg in (1,-1):
   w=h*(.025+i*.009)*r.uniform(.6,1)
   poly(d,[(x,b-h*.087),(x+w*sg,b+h*.057),(x,b)],c)
def sky(warm,r,k):
 im=gradient([(0,'241d2d'),(232,'ce6240'),(350,'ffbf64'),(535,'602b2b'),(720,'100f18')] if warm else [(0,'071321'),(175,'184058'),(335,'578195'),(452,'f8c188' if k=='ridge' else '97aeb0'),(720,'193041')])
 d=D.Draw(im)
 x,y=(970,274) if warm else (942,152)
 light(im,x,y,380,'ffbb52' if warm else 'c8e6e3',.68)
 rad=63 if warm else 42
 oval(d,(x-rad,y-rad,x+rad,y+rad),'fff3be' if warm else 'd1dcce')
 if not warm:
  for _ in range(210):
   x=r.randrange(W);y=r.randrange(245)
   d.point((x,y),fill=col('2c5369','e4ede2',r.random()*.75))
 for _ in range(48):
  x=r.randrange(W);y=r.randrange(90,349);ln=r.randrange(18,290)
  D.Draw(im,'RGBA').polygon([(x,y),(x+ln*.65,y-r.randrange(2,9)),(x+ln,y+1),(x+25,y+3)],(249,213,169,r.randrange(6,35)))
 for j,h in enumerate(['b56643','834333','542934','321e29'] if warm else ['517281','35576a','213e51','132b3d']):
  step=105
  path=[(i*step, (335 if warm else 270)+j*65+r.uniform(-95,70)+72*cos(i*.81+j)) for i in range(14)]
  points=crag(d,path,h,r,1.4)
  for x,y in points[::4]:
   if j<2:
    D.Draw(im,'RGBA').polygon([(x,y+2),(x-r.randrange(5,21),y+58),(x+4,y+9)],(251,223,188,17))
   elif r.random()<.8:pine(d,x,y+9,r.randrange(14,61),h,r)
  if j<3:
   haze=I.new('L',im.size,0)
   D.Draw(haze).ellipse((70,320+60*j,1610,455+66*j),83)
   im.paste('#ffd08a' if warm else '#adc5c6',(0,0,W,H),haze.filter(B.GaussianBlur(33)))
 return im
def house(d,x,y,s):
 def p(points,h):poly(d,[(x+a*s,y+b*s) for a,b in points],h)
 p([(-129,7),(-129,-110),(-25,-152),(139,-116),(139,12)],'111c26')
 p([(-149,-103),(-34,-169),(133,-160),(173,-105),(2,-108),(-33,-141)],'08111c')
 p([(-149,-103),(-34,-169),(133,-160),(-34,-163)],'9bb1ae')
 p([(-16,0),(-16,-98),(39,-98),(39,0)],'ffc374')
 p([(-11,0),(-11,-94),(29,-94),(29,0)],'ffedb5')
 p([(30,0),(54,9),(54,-90),(30,-97)],'60382b')
 p([(-85,-36),(-85,-77),(-45,-77),(-45,-36)],'d88540')
 for a in (-76,-64,-53):line(d,[(x+a*s,y-77*s),(x+a*s,y-36*s)],'13191f',max(1,int(s*3)))
 p([(-16,0),(33,0),(-6,50),(-215,72)],'a4754b')
def shed(d,x,y,s):
 def ln(p,h,w):line(d,[(x+a*s,y+b*s) for a,b in p],h,max(1,int(s*w)))
 for dx in [-112,88]:
  ln([(dx,4),(dx+5,-145)],'0a141e',14)
  ln([(dx+7,0),(dx+12,-146)],'6d8587',2)
  ln([(dx,-87),(dx+(50 if dx<0 else -44),-140)],'0c131c',8)
 ln([(-148,-136),(83,-159),(150,-140)],'0c141e',17)
 for j in range(-6,7):
  if j in [2,3]:continue
  ln([(j*21,-156-j*2),(j*21+26,-135-j*2+(20 if j>3 else 0))],'101a22',17)
 ln([(-149,-164),(11,-176)],'95aaa8',3)
 ln([(80,-165),(176,-125)],'657e85',3)
 ln([(146,-140),(146,-86)],'15212c',2)
 ln([(145,-87),(170,-50)],'15212c',5)
def road(x):return 567-.48*(x-580)+10*sin(x/31)
def valley(im,k,r):
 d=D.Draw(im)
 if k in ('ridge','walk','run','descend','part','post','child'):
  crag(d,[(0,536),(240,499),(431,525),(569,558),(702,495),(912,393),(1082,303),(1280,290)],'0a1724',r)
  for x in range(590,1100,17):
   y=road(x);line(d,[(x-14,y+6),(x+20,y-4)],'708289',3)
   line(d,[(x-16,y+10),(x+17,y+2)],'263541',6)
  for x in range(620,1090,78):
   y=road(x)
   line(d,[(x,y),(x-4,y-40)],'101924',5)
   if x<1030:line(d,[(x-4,y-32),(x+34,road(x+37)-21),(x+74,road(x+78)-32)],'192632',2)
  house(d,547,565,.87);light(im,551,532,174,'ff9739',.76)
  shed(d,1120,309,.79)
  for x in [25,143,225,265,335,398,1255]:pine(d,x,610 if x<500 else 435,r.randint(180,415),'071520',r)
  crag(d,[(0,466),(290,568),(610,666),(930,581),(1080,477),(1290,434)],'06111d',r)
 elif k in ('bend','threshold','return'):
  crag(d,[(0,550),(431,526),(795,434),(1020,452),(1290,446)],'142331',r)
  house(d,976,452,1.78);light(im,990,357,308,'ff922e',.84)
  for j in range(9):
   x=932-53*j;y=462+j*26
   poly(d,[(x-45,y),(x+140,y),(x+106,y+16),(x-76,y+22)],'384049')
   line(d,[(x-55,y+6),(x+112,y+1)],'ab8257',3)
  crag(d,[(0,112),(419,189),(532,321),(589,574),(743,721)],'0a1623',r)
  if k=='bend':crag(d,[(577,709),(693,399),(809,269),(975,243),(1060,382),(1135,698)],'0a1521',r,2)
 else:
  crag(d,[(0,547),(496,494),(751,443),(982,451),(1281,428)],'0b1724',r)
  shed(d,914,450,1.4)
  for i in range(31):
   x=r.randrange(490,1280);y=r.randrange(463,601)
   line(d,[(x,y),(x+r.randrange(3,105),y-r.randrange(2,13))],'233440',r.randrange(1,6))
  line(d,[(718,478),(1042,538)],'030d19',17)
  line(d,[(718,471),(1042,531)],'53636a',2)
  crag(d,[(0,327),(290,253),(479,390),(625,420),(769,684),(1281,658)],'06111e',r,2)
  crag(d,[(1034,730),(1207,473),(1280,439)],'060f1c',r,1.6)
def wheat(d,x,y,h,b,color):
 end=x+b
 line(d,[(x,y),(x+b*.21,y-h*.49),(end,y-h)],color,max(1,int(h/125)))
 for j in range(8):
  a=end+b*j*.018;v=y-h-j*h*.024
  for sg in (-1,1):
   line(d,[(a,v),(a+sg*h*.033+b*.03,v-h*.052)],color,max(1,int(h*.017)))
   line(d,[(a,v),(a+sg*h*.047+b*.065,v-h*.089)],color,1)
def field(im,r):
 d=D.Draw(im)
 crag(d,[(0,540),(300,460),(780,492),(1290,431)],'48202a',r)
 for _ in range(890):
  x=r.randrange(W);y=r.randrange(509,749)
  wheat(d,x,y,r.randrange(32,123),r.randint(4,38),r.choice(['54262a','913e25','cb7035','372029','2c1e29']))
def table(im,r,y=451):
 d=D.Draw(im)
 for j in range(11):
  v=y+j*j*4
  poly(d,[(0,v),(1280,v-21),(1280,v+4+j*8),(0,v+3+j*8)],r.choice(['492c27','55302a','37252a','3e2827']))
  for i in range(32):
   x=r.randrange(1280);b=v+r.randrange(1,4+j*8)
   line(d,[(x,b-x*.017),(x+155,b-3-x*.017)],r.choice(['643b2e','241d22','684032']),1)
 light(im,946,y+39,450,'ffad58',.53)
def bowl(im,x,y,r,full=False):
 d=D.Draw(im);a=r
 def el(w,v,h,c):oval(d,(x-w*a,y+(v-h)*a,x+w*a,y+(v+h)*a),c)
 el(1.1,.72,.17,'1d181c');el(.49,.69,.105,'0d151b')
 el(.44,.65,.093,'ae835d')
 for j in range(44):
  f=j/44
  w=(1-.88*f**1.85)**.5
  z=y+f*a*.66
  d.rectangle((x-w*a,z,x+w*a,z+a/44),fill=col('9b7554','132131',min(1,f*1.4)))
 el(1,0,.27,'e7c89a');el(.967,.005,.242,'51372a');el(.898,.046,.173,'8f6140')
 el(.67,.108,.09,'b38151')
 if full:
  el(.915,-.035,.214,'dcbf94')
  rng=random.Random(128)
  for _ in range(360):
   u=rng.uniform(-.86,.86);v=rng.uniform(-.215,.11)
   if u*u+(v*4)**2<.77:
    line(d,[(x+a*u,y+a*v),(x+a*u+4,y+a*v-2)],rng.choice(['fff0c9','d2aa78','efd0a4']),3)
 for j in [0,5,11]:
  d.arc((x-a,y-a*.27+j,x+a,y+a*.27+j),12,169,fill='#'+('fff0bd' if j==0 else '482e29'),width=2)
 d.arc((x-a*.92,y-a*.28,x+a*.92,y+a*.28),24,92,fill='#fff2bf',width=3)

rooms={'meal','near','seat','end','lamp','bedside','still','letter','paper','cloth','knot','eyes','hold'}
def build(k):
 r=random.Random(73 if k in rooms else 19)
 if k not in rooms:
  im=sky(k in ('field','sunset'),r,k)
  if k in ('field','sunset'):field(im,r)
  else:valley(im,k,r)
 else:
  im=gradient([(0,'08121f'),(300,'223346'),(650,'0b111e')])
  d=D.Draw(im)
  if k in ('meal','near','seat','end','lamp','bedside','still'):
   for i in range(16):
    x=i*90;line(d,[(x,0),(x+4,500)],'101b26',7)
    line(d,[(x+6,0),(x+8,500)],'3a4144',2)
   for x,y in [(701,105),(1048,105)]:
    d.rectangle((x,y,x+170,y+203),fill='#081524')
    d.rectangle((x+8,y+8,x+162,y+196),fill='#a16236' if x==701 else '#364354')
    for j in range(4):line(d,[(x+8+42*j,y),(x+8+42*j,y+205)],'0a1522',8)
    line(d,[(x,y+96),(x+170,y+96)],'0a1522',8)
   light(im,786,202,320,'ff9226',.7)
   if k in ('meal','seat','near','end'):
    d.rectangle((486,59,641,456),fill='#080f18')
    d.rectangle((501,73,629,452),fill='#304657')
    poly(d,[(501,73),(580,102),(580,437),(501,452)],'121d26')
    line(d,[(581,103),(581,437)],'e3994b',3)
    for x in (677,998):
     for u in (x-90,x+90):line(d,[(u,315),(u,478)],'100f15',17)
     line(d,[(x-94,334),(x+97,331)],'17151a',36)
     line(d,[(x-94,315),(x+97,312)],'92633f',3)
    im=im.filter(B.GaussianBlur(5))
    table(im,r,435)
    if k!='end':bowl(im,725,497,113,True)
    else:bowl(im,470,480,123,True)
   else:
    im=im.filter(B.GaussianBlur(8))
    table(im,r,510)
    if k=='bedside':
     d=D.Draw(im)
     d.rounded_rectangle((994,377,1230,528),12,fill='#18252b',outline='#705743',width=5)
     d.rounded_rectangle((1076,355,1146,396),10,outline='#111720',width=8)
     line(d,[(995,422),(1230,422)],'916644',3)
     line(d,[(1110,441),(1110,496)],'a28156',12);line(d,[(1082,468),(1138,468)],'a28156',12)
  else:
   light(im,950,302,526,'598da4',.64)
   for i in range(64):
    x=r.randrange(1280);y=r.randrange(720)
    line(d,[(x,y),(x+178,y-49)],'243849',1)
   if k in ('knot','cloth','letter','paper'):
    poly(d,[(568,726),(661,249),(1212,60),(1280,84),(1280,720)],'192c3b')
    for i in range(45):
     x=r.randrange(711,1290)
     line(d,[(x,261),(x+82,700)],r.choice(['203242','102030']),r.randint(1,6))
    if k in ('letter','paper','knot'):
     poly(d,[(749,247),(1067,170),(1122,418),(800,486)],'100f1a')
     poly(d,[(746,236),(1060,163),(1116,402),(799,467)],'c09867')
     poly(d,[(746,236),(937,328),(1060,163)],'f0d197')
     line(d,[(746,236),(937,328),(1060,163)],'8f6042',4)
     line(d,[(799,466),(903,317)],'865d40',2)
     line(d,[(1116,402),(974,286)],'986844',2)
     for i in range(72):
      x=r.gauss(1010,15);y=r.gauss(347,12);b=r.randrange(2,12)
      D.Draw(im,'RGBA').ellipse((x-b,y-b,x+b,y+b),fill=(45,43,40,18))
     if k!='paper':poly(d,[(584,473),(1283,282),(1283,728),(584,728)],'102232')
    if k in ('cloth','knot'):
     poly(d,[(732,723),(674,437),(1138,311),(1290,360),(1290,690)],'364855')
     line(d,[(680,450),(1161,320)],'9ca59e',3)
     for j in range(30):
      x=700+j*17;line(d,[(x,454-(x-700)*.26),(x+15,481-(x-700)*.26)],'748185',2)
     for j in range(5):
      line(d,[(821,412+j*8),(900,456+j*6),(1007,364+j*10)],'b8976d' if j in (0,3) else '95765c',16)
     poly(d,[(890,421),(930,409),(955,445),(910,481),(878,460)],'d4b484')
     line(d,[(896,421),(921,451),(948,438)],'896a50',3)
 im=grain(im,11)
 mask=I.fromarray(np.interp(np.arange(W),[0,260,480,750,1090,W],[220,193,155,32,4,66]).astype('uint8')[None,:]).resize(im.size)
 im.paste('#050e1a',(0,0,W,H),mask)
 fall=I.fromarray(np.interp(np.arange(H),[0,120,550,720],[72,0,0,159]).astype('uint8')[:,None]).resize(im.size)
 im.paste('#040b15',(0,0,W,H),fall)
 return im
def lantern(im,x,y,z,t):
 d=D.Draw(im)
 def pt(a,b):return x+z*a,y+z*b
 def rect(a,b,c,e,h):d.rectangle((*pt(a,b),*pt(c,e)),fill='#'+h)
 d.arc((*pt(-69,-317),*pt(69,-110)),175,362,fill='#151619',width=6)
 rect(-49,-225,49,-53,'b75e22')
 for i in range(1,42):rect(i-44,-220,44-i,-55,'f49632' if i<13 else 'ffd373')
 light(im,x,y-132*z,int(297*z),'ff9b2f',.83+.08*sin(5*t))
 light(im,x,y-125*z,int(147*z),'ffeb8e',.92)
 for sg in (-1,1):
  line(d,[pt(48*sg,-234),pt(65*sg,-158),pt(53*sg,-46)],'211c20',int(9*z))
 for v,w in [(-249,39),(-232,65),(-55,58),(-38,67),(-20,77)]:
  rect(-w,v,w,v+17,'18191d');line(d,[pt(-w,v),pt(w,v)],'98653b',2)
 poly(d,[pt(-9,-94),pt(-12,-112),pt(5*sin(t*8),-149-sin(9*t)*11),pt(11,-108),pt(8,-94)],'fffee0')
def animate(base,k,t,u):
 im=base.copy();d=D.Draw(im)
 s=smooth(u)
 def pair(x,y,dist=42,p=1):
  spark(im,x,y,1,False,8);spark(im,x+dist,y-4,p,True,7)
 def on(x,p=1,r=6,c=False):spark(im,x,road(x)-24,p,c,r)
 if k in ('field','sunset'):
  x0=865 if k=='field' else 997
  for i in range(54):
   x=16+i*25;y=750;h=100+65*sin(i*.74)+35*cos(i*3)
   wheat(d,x,y,h,26+20*sin(t*1.22+i*.28),'211725')
  for i in range(2):
   wheat(d,x0+i*70,752,356-i*44,34+36*sin(t*.89+i*.46),'412028')
   wheat(d,x0+i*70+1,752,356-i*44,38+36*sin(t*.89+i*.46),'e5a349')
 elif k in ('ridge','post','part','child','walk','run','descend'):
  if k in ('ridge','post','child','part'):
   for i in range(8):
    x=615+i*43-28*u
    on(x,.67+.17*sin(t*2+i),3)
   if k=='child':
    on(940-209*s,1,4);on(755-41*s,1,6)
   else:
    on(1054-112*smooth((u-.64)/.36) if k=='part' else 1054,1,7)
   spark(im,1113,281,1,True,7)
  elif k=='walk':
   for i in range(9):
    x=677+41*i-358*u
    if x>566:on(x,.86,4)
   on(1034-328*u,1,8);spark(im,1113,281,1,True,7)
  elif k=='run':
   x=613+480*smooth(u*1.32)
   for j in range(8):on(x-j*6,(1-j/8)*.5,4)
   on(x,1,9)
  else:
   x=1093-523*smooth(u*2.75)
   pair(x,road(x)-31,14,.55)
   if t>=234:
    v=smooth((t-234)/2.8)
    spark(im,452+93*v,554-40*v,.9*v,False,5)
 elif k in ('threshold','return'):
  if k=='threshold':
   x=667+84*sin(pi*u)
   spark(im,x,527-36*sin(pi*u),1,False,8)
   a=781+211*(.62*smooth(u*1.62)+.38*smooth((u-.67)*4))
   spark(im,a,490-.36*(a-781),1-smooth((u-.86)*10),False,5)
  else:
   x=1041-152*s
   spark(im,765,470,1,False,8);spark(im,x,436+40*s,.88,False,5);spark(im,x+26,440+40*s,.75,False,3)
 elif k in ('empty','found'):
  if k=='empty':
   spark(im,787,429,1,False,7)
   for start in [149.5,155]:
    v=(t-start)/4
    if 0<v<1:
     z=255*v
     D.Draw(im,'RGBA').ellipse((787-z,428-z*.54,787+z,428+z*.54),outline=(253,218,146,int(120*(1-v))),width=2)
  else:
   spark(im,745+168*s,414+67*s,1,False,8)
   spark(im,979,502,smooth(u*3)*(.6+.13*sin(t*3)),True,7)
 elif k in ('cloth','knot'):
  for j in range(2):
   a=sin(t*2+j)*8+(18*s if k=='cloth' else 0)
   x=932+(-1)**j*(116+j*25)
   poly(d,[(906,451),(x+a,485+j*117),(x+12+a,471+j*118),(x+25+a,497+j*115),(940,445)],'ac8b65')
  light(im,918,435,210,'ffbf68',.27+.13*sin(t))
 elif k in ('letter','paper'):
  light(im,908,293,323,'ffce84',.26+.46*(s if k=='paper' else 1-s))
  spark(im,1013-59*s,365-44*s,.56,True,4)
 elif k in ('hold','eyes'):
  x=878+32*sin(u*4);y=326+79*smooth((u-.37)*6) if k=='hold' else 372
  light(im,x,y,375,'ce8239',.63)
  light(im,x+87,y-16,265,'80c4df',.55)
  spark(im,x,y,1,False,14)
  spark(im,x+98-57*s,y-31+15*s,.36+.61*s if k=='eyes' else .5,True,11)
  if k=='eyes':
   v=smooth((u-.44)*1.9)
   spark(im,x+60,y-2+34*v,v,True,4)
 elif k in ('lamp','still','bedside'):
  if k=='lamp':lantern(im,1100-236*s,574,1.43,t)
  if k=='bedside':
   lantern(im,798,485+106*s,1.04,t)
   if u>.64:poly(d,[(1279-423*smooth((u-.64)/.36),0),(1280,0),(1280,720),(1440-444*smooth((u-.64)/.36),720)],'080f1a')
  if k=='still':
   lantern(im,895,565,1.14,t)
   im=I.blend(im,I.new('RGB',im.size,'#060d17'),.83*smooth((u-.23)*1.74))
 elif k in ('meal','near','seat','end'):
  x=1030 if k=='meal' else 1030-65*smooth((t-345.3)/3) if k=='near' else 965 if k=='seat' else 886
  if k=='meal' and u<.52:x+=316*(1-smooth((u-.26)/.26))
  bowl(im,x,508,115 if k!='end' else 158)
  if k=='seat':
   v=smooth((t-350)/5)
   spark(im,727-118*v,363-107*v,.96,False,7)
   if t>=355:spark(im,540+32*smooth((t-355)/4),274,.86,False,5)
  if k!='end':
   for j in range(3):
    pts=[(704+26*j+sin(v*.042+t*1.5+j)*v*.137+v*.054,477-v) for v in range(0,118,3)]
    D.Draw(im,'RGBA').line(pts,fill=(255,230,201,int(38+13*sin(t*1.7+j))),width=3)
  line(d,[(521,621),(818,577)],'ac7246',6);line(d,[(525,632),(820,587)],'bc8158',5)
 for i in range(55):
  x=(i*317+t*(4+4*sin(i*.7))+sin(i+t*.44)*15)%1280
  y=(i*61-t*(3+i%7)+12*cos(i+t*.32))%720
  p=(.5+.5*sin(t*.67+i))**2
  if i%8==0:light(im,x,y,8,'ffd581',.59*p)
  elif p>.45:oval(d,(x,y,x+1,y+1),'bda577')
 return im


@lru_cache(None)
def font(n,b=False):return F.truetype('C:/Windows/Fonts/'+('STZHONGS.TTF' if b else 'STKAITI.TTF'),n)
@lru_cache(96)
def caption(who,txt):
 a=I.new('RGBA',(740,310));d=D.Draw(a)
 if who=='片名':
  d.text((24,32),'崖  边  戍  卒',font=font(26,True),fill='#e2bf84')
  line(d,[(24,81),(278,81)],'b58957',2)
  d.text((15,91),'换 班',font=font(112),fill='#fff2d5')
  d.text((24,243),'林 霰   ·   第 四 卷',font=font(23,True),fill='#cec1ab')
 else:
  if who!='-':
   line(d,[(23,54),(57,54)],'eeb067',2)
   d.text((73,35),who,font=font(30,True),fill='#aee6ed' if who=='林霰' else '#f7cd91',stroke_width=1,stroke_fill='#0c1721')
  ft=font(42 if len(max(txt.splitlines(),key=len))<=13 else 38,True)
  d.multiline_text((20,91),txt,font=ft,fill='#fff6e4',spacing=18,stroke_width=1,stroke_fill='#0a1422')
 return a
def frame(base,k,t,u):
 im=animate(base,k,t,u)
 # Keep the camera centered on the prop as the landscape moves.
 near=k in ('post','child','run','empty','found','sunset','near','return','end')
 scale=(.16 if near else .02)+(.082 if k in ('run','found','still','end') else .042)*(1-u if k in ('ridge','walk','part','meal','lamp','descend','seat') else u)
 cx=987 if near else 800;cy=400
 box=(cx*scale,cy*scale,W-(W-cx)*scale,H-(H-cy)*scale)
 im=im.resize((W,H),I.Resampling.BILINEAR,box=box)
 for a,b,who,txt in caps:
  if a<=t<b:
   layer=caption(who,txt)
   opacity=smooth(min(t-a,b-t)/.44)
   im.paste(layer,(66,211 if who=='片名' else 226),layer.getchannel('A').point([int(v*opacity) for v in range(256)]))
   break
 fade=min(smooth(t/1.25),smooth((374.5-t)/1.35),1)
 if fade<1:im=I.blend(I.new('RGB',im.size,'#030910'),im,fade)
 return im
def sample():
 sheet=I.new('RGB',(4*384,7*216))
 for i,(a,b,k) in enumerate(shots):
  u=.44
  im=frame(build(k),k,a+(b-a)*u,u)
  sheet.paste(im.resize((384,216)),(i%4*384,i//4*216))
 sheet.save(cache/'survey.jpg',quality=91)
def movie(shot):
 a,b,k=shot
 tag=hashlib.sha256(Path(__file__).read_bytes()+(root/'分镜.txt').read_bytes()).hexdigest()[:8]
 path=cache/(tag+'_'+k+'.mp4')
 if path.is_file():return path
 base=build(k)
 cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-s','1280x720','-r','24','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-threads','2','-preset','veryfast','-crf','19','-maxrate','1800k','-bufsize','3600k','-video_track_timescale','24000',str(path.with_suffix('.part.mp4'))]
 enc=sp.Popen(cmd,stdin=sp.PIPE)
 n=round((b-a)*FPS)
 for i in range(n):
  t=a+i/FPS
  enc.stdin.write(frame(base,k,t,i/n).tobytes())
 enc.stdin.close()
 if enc.wait():raise RuntimeError(k)
 path.with_suffix('.part.mp4').replace(path)
 print(k,'ok',flush=True)
 return path
if __name__=='__main__':
 script()
 if 'sample' in sys.argv:sample()
 else:
  with ProcessPoolExecutor(4) as workers:files=list(workers.map(movie,shots))
  manifest=cache/'concat.txt'
  manifest.write_text(''.join("file '"+f.name+"'\n" for f in files),encoding='utf8')
  sp.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(audio),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','224k','-movflags','faststart','-metadata','title=换班 · 崖边戍卒',str(out/'film.mp4')],check=True)

