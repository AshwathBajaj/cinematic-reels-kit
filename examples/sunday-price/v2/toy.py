import moderngl as gl,numpy as np,cv2 as cv,sys,time
from pathlib import Path
ctx=gl.create_standalone_context()
W,H=720,1280
anim=np.load('anim.npz');M=anim['m'];C=anim['c']
vs="""#version 330
in vec3 p,n,col;in float id;
uniform mat4 vp,sun;uniform sampler2D pose;
out vec3 N,P,K,S;
void main(){
 vec4 a=vec4(p,1);N=n;K=col;
 if(id>=0.){
 int j=int(id);mat4 m=mat4(texelFetch(pose,ivec2(0,j),0),texelFetch(pose,ivec2(1,j),0),texelFetch(pose,ivec2(2,j),0),texelFetch(pose,ivec2(3,j),0));
 float smile=m[0].w;m[0].w=0.;
 if(abs(smile)>0.000001)a.z+=(smile-.014)*pow(clamp(abs(a.x)/.08,0.,1.),2.);
 N=transpose(inverse(mat3(m)))*n;a=m*a;
 }
 P=a.xyz;S=(sun*a).xyz*.5+.5;gl_Position=vp*a;
}"""
fs="""#version 330
uniform sampler2DShadow sh;uniform vec3 eye;uniform float night;
in vec3 N,P,K,S;out vec4 result;
void main(){
 vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.76,-.8,.87)),h=normalize(v+l);
 if(dot(n,v)<0.)n=-n;
 float vis=0.;
 for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)vis+=texture(sh,S+vec3(vec2(i,j)*.0012,-.00165))/9.;
 float d=max(dot(l,n),0.),edge=pow(1.-max(dot(v,n),0.),3.);
 float rough=.32+.065*sin(P.x*112.+P.z*24.)*sin(P.z*83.+P.y*55.);
 vec3 bounce=mix(vec3(.46,.25,.19),vec3(.53,.66,.9),n.z*.5+.5);
 vec3 light=bounce+vec3(1.32,.87,.47)*d*(.15+.85*vis)+vec3(.28,.21,.15)*max(0.,dot(n,v));
 float coat=pow(max(dot(n,h),0.),12./(rough*rough))*.98*vis+pow(max(dot(n,normalize(vec3(.64,-.59,.5))),0.),34.)*.21;
 float fres=pow(max(0.,dot(reflect(-v,n),normalize(vec3(.43,-.6,.69)))),22.);
 coat+=.19*fres;
 vec3 c=K*light*mix(vec3(1),vec3(.38,.54,.86),night)+vec3(1.,.91,.72)*coat+vec3(.42,.32,.23)*edge;
 if(K.g>.84&&K.b>.65&&K.r<.4)c+=K*.58;
 if(K.r>.96&&K.g>.69&&K.b<.43)c+=K*.34;
 result=vec4(c,gl_FragCoord.w);
}"""
pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
dp=ctx.program(vertex_shader=vs,fragment_shader='#version 330\nvoid main(){}')
tex=ctx.texture((4,M.shape[1]),4,dtype='f4')
depth=ctx.depth_texture((1536,1536));depth.repeat_x=depth.repeat_y=False
shadow=ctx.framebuffer(depth_attachment=depth)
plate=ctx.texture((W,H),4,dtype='f2');plate.repeat_x=plate.repeat_y=False
raw=ctx.framebuffer([plate],ctx.depth_renderbuffer((W,H)))
out=ctx.simple_framebuffer((W,H))
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}""",fragment_shader="""#version 330
in vec2 uv;out vec4 result;uniform sampler2D img;uniform float focus;
void main(){
 vec4 a=texture(img,uv);vec3 c=a.rgb;
 float blur=clamp(abs(1.-focus*a.a)*13.-.65,0.,5.);
 float w=1.;vec3 spill=vec3(0);
 for(int i=0;i<12;i++){
 float k=float(i);vec2 q=vec2(cos(k*2.4),sin(k*2.4))*sqrt(.08+k*.08)/vec2(720,1280);
 vec4 b=texture(img,uv+q*max(blur,.55));c+=b.rgb;w++;
 vec4 e=texture(img,uv+q*18.);
 float dz=(e.a-a.a)*focus;
 spill+=e.rgb*clamp(dz*3.,0.,1.)*(1.-smoothstep(.04,.48,abs(dz)));

 }
 c=c/w*clamp(1.-length(spill)*.155,.71,1.)+min(spill*.058,vec3(.08));
 if(a.a==0.) c=mix(vec3(2.,1.3,.7),vec3(.31,.58,.95),smoothstep(.65,1.,uv.y))+vec3(3.,1.9,.64)*exp(-length((uv-vec2(.22,.85))*vec2(.56,1.))*28.);
 c=c/(1.+.28*c);
 result=vec4(pow(max(c,vec3(0)),vec3(.4545)),1);
}""")
quad=ctx.vertex_array(post,[])
va={}
for file in Path('.').glob('g[0-9].npy'):
 buf=ctx.buffer(np.load(file).astype('f').tobytes())
 va[int(file.stem[1])]=[ctx.vertex_array(dp,[(buf,'3f 24x 1f','p','id')]),ctx.vertex_array(pr,[(buf,'3f 3f 3f 1f','p','n','col','id')])]
def unit(x):return x/np.linalg.norm(x)
def view(p,z):
 x=unit(np.cross([0,0,1],z));v=np.eye(4);v[:3,:3]=[x,np.cross(z,x),z];v[:3,3]=-v[:3,:3]@p;return v
def mat(m):return m.T.astype('f').tobytes()
def draw(i):
 x,y,z,l,a,b,r=C[i];p=np.array([x,y,z]);g=round(x/10);town=g==9
 d=unit(np.array([np.sin(a)*np.sin(r),-np.sin(a)*np.cos(r),np.cos(a)]))
 vp=np.array([[2*l/20.25,0,0,0],[0,l/18,0,0],[0,0,-1.002,-.1],[0,0,-1,0]])@view(p,d)
 span=11 if town else 3.65
 sun=np.diag([1/span,1/span,-1/16,1])@view(np.array([10*g,-2 if town else 0,1.4]),unit(np.array([-.76,-.8,.87])))
 tex.write(M[i].transpose(0,2,1).copy().tobytes());tex.use(0)
 ctx.enable(gl.DEPTH_TEST)
 for j,(fb,prog) in enumerate([(shadow,dp),(raw,pr)]):
  fb.use();fb.clear(.78,.59,.4,0);prog['pose']=0;prog['vp'].write(mat(vp if j else sun))
  if j:
   depth.use(1);prog['sh']=1;prog['eye']=tuple(p);prog['sun'].write(mat(sun));prog['night']=float(g==3)
  va[g][j].render()
  if not town:va[8][j].render()
 out.use();ctx.disable(gl.DEPTH_TEST);plate.use(2);post['img']=2;post['focus']=float(-y-(.05 if town else .27 if g!=6 else .13));quad.render(vertices=3)
 return np.frombuffer(out.read(components=3,alignment=1),np.uint8).reshape(H,W,3)[::-1,:,::-1].copy()
if __name__=='__main__':
 for i in [0,88,122,283,481,702,876,1000,1250,1690,1930]:
  cv.imwrite(str(i)+'.jpg',cv.resize(draw(i),(225,400)))
