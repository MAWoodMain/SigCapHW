import cadquery as c,math,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
O=Path(sys.argv[1]);b=c.importers.importStep(str(O/'base.step'));old=c.importers.importStep(str(ROOT/'generated/base.step'))
places=[(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)];report=[]
for reverse in [False,True]:
 for y,z in places:
  sx,ex=(144.7,153) if reverse else (7,15.3)
  sweep=c.Workplane('YZ',origin=(sx,y,z)).polygon(6,6.0/math.cos(math.pi/6)).extrude(ex-sx)
  v=b.intersect(sweep).val().Volume();assert v<.001,('axial',reverse,y,z,v)
  dx=144.7 if reverse else 12.6
  drop=c.Workplane('XY').box(2.7,6/math.cos(math.pi/6),70-(z-3),centered=False).translate((dx,y-3/math.cos(math.pi/6),z-3))
  vdrop=b.intersect(drop).val().Volume();assert vdrop<.001,('vertical',reverse,y,z,vdrop)
  seatx=150.4 if reverse else 7.1
  rotated=c.Workplane('YZ',origin=(seatx,y,z)).polygon(6,5.5/math.cos(math.pi/6)).extrude(2.4).rotate((0,y,z),(1,y,z),30)
  lock=b.intersect(rotated).val().Volume();assert lock>.01,('nut can rotate',reverse,y,z,lock)
  report.append({'end':'signal' if reverse else 'mains','centre_yz_mm':[y,z],'clearance_envelope_AF_mm':6.0,'nut_thickness_allowance_mm':2.7,'axial_path_overlap_mm3':v,'drop_path_overlap_mm3':vdrop,'rotation_blocked':True})
removed=old.cut(b);assert b.cut(old).val().Volume()<.01
for y in [-.4,119]:
 guides=c.Workplane('XY').box(153,1.4,8.6,centered=False).translate((3.5,y,3.2));assert removed.intersect(guides).val().Volume()<.01,'PCB guide altered'
for x in [16.4,136.4]:
 for y in [-8,120.4]:
  lid_region=c.Workplane('XY').box(7.2,7.6,7.4,centered=False).translate((x,y,44.4));assert removed.intersect(lid_region).val().Volume()<.01,'Lid nut area altered'
# Material removal must not break through the base or either outside wall.
for probe in [c.Workplane('XY').box(161,136,.79,centered=False).translate((-.2,-8,0)),c.Workplane('XY').box(161,.1,51.8,centered=False).translate((-.2,-8,0)),c.Workplane('XY').box(161,.1,51.8,centered=False).translate((-.2,127.9,0))]:
 assert removed.intersect(probe).val().Volume()<.01,'Exterior breakthrough'
for name in ['mains_endcap','signal_endcap','rail_fit_gauge']:
 assert (O/(name+'.stl')).read_bytes()==((ROOT/'generated' if name=='rail_fit_gauge' else ROOT/'revisions/endcaps-trial-A')/(name+'.stl')).read_bytes(),name
out={'all_eight_paths_clear':True,'enlarged_hex_still_blocks_rotation':True,'pcb_guides_unchanged':True,'lid_nut_areas_unchanged':True,'exterior_wall_and_floor_preserved':True,'endcaps_and_pcb_fit_gauge_unchanged':True,'pockets':report}
(O/'nut_access_checks.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
# One short end-section exercises all four pocket positions and nearby lid nuts.
test=b.intersect(c.Workplane('XY').box(26.1,136,51.8,centered=False).translate((-.1,-8,0)))
assert test.val().isValid() and len(test.val().Solids())==1
c.exporters.export(test,str(O/'nut_access_test.step'))
q=test.translate((.1,8,0));c.exporters.export(q,str(O/'nut_access_test.stl'))
import trimesh
assert trimesh.load(O/'nut_access_test.stl').is_watertight
