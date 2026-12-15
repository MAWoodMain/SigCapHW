SIGCAP ONE-PIECE SLEEVE — VARIANT S2
15 December 2026

S2 supersedes S1: the mid-height wall step is removed, the right wall is
uniformly 6.5 mm thick, and corner pocket entries are plain 7 x 6 mm
rectangles. The upper loading channels no longer contain triangular ramp
remnants. Lower corner blocks now join the side walls fully, and all boss
faces are flush with the end rims. Rectangular nut-loading mouths remain
open intentionally. The original PCB seating edges, nut seats and endcap holes remain.
Compatible with the existing enclosure v0.4 endcaps, without modifications.

WHAT TO PRINT
one_piece_sleeve.stl replaces BOTH base.stl and lid.stl. It is one solid part.
Reuse the current mains and signal endcaps, and the same M3 endcap fixings.
There is no removable lid, lid seam, lid nut slot or lid screw hole.

The existing v0.4 endcap files and their Bambu project are included unchanged
for convenience. Do not print the old base or lid for this variant.

PRINTING
The main STL already stands on its mains-end face: footprint 55 x 136 mm,
height 160.2 mm. Do not auto-orient it onto its long side. The supplied Bambu
project uses H2D 0.4 mm, 0.20 mm layers, 5 walls, 6 top/bottom layers, 25%
gyroid, SUPPORTS OFF and an 8 mm outside-only brim. The end-up orientation
makes the integral roof a vertical wall during printing. Axial haunches and
short nut-pocket bridges are designed into the end regions.

Select your actual calibrated filament before slicing. The prepared projects
use Generic PETG on Textured PEI as an example, one material, no AMS or colour
changes. No sliced G-code is supplied. Keep 100% scale, millimetres.

TEST SECTIONS FIRST
mains_end_fit_test.stl and signal_end_fit_test.stl are optional 24.1 mm tall
closed-roof end sections, printed in the same direction as the full sleeve.
Try nut loading and an existing endcap on these before printing the full part.
Load the nuts through the actual endcap-facing opening, not through the
artificial cut face of a test section. The true end has the four screw bosses.
In the supplied orientation, the mains test's true end is on the bed; the
signal test's true end is at the top. Supports OFF; the test project uses a
3 mm outer brim. Remove brim/elephant-foot from the endcap mating faces.
These test pieces are not installed in the final assembly.

INSIDE NUT LOADING — BEFORE THE PCB
Set the sleeve horizontally on the broad face nearest the PCB guide slots.
Keep both endcaps off. There are four regular M3 nuts per end, eight total.
Each seat is reached from the open end through an internal approach area.
No outside nut-loading hole or lid opening is used.

Use fine long-nose pliers or tweezers to feed a nut through the open interior
below its boss. About 15 mm behind the end, lower the two lower nuts into
their floor wells, or raise the two upper nuts into their clearance channels.
Keep the flats aligned, then slide the nut towards the endcap into its hex
seat. A spare M3 x 20 mm or longer screw through the matching endcap screw
axis helps engage and draw the positioned nut into the seat. Remove that
positioning screw afterwards. Do not force or overtighten the nut.

The clearance channels accommodate a 6.0 mm AF x 2.7 mm loading envelope;
regular M3 nuts are assumed to be about 5.5 mm AF and 2.4 mm thick. Printed
hex flats still stop the nuts from turning. Test with your actual nuts first.
Keep the body horizontal and handle it gently so the preloaded nuts stay in
place while fitting the PCB. Confirm all eight seats before inserting it.

PCB AND ENDCAP ASSEMBLY
With all power disconnected, fit the mains endcap to the PCB's two mains
connectors on the bench, using the existing connector-flange screws/nuts.
Slide the PCB through the sleeve's MAINS end with the SIGNAL edge (BNC/USB)
leading. The attached mains cap trails behind and stays outside the sleeve.
This lets you fit the connector-flange nuts before they become harder to
reach inside the tube. The PCB edge seating profiles and height are retained.
The signal connectors should emerge at the far end without forcing.

Seat and secure the mains cap with its four existing M3 x 14 mm cap screws.
Fit the existing signal cap over the BNCs and switch stems, then secure it
with the other four M3 x 14 mm screws. Confirm plugs, fuse-drawer access and
RST/BOOT operation. The new sleeve does not require the six lid nuts/screws.
For UART access or board servicing, disconnect all power, remove the endcaps
and withdraw the PCB. No electrical rewiring is part of this variant.

HARDWARE
8 x M3 x 14 mm cap screws + 8 M3 nuts for the endcaps, unchanged from v0.4.
4 x M3 x 10 mm cap screws + 4 M3 nuts for mains connector flanges, unchanged.
If reusing assembled endcaps, keep their existing flange hardware.
A longer M3 screw and tweezers/long-nose pliers are temporary assembly tools.
Check full engagement and clear screw tips; tighten gently.

FILES
PRINT/STL: one sleeve, two optional collar tests and two unchanged endcaps.
PRINT/BambuStudio: 01 sleeve end-up (supports OFF), 02 collar tests (OFF),
03 existing endcaps (ON, copied unchanged from v0.4).
CAD: editable parts and a three-part assembly with the existing endcaps.
DOCS: end-up view and closed-roof nut-loading sections.
SOURCE: standalone sleeve/plate generators and requirements.
VALIDATION: geometry, nut paths, PCB/component insertion and slice reports.
MANIFEST.json / SHA256SUMS.txt: identity, compatibility and checksums.

CHECKED / NOT YET PHYSICALLY VERIFIED
The sleeve and both collars are single valid CAD solids and watertight meshes.
All eight inside feed, raise/lower and axial seating routes were checked with
the roof CLOSED. All eight existing endcap bolt axes clear in the assembled
models, with the original nut seats and M3 x 14 mm screw reach retained.
The PCB plate can slide continuously through the guides. Ninety available
component models clear in position and during insertion; nine missing models
are listed in the report. The saved projects re-opened and sliced with
supports OFF, no plate warnings and no filament changes.

These are CAD/slicer results, not a physical assembly or print test of S2.
Try the collars first, including the practical tool access and nut fit. Check
all real components and solder leads during insertion; stop rather than force
anything. The PCB-width fit of the earlier guide is the prior physical result.

This remains a mechanical prototype for a board carrying hazardous mains.
The earlier material, fire, thermal, insulation, earthing and accessibility
limitations still apply. Plastic provides no conductive chassis earth bond
or aluminium shielding. No electrical-safety qualification or IP rating is
claimed. Do not energise based on mechanical fit alone.
