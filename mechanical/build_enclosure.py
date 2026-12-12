#!/usr/bin/env python3
"""Working enclosure revisions. CadQuery 2.8, mm. See revisions/ for piece-specific guides."""
import cadquery as cq
import math, json, sys
from pathlib import Path
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'generated'); OUT.mkdir(parents=True,exist_ok=True)
# Right handed assembly coordinates: PCB x=KiCad X-60, y=150-KiCad Y.
# PCB top Z=10, underside=8.4. Board is 160 x 120 x 1.6.
WMIN,WMAX=-8,128
H=55; T=3.2; PCB_TOP=10.0
NUT_AF=5.8; NUT_DEPTH=2.7; CLEARANCE=3.4
END_NUT_AF=6.0  # M3 endcap nuts: extra printing clearance, lid sockets unchanged.

def box(x,y,z,dx,dy,dz):return cq.Workplane('XY').box(dx,dy,dz,centered=False).translate((x,y,z))
def holex(x,y,z,d,length):return cq.Workplane('YZ',origin=(x,y,z)).circle(d/2).extrude(length)
def holez(x,y,z,d,length):return cq.Workplane('XY',origin=(x,y,z)).circle(d/2).extrude(length)
def hexx(x,y,z,length,af=END_NUT_AF):return cq.Workplane('YZ',origin=(x,y,z)).polygon(6,af/math.cos(math.pi/6)).extrude(length)
def hexz(x,y,z,length):return cq.Workplane('XY',origin=(x,y,z)).polygon(6,NUT_AF/math.cos(math.pi/6)).extrude(length)

# Open U tray; the PCB is lowered in, then translated into its edge grooves.
base=box(-.1,WMIN,0,160.2,WMAX-WMIN,T)
for y in [WMIN,120.4]:base=base.union(box(-.1,y,0,160.2,7.6,51.8))
for y in [-.4,119]:
 base=base.union(box(3.5,y,3.2,153,1.4,5.2))
 wall,tip=(-.4,1) if y<0 else (120.4,119)
 base=base.union(cq.Workplane('YZ',origin=(3.5,0,0)).polyline([(wall,10.35),(tip,11.75),(tip,11.8),(wall,11.8)]).close().extrude(153))
