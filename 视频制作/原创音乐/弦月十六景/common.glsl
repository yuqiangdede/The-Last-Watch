#version 430
uniform float t,q,seed,fade,heading;
uniform int s;
uniform vec4 a,b;
uniform vec3 ink,dye,fire,ice;
uniform vec3 moon;
uniform sampler2D paper;
#define PI 3.14159265
#define TAU 6.2831853
#define en a.x
#define low a.y
#define mid a.z
#define hi a.w
#define pitch b.x
#define hit b.y
#define breath b.w
float h(float n){return fract(sin(n*33.431+seed)*17471.123);}
vec2 dir(float x){return vec2(cos(x),sin(x));}
vec2 rot(vec2 p,float x){vec2 r=dir(x);return mat2(r.x,r.y,-r.y,r.x)*p;}
float sat(float v){return clamp(v,0.,1.);}
float bell(float x){return exp(-x*x);}
vec2 clip(vec2 p){return vec2(p.x*1.125,-2.*p.y);}
float noise(vec2 p){return textureLod(paper,p,0.).x;}
vec2 anchor(){return moon.xy+vec2(.071*sin(t*.046+seed)+.13*(q-.5),.038*cos(t*.069)+.14*(q-.5));}
