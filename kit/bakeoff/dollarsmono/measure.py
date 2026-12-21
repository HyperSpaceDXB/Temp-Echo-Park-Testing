import numpy as np,json,zipfile,re,glob
from pathlib import Path
from collections import Counter,defaultdict
R=Path('../results')
def rows(p):
 with p.open(encoding='utf8') as f:
  for l in f:yield json.loads(l)
def takes():
 for c in sorted(Path('../clips').glob('c*.mp4')):
  yield c.stem,max(Path('out/live').glob(c.stem+'*'),key=lambda p:p.stat().st_mtime)
z=zipfile.ZipFile(glob.glob('third_party/*Live*.zip')[0])
s=z.read(next(f for f in z.namelist() if '5.9/' in f and f.endswith('LiveLinkSource.cpp'))).decode()
names=re.findall(r'TEXT\("(\w+)"\)',s.split('StandardBoneNames = {')[1].split('};')[0])
parents=list(map(int,re.findall(r'^\s*(-?\d+),?\s*//',s.split('StandardBoneParents = {')[1].split('};')[0],re.M)))
angles=np.array([list(map(float,t)) for t in re.findall(r'FRotator\(([-.\d]+)f, ([-.\d]+)f, ([-.\d]+)f\)',s)])
def mul(a,b):
 x,w=a[...,:3],a[...,3:]
 y,v=b[...,:3],b[...,3:]
 return np.concatenate([w*y+v*x+np.cross(x,y),w*v-(x*y).sum(-1,keepdims=True)],-1)
def unit(a):return a/np.linalg.norm(a,axis=-1,keepdims=True)
inv=np.array([-1,-1,-1,1])
def axis(i,a):
 q=np.zeros((len(a),4))
 q[:,i]=np.sin(a);q[:,3]=np.cos(a)
 return q
p,y,r=np.deg2rad(angles.T)/2
bind=mul(mul(axis(2,y),axis(1,-p)),axis(0,-r))
def fk(q,pos):
 rot=mul(bind,unit(q))
 loc=pos.copy()
 for i,k in enumerate(parents):
  if k<0:continue
  a=rot[:,k]
  v=pos[:,i]
  loc[:,i]=loc[:,k]+v+2*np.cross(a[:,:3],np.cross(a[:,:3],v)+a[:,3:]*v)
  rot[:,i]=mul(a,rot[:,i])
 return loc
def smooth(q):
 d=mul(q[:-1]*inv,q[1:])
 return np.rad2deg(2*np.arccos(np.clip(abs((d[:-1]*d[1:]).sum(-1)),0,1)))
def resample(t,q):
 x=np.arange(t[0],t[-1],1/30)
 i=np.maximum(0,np.searchsorted(t,x)-1)
 a,b=q[i],q[i+1]
 b=b*np.where((a*b).sum(-1,keepdims=True)<0,-1,1)
 u=((x-t[i])/(t[i+1]-t[i]))[:,None,None]
 h=np.arccos(np.clip((a*b).sum(-1,keepdims=True),0,1))
 return unit(a*(1-u)*np.sinc((1-u)*h/np.pi)+b*u*np.sinc(u*h/np.pi))
def cache(c,d):
 f=list(rows(d/'feed_log.jsonl'));start=f[0]['perf_counter']
 groups=defaultdict(list)
 for a in rows(d/'udp_log.jsonl'):
  if 'json_text' not in a:continue
  b=json.loads(a['json_text']);k=int(b['name'][-1]) if b['name'][-1].isdigit() else 0
  groups[k].append((a['perf_counter']-start,b['present'],b['bones']))
 for k,g in groups.items():
  t,on,b=zip(*g)
  def mat(key):return np.array([[list(j[key].values()) for j in frame] for frame in b])
  q=mat('rotation');pos=mat('position')
  np.savez(d/f'{k}.npz',t=t,on=on,q=q,pos=pos,loc=fk(q,pos))
def data(d,k):
 with np.load(d/f'{k}.npz') as a:return [a[x] for x in ['t','on','q','pos','loc']]

if __name__=='__main__':
 assert len(names)==len(parents)==len(bind)==52
 for c,d in takes():
  if c[1]!='2':cache(c,d)
