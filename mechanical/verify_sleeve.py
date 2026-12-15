#!/usr/bin/env python3
"""Check closed-roof nut loading, endcap interface and available PCB models."""
from pathlib import Path
import cadquery as cq,math,json,sys
ROOT=Path(__file__).resolve().parent;O=Path(sys.argv[1]);REPO=ROOT.parent
body=cq.importers.importStep(str(O/'one_piece_sleeve.step'))
def box(x,y,z,dx,dy,dz):return cq.Workplane('XY').box(dx,dy,dz,centered=False).translate((x,y,z))
def hx(x,y,z,l,af=6):return cq.Workplane('YZ',origin=(x,y,z)).polygon(6,af/math.cos(math.pi/6)).extrude(l)
paths=[]
for reverse in [False,True]:
 for y,z in [(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]:
  initial_z=20 if z==4 else 35
  # Feed through the open end at an unobstructed middle height.
  feed=hx(142.3 if reverse else -.3,y,initial_z,18)
  approach=142.3 if reverse else 15
  vertical=box(approach,y-3/math.cos(math.pi/6),min(initial_z,z)-3,2.7,6/math.cos(math.pi/6),abs(initial_z-z)+6)
  axial=hx(142.3 if reverse else 7,y,z,10.7)
  values=[body.intersect(s).val().Volume() for s in [feed,vertical,axial]]
  assert max(values)<.001,('nut obstruction',reverse,y,z,values)
  nut=hx(150.4 if reverse else 7.1,y,z,2.4,5.5).rotate((0,y,z),(1,y,z),30)
  assert body.intersect(nut).val().Volume()>.01,'Nut not retained against rotation'
  paths.append({'end':'signal' if reverse else 'mains','axis_yz_mm':[y,z],'feed_height_mm':initial_z,'nut_AF_clearance_mm':6,'thickness_clearance_mm':2.7,'feed_raise_or_lower_axial_overlaps_mm3':values,'rotation_blocked':True})
# The long internal roof and walls must not have any obsolete lid holes.
for probe in [box(-.09,-8,54.8,160.18,136,.2),box(-.09,-8,0,160.18,136,.2),box(-.09,-8,0,160.18,.2,55),box(-.09,127.8,0,160.18,.2,55)]:
 assert probe.cut(body).val().Volume()<.01,'Exterior wall or roof breakthrough'
# Mid-span PCB seating/retaining sections are identical to the issued guides.
old=cq.importers.importStep(str(ROOT/'generated/base.step'))
for y in [-.4,119]:
 r=box(3.5,y,3.2,153,1.4,8.6);a=old.intersect(r);b=body.intersect(r)
 assert a.cut(b).val().Volume()<.01 and b.cut(a).val().Volume()<.01,'PCB guide changed'
results=[];missing=[];moving=[]
# Conservative YZ screening: a model missing every projected structural region
# cannot strike the sleeve at any position along its X insertion movement.
regions=[(-8,-.4,0,55),(120.4,128,0,55),(-8,128,0,3.2),(-8,128,51.8,55),(-.4,1,3.2,11.8),(119,120.4,3.2,11.8),(-.4,9,0,8),(111,120.4,0,8),(-.4,9,43.5,55),(113.5,128,43.5,55)]
for d in json.loads((ROOT/'pcb-models.json').read_text()):
 f=Path(d['file'].replace('${KICAD10_3DMODEL_DIR}','/usr/share/kicad/3dmodels'))
 if not f.exists():f=REPO/'SigCap.pretty'/f.name
 if not f.exists():missing.append(d['ref']+': '+f.name);continue
 m=cq.importers.importStep(str(f))
 for ax,deg in zip([(1,0,0),(0,1,0),(0,0,1)],d['rotate']):m=m.rotate((0,0,0),ax,-deg)
 m=m.translate(d['offset']).rotate((0,0,0),(0,0,1),d['pos'][2] if len(d['pos'])>2 else 0).translate((d['pos'][0]-60,150-d['pos'][1],10))
 v=body.intersect(m).val().Volume();assert v<.01,('component static interference',d['ref'],v)
 b=m.val().BoundingBox();candidate=any(b.ymax>a and b.ymin<bb and b.zmax>c and b.zmin<dd for a,bb,c,dd in regions)
 results.append({'reference':d['ref'],'static_overlap_mm3':v,'insertion_screen_requires_sampling':candidate})
 if candidate:moving.append((d['ref'],m,b))
print('Motion candidates:',[r for r,_,_ in moving],flush=True)
motion=[]
for ref,m,b in moving:
 envelope_overlap=sum(m.intersect(box(-250,a,c,500,bb-a,dd-c)).val().Volume() for a,bb,c,dd in regions)
 if envelope_overlap<.001:
  motion.append({'reference':ref,'method':'Continuous X-motion clearance by conservative YZ structural-envelope test','envelope_overlap_mm3':envelope_overlap});continue
 # Signal-leading PCB insertion from the mains end, with 0.5 mm sampling.
 samples=0;maxvol=0
 for i in range(401):
  t=-200+i*.5
  if b.xmax+t<-.1:continue
  v=body.intersect(m.translate((t,0,0))).val().Volume();samples+=1;maxvol=max(maxvol,v)
  assert v<.01,('component insertion interference',ref,t,v)
 motion.append({'reference':ref,'sample_spacing_mm':.5,'samples':samples,'maximum_overlap_mm3':maxvol})
assert body.intersect(box(-1,0,8.4,162,120,1.6)).val().Volume()<.01,'PCB cannot slide through'
interface=[]
for name,x,length in [('mains_endcap',-3.31,14.11),('signal_endcap',149.0,14.2)]:
 cap=cq.importers.importStep(str(ROOT/'revisions/endcaps-trial-A'/(name+'.step')))
 for y,z in [(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]:
  bolt=cq.Workplane('YZ',origin=(x,y,z)).circle(3.3/2).extrude(length)
  overlap=body.intersect(bolt).val().Volume()+cap.intersect(bolt).val().Volume();assert overlap<.01,(name,'bolt misalignment',y,z,overlap)
  interface.append({'endcap':name,'axis_yz_mm':[y,z],'M3_bolt_clearance_overlap_mm3':overlap})
report={'bolt_interface_checks':interface,'continuous_pcb_plate_insertion_clear':True,'nut_paths':paths,'all_eight_inside_loading_paths_clear':True,'closed_roof_and_outer_walls':True,'mid_span_PCB_guides_identical':True,'models_checked':len(results),'models_unavailable':missing,'static_component_checks':results,'PCB_insertion':'Signal edge first, through mains end. Bounding-box YZ screening, then 0.5 mm sampling for possible contacts. Not a physical fit test.','sampled_insertion_checks':motion}
(O/'sleeve_validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('All sleeve/nut/static component/insertion checks passed.')
