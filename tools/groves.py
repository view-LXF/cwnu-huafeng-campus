"""Add illustrative peripheral groves. All campus footprints stay unchanged.

Run after build.py. Exclude the two campus polygons, roads, buildings, river
and projected extents of the indicative high-rise meshes outside campus.
"""
from pathlib import Path
import gzip
import json

import numpy as np
import shapely as sh
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / 'build'
d = json.loads((B / 'scene.json').read_text(encoding='utf-8'))
rng = np.random.default_rng(194610)
protection = [sh.Polygon(x).buffer(9) for x in d['bounds'] + d['lakes']]
protection.append(sh.Polygon(d['river']).buffer(6))
protection.extend(sh.LineString(line).buffer(5 + 0.5 * w, quad_segs=3) for line,w,_ in d['roads'])
protection.extend(sh.Polygon(x).buffer(7, quad_segs=2) for x in d['blocks'])
with gzip.open(B / 'scene.gz', 'rb') as f:
    grid=np.frombuffer(f.read(2 * 551 * 601), dtype='<i2').reshape((551,601)) / 100.
    # The vertical glass strips span 89% of each skyline tower and repeat by
    # floor. Use the ground projection and a conservative outline clearance.
    glass=[]
    for key,n in d['chunks']:
        raw=f.read(n*12)
        if key=='distant':
            p=np.frombuffer(raw,dtype='<i4').reshape(-1,3)[:,::2] / 1000.
            glass.extend(np.unique(p,axis=0).tolist())
    cities=sh.MultiPoint(glass).buffer(26,quad_segs=5)
    protection.append(cities)
mask=sh.union_all(protection)
sh.prepare(mask)
# Jitter one point per cell. This gives a minimum separation without an
# expensive simulation, while four broad frequencies break up the boundary.
spacing=7.8
x,z=np.meshgrid(np.arange(-990,1390,spacing),np.arange(-1390,790,spacing))
x,z=[a.ravel()+rng.uniform(-.31,.31,a.size)*spacing for a in (x,z)]
near=cKDTree(np.array(d['trees'])[:,::2][:,:2])
sel=~sh.intersects_xy(mask,x,z)&(near.query(np.c_[x,z])[0]>4.8)
x,z=x[sel],z[sel]
u,v=(x+1000)/4,(z+1400)/4
i,j=u.astype(int),v.astype(int)
u,v=u-i,v-j
a,b,c,e=grid[j,i],grid[j,i+1],grid[j+1,i],grid[j+1,i+1]
y=a+(b-a)*u+(c-a)*v+np.minimum(u,v)*(e+a-b-c)
ridge=(np.sin(.042*x+.011*z)+np.cos(.051*z-.019*x)+.77*np.sin(.087*x-.062*z)+.61*np.cos(.13*z+.061*x))
edge=np.clip((y-8)*.038,0,.42)
plant=(ridge+edge+np.cos(x*.007)*.5+rng.random(len(x))*1.35>1.13) & (y>3.45)
x,y,z,ridge=[a[plant] for a in (x,y,z,ridge)]
h=rng.uniform(7.25,14,len(x))+np.clip(ridge*.85,0,3.5)
kind=(np.cos(x*.065+z*.027)+rng.uniform(0,1,len(x))>1.4).astype(int)
a=rng.uniform(0,6.283,len(x))
trees=[[round(float(t),2) if k!=4 else int(t) for k,t in enumerate(row)] for row in zip(x,y,z,h,kind,a)]
assert not any(sh.intersects_xy(mask,np.array(trees)[:,0],np.array(trees)[:,2]))
(ROOT / 'data/groves.json').write_text(json.dumps(trees,separators=(',',':')),encoding='utf-8')
print(len(trees),'peripheral trees', len(glass),'skyline vertices, 0 exclusions violated')
