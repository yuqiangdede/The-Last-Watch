from film import *
Path('frames').mkdir(exist_ok=True)
out=sp.Popen('ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 12 -i - -r 24 -c:v libx264 -threads 6 -preset veryfast -crf 19 -pix_fmt yuv420p picture.mp4'.split(),stdin=sp.PIPE)
F=font(35);S=font(26);H=font(63)
for k in tl:
 i,m,start,end,N,n,x=k;print(i,m,flush=True)
 im=draw(k);r=random.Random(i)
 snow=[(r.random()*1350,r.random()*730,r.random()) for j in range(137)]
 for j in range(N):
  t=j/N;u=t if i%2 else 1-t
  z=.99-.079*u;left=(1-z)*922;top=(1-z)*370
  img=im.resize((1280,720),Image.Resampling.BILINEAR,(left,top,left+1280*z,top+720*z))
  d=ImageDraw.Draw(img,'RGBA')
  def point(a,b,c):
   for w in [31,20,11,5]:d.ellipse((a-w,b-w,a+w,b+w),c+(int(690/w),))
  if m=='路':
   for h in range(1 if i<36 or i in (49,72) else 2):
    p=t*.78+.13-h*.089
    if i in [36,49]:p=1-p
    point(613+p*466,690-p*175,[(255,183,73),(127,222,247)][h])
  if m=='台':d.line([(825+a,351+math.sin(a*.32+j)*math.sin(a*.043)*math.sin(t*math.pi)*(21 if n else 3)) for a in range(228)],ice,2)
  if i in (62,63,64,74):
   d.polygon([(922,90),(991,90),(971,236),(1001,307),(947,427),(940,320),(916,267),(936,210)],ink)
   d.line([(991,90),(971,236),(1001,307),(947,427)],ice,3)
   p=min(1,t*2.4) if i==64 else 0
   u=847+52*p;v=550-56*p
   if i==74:u=890;v=497
   point(u,v,(255,180,60));point(u+77,v-30,(105,212,255))
   d.text((u-60,v+26),'陈渡',fill=gold,font=S);d.text((u+79,v-20),'林霰',fill=ice,font=S)
   if i==63:
    d.polygon([(955,287),(724,503),(833,515)],(245,225,149,int(60*math.sin(t*math.pi))))
    d.polygon([(701,534),(731,495),(810,490),(850,534)],ink)
   if i==64:
    q=min(1,max(0,(t-.29)*4))
    d.polygon([(912,228+41*q),(985,214+41*q),(972,241+41*q),(933,244+41*q)],'#d6e5eb')
    for h in range(34):
     b=239+q*(h*3+40);a=918+h*2;d.ellipse((a,b,a+4,b+5),ice)
   if i==74:
    d.line([(951,263),(978,263),(1004,290+15*math.sin(t*9))],ice,5)
  if i==52:
   y=int(255*max(0,1-t*1.7));d.polygon([(635,499-y),(1245,365-y),(1280,558),(655,673)],'#493528')
  if i==78 and t<.27:d.rectangle((656,149,1194,565),(2,12,20,int(225*(1-t/.27))))
  if i==82 and t>.74:d.rectangle((0,0,1280,720),(0,0,0,int(255*(t-.74)/.26)))
  if m=='亮':point(969,189,(255,211,106));d.rectangle((0,0,1280,720),(255,195,89,int(t*47)))
  if m=='新':
   for a in [0,1]:
    p=max(0,t-a*.19);b=150+700*p*p;d.ellipse((1070-180*p,b,1085-180*p,b+13),ink)
  if m=='纸':d.line((805,349+103*(i==18),805+min(1,t*2)*278,349+103*(i==18)),rust,3)
  for a,b,c in snow:
   a=(a+j*(.6+c*2))%1350;b=(b+j*(.4+c))%730
   if m=='火':b=720-b
   d.line((a,b,a+c*3,b+c*2),(250,233,200,int(25+100*c)),1+int(2*c))
  d.rectangle((0,0,1280,41),'black');d.rectangle((0,678,1280,720),'black')
  if j<3 or j>N-4:d.rectangle((0,0,1280,720),(2,7,12,int(112*(1-min(j,N-j-1)/3))))
  if 1<j<N-1:
   d.line((87,292,133,292),gold,3)
   if n:d.text((150,277),n,font=S,fill=gold)
   for h,l in enumerate(x.split('|')):d.text((83,324+h*(85 if not i else 54)),l,font=H if not i and not h else F,fill=gold if not i and h else '#fff2d9',stroke_width=1,stroke_fill=ink)
  if j==N//2:img.resize((320,180)).save(f'frames/{i:02}.jpg')
  out.stdin.write(img.tobytes())
out.stdin.close();assert out.wait()==0
