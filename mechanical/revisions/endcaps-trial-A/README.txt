SIGCAP — WORKING ENDCAP REVISIONS, TRIAL A2
12 December 2026

A2 change: removed the small central ledge at the bottom of the inlet
opening. Its bottom edge is now straight. Only that material was removed;
the signal cap STL is byte-for-byte identical to trial A. Connector
clearances were rechecked and both caps re-sliced with supports enabled.

These are the two endcap revisions for review before the next complete
case version. The published v0.3 kit is unchanged. The PCB width has been
physically confirmed by the user's rail-fit print; the new caps are CAD-
and slicer-checked but have not yet been physically tested.

SIGNAL CAP
Round outer BNC holes: diameter 13.3 mm, at the existing centres.
Square internal body reliefs: 15.4 x 15.4 mm, 2.2 mm deep.
Remaining outer lip: 0.8 mm (four layers at 0.20 mm).
USB, switch openings, embossed symbols and mounting holes retain their
previous geometry. The round face covers the connector-body corners.

MAINS CAP
One piece again: no separate inlet mounting frame or its two extra screws.
The inlet's front opening follows the housing/fuse-drawer outline with
0.25 mm clearance per side. A 44.8 x 36.7 mm blind recess on the inside
hides its flange. The original inlet-flange screws are accessible from
outside through two clearance holes.
The outlet cutout follows its actual STEP profile, also with 0.25 mm
clearance per side; its rounded corners replace the oversized rectangle.
The cap is 3.2 mm thick instead of 2.8 mm, extending 0.4 mm outward.
Its inlet recess is 1.85 mm deep and leaves a 1.35 mm front skin.
Corner screw positions and PCB location are unchanged. The case/lid and
PCB-guide dimensions are not revised here.

PRINTING
Use the supplied STL orientation: marked outside faces UP, backs on bed.
Use one material throughout. Supports are required beneath the internal
inlet-flange pocket and the two square BNC-pocket roofs.
Verified slicer starting point: H2D 0.4 mm nozzle, 0.20 mm layers, 5 walls,
6 top/bottom layers, 25% gyroid, normal(auto) supports, build plate only,
45-degree threshold, support for bridges enabled, 0.20 mm top separation,
3 top interface layers. The geometry check used Generic PETG and Textured
PEI; select the calibrated profile for your actual filament.

The first-layer image uses pink for model paths and teal for support paths.
These are preview colours only: no colour or filament changes are needed.
Remove all support before inserting connectors or fitting the PCB. Clear
support carefully around the thin BNC lips. Do not scale the whole parts:
it would move the tested connector centres.

FIT CHECK
With all power disconnected, check both endcaps against the fitted parts.
Confirm BNC mating/bayonet access, USB/switch access, inlet seating and fuse-
drawer removal, and outlet plug insertion. These clearances are drawn from
nominal CAD and must still be checked on the actual assembly. The existing
M3 connector and corner fixings remain; select lengths for full nut engagement
and clear tips. The separate-frame retaining screws are no longer used.

FILES
mains_endcap.stl / signal_endcap.stl: ready-oriented, millimetres.
Corresponding STEP files: editable solids in assembly coordinates.
endcaps_preview.png: actual outside and inside geometries.
first_layer_with_supports.png: generated Bambu Studio extrusion paths.
validation.json: valid solids, watertight meshes, case/PCB clearances and
bed orientation. feature_checks.json checks round/square BNC sections and
confirms no separate inlet slot or obsolete frame-retaining holes.
component_validation.json: 90 available component models checked without
intersection; nine unavailable models are listed in the report.
slicer_validation.json: successful Bambu Studio 02.06.00.51 slice, with
supports generated and no plate warnings. G-code is not included.

REGENERATE FROM REPOSITORY
The working mechanical/build_enclosure.py plus mains_connector_profiles.json
create these revisions. mechanical/generated/ and PRINT_GUIDE.txt retain the
published v0.3 kit and its instructions; they are not the new cap outputs.
Run the generator into a fresh output directory, not over the v0.3 baseline:
python mechanical/build_enclosure.py /path/to/fresh/output
Requires CadQuery 2.8 and trimesh. The sampled connector outlines are derived
from the repository Bulgin STEP files and include the fuse-drawer feature.

This remains a mechanical fit prototype; the prior electrical-safety limits
of the complete enclosure still apply. No physical fit or safety testing of
these revised caps is claimed.
