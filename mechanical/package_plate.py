#!/usr/bin/env python3
"""Create separate geometry plates; the release adds H2D process settings later."""
import sys,trimesh,zipfile,xml.etree.ElementTree as E
from pathlib import Path
O=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('generated')
D=Path(sys.argv[2]) if len(sys.argv)>2 else O/'geometry_plates';D.mkdir(parents=True,exist_ok=True)
ns='http://schemas.microsoft.com/3dmanufacturing/core/2015/02';E.register_namespace('',ns);q=lambda n:'{'+ns+'}'+n
plates=[('01_body_and_lid',[('base',(5,5)),('lid',(5,151))]),('02_endcaps_supports_on',[('mains_endcap',(20,20)),('signal_endcap',(85,20))]),('03_fit_checks',[('nut_access_test',(20,20)),('rail_fit_gauge',(60,20))])]
for title,layout in plates:
 root=E.Element(q('model'),{'unit':'millimeter','{http://www.w3.org/XML/1998/namespace}lang':'en-US'})
 E.SubElement(root,q('metadata'),{'name':'Title'}).text='SigCap Enclosure v0.4: '+title
 res=E.SubElement(root,q('resources'));build=E.SubElement(root,q('build'))
 for i,(name,xy) in enumerate(layout,1):
  m=trimesh.load(O/(name+'.stl'));obj=E.SubElement(res,q('object'),{'id':str(i),'type':'model','name':name});mesh=E.SubElement(obj,q('mesh'));vs=E.SubElement(mesh,q('vertices'));fs=E.SubElement(mesh,q('triangles'))
  for x,y,z in m.vertices:E.SubElement(vs,q('vertex'),dict(x=f'{x:.6f}',y=f'{y:.6f}',z=f'{z:.6f}'))
  for a,b,c in m.faces:E.SubElement(fs,q('triangle'),dict(v1=str(a),v2=str(b),v3=str(c)))
  E.SubElement(build,q('item'),{'objectid':str(i),'transform':f'1 0 0 0 1 0 0 0 1 {xy[0]} {xy[1]} 0'})
 path=D/(title+'.3mf')
 with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('[Content_Types].xml','<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
  z.writestr('_rels/.rels','<?xml version="1.0"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
  z.writestr('3D/3dmodel.model',E.tostring(root,encoding='utf-8',xml_declaration=True))
 scene=trimesh.load(path);assert len(scene.geometry)==2;assert scene.bounds[1,0]<300 and scene.bounds[1,1]<320
 print(title,len(scene.geometry),'objects',scene.bounds.tolist())
