#!/usr/bin/env python3
"""One-piece sleeve S1, compatible with unchanged SigCap enclosure v0.4 caps."""
from pathlib import Path
import sys,math,json
import cadquery as cq
import trimesh
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'generated_sleeve');OUT.mkdir(parents=True,exist_ok=True)
CAPS=Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).with_name('revisions')/'endcaps-trial-A'
if len(sys.argv)<=2 and not (CAPS/'mains_endcap.step').exists():CAPS=Path(__file__).resolve().parent.parent/'CAD'
AF=6.0;HOLES=[(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]
def box(x,y,z,dx,dy,dz):return cq.Workplane('XY').box(dx,dy,dz,centered=False).translate((x,y,z))
def hole(x,y,z,d,length):return cq.Workplane('YZ',origin=(x,y,z)).circle(d/2).extrude(length)
def hexhole(x,y,z,length,af=AF):return cq.Workplane('YZ',origin=(x,y,z)).polygon(6,af/math.cos(math.pi/6)).extrude(length)
def wedge(points,y,width):return cq.Workplane('XZ',origin=(0,y,0)).polyline(points).close().extrude(-width)
# Preserve all outside dimensions and end faces. No lid holes or lid nut slots.
sleeve=box(-.1,-8,0,160.2,136,55).cut(box(-.2,-.4,3.2,160.4,120.8,48.6))
# Closed internal clearance band permits the upper-right nut to be fed through
# an open end at Z=35, then raised behind its boss. Outside wall remains 6.5 mm.
sleeve=sleeve.cut(box(-.2,120.4,30,160.4,1.1,21.8))
# Existing PCB seating profiles, with 45-degree axial entry/print lead-ins.
for left in [True,False]:
 y=-.4 if left else 119
 wall,tip=(-.4,1) if left else (120.4,119)
 lower=box(2.1,y,3.2,155.8,1.4,5.2)
 upper=cq.Workplane('YZ',origin=(2.1,0,0)).polyline([(wall,10.35),(tip,11.75),(tip,11.8),(wall,11.8)]).close().extrude(155.8)
 mask=box(3.5,-1,0,153,123,20)
 for pts in [[(2.1,wall),(3.5,wall),(3.5,tip)],[(156.5,tip),(156.5,wall),(157.9,wall)]]:
  mask=mask.union(cq.Workplane('XY').polyline(pts).close().extrude(20))
 sleeve=sleeve.union(lower.intersect(mask)).union(upper.intersect(mask))
# Corner bosses and axial 45-degree haunches for end-up printing. Wider bands
# on either side of the loading wells support the short nut-pocket bridges.
for end in [0,148]:
 for y,z in HOLES:
  if z==4:
   y0,width=y-4.5,9
   sleeve=sleeve.union(box(end,y0,0,12,width,8))
   pts=[(12,3.1),(12,8),(16.9,3.1)]
  else:
   y0,width=(-.4,9.4) if y==4.5 else (113.5,9)
   sleeve=sleeve.union(box(end,y0,43.5,12,width,11.5))
   pts=[(12,43.5),(12,51.9),(20.4,51.9)]
  if end:pts=[(160-x,zp) for x,zp in pts]
  sleeve=sleeve.union(wedge(pts,y0,width))
# Original nut seats and screw axes retained: X=7 and X=153, M3 x 14 cap screws.
for reverse in [False,True]:
 for y,z in HOLES:
  x=148 if reverse else 0
  sleeve=sleeve.cut(hole(x-.2,y,z,3.4,12.4))
  sleeve=sleeve.cut(hexhole(147.8 if reverse else 7,y,z,5.2))
  lx=147.8 if reverse else 11.2
  a,b=(6.4,6.0) if reverse else (6.0,6.4)
  lead=cq.Workplane('YZ',origin=(lx,y,z)).polygon(6,a/math.cos(math.pi/6)).workplane(offset=1).polygon(6,b/math.cos(math.pi/6)).loft()
  sleeve=sleeve.cut(lead.intersect(box(lx-.1,y-3.5,z-4,1.2,7,8)))
  wx=136 if reverse else 12
  if z==4:sleeve=sleeve.cut(box(wx,y-3.5,.9,12,7,7.3))
  else:sleeve=sleeve.cut(box(wx,y-3.5,44.4,12,7,7))
# Main STL stands on the mains-end face. +assembly X becomes +print Z.
def print_pose(p):
 q=p.rotate((0,0,0),(0,1,0),-90);b=q.val().BoundingBox();return q.translate((-b.xmin,-b.ymin,-b.zmin))
parts={'one_piece_sleeve':sleeve,
 'mains_end_fit_test':sleeve.intersect(box(-.1,-8,0,24.1,136,55)),
 'signal_end_fit_test':sleeve.intersect(box(136,-8,0,24.1,136,55))}
report={}
for name,p in parts.items():
 assert p.val().isValid() and len(p.val().Solids())==1,name
 cq.exporters.export(p,str(OUT/(name+'.step')))
 q=print_pose(p);cq.exporters.export(q,str(OUT/(name+'.stl')),tolerance=.04,angularTolerance=.1)
 mesh=trimesh.load(OUT/(name+'.stl'));assert mesh.is_watertight and mesh.volume>0,name
 report[name]={'valid_solid':True,'watertight':True,'print_bounds_mm':mesh.extents.tolist(),'volume_mm3':p.val().Volume()}
assert all(abs(a-b)<.001 for a,b in zip(report['one_piece_sleeve']['print_bounds_mm'],[55,136,160.2]))
pcb=box(0,0,8.4,160,120,1.6);v=sleeve.intersect(pcb).val().Volume();assert v<.01
report['pcb_overlap_mm3']=v
asm=cq.Assembly();asm.add(sleeve,name='one_piece_sleeve');compat={}
for name in ['mains_endcap','signal_endcap']:
 p=cq.importers.importStep(str(CAPS/(name+'.step')));v=p.intersect(sleeve).val().Volume();assert v<.01,(name,v)
 compat[name]={'intersection_mm3':v,'unchanged_source':str(CAPS/(name+'.step'))};asm.add(p,name=name)
asm.export(str(OUT/'sleeve_with_existing_endcaps.step'))
report['endcap_compatibility']=compat
(OUT/'geometry_validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
