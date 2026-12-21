in vec2 uv;
out vec4 frag;
void main(){
 vec2 p=(uv-.5)*vec2(1.777778,-1.);
 vec2 v=p-anchor();
 float r=length(v),R=moon.z*(.91+.13*breath+.025*low);
 float mist=noise(p*.45+vec2(.006*t,seed))-.5;
 float y=p.y+.038*sin(p.x*4.+.12*t)+.18*mist;
 float grain=noise(p*1.5+vec2(0,.003*t));
 vec3 col=ink*(.73+.18*p.y)+dye*(.14+.53*exp(-abs(y)*3.)+.16*en)*(.23+grain*1.08+mist);
 col+=fire*(.065+.09*mid)*exp(-r*3.4)*(.7+mist);
 if(s==15)R*=1.-.83*smoothstep(.8,.995,q);
 float d=r-R;
 float m=1.-smoothstep(-.001,.001,d);
 float e=1.;
 if(s==0||s==3||s==5||s==9||s==12||s==14){
  e=smoothstep(-.001,.001,length(v-vec2(R*(.12+.85*abs(2.*q-1.)),R*.13))-R*.96);
 }
 float paperTone=.55+.42*grain+.14*mist;
 float mask=(s==1||s==4||s==8||s==12||s==14)? .09:1.;
 vec3 light=mix(fire,ice,.13+.13*sin(seed));
 col+=light*(.14+low*.095)*exp(-abs(d)*16.);
 col+=light*exp(-abs(d)*490.)*(.75+.35*hit);
 col=mix(col,light*paperTone*(.87+.18*en)+col*.27,m*e*mask);
 float rr=abs(r-R*(1.16+.12*cos(.175*t)+.035*low));
 col+=ice*.3*exp(-rr*820.)*smoothstep(.42,.64,grain);
 float phi=atan(v.y,v.x);
 if(s==0||s==6||s==8||s==12||s==9||s==14){
  float lobes=(s==12?5.:s==6?9.:s==0?16.:7.);
  for(int j=0;j<4;j++){
   float l=float(j);
   float pet=abs(sin(phi*lobes*.5+t*.12+l*.36+.26*sin(t*.41+l)));
   float arc=R*(.54+.15*l)+(.038+.053*mid+.027*en)*pet;
   float delta=abs(r-arc);
   col+=light*(.35*exp(-delta*560.)+.058*exp(-delta*64.))*(.52+.6*grain);
  }
 }
 if(s==2||s==10||s==15){
  float spokes=pow(abs(cos(phi*86.+t*.2)),14.);
  col+=fire*spokes*(.34+.45*hi)*exp(-abs(d)*34.)*smoothstep(.0,.011,d);
 }
 // Long veils of ink and the dark edges of folded paper
 for(int i=0;i<4;i++){
  float j=float(i);
  vec2 w=vec2(p.x,.0)+vec2(seed+2.*j+t*(.007-j*.003),j*.34);
  float ridge=-.01-j*.094+.08*sin(4.1*w.x+j)+(.68-.08*j)*(noise(w*vec2(.41,.04))-.5)+.009*(grain-.5);
  if(s==2||s==10||s==11)ridge+=p.x*(s==2?.21:-.23);
  if(s==1||s==5||s==8||s==12||s==14)ridge-=.25;
  float dy=p.y-ridge+.04*breath;
  vec3 fold=ink*.6+dye*(.12+.34*grain+.07*en)*exp(-abs(dy)*7.);
  col=mix(col,fold,(1.-smoothstep(-.003,.003,dy))*.61);
  col+=ice*exp(-abs(dy)*350.)*.08*(.3+grain);
 }
 if(s==1||s==4||s==7||s==11||s==13||s==14||s==15){
  float rip=noise(p*vec2(.95,16.)+vec2(.019*t,-.13*t));
  float hgt=p.y+.155+.012*sin(t*.21);
  float xx=v.x+.31*(rip-.5)+.065*sin(p.y*120.+t*.8);
  float glow=bell(xx/(.1+.23*abs(hgt)))*exp(-abs(hgt)*3.);
  col=mix(col,ink+(.22+.42*rip)*dye+light*glow*(.07+.85*smoothstep(.56,.84,rip)),.9*(1.-smoothstep(-.004,.004,hgt)));
 }
 frag=vec4(col,1);
}
