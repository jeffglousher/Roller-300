# Roller-300 mechanical completion review

**Update** · [K38](../roller-k38/README.md) revises all four seats, locates both arches and adds a replaceable rear skid. The measurements and open items below describe the earlier design. Use the [K38 fit sheet](../roller-k38/fit.csv) for the revised hardware.

**Start with the [K35 housing](../roller-k35/README.md) and bare [K36 wheels](../roller-k36/README.md) for the unpowered fit trial.** Skip the K37 tire. Keep both internal TPU connections. If temporary tape is needed for a traction comparison, mark it on the trial record and recheck runout. Leave the tread decision for the full wheel.

**Full build reference** · [K32 assembly, view 70](../roller-k32/review/Roller-300-K32.limo) · [K31 editable lower and arches](../roller-k31/integrated/Chassis.limo) · [K30 drive section](../roller-k30/README.md) · [K23 full treaded wheel](../roller-k23/README.md)

**Fit reference** · [K36 assembly, view 67](../roller-k36/review/Roller-300-K36.limo) · [Drive measurements](../roller-k30/fit.csv) · [Coupon transfer checks](../roller-k34/trial.csv) · [Wheel measurements](../roller-k36/trial.csv)

Keep both continuous servos, direct drive, printed hubs, one inner spacer per side, two 6907 bearings per side at 31 mm centers, sacrificial TPU interfaces and the printed nut and cross-pin. No wheel sensor or enclosure work in this review. The K35 cut removes the arch mounts. Transfer the drives to the full lower when ready. The fit coupon cannot be extended into the full frame.

## First decision · Where does the axle sit?

The coupling alignment target is ≤0.10 mm at both ends. The current pocket alone does not hold the bearing center within that target. This is a tolerance risk even with nominal PETG geometry. It is **not** a measured offset in the assembled vehicle.

[New native bearing checks](seats.json) use the actual saved K32 and K36 body definitions. Four bearing envelopes per model were translated independently in Z at their installed axial positions. Each result below was the same on both sides of both models.

| Bearing center from nominal | Native result |
|---|---|
| 0.17 mm down | Intersects lower |
| 0.13 mm down | Clears lower and lid |
| Nominal | Clears lower and lid |
| 0.09 mm up | Clears lower and lid |
| 0.20 mm up | Intersects lid |

The 45° lower tangents give a theoretical centered drop of (27.60 − 27.50) × √2 = 0.141 mm. The upward allowance in the nominal crown is 0.10 mm. The earlier [K30 roof test](../roller-k30/stops.json) also bounded contact at +0.12 mm. The [hub and spacer probes](hub.json) clear both halves at −0.13 mm and intersect the lower at a deliberately excessive −9 mm. These are sampled rigid positions. Actual bearing play, journal fit, molded teeth, TPU deflection, servo alignment, loads and PETG distortion determine where the assembly sits. The load direction can reverse between a supported frame and a vehicle resting on its wheels.

**Next bench check.** With power disconnected, fit the bearings, spacer and hub without the servo. Check both lids seat by hand. Compare drag and measure the hub axis relative to the housing while gently reversing radial load. Use two axial stations to distinguish tilt from translation. Compare to the actual servo axis with the case seated. Repeat on both sides after the lids are secured and after 24 hours. Check the 40.50 mm servo opening, which has zero nominal height allowance. Check both spline pilots by hand. The smooth references overlap the pilots 0.10 mm radially, and actual tooth engagement remains unproven. Check both TPU fits, seal clearance, axial travel ≤0.30 mm, parking gap ≥0.15 mm, printed nut engagement, pin release and a fresh pin on reassembly.

**If the axes miss**, trial two broad bearing lands on the lower slopes with the roof relief retained. Adjust against the measured print error. Preserve the flat print seam, lead exit, curved side contact, lid clearance and independent bearing support. Avoid applying preload through the lid or using the servo to center the shaft. First verify the change on a short cut from the revised housing. A centered, free-running assembly that meets the limits under both load directions needs no speculative seat change.

## Remaining mechanical work in order