# Endcap bosses are kept below the PCB and above component bodies.
cap_holes=[(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]
for x,reverse in [(0,False),(148,True)]:
 for y,z in cap_holes:
  z0=0 if z==4 else 43.5
  boss=box(x,y-4,z0,12,8,8 if z==4 else 8.3)
  # Tie upper boss to sidewall with a rib above the PCB.
  if z>40:
   by=-.4 if y<60 else y
   boss=boss.union(box(x,by,43.5,12,4.9,8.3))
  # 45 degree gussets make the upper end bosses printable from the floor.
  if z>40:
   wall,tip=(-.4,y+4) if y<60 else (120.4,y-4)
   ramp=cq.Workplane('YZ',origin=(x,0,0)).polyline([(wall,43.5-abs(tip-wall)),(wall,43.5),(tip,43.5)]).close().extrude(12)
   boss=boss.union(ramp)
  base=base.union(boss)
  # All screw/pocket/access cuts are applied after every boss is united.
  # This also prevents later unions from refilling another socket.
# Lid retained by six M3 nuts loaded from the outside of each wall.
lid_holes=[(x,y) for x in [20,80,140] for y in [-4.2,124.2]]
for x,y in lid_holes:
 base=base.cut(holez(x,y,44.5,CLEARANCE,8))
 base=base.cut(hexz(x,y,46.5,NUT_DEPTH))
 sy=-8.1 if y<0 else y
 base=base.cut(box(x-3.35,sy,46.5,6.7,4.3,NUT_DEPTH))
# Final endcap fastener cuts: accessible, chamfered M3 nut sockets.
# Nuts still bear against the original seats X=7 and X=153.
for x,reverse in [(0,False),(148,True)]:
 for y,z in cap_holes:
  base=base.cut(holex(x-.2,y,z,CLEARANCE,12.4))
  base=base.cut(hexx(x-.1 if reverse else x+7,y,z,5.1))
  # 1 mm tapered lead-in at each interior mouth; hex flats prevent rotation.
  a0,a1=(6.4,END_NUT_AF) if reverse else (END_NUT_AF,6.4)
  lead_x=x-.1 if reverse else x+11.1
  lead=cq.Workplane('YZ',origin=(lead_x,y,z)).polygon(6,a0/math.cos(math.pi/6)).workplane(offset=1).polygon(6,a1/math.cos(math.pi/6)).loft()
  # Limit the funnel width so it cannot nick either PCB guide.
  lead=lead.intersect(box(lead_x-.1,y-3.5,z-4,1.2,7,8))
  base=base.cut(lead)
  if z==4:
   # Lower a nut into this floor recess, then slide axially into its socket.
   # Keep a closed 0.9 mm floor and preserve the 1 mm PCB-edge support.
   wx=x-12 if reverse else x+12
   base=base.cut(box(wx,y-3.5,.9,12,7,7.3))
  elif y==118:
   # Short top-open well clears the right wall without touching the nearby
   # lid nut pocket at X=20/140. Nut is lowered here before sliding outward.
   wx=x-3.8 if reverse else x+12
   base=base.cut(box(wx,y-3.5,44.4,3.8,7,10))
lid=box(-.1,WMIN,51.8,160.2,136,T)
for x,y in lid_holes:lid=lid.cut(holez(x,y,51.7,CLEARANCE,3.5))
# Working mains-cap revision: single piece with a hidden inlet-flange pocket.
# Add 0.4 mm outward thickness for a 1.35 mm front skin over the flange.
front=box(-3.3,WMIN,0,3.2,136,55)
profiles=json.loads(Path(__file__).with_name('mains_connector_profiles.json').read_text())
def mains_aperture(name):
 return cq.Workplane('YZ',origin=(-3.5,0,0)).polyline(profiles[name]['points_yz_mm']).close().extrude(3.7)
# Visible openings follow the connector STEP outlines, offset 0.25 mm per side.
front=front.cut(mains_aperture('in'))
front=front.cut(box(-1.95,66.6,9.65,2.2,44.8,36.7))
for y in [71,107]:front=front.cut(holex(-3.5,y,28.93,3.4,3.7))
front=front.cut(mains_aperture('out'))
for y in [19.8,59.8]:front=front.cut(holex(-3.5,y,25.57,3.4,3.7))
rear=box(160.1,WMIN,0,3,136,55)
# Signal-cap revision: circular outer apertures, square reliefs inside.
# 13.3 mm bore clears the nominal 12.7 mm BNC barrel. The 15.4 mm
# square body pockets are 2.2 mm deep, leaving a 0.8 mm outer skin.
# Keep the marked face UP; supports are required inside these pockets.
BNC_BORE=13.3; BNC_RELIEF=15.4; BNC_RELIEF_DEPTH=2.2
for y in [15,45]:
 rear=rear.cut(holex(159.9,y,17.1,BNC_BORE,3.5))
 rear=rear.cut(box(159.9,y-BNC_RELIEF/2,17.1-BNC_RELIEF/2,
                   BNC_RELIEF_DEPTH+.2,BNC_RELIEF,BNC_RELIEF))
# USB opening permits plug overmould; centre and height from USB4105 STEP.
rear=rear.cut(box(159.9,79,8.3,3.5,14,8))
# Fitted SKHHLQA010 actuator axis is 4 mm above the PCB; generic model is absent.
for y in [73,62]:rear=rear.cut(holex(159.9,y,14,4.5,3.5))
for y,z in cap_holes:
 front=front.cut(holex(-3.5,y,z,CLEARANCE,3.7))
 rear=rear.cut(holex(159.9,y,z,CLEARANCE,3.5))
# Raised, single-material markings. Local u runs right when viewed from outside,
# local v runs up. All strokes are 1 mm wide and stand 0.6 mm proud.
EMBOSS=0.6

def mark_plane(side,y,z):
 return cq.Plane(origin=(-3.25 if side=='front' else 163.05,y,z),
                 xDir=(0,-1 if side=='front' else 1,0),
                 normal=(-1 if side=='front' else 1,0,0))

def strokes(plane,paths,width=1.0):
 result=None
 for path in paths:
  for a,b in zip(path,path[1:]):
   # Hull of two circles gives a continuous, rounded, robust stroke.
   dx,dy=b[0]-a[0],b[1]-a[1]; length=math.hypot(dx,dy)
   if length<1e-8:continue
   nx,ny=-dy/length*width/2,dx/length*width/2
   s=cq.Workplane(plane).polyline([(a[0]+nx,a[1]+ny),(b[0]+nx,b[1]+ny),(b[0]-nx,b[1]-ny),(a[0]-nx,a[1]-ny)]).close().extrude(EMBOSS+.05)
   for pt in [a,b]:s=s.union(cq.Workplane(plane).center(*pt).circle(width/2).extrude(EMBOSS+.05))
   result=s if result is None else result.union(s)
 return result

def triangle(plane,pts):return cq.Workplane(plane).polyline(pts).close().extrude(EMBOSS+.05)
# AC sine plus arrows: down = input into enclosure, up = load output.
for y,inward in [(89,True),(39.8,False)]:
 plane=mark_plane('front',y,50)
 wave=[(0.2+6*i/24,1.15*math.sin(2*math.pi*i/24)) for i in range(25)]
 d=-1 if inward else 1
 front=front.union(strokes(plane,[wave,[(-4,-2*d),(-4,2*d)]]))
 front=front.union(triangle(plane,[(-6,0),(-2,0),(-4,2.7*d)]))
# I and V describe the measured quantities at the BNCs; these are signal outputs.
for y,label in [(15,'I'),(45,'V')]:
 plane=mark_plane('rear',y,29)
 rear=rear.union(cq.Workplane(plane).text(label,6,EMBOSS+.05,font='DejaVu Sans',kind='bold',halign='center',valign='center',combine=True))
# USB trident, drawn as geometry rather than relying on a symbol font.
plane=mark_plane('rear',86,27)
rear=rear.union(strokes(plane,[[(0,-4),(0,4)],[(-3,1),(-3,-1),(0,-2)],[(3,2),(3,0),(0,-1)]]))
rear=rear.union(cq.Workplane(plane).center(0,-4).circle(1.15).extrude(EMBOSS+.05))
rear=rear.union(cq.Workplane(plane).center(-3,1).circle(1.1).extrude(EMBOSS+.05))
rear=rear.union(cq.Workplane(plane).center(3,2).rect(1.9,1.9).extrude(EMBOSS+.05))
rear=rear.union(triangle(plane,[(-1.45,3),(1.45,3),(0,5.1)]))
# Circular arrow for reset; BOOT stays textual to avoid an ambiguous pictogram.
plane=mark_plane('rear',73,23)
arc=[(2.45*math.cos(math.radians(35+285*i/40)),2.45*math.sin(math.radians(35+285*i/40))) for i in range(41)]
rear=rear.union(strokes(plane,[arc]))
rear=rear.union(triangle(plane,[(2.7,-2.7),(2.95,.05),(.35,-1)]))
plane=mark_plane('rear',62,23)
rear=rear.union(cq.Workplane(plane).text('BOOT',3.5,EMBOSS+.05,font='DejaVu Sans',kind='bold',halign='center',valign='center',combine=True))

# Short groove gauge; print before the 160 mm tray.
gauge=base.intersect(box(72,-9,-.1,16,138,13))
parts={'base':base,'lid':lid,'mains_endcap':front,'signal_endcap':rear,'rail_fit_gauge':gauge}
# Markings stay UP. Both endcaps require supports in their rear pockets.
print_parts={'base':base,'lid':lid.rotate((0,0,0),(1,0,0),180),
 'mains_endcap':front.rotate((0,0,0),(0,1,0),90),
 'signal_endcap':rear.rotate((0,0,0),(0,1,0),-90),'rail_fit_gauge':gauge}
report={}
for name,p in parts.items():
 s=p.val(); assert s.isValid() and len(s.Solids())==1,(name,'invalid/disconnected')
 cq.exporters.export(p,str(OUT/(name+'.step')))
 q=print_parts[name]; b=q.val().BoundingBox();q=q.translate((-b.xmin,-b.ymin,-b.zmin))
 cq.exporters.export(q,str(OUT/(name+'.stl')),tolerance=.04,angularTolerance=.10)
 import trimesh
 m=trimesh.load(OUT/(name+'.stl')); assert m.is_watertight and m.volume>0,name
 report[name]={'valid_solid':True,'watertight_stl':True,'print_bounds_mm':list(map(float,m.extents)),'volume_mm3':s.Volume()}
assembly=cq.Assembly()
for name,p in parts.items():
 if name!='rail_fit_gauge':assembly.add(p,name=name)
assembly.export(str(OUT/'enclosure_assembly.step'))
# Check all enclosure pairs for actual solid overlap (shared boundaries are OK).
keys=[k for k in parts if k!='rail_fit_gauge']; overlaps={}
for i,a in enumerate(keys):
 for b in keys[i+1:]:
  v=parts[a].intersect(parts[b]).val().Volume(); overlaps[a+' / '+b]=v
  assert v<.01,(a,b,v)
report['assembly_overlap_mm3']=overlaps
# Flat-bed coverage: sections immediately above the bed must match the face
# outline through the first 0.8 mm. This catches floating first-layer geometry.
flat_report={}
for name in ['mains_endcap','signal_endcap']:
 q=print_parts[name];bb=q.val().BoundingBox();q=q.translate((0,0,-bb.zmin))
 slices=[q.intersect(box(-200,-200,h,500,500,.02)).val().Volume()/.02 for h in [.02,.18,.38,.78]]
 assert min(slices)>4500 and min(slices)>.98*max(slices),(name,'bed contact/orientation',slices)
 assert q.val().BoundingBox().zlen<4.1,(name,'not lying flat')
 flat_report[name]={'bed_section_areas_mm2':slices}
report['flat_bed_checks']=flat_report
# A PCB envelope verifies the slot floor and end-panel clearances.
pcb=box(0,0,8.4,160,120,1.6)
for name in keys:
 v=pcb.intersect(parts[name]).val().Volume();report[name]['pcb_overlap_mm3']=v
 assert v<.01,(name,'PCB overlap',v)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
