out vec4 color;
uniform int kind;
uniform vec4 notes[16];
void main(){
 int id=gl_InstanceID;
 float n=float(id),z=h(n+4.),w=h(n+192.),j=h(n+137.)-.5;
 float u=float(gl_VertexID/2)/399.;
 float side=float(gl_VertexID%2)*2.-1.;
 float g=float(id%3),k=g-1.,x=u*2.-1.,l=u*TAU;
 float phase=.192*t+seed+.46*sin(t*.071)+.44*pitch;
 float y=.042*sin(phase+x*3.);
 float swell=.48+.49*breath+.26*mid;
 float drift=.021*sin(phase*.41+g*4.)+.045*(pitch-.45);
 float F=.5+.5*sin(.15*t+g*2.+x*3.);
 float width=.00056;
 vec2 p,normal=vec2(0.,1.);
 vec3 c=mix(ice,dye,w*.62);
 float power=(.072+.21*w*w)*(.52+.73*mid+.17*hi);
 float dist=j*(.055+.084*en);
 if(id%3==1)c=mix(fire,ice,w*.3);
 if(id%3==2)c=mix(dye,ice,.34+w*.41);
 if(kind==0){
  float ang=l+phase*.35+g*2.09;
  float f=sin(phase*.75+x*(4.+.4*k)+k*1.8+j*.7);
  float thick=dist*(.8+.74*sin(phase*.68+3.*x+g))+.009*sin(z*8.+x*7.+phase);
  float r=0.;
  vec2 M=anchor();
  if(s==0){
   p=vec2(x,.012+.12*k*cos(x*3.8+phase*.57)+swell*.108*f+thick+y);
  }else if(s==1){
   p=vec2(.67*x+.33*sin(x*3.+phase*.35)+k*.26+thick+x*.27,-x*.72);
   normal=vec2(1.,0.);
  }else if(s==2){
   p=vec2(x,-.085+x*.26+thick+.065*f*swell+.105*k*cos(x*2.+phase*.3)+.036*sin(7.*x-phase));
  }else if(s==3||s==9){
   // Two incomplete silken orbits, oval and off centre
   ang=l*.94+g*2.1+phase*.46;
   r=.235+thick+.063*sin(3.*ang+g+phase*.54)*swell+.044*k;
   normal=dir(ang);
   p=vec2(.12*k,0.)+rot(normal*vec2(1.69,.86)*r,(s==9?-.65:.32)+.19*sin(phase*.39)+.34*k);
   if(s==9)p.x+=k*.13;
  }else if(s==4||s==14){
   ang=l+.05*phase;
   float ax=.27+.13*k+.026*cos(phase+g)+thick*.54;
   normal=dir(ang);
   p=vec2(M.x,-.205)+normal*vec2(1.78,.32)*ax+vec2(.014*sin(9.*l+phase),.005*f);
   if(s==14){p.y+=.14+.34*pow(abs(x),2.);p.x+=k*.06;}
  }else if(s==5){
   float m=.23+.11*sin(phase*.54);
   p=vec2((k==0.?1.:-1.)*(.025+m*x*x)+.078*f*swell+thick+k*.12*sin(x*3.+phase*.4),x*.7);
   normal=vec2(1.,0.);
  }else if(s==6){
   float v=l*.8+phase*.37+g*2.1;
   normal=dir(v);
   p=vec2(k*.25,.09*sin(g+phase*.61))+normal*(.083+.38*u+.081*sin(2.*v+phase)*swell+thick)*vec2(1.2,.72);
  }else if(s==7||s==13){
   float waves=.1*cos(x*5.-phase+k*1.3)+.036*sin(x*11.-phase*1.5+g);
   p=vec2(x,-.12+thick+.07*k+swell*waves);
   p.x+=.11*swell*sin(x*5.-phase+k*1.3);
   if(s==13)p.y+=.13*x+.108*cos(x*3.-phase*.37);
  }else if(s==8){
   ang=l*.91+phase*.21+g*.45;
   normal=dir(ang);
   r=(.12+.075*g+thick+.042*swell*sin(ang*2.+phase*.53));
   p=M+normal*vec2(1.18,1.)*r;
  }else if(s==10){
   p=vec2(x,.18*x+.052*k+.147*sin(x*3.7+phase-g*.5)*swell+thick+.06*sin(x*6.+phase*1.37+j));
  }else if(s==11){
   float flank=k<0.?-1.:1.;
   p=vec2(flank*(.165+.18*x+.08*sin(phase*.5+x*3.)+thick)+.12*k,x*.69+.076*f);
   normal=vec2(1.,0.);
  }else if(s==12){
   ang=l*.93+.06*phase+g*1.25;
   normal=dir(ang);
   r=.205+.075*k+thick*.51+.038*swell*cos(ang*5.+phase*.85+.3*g);
   p=M+normal*r*vec2(1.48,1.);
  }else{
   p=vec2(x,-.055+.24*k*(1.-q)*sin(x*3.+phase*.3)+.114*f*swell+thick+y);
   p.y=mix(p.y,-.15+.024*f+thick*.27,smoothstep(.68,1.,q));
  }
  p.y+=drift;
  float lift=smoothstep(.2,.58,q)*(1.-smoothstep(.75,.99,q));
  p.y+=.062*k*lift*sin(l+phase*.22);
  if(s==11)p.y-=.28*smoothstep(.62,.93,q);
  if(s==5)p.x+=k*.27*(1.-smoothstep(.1,.72,q));
  if(s==10)p.y+=k*.17*(1.-smoothstep(.25,.8,q));
  if(s==15)p.y=mix(p.y,-.15+.007*f,smoothstep(.88,1.,q));
  float fil=noise(vec2(.1*n+seed,u*.77+.023*t));
  p+=normal*(.004*(fil-.5)+.0015*sin(u*35.+n+.68*t));
  power*=pow(max(.001,sin(PI*u)),.61)*(.22+fil*1.21)*(.44+.56*F);
  if(id%17<2){c=mix(fire,ice,.16);power*=3.7;width=.001;}
  if(id%6==0){width=.0045;power*=.10;}
  if(id%19==0){width=.018;power*=.054;}
  power*=1.+1.85*bell((u-fract(t*.11+z))/.064)*hi;
  p+=normal*side*width;
 }else{
  vec4 note=notes[id/3];
  float age=t-note.x,amp=note.y;
  float rad=.012+.075*age+.018*k;
  vec2 source=note.zw;
  if(s==4||s==8||s==12||s==14)source=mix(source,anchor(),.64);
  if(s==1||s==7||s==13||s==14)source.y=-.24+.11*source.y;
  float ang=l+g*.24;
  normal=dir(ang);
  float wave=1.+.03*sin(ang*5.+phase+z*7.);
  if(s==1||s==7||s==13||s==14)normal.y*=.21;
  p=source+normal*(rad*wave+side*.00083);
  power=amp*exp(-age*1.32)*(.56+.78*hi)*(.5+.5*cos(l*2.+g+phase))*(k==0.?1.:.5);
  if(age<0.||age>4.)power=0.;
  c=mix(fire,ice,.4);
 }
 gl_Position=vec4(clip(p),0.,1.);
 color=vec4(c*power,1.);
}
