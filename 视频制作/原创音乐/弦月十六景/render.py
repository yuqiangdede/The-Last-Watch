from paint import *
# pack four consecutive luma or NV12 chroma bytes per RGBA pixel before GPU readback
compress=program(tri,'''#version 430
uniform sampler2D img;
out vec4 frag;
vec3 rgb(ivec2 p){return texelFetch(img,p,0).rgb;}
float Y(vec3 p){return dot(p,vec3(.2126,.7152,.0722));}
vec2 chroma(ivec2 p){
 vec3 a=(rgb(p)+rgb(p+ivec2(1,0))+rgb(p+ivec2(0,1))+rgb(p+ivec2(1,1)))*.25;
 return vec2(.50196)+vec2(.47343,.55781)*(a.br-Y(a));
}
void main(){
 ivec2 p=ivec2(gl_FragCoord.xy);p.x*=4;
 if(p.y<1080){
  frag=.062745+.858824*vec4(Y(rgb(p)),Y(rgb(p+ivec2(1,0))),Y(rgb(p+ivec2(2,0))),Y(rgb(p+ivec2(3,0))));
 }else{
  p.y=(p.y-1080)*2;
  frag=vec4(chroma(p),chroma(p+ivec2(2,0)));
 }
}''')
compress[0]['img'].value=3
packed=ctx.framebuffer([ctx.texture((W//4,H*3//2),4)])
def frame(i):
 paint(i)
 packed.use()
 dst.use(3)
 compress[1].render(vertices=3)
 return packed.read(components=4)
def encode(n,trial):
 item=timeline[n]
 choose(n)
 name='sample' if trial else '%02d'%n
 final=Path('work/'+name+'.mp4')
 if final.exists() and not trial:return
 tmp=final.with_suffix('.tmp.mp4')
 proc=sp.Popen('ffmpeg -hide_banner -loglevel error -y -f rawvideo -pix_fmt nv12 -s 1920x1080 -r 24 -i - -an -c:v h264_nvenc -preset p4 -rc vbr -cq 18 -b:v 6M -maxrate 15M -bufsize 30M -g 96 -colorspace bt709 -color_primaries bt709 -color_trc bt709'.split()+[str(tmp)],stdin=sp.PIPE)
 start=time.time(); count=360 if trial else item['end']-item['start']
 for i in range(count):
  proc.stdin.write(frame(i))
  if i==72 or (i and i%1200==0):print(n,i,round((i+1)/(time.time()-start),2),'fps',flush=True)
 proc.stdin.close()
 if proc.wait()!=0:raise RuntimeError()
 tmp.replace(final)
 print(name,count,round(count/(time.time()-start),2),flush=True)
if __name__=='__main__':
 if len(sys.argv)>1:encode(0,True)
 else:
  for n in range(16):encode(n,False)