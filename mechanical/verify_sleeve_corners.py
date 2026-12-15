import cadquery as c,json,sys
from pathlib import Path
O=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('generated');b=c.importers.importStep(str(O/'one_piece_sleeve.step'))
def box(x,y,z,dx,dy,dz):return c.Workplane('XY').box(dx,dy,dz,centered=False).translate((x,y,z))
wall=[]
for z in [15,25,35,45]:
 t=b.intersect(box(79.5,119,z-.01,1,9,.02)).val().Volume()/.02;assert abs(t-6.5)<.001
 wall.append({'height_mm':z,'wall_thickness_mm':t})
ports=[]
for x in [11.7,148.3]:
 for y,z in [(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]:
  a=box(x-.01,y-4,z-3.75,.02,8,7.5).cut(b).val().Volume()/.02;assert abs(a-42)<.001
  ports.append({'plane_x_mm':x,'axis_yz_mm':[y,z],'rectangular_opening_mm':[7,6],'area_mm2':a})
for x in [12.25,136]:
 for y in [4.5,118]:assert b.intersect(box(x,y-3.4,40,11.5,6.8,11.7)).val().Volume()<.001
for x in [0.2,159]:
 for y,w in [(-.3,.29),(120.1,1.3)]:assert box(x,y,3.4,.5,w,4.3).cut(b).val().Volume()<.001,'Lower boss-wall gap'
for x in [-.09,160.08]:
 for y,z in [(4.5,4),(115.5,4),(4.5,47.5),(118,47.5)]:
  assert box(x,y+2.8,z-.1,.01,.2,.2).cut(b).val().Volume()<.001,'Boss face not flush'
(O/'wall_and_corner_checks.json').write_text(json.dumps({'uniform_right_wall':wall,'eight_plain_rectangular_entries':ports,'upper_loading_channels_clear_of_haunch_fragments':True,'lower_bosses_join_sidewalls_without_gaps':True,'all_corner_boss_faces_flush_with_end_rims':True},indent=2)+'\n')
print('Wall, channels, all eight entrances and flush corner joins passed.')
