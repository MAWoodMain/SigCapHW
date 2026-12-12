SIGCAP — MAIN BODY NUT ACCESS, WORKING REVISION A
12 December 2026

This is a main-body revision for review before the next complete kit version.
The earlier full kit and the current endcap shapes are not replaced here.

WHAT WAS OBSTRUCTED
The four lower endcap nut mouths opened just above the floor, but the floor
beyond each mouth blocked the lower portion of a nut during axial insertion.
At both ends, the upper-right pocket also intersected the continuing side
wall along its insertion path. These were geometric access obstructions.

CHANGES
Endcap nut pockets are now 6.0 mm across flats, with tapered lead-ins. Standard
M3 nuts are assumed to be about 5.5 mm AF and 2.4 mm thick. Nut seat positions
and screw lengths remain as before. The lower pockets have floor access wells;
the upper-right pockets have short top-open wall wells, located before the
nearby lid nut pockets. These are blind internal recesses, not outside holes.
The well floors are nominally 0.9 mm thick; the lowest part of each lead-in
retains 0.8 mm. PCB guides, lid nut areas and corner screw axes are unchanged.
All fastener cuts are applied after the structural unions to prevent refill.

PRINT THE TEST SECTION FIRST
nut_access_test.stl is a 26.1 x 136 x 51.8 mm section of the front end of the
actual revised body. It contains all four endcap pocket positions and the
nearest two lid nut areas. The rear end is mirrored; its paths were checked
separately in CAD. The previously successful PCB-width fit gauge is unchanged.

Print both the test and full body with the supplied floor-down orientation,
0.4 mm nozzle, 0.20 mm layers, 5 walls, 6 top/bottom layers, 25% gyroid, and
SUPPORTS DISABLED. In particular, do not fill the screw/nut pockets with
supports. Check the small bridges at the pocket roofs in the slicer. These
body instructions differ from the recessed endcaps, which need supports.
Use your calibrated single-material filament profile.

LOAD NUTS WITH LID OFF, BEFORE INSERTING PCB
1. Remove any strings, burrs or bridge droop at the nut mouths.
2. Lower a nut into the clear area behind the boss. For lower nuts this is
   the floor well; for upper-right nuts it is the short top-open wall well.
   Keep the nut hole aligned with the endcap screw axis and its flats level.
3. Slide the nut toward the endcap face into the hex pocket until it reaches
   the original seat. A spare M3 x 20 mm or longer screw through the body end
   face can help start the threads and draw the nut in. Hold the nut aligned
   until it enters the hex; do not force it or use high tightening torque.
4. Remove the temporary screw, then use the normal endcap fixings during
   assembly. Repeat for all eight nuts before fitting the PCB. The two
   upper-left pockets already had an open approach; their lead-ins are larger
   now. Existing endcap screw positions and engagement remain unchanged.

CHECKS AND LIMITS
All eight paths were checked with a 6.0 mm AF x 2.7 mm thick nut-clearance
allowance: both lowering into the approach area and sliding axially into
position. All swept paths are clear. A rotated standard M3 nut intersects
the retaining flats, confirming the seats still block free rotation.
CAD comparisons confirm no changes to PCB guides or lid nut regions, and no
breakthrough of the outside side walls or bottom skin. The endcap STLs and
PCB-width gauge are byte-for-byte unchanged. The new body only removes
material from the earlier body.

The body and test section are valid single CAD solids and watertight meshes.
Bambu Studio 02.06.00.51 sliced them for H2D 0.4 mm, 0.20 mm layers, Generic
PETG on Textured PEI with supports off; it returned Success and no plate
warnings. Ninety available component models still clear the enclosure; the
nine unavailable models are listed in component_validation.json.
No physical print or strength test of this revision has yet been performed.
The local thin floors and retention features need the proposed fit trial.
The previous electrical-safety limits of the mechanical prototype still apply.

FILES
base.stl / base.step: revised full body (STL oriented for the bed).
nut_access_test.stl / .step: short end-section fit test.
body_nut_access_preview.png: cutaway access diagrams and loading directions.
nut_access_checks.json: insertion sweeps, retaining-flat and preservation checks.
validation.json / component_validation.json / slicer_validation.json: results.

REPRODUCE IN THE REPOSITORY
mechanical/build_enclosure.py creates the revised body and current working
endcaps; it needs mains_connector_profiles.json beside it. Generate into a
fresh output directory. Then run mechanical/verify_nut_access.py with that
output directory as its argument; this also exports the short nut test section.
mechanical/generated/ remains the archived v0.3 baseline for comparisons.
