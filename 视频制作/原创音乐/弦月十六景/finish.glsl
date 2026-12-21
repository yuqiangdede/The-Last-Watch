uniform sampler2D scene,letters;
in vec2 uv;
out vec4 frag;
void main(){
 vec2 d=uv-.5;
 vec3 c=texture(scene,uv).rgb;
 vec3 glow=textureLod(scene,uv,4.).rgb;
 c+=.21*glow+.13*textureLod(scene,uv,6.).rgb;
 float vign=1.-.89*dot(d,d);
 c=1.-exp(-c*vign*1.37);
 float g=fract(52.982*fract(dot(gl_FragCoord.xy+floor(t*8.),vec2(.06711056,.00583715))))-.5;
 c+=g*.024;
 if(heading>.001){
  float shadow=exp(-dot(d,d)*8.);
  c*=1.-heading*.72*shadow;
  vec4 text=texture(letters,uv);
  c=mix(c,text.rgb,text.a*heading);
 }
 frag=vec4(c*fade,1.);
}