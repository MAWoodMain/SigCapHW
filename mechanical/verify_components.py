import cadquery as c,json, pathlib,sys
REPO=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
OUT=pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'mechanical/generated').resolve()
MANIFEST=pathlib.Path(__file__).with_name('pcb-models.json')
part_names=['base','lid','mains_endcap','signal_endcap']
if (OUT/'inlet_mounting_frame.step').exists():part_names.append('inlet_mounting_frame')
parts={x:c.importers.importStep(str(OUT/(x+'.step'))) for x in part_names}
results=[];missing=[];vis=c.Assembly()
for d in json.load(open(MANIFEST)):
 f=d['file'].replace('${KICAD10_3DMODEL_DIR}','/usr/share/kicad/3dmodels')
 if not pathlib.Path(f).exists():f=str(REPO/'SigCap.pretty'/pathlib.Path(f).name)
 if not pathlib.Path(f).exists():missing.append(d['ref']+': '+pathlib.Path(f).name);continue
 a=c.importers.importStep(f)
 for ax,deg in zip([(1,0,0),(0,1,0),(0,0,1)],d['rotate']):a=a.rotate((0,0,0),ax,-deg)
 a=a.translate(d['offset']).rotate((0,0,0),(0,0,1),d['pos'][2] if len(d['pos'])>2 else 0).translate((d['pos'][0]-60,150-d['pos'][1],10))
 overlaps={n:round(a.intersect(p).val().Volume(),5) for n,p in parts.items()}
 results.append({'ref':d['ref'],'overlap_mm3':overlaps})
 if any(x>.01 for x in overlaps.values()):print('INTERFERENCE',results[-1],flush=True)
 if d['ref'] in ['J1','P1','J2','J3','J4']:vis.add(a,name=d['ref'])
report={'models_checked':len(results),'models_unavailable':missing,'component_overlaps':results}
pathlib.Path(OUT/'component_validation.json').write_text(json.dumps(report,indent=2))
vis.add(c.Workplane('XY').box(160,120,1.6,centered=False).translate((0,0,8.4)),name='pcb_envelope')
vis.export(str(OUT/'connector_preview.step'))
print('CHECKED',len(results),'MISSING',missing)
