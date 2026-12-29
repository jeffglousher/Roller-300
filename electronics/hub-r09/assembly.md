# R09 · Print and assemble at home

**Assembly plan for review.** Use the [harness fit study](harness/Harness.limo) and the [four tie points](cables.md#cable-routing-in-the-printed-housing). Printable files are still pending. Resolve the retention, controller hole patterns, plug clearances and loaded wheel fit before releasing the enclosure.

## What goes into one hub

| Source | Parts |
|---|---|
| Board supplier | One [fully soldered carrier](factory.md) including the Pi socket, both USB connectors and anchors, depth and telemetry sockets, onboard sensors and six LEDs. Optional bare footprints stay empty. |
| Print at home | Base with camera seats, two thermal guide rails, two front controller risers, rear bridge, front mask and collar, vented cover, rear cap, cable restraints and opaque light baffles. Use R09 geometry for the bridge and cable exit. |
| Fit separately | Screws, captive hardware, Pi spacers, controller isolators and compression stops, compliant pads, two front diffusers and four light guides. Include four soft lacing ties per hub. The optical pieces need light-transmitting material. Printed opaque sleeves around the guides block stray light. |
| Plug in at home | Header-equipped Pi Zero 2 W, one Pixracer, their cards, downward Camera Module 3 Standard, Adafruit 6574 depth board and TOPDON TC002C Duo when fitted. Use preterminated cables. |

The [parts list](components.csv) covers two hubs with one original Pixracer and one mRo Pixracer Pro M10064C. One Pi and one thermal camera are recorded. A second Pi is needed to populate both. A second TOPDON is only required for simultaneous thermal imaging.

**Check before ordering.** The Pi needs its male 40-pin header already soldered. Verify the required output headers on each controller, especially the Pro's right-angle 3×8. If missing, arrange supplier installation or obtain the preassembled version. Verify the orientation and pin order of each ready-made lead. No soldering or crimping at home.

## Installation order

Keep battery, drive and external feeds disconnected during fitting. Follow the [cable guide](cables.md) and [connections](interfaces.csv). Tag both ends of the six-pin leads **T2** and **FC POWER** and route them through separate printed restraints. Keep T2 captive inside the hub. Check that FC POWER cannot reach J4 or TELEM2 and T2 cannot reach POWER. Both accept the same plug. If needed, revise the restraints or guard the sockets before powering. Mark **PI PWR** and **USB HOST** at the Pi as well.

1. **Prepare the lower housing.** Dry-fit the floor camera, depth head, light guides, restraints and captive hardware while the underside is accessible. Before seating the depth board plug the Qwiic lead into CONN4 on the +Y side. Feed the free end around the edge with the cover off. Thread soft ties into the guide and rear panel while accessible. Pass the disconnected FC POWER and PI PWR leads through their own rear openings before mating them. Use insulating bearing surfaces. Check screw heads against exposed copper. Keep the sensor vent open.
2. **Connect the Pi before seating it.** Insert both microSD cards in their respective boards. Connect power to PWR IN, the host end of the directional OTG jumper to the Pi USB data port and the 22-pin end of the CSI ribbon to the Pi. Route the ribbon through the side notch. Face the Pi downward, card end to the right in KiCad's top view. Align pin 1 and lower the Pi squarely onto J1 and four 11 mm spacers. Never pull the header home with screws.
3. **Connect the carrier.** Seat the other end of the OTG jumper vertically in J8. Plug the straight GH6 lead into J4 and the free Qwiic end into J2. Route J2 below the servo lead exit, clear of the LEDs. Connect the 15-pin ribbon end to the downward camera. Secure the depth lead to the guide tab and align it with the side recess before fitting the cover.
4. **Install the printed bridge and two front risers.** The bridge blocks both Pi plugs if fitted first. Keep the underside of the beam flush. Check the actual cable boots and bends before tightening.
5. **Mount the Pixracer on its isolators.** Check underside access first. On the Pro, pre-fit the unpowered FC POWER lead if the bridge will obstruct its latch. Connect T2 from J4 to the original's TELEM2 or the Pro's six-pin U3/T2. Avoid the Pro four-pin telemetry port. Use the raised side exit and check controller orientation, card access, isolation travel and cable slack.
6. **Fit the thermal camera and close the case.** When fitted, support the TOPDON in its printed cradle with the USB-C plug seated in J7. Keep bending loads off the socket. Position the rear panel with the cover off. Lace T2 on the two upper shelves and FC POWER on the lower tongue. Verify the free ends cannot reach the wrong ports, then check the lenses, edge recess and guide clearances while closing the cover. Label the controller type and revision.

For Pi service, disconnect power, lift the cover, release the lacing and free the rear panel. Remove the controller and rear bridge before lifting the Pi. Release the cables without pulling on the ribbon or bending the header. Check tool and latch access on the first physical fit.

## Mechanical checks before print release

Use the seated [clearance check](fit.json) in the R07 carrier frame, in millimetres with X forward. The exploded view is illustrative. Check 5 mm spacer diameters against the assumed 6 mm clear Pi mounting lands. The bridge has only 1 mm nominal clearance over the plugs. Check the flush anchor, bridge stiffness, vibration, harness supports and enclosure hold-downs.

The bridge bears at local X34.75, Y1 and Y15.25. The controller mounts still use Y±15.25. The free end over the boots needs a flush retention solution. No protrusion below the beam is allowed in the cable path. Validate bridge flex and vibration before accepting any print. Fit the two front posts at X65.25, Y±15.25. Support height is 16.9 mm plus the 6 mm isolator trial. Verify the actual mounting pitch, fastener diameter, compression stops, orientation and card access for each controller.

## System checks after design release

Follow the [power limits and sequence](power.md) and [acceptance register for both controllers](power-tests.csv). Complete unpowered isolation checks first. Confirm both power inputs at the actual connectors. Perform electronics-only checks with the servo feeds physically disconnected. Vehicle tests require separate authorization and a qualified independent drive cutoff.

Keep drive power disconnected for initial checks. For each hub record power sequencing, latch-off and recovery, no USB backfeed, camera capture with the exact Pi and operating system, simultaneous Wi-Fi and CSI, ToF current and HDC readings, telemetry in both directions and independent front and floor dimming. Verify dark startup, 0/50/100% outputs, stale commands and full-duty heat. Check for image bands and internal flare. Verify removable covers and leads with the wheels loaded. Record any unavailable software separately. No claim of operational Robot Studio control until the real link passes its own stop and fault tests.
