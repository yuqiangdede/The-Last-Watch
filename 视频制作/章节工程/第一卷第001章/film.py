from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,math,json,subprocess as sp
from pathlib import Path
rows=[l.split(' ',2) for l in Path('剧本.txt').read_text('utf8').splitlines()]
def stamp(t):
 t=round(t*1000);return '%02d:%02d:%02d,%03d'%(t//3600000,t//60000%60,t//1000%60,t%1000)
t=0;subs=[];tl=[]
for i,(m,n,x) in enumerate(rows):
 a=round(max(2.2,len(x)/5.9+.72)*12) if i else 52
 b=t+a/12
 txt=(n+' · ' if n else '')+x.replace('|','\n')
 subs.append(f'{i+1}\n{stamp(t+.13)} --> {stamp(b-.12)}\n{txt}\n')
 tl.append([i,m,t,b,a,n,x]);t=b
Path('sub.srt').write_text('\n'.join(subs),'utf8')
Path('timeline.json').write_text(json.dumps(tl,ensure_ascii=False,indent=1),'utf8')
print(len(rows),t,flush=True)
def font(sz):return ImageFont.truetype('C:/Windows/Fonts/simkai.ttf',sz)
gold='#edbc78';ice='#abd6de';dark='#081522';ink='#030c16';rust='#ad593c'
Y,X=np.mgrid[0:720,0:1280]
rng=np.random.default_rng(8)
noise=rng.normal(0,3,X.shape)
def draw(k):
 i,m,start,end,N,n,x=k
 r=random.Random(i//3);warm=m in '火棚袋绳亮'
 h=np.exp(-((X-943)**2+(Y-280)**2)/157000)
 im=Image.fromarray(np.clip(np.array([5,13,23])+h[:,:,None]*([229,139,65] if warm else [103,150,161])+noise[:,:,None],0,255).astype('uint8'))
 d=ImageDraw.Draw(im)
 def L(p,c,w=2):d.line(p,c,w,joint='curve')
 def P(p,c):d.polygon(p,c)
 def O(a,b,u,v,c,w=0):d.ellipse((a-u,b-v,a+u,b+v),fill=None if w else c,outline=c,width=w or 1)
 def R(a,b,u,v,c):d.rectangle((a,b,u,v),c)
 O(992,204,47,47,'#ffdeb1' if warm else '#bbd3d0')
 for j,c in enumerate(['#4b656d','#304855','#1c3342','#102533','#091927',dark]):
  pts=[];z=0
  for a in range(0,1290,5):
   z=.9*z+r.uniform(-6,6);pts.append((a,293+62*j+z+57*math.sin(a/92+j*4)+30*math.cos(a/44+j)))
  P(pts+[(1290,730),(0,730)],c);L(pts,ice if j==0 else '#49616b',1)
 if m in '牙亮山':
  P([(610,720),(860,430),(970,178),(996,212),(1015,324),(1130,476),(1280,420),(1280,720)],dark)
  P([(970,178),(996,212),(1015,324),(982,263),(960,292)],gold if m=='亮' else '#506875')
 if m in '路松':
  L([(590,710),(1080,525),(816,426),(978,372)],'#526570',19)
  for j in range(12):
   a=625+j*37;b=678-j*14;L((a,b,a,b-44),ink,8);L((a,b-36,a+37,b-50),ink,3)
 if m in '松墙缝蛛断':
  for j in range(5):
   a=992+j*44;P([(a-115,720),(a,85+j*26),(a+112,720)],ink)
   for b in range(175+j*26,630,45):P([(a,b-65),(a-(b-60)*.27,b+30),(a,b),(a+61,b+20)],dark)
  if m!='松':
   for j in range(5):
    for a in range(465-(j%2)*115,1300,239):
     b=274+j*86;P([(a,b),(a+222,b-6),(a+233,b+68),(a+6,b+83)],'#233743');L((a,b,a+222,b-6),'#81969c')
 if m in '棚照':
  R(735,310,1120,525,dark);R(795,348,871,525,gold);R(930,362,1053,421,'#cf8954')
  for a in range(940,1053,25):L((a,362,a,421),dark,6)
  P([(668,320),(894,190),(1172,320)],ink);L([(668,320),(894,190),(1172,320)],ice,7)
  if m=='照':
   for a in [931,1043]:
    for j in range(15):O(a+j%5*19,516-j//5*19,9,9,'#b37b50')
    L((a+39,452,a+39,530),ink,7)
   d.rectangle((652,145,1198,568),outline=ice,width=3)
   for b in range(149,565,5):L((655,b,1195,b),dark,1)
 if m in '盐袋':
  P([(729,317),(943,256),(1105,373),(1027,545),(800,488)],'#896849')
  for j in range(35):L((748+j*5,327-j,818+j*5,487+j),'#674c38')
  O(845,442,96,32,ink)
  for j in range(1450):
   a=r.gauss(850,78);b=r.uniform(434,596);d.point((a+(b-434)*.6,b),r.choice([ice,'white',gold]))
 if m in '靴泥印新':
  if m=='靴':
   P([(805,142),(957,150),(938,389),(1082,441),(1100,502),(788,502)],ink)
   L((788,502,1100,502),'#82654b',13)
   for a in range(833,934,15):L((a,330,a+8,359),gold,4)
  else:
   for j in range(2400):O(r.gauss(938,134),r.gauss(404,98),r.randrange(1,6),2,r.choice([rust,'#713729','#60362c']))
   O(928,330,78,113,ink)
   for b in range(257,415,29):L([(869,b),(928,b+28),(985,b)],'#754839',12)
   if m!='印':O(928,506,62,56,ink);L((879,501,978,501),rust,10)
   else:P([(624,499),(1245,365),(1280,558),(655,673)],'#493528')
 if m=='辙':
  for a in [780,1150]:
   for j in range(40):
    q=j/40;u=948+(a-948)*q;v=341+q*q*374;L((u-42*q,v,u+42*q,v+4),rust,int(1+11*q))
    L((u,v,u+18*q,v),ice)
 if m=='桩':
  R(835,217,952,567,'#442f26');O(893,217,59,24,'#926e48')
  for j in range(6):L((796,301+j*10,982,326+j*9),gold,6)
 if m=='纸':
  P([(745,214),(1124,179),(1151,504),(775,546)],'#d3be97')
  for j,label in enumerate(['原定换岗','昨夜改时']):
   d.text((820,282+j*103),label,font=font(45),fill='#49382c')
 if m=='铜':
  O(925,207,67,114,gold,5)
  P([(810,203),(1045,203),(1045,487),(1004,534),(810,534)],'#c78b50')
  R(820,213,1031,480,'#64402a');O(925,236,11,11,ink);d.text((889,265),'林\n霰',font=font(74),fill='#ffda94')
 if m=='台':
  L((1020,338,1065,99),ink,12);R(790,281,1086,577,ink);R(820,316,1055,387,'#275353')
  for b in range(422,548,14):L((828,b,1046,b),'#33434a',5)
 if m=='壶':
  O(920,399,147,173,'#34444b');O(920,399,137,163,'#ac976e',4);R(878,182,962,287,'#5f5644');R(869,173,970,207,gold)
 if m in '绳断':
  for j in range(9):
   if m=='绳':O(907+j*5,380+j*8,172-j*6,111-j*4,'#cb9458',6)
   else:L([(629,490+j*3),(808,325+j*3),(934,356+j*3)],gold,2);L((1019,383+j*3,1220,450+j*3),gold,2)
  if m=='断':L([(821,315),(837,359),(859,334),(862,373)],'white',6)
 if m=='火':
  for j in range(38):
   a=r.randint(783,1057);P([(a-22,535),(a+19,535),(a+r.randint(-40,60),r.randint(253,471))],r.choice([rust,gold,'#f08a37']))
 if m in '壳蛛':
  if m=='蛛':
   for a in [-1,1]:
    for j in range(4):
     pts=[(922,387),(922+a*(141+j*29),237+j*75),(922+a*(181+j*33),348+j*83)];L(pts,ink,19);L(pts,ice,2);O(*pts[1],12,12,ink)
  O(922,375,148,95,ink);O(922,375,143,89,'#426573',4)
  if m=='壳':P([(774,328),(885,387),(945,357),(1077,422),(1091,527),(759,517)],dark);L([(774,328),(885,387),(945,357),(1077,422)],'#50ceff',5)
  else:O(922,354,49,49,'#317a91');L([(921,298),(902,346),(935,358),(909,410)],ink,11)
 shade=Image.fromarray(np.broadcast_to(np.clip((770-X)*.41,0,224).astype('uint8'),X.shape))
 im.paste((3,10,19),(0,0,1280,720),shade)
 return im
