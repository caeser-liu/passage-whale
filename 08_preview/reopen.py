"""Native motion audit. Use Blender 4.5.18 LTS in background with automatic script execution off."""
from pathlib import Path
import bpy,sys,csv,json,math
from mathutils import Vector as V
opts=sys.argv[sys.argv.index('--')+1:]
source=Path(opts[0]).resolve()
bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
s=bpy.context.scene
assert (s.render.resolution_x,s.render.resolution_y,s.render.resolution_percentage)==(1920,1080,100)
assert s.render.fps==24 and s.render.fps_base==1 and s.frame_start==1 and s.frame_end==648
assert s.unit_settings.system=='METRIC'and s.unit_settings.scale_length==1
assert s.render.image_settings.file_format=='PNG'and s.render.image_settings.color_mode=='RGB'and s.render.image_settings.color_depth=='16'
assert s.render.filepath=='//../04_render/SH01/PS_'and s.render.engine=='CYCLES' and s.cycles.samples==28 and not s.render.use_persistent_data
assert not s.render.use_stamp_filename and not s.render.use_stamp
assert not list(bpy.data.libraries)and not tuple(bpy.utils.blend_paths(absolute=False,packed=False))
assert not [o for o in s.objects if o.type=='FONT'or o.constraints or any(m.type in ('FLUID','CLOTH','DYNAMIC_PAINT','PARTICLE_SYSTEM')for m in o.modifiers)]
assert not [o for o in s.objects if o.animation_data and (o.animation_data.drivers or (o.animation_data.action and not o.animation_data.action_slot))]
assert not [a for a in bpy.data.actions if a.users==0]
assert not [m for m in bpy.data.meshes if m.users==0]
assert not any(t.use_module for t in bpy.data.texts)
cuts={m.frame:m.camera.name for m in s.timeline_markers}
assert sorted(cuts)==[1,51,100,133,193,283,345,425,521,589] and len(set(cuts.values()))==10
rigs=[s.objects['RIG | '+k]for k in ('Plum','Pier')]
assert all(len(r.pose.bones)==27 for r in rigs)
dish=s.objects['PRP_01 | Whale service']
bell=s.objects['BG | Clapper 1 1']
boat=s.objects['BG | Launch 1 0']
posts=[s.objects['Jamb post '+str(j)] for j in [-1,1]]
tips=[s.objects['Bumper %d -1'%j]for j in [-1,1]]
plates=[s.objects['Contact plate %d 1'%j]for j in [-1,1]]
def limits(x,k):return [c((x.matrix_world@V(v))[k]for v in x.bound_box)for c in [min,max]]
opening=limits(posts[1],0)[0]-limits(posts[0],0)[1]
assert abs(opening-1.12)<.00001
from bpy_extras.object_utils import world_to_camera_view
def uv(point):return world_to_camera_view(s,s.camera,point)
drift=[];grip=[];release=[];rest={};cams={k:[]for k in cuts}
feet=[];travel=[];outside=[];sounds=[];bg=[];rows=[];contacts=[];angles=[];assembly=[]
for f in range(1,649):
 s.frame_set(f);j=max(c for c in cuts if c<=f)
 assert s.camera.name==cuts[j]
 cams[j].append(s.camera.matrix_world.translation.copy())
 M=dish.matrix_world
 travel.append(list(M.translation))
 yaw=math.degrees(math.atan2(-M[1][0],M[0][0]));angles.append(yaw)
 sounds.append(bell.rotation_euler.y);bg.append(boat.matrix_world.translation.x)
 assert all(math.isfinite(x)for row in M for x in row)
 gaps=[];ys=[]
 for sign,rig,actor in zip([-1,1],rigs,['Plum','Pier']):
  point=lambda b:rig.matrix_world@rig.pose.bones[b].head
  ys.append(point('Hips').y)
  for side,k in [(-1,'A'),(1,'B')]:
   p=point('Grip.'+k)
   ref=s.objects['PRP_01 | Rail contact %d %d'%(sign,side)]
   d=(ref.matrix_world.translation-p).length
   gaps.append(d)
   if f<=589:grip.append(d)
   if f>=614:release.append(d)
   shoe=point('Boot.'+k)
   assert shoe.z>.11198,(f,shoe)
   key=actor+k
   if shoe.z<.11202:
    shoeM=rig.matrix_world@rig.pose.bones['Boot.'+k].matrix
    pos=[shoeM@V(c)for c in [(0,0,0),(0,.237,-.112),(0,-.084,-.112)]]
    if key in rest:feet.extend([(x-y).length for x,y in zip(rest[key],pos)])
    rest[key]=pos
   else:rest.pop(key,None)
   for parent,child,target in [('Arm','Sleeve',.349),('Thigh','Calf',.412 if sign<0 else .433),('Calf','Boot',.401 if sign<0 else .426)]:
    drift.append(abs((point(parent+'.'+k)-point(child+'.'+k)).length-target))
   tip=rig.matrix_world@rig.pose.bones['Sleeve.'+k].tail
   near=s.objects[actor+' · Handle locator '+k].matrix_world@V((.109,0,.004))
   drift.append((tip-near).length)
 gap=None
 if f<=188:
  gap=min(limits(x,1)[0]-limits(y,1)[1] for x,y in zip(tips,plates))
  assert gap>-.00002,(f,gap)
  if abs(gap)<.00002:contacts.append(f)
  if j==100:
   u=uv(tips[1].matrix_world.translation)
   assert .08<u.x<.92 and .08<u.y<.92,(f,u)
 width=max(limits(x,0)[1]for x in tips)-min(limits(x,0)[0]for x in tips)
 bottom=min(limits(s.objects['Foot'+ext],2)[0]for ext in ('','.001','.002','.003'))
 assert bottom>=.71498,(f,bottom)
 rows.append([f,sorted(cuts).index(j)+1,*[round(v,7)for v in travel[-1]],round(yaw,5),*[round(z,6)for z in ys],round(bottom,6),round(gap,6)if gap!=None else '',*[round(g,7)for g in gaps]])
