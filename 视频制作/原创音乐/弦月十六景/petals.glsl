uniform vec4 notes[16];
out vec4 color;
out vec2 local;
flat out float shape;
void main(){
 int id=gl_InstanceID;
 float n=float(id),z=h(n+401.),w=h(n+181.),j=h(n+72.);
 vec2 st=vec2((gl_VertexID%2)*2-1,(gl_VertexID/2)*2-1);
 float phase=.19*t+seed;
 float power=.26+z*.68;
 float sz=.0006+.0018*w*w;
 vec2 dims=vec2(sz);
 float angle=phase+n;
 vec2 p=vec2(2.*fract(w+.007*t*(.1+j)) -1.,fract(z-t*(.012+j*.026))-.5);
 p.x+=.09*sin(p.y*7.+phase+j*6.);
 p.y+=.055*sin(p.x*6.+phase+w);
 vec3 c=mix(ice,fire,h(n+862.));
 shape=0.;
 if(id<3072){
  power*=.22+.44*hi+.21*cos(phase*4.+37.*z);
  if(s==1&&id<950){angle=1.28;dims=vec2(.018*j+.002,.00062);power*=.77;shape=1.;p.y=fract(z-.21*t*(.5+w))-.5;p.x=2.*fract(j-.04*t)-1.;}
 }else if(id<3264){
  shape=2.;
  float life=fract(z+.019*t*(.36+w));
  p=vec2(2.*life-1.,.18*sin(5.*life+phase+j*3.)+.52*(w-.5));
  if(s==1||s==5||s==11)p=vec2(j*1.8-.9+.12*sin(phase+w*8.),.59-life*1.2);
  if(s==3||s==6||s==8||s==9||s==12){
   float ang=z*TAU+t*(.091+w*.052);
   p=anchor()+dir(ang)*vec2(1.65,1.)*(.19+.25*j+.065*sin(4.*ang+phase));
   angle+=ang;
  }
  angle+=w*t*.31;
  dims=vec2(.003+.019*pow(j,3.),.001+.008*w*j);
  power*=.37+.67*mid+.26*sin(angle);
  c=mix(fire,ice,j*.43);
 }else{
  int m=id-3264;
  vec4 note=notes[m/32];
  float age=max(0.,t-note.x);
  vec2 source=note.zw;
  if(s==4||s==8||s==12||s==14)source=mix(source,anchor(),.64);
  if(s==1||s==7||s==13||s==14)source.y=-.24+.11*source.y;
  angle=TAU*w;
  p=source+dir(angle)*(.005+age*(.024+.14*j));
  p.y+=age*(.05-.051*age);
  power=note.y*exp(-age*1.44)*(1.+hi)*(.5+w);
  dims*=1.+1.7*note.y;
  if(m%32==0){p=source;dims=vec2(.022);power*=.8;}
  if(m%32==1){p=source;dims=vec2(.035,.00087);angle=.03;shape=1.;}
  if(m%32==2){p=source;dims=vec2(.015,.00075);angle=1.59;shape=1.;}
  if(age>3.)power=0.;
  c=mix(fire,vec3(1.,.86,.65),.4);
 }
 local=st;
 color=vec4(c*power,1.);
 gl_Position=vec4(clip(p+rot(st*dims,angle)),0.,1.);
}
