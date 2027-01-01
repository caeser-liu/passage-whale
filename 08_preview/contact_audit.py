import bpy,sys,json,math,time
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import numpy as np
src=Path(sys.argv[sys.argv.index('--')+1])if '--' in sys.argv else Path('01_project/Passage.blend')
bpy.ops.wm.open_mainfile(filepath=str(src.resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
def under(o,n):
 while o:
  if o.name.startswith(n):return True
  o=o.parent
 return False
def solid(o):return o.type in ('MESH','CURVE') and not o.hide_render
vessel=[o for o in s.objects if solid(o)and under(o,'PRP_01 | Whale service')]
actors=[o for o in s.objects if solid(o)and o.parent_type=='BONE']
support=[o for o in s.objects if solid(o) and o.parent_type!='BONE' and not under(o,'PRP_01 | Whale service')]
bodies=vessel+actors+support
def local(o):
 node=o.evaluated_get(dg);me=node.to_mesh();ret=([v.co.copy()for v in me.vertices],[tuple(t.vertices)for t in me.polygons])
 node.to_mesh_clear()
 return ret
geom=[local(o)for o in bodies]
centres=[];halves=[]
for P,U in geom:
 dat=np.asarray(P);mi=dat.min(0);ma=dat.max(0)
 centres.append((ma+mi)*.5);halves.append((ma-mi)*.5)
centres=np.array(centres);halves=np.array(halves)
def tree(i):
 if i not in trees:
  verts,fac=geom[i];M=bodies[i].matrix_world
  trees[i]=BVHTree.FromPolygons([M@v for v in verts],fac)
 return trees[i]
v=len(vessel);a=v+len(actors)
def compare(l,r,t,u):
 global narrow,broad
 broad+=(r-l)*(u-t)
 yes=np.ones((r-l,u-t),bool)
 for axis in [0,1,2]:
  yes&=high[l:r,axis,None]>low[t:u,axis]+.00002
  yes&=high[None,t:u,axis]>low[l:r,axis,None]+.00002
 for j,k in zip(*np.nonzero(yes)):
  i1=l+j;i2=t+k
  o=bodies[i1];b=bodies[i2]
  narrow+=1
  if tree(i1).overlap(tree(i2)):
   key=o.name+' / '+b.name
   if key not in bad:bad[key]=[f,f,1]
   else:bad[key][1]=f;bad[key][2]+=1
bad={};narrow=0;broad=0;actual=[];zmin=[];inside=[]
for f in range(1,649):
 s.frame_set(f);trees={}
 mat=np.asarray([o.matrix_world for o in bodies])
 rot=mat[:,:3,:3]
 mean=mat[:,:3,3]+np.einsum('aij,aj->ai',rot,centres)
 radius=np.einsum('aij,aj->ai',np.abs(rot),halves)
 low=mean-radius;high=mean+radius
 compare(0,v,v,len(bodies))
 compare(v,a,a,len(bodies))
 zmin.append((f,float(low[:v,2].min())))
 if 280<=f<=429:
  ids=np.nonzero((high[:a,1]>=-.162)&(low[:a,1]<=.162))[0]
  for ix in ids:
   if max(-low[ix,0],high[ix,0])>.34:
    coords=np.asarray(geom[ix][0])@rot[ix].T+mat[ix,:3,3]
    inside.append((float(.56-max(abs(coords[:,0]))),f,bodies[ix].name))
 for sgn,name in [(-1,'Plum'),(1,'Pier')]:
  for side,letter in [(-1,'A'),(1,'B')]:
   p=s.objects[name+' · Handle locator '+letter].matrix_world.translation
   q=s.objects['PRP_01 | Rail contact %d %d'%(sgn,side)].matrix_world.translation
   if f<=589:actual.append((f,(p-q).length))
result={'objects':len(bodies),'components':[v,a-v,len(support)],'frames':len(zmin),'pairs':broad,'narrow':narrow,'intersections':bad,'grip_samples':len(actual),'max_grasp_error_m':max(b for _,b in actual),'min_lower_point_m':min(b for f,b in zmin),'gate_side_clearance_lower_bound_m':min(inside),'frames_table_height':[f for f,b in zmin if b<.71505][:5]}
print('RESULT',str({k:v for k,v in result.items()if k!='intersections'}),len(bad))
for k,w in list(bad.items())[:24]:print(k,w)
if '--report' in sys.argv:Path(sys.argv[sys.argv.index('--report')+1]).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
assert not bad