print('CHECK',contacts,'grip',len(grip),max(grip),'drift',max(drift),'feet',max(feet),'release',min(release))
print('GATE',opening,angles[280:284],rows[355])
assert 81 in contacts and 113 in contacts and 120 in contacts
assert rows[87][9]>.06 and rows[184][2+1]>2
assert len(grip)==2356 and max(grip)<.00002 and max(drift)<.00002
assert feet and max(feet)<.00002
assert min(release)>.14 and max(bg)-min(bg)>4 and max(sounds)-min(sounds)>.32
assert abs(angles[0])<.01 and min(angles[282:426])>89.99 and abs(angles[-1])<.01
assert min(rows[285][6:8])>.5 and max(rows[425][6:8])<-.5
assert rows[586][8]>.7151 and all(abs(q[8]-.715)<.00002 for q in rows[587:])
passes={}
for index,tag in [(7,'Pier'),(3,'Whale'),(6,'Plum')]:
 passes[tag]=next(q[0] for q in rows if q[index]<=0)
assert list(passes.values())==sorted(passes.values())
paths={k:round(sum((a-b).length for a,b in zip(points,points[1:])),4)for k,points in cams.items()}
assert min(paths.values())>.15
d=dict(application=bpy.app.version_string,objects=len(s.objects),materials=len(bpy.data.materials),meshes=len(bpy.data.meshes),actions=len(bpy.data.actions),bones=[len(r.pose.bones)for r in rigs],cameras=cuts,camera_path_metres=paths,grip_samples=len(grip),grip_max_m=max(grip),limb_samples=len(drift),limb_max_m=max(drift),planted_samples=len(feet),plant_drift_m=max(feet),door_opening_m=opening,front_contact_frames=contacts,centre_crossings=passes,y_range_m=[min(p[1]for p in travel),max(p[1]for p in travel)],release_gap_F614_on_m=min(release),ship_path_m=max(bg)-min(bg),bell_swing_rad=max(sounds)-min(sounds),touchdown_frame=588,external_dependencies=[])
print('AUDIT PASS',d)
if len(opts)>1:
 dest=Path(opts[1]);dest.mkdir(exist_ok=True,parents=True)
 (dest/'audit.json').write_text(json.dumps(d,indent=2)+'\n')
 with open(dest/'motion.csv','w',newline='')as fp:
  w=csv.writer(fp);w.writerow(['frame','shot','dish_x_m','dish_y_m','dish_z_m','turn_cw_deg','plum_y_m','pier_y_m','stud_bottom_m','door_stop_gap_m','plum_A_gap_m','plum_B_gap_m','pier_A_gap_m','pier_B_gap_m']);w.writerows(rows)