1. **Locate the circular chassis.** Return to the integrated K31 lower with solid K30 lids. Add short, broad, self-locating steps at the two removable arch joints. Use one locating end and relieve the other along the span to accommodate shrinkage. Keep the flat printing faces and existing screws. Prove that either arch sits without screws, then lifts straight off without disturbing the other drive. Check tall 4 mm plates, ear roots, washer seats and lower junctions for flex, cracking and creep. The one-wall profile is a fit setting.
2. **Finish the full wheel and service path.** Retain Ø246 mm as the finished diameter. The [K23 wheel](../roller-k23/BENCH.md) is the keyed TPU and separate rim-ring reference. Test skin walk, key compression, runout, backlash, pin and nut access, floor marking and noise. In the [full chassis](../roller-k31/README.md), each full tire blocks two outer lid drivers and the arch crosses the lid exit. Remove pin, nut and wheel, then arch, lid and drive. Reassemble in reverse with a fresh pin. Check both sides with real hands, tools and leads. Keep 52 mm for pin withdrawal and 70 mm for the checked wheel pull. A lid-on lift is blocked.
3. **Control rocking and protect the underside.** Preserve the [K32 carrier](../roller-k32/README.md) and 170 mm battery slide. Verify rear restraint with an inert pack. The present design relies on strap friction. Measure resting angle and front and rear ground clearance with representative masses. The 13.06° nose-down estimate uses provisional masses. Separately, at 15° rear-down the pad has only 3.15 mm nominal ground gap and reaches the floor around 17.1° rear-down. These are opposite directions. Design a replaceable skid or bumper so the carrier and dock faces are protected without obstructing extraction or docking. Set adjustable dock height and contact travel after measuring.
4. **Guard the moving interfaces.** Protect fingers, hair and wires at the spokes, wheel-to-frame gaps, coupling openings, threaded locks and loose hardware. Keep the guards removable for drive service and verify clearance with wheel flex and full axial travel. Assess retention and access again after impact and wear. Include cleaning and inspection. [CPSC toy safety guidance](https://www.cpsc.gov/Business--Manufacturing/Business-Education/Toy-Safety) identifies wheels, tires, axles and access to moving parts as relevant review areas. No child-use qualification is implied.
5. **Close the build and tests.** Consolidate one mechanical parts list, support-free PETG orientations, actual wall counts, assembly steps, screw lengths, purchase delta and current CAD. After the unpowered checks, require independent support, guarding, verified controls, stopping and cutoff before any separately authorized powered trial. Check startup, minimum repeatable speed, neutral drift, coast, pitch, noise and tire grip on the final wheels. Test durability, impact and fatigue separately.

## Constraints to carry into CAD

- Width is 295.8 mm on the bare coupon and **296.6 mm** at the full rim rings. At 0.30 mm outward travel on each side, the full build has **2.8 mm combined** left for other play, print error, runout, guard protrusion and uncertainty. Measure through a full revolution at both axial limits. The project limit is 300 mm. Keep added protection inboard where possible.
- The full model calls for 12 M4 × 20 screws at the lids, four at the arches, eight at the rim rings and four on the carrier. That is 28 screws, 28 nuts and 20 washers, plus four M4 × 16 sets on the existing arms and two factory servo screws. The pictured kit lists 20 M4 × 20. Recount before ordering. The trial needs just the twelve lid sets and factory screws. Evaluate eliminating the eight rim screws only if a simpler lock can retain the tread and still allow service.
- Two bare K36 wheels have about 15% of the estimated rotational inertia of the K23 treaded pair, from [K36 extrusion](../roller-k36/plate/audit.json) and [K23 deposition](../roller-k23/moment.json). A temporary wrap cannot reproduce the final rolling behavior. The bare trial can reveal fit, rub, runout and obvious flex.

## Reproduce the review

The read-only K30, K31, K32, K35 and K36 checks matched their retained evidence. The [first attempt](failed-thin.json) at the extra bearing screen stopped while triangulating the +0.15 mm upper overlap, with no accepted rows. The completed screen uses +0.20 mm for that positive control. The [seat](seat_review.py) and [hub](hub_review.py) scripts recorded 78 and 38 native intersections respectively, including self and interference controls. Both replayed the original subsets after probing. No CAD or printer settings changed. No physical measurements were inferred.

Run `py -B design/mechanical-review/hub_review.py` from the repository root to validate both records and source models without relaunching CAD. The next action is measuring the bearing and servo alignment on the existing coupon. Arch registration can proceed independently. The full assembly remains incomplete.
