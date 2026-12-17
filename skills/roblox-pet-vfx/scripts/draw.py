"""Render paired, rooted 16-frame sheets with PhotoCraft. UV center is the fixed point."""
import os,sys,glob,shutil
from math import *
from pathlib import Path
import json,subprocess

class PhotoCraft:
 def __init__(self,exe,root):
  self.n=0
  self.p=subprocess.Popen([exe,'serve','--automation-read-root',root,'--automation-write-root',root],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
 def call(self,method,params=None):
  self.n+=1
  print(json.dumps(dict(id=self.n,method=method,params=params or {})),file=self.p.stdin,flush=True)
  for row in self.p.stdout:
   v=json.loads(row)
   if v.get('id')!=self.n: continue
   if not v.get('ok'): raise RuntimeError(v.get('error'))
   return v.get('result')
  raise RuntimeError('PhotoCraft session ended')
 def cmd(self,command,params):return self.call('engine.execute',dict(command=command,params=params))
 def close(self):
  self.p.stdin.close()
  self.p.wait(timeout=30)

if any(Path(f).exists() for f in ['upload','sheets','LivingTips.pcraft']):
 raise SystemExit('Run this in a fresh directory to preserve existing artwork.')
cli=shutil.which('photocraft-cli')
if not cli:
 raise SystemExit('Install PhotoCraft and add photocraft-cli to PATH before running draw.py.')
Path('upload').mkdir()
pc=PhotoCraft(cli,os.getcwd())
pc.call("doc.new",{"width":512,"height":512,"background":"#171833","name":"Contact"})
bg=pc.call("doc.inspect")["activeLayer"]
for name in ('Rime','Surf','Petals','Volt','Plume','Moon','Sprout','Sun'):
 for core in (0,1):
  pc.cmd("layer.new.layer",{"name":name+('Hot' if core else 'Tint')})
  for f in range(16):
   paths=[]
   t=tau*f/16
   def poly(z):
    assert all(abs(x)<60 and abs(y)<60 for x,y in z),(name,z)
    paths.append(dict(closed=True,op='combine',knots=[[64+128*(f%4)+x,64+128*(f//4)+y] for x,y in z]))
   def rot(z,a,x0=0,y0=0):
    return [(x0+x*cos(a)-y*sin(a),y0+y*cos(a)+x*sin(a)) for x,y in z]
   def stroke(fn,width):
    pts=[]
    for side in [1,-1]:
     for j in range(31):
      u=(j if side==1 else 30-j)/30
      x,y=fn(u)
      a,b=fn(u+.0001)
      q=side*width(u)/max(.000001,hypot(x-a,y-b))
      pts.append((x+q*(b-y),y-q*(a-x)))
    poly(pts)
   def spire(a,l,w):
    if core: z=[(-.18*w,1),(-.68*w,-l*.64),(0,-l*.93),(-.06*w,-l*.62),(.28*w,-l*.33)]
    else: z=[(-2,4),(-w,-l*.56),(0,-l),(w,-l*.68),(2,2)]
    poly(rot(z,a))
   if name in ('Rime','Sun'):
    for i in range(-2,3):
     u=t+i*2.6
     a=i*(.47 if name=='Rime' else .61)+.08*sin(u)
     spire(a,48-10*abs(i)+6*cos(u), (9 if name=='Rime' else 4)+1.4*sin(u))
    if name=='Sun':
     for i in range(2):
      r=19+10*i+3*sin(t)
      stroke(lambda u:(r*sin(u*2.7-1.35),-r*cos(u*2.7-1.35)),lambda u:(.65 if core else 2.6)*sin(pi*u))
   elif name in ('Plume','Sprout','Petals'):
    for i in (-2,-1,0,1,2):
     a=i*(.38 if name=='Plume' else .59)+.13*sin(t+i)
     l=46-8*abs(i)+5*sin(t-i)
     if name=='Petals':
      z=[(0,0),(-7,-.37*l),(-10,-.79*l),(-5,-l),(0,-.83*l),(6,-.99*l),(11,-.72*l),(6,-.34*l)]
     elif name=='Sprout': z=[(0,0),(-6,-.3*l),(-8,-.63*l),(4,-l),(9,-.57*l),(7,-.35*l)]
     else: z=[(0,3),(-6,-.42*l),(-3,-.68*l),(9,-l),(5,-.63*l),(1,-.48*l),(6,-.53*l),(5,-.33*l)]
     if core: z=[(0,1),(-3,-l*.31),(1,-l*.74),(2,-l*.37)]
     poly(rot(z,a))
   elif name=='Volt':
    for i in (-1,0,1):
     a=.76*i+.14*sin(t*3+i)
     l=48-14*abs(i)+5*sin(t-2*i)
     h=7*cos(t*3+i*2)
     z=[(0,3),(-6,-l*.41),(4+h,-l*.46),(-4+h,-l*.73),(12,-l),(1+h,-l*.74),(12+h,-l*.38),(1,-l*.32)]
     if core:z=[(0,1),(-3,-l*.38),(7+h,-l*.43),(-2+h,-l*.74),(9,-l*.93),(h,-l*.74),(10+h,-l*.4),(0,-l*.34)]
     poly(rot(z,a))
   else:
    for i in [-1,1]:
     r=19+4*i+2.5*sin(t+i)
     def wave(u):
      a=u*((4.65 if name=='Surf' else 2.75)+.32*sin(t+i))
      d=r*(1-u*.37 if name=='Surf' else 1)
      return (i*d*sin(a),d*cos(a)-r)
     stroke(wave, lambda u: (2.1 if core else 6.2)*sin(pi*u)**.66*(1+.21*cos(9*u-t)))
     if name=='Surf':
      x,y=wave(.53)
      poly([(x-4,y+2),(x-4,y-6),(x+1,y-10),(x+5,y-5),(x+5,y+3)])
     else:spire(i*.15,34+6*sin(t),3)
   for i in range(4):
    u=(f/16+i*.249)%1
    a=1.16*sin(i*2.1+.36*tau*u)
    x,y=(19+32*u)*sin(a),-(19+32*u)*cos(a)
    r=(2 if core else 3.9)*sin(pi*u)
    if r>.12: poly(rot([(-r,0),(0,-1.9*r),(r,0),(0,1.9*r)],a,x,y))
   pc.cmd('path.set',{'name':'work','path':{'subpaths':paths,'fillRule':'nonzero'}})
   pc.cmd('path.fill',{'color':'#FFFFFF','antiAlias':True})
   pc.cmd('path.delete',{'name':'work'})
pc.cmd('layer.setProps',{'layer':bg,'visible':False})
pc.call('doc.exportLayers',{'dir':'sheets','format':'png','prefix':'Tip','visible_only':True})
pc.call('doc.save',{'path':'LivingTips.pcraft'})
pc.close()
for path in glob.glob('sheets/Tip*.png'):shutil.copyfile(path,'upload/Tip_'+path.split('_')[-1])
