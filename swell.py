"""Deep-water wave components. Metres, radians and seconds."""
from math import sin,cos,sqrt
COMPONENTS=((.046,.63,1.12,.2),(.028,-1.51,.53,1.8),(.013,2.21,2.45,3.9))
def surface(x,y,t,sine=sin):
 return sum(a*sine(k*x+l*y-sqrt(9.81*sqrt(k*k+l*l))*t+phase) for a,k,l,phase in COMPONENTS)
def buoyancy(x,y,t,yaw,span):
 def point(dx,dy):
  return surface(x+dx*cos(yaw)-dy*sin(yaw),y+dx*sin(yaw)+dy*cos(yaw),t)
 bow,stern,left,right=point(span,0),point(-span,0),point(0,.37),point(0,-.37)
 return ((bow+stern+left+right)/4,(left-right)/.74,(stern-bow)/(2*span))
