# Roller 300 · S03 controller and power package

**Use the controller underside for Rev G.** The Pi and Pixracer hub moved forward 8 mm. Both arms carry the existing power card horizontally. The battery, dock and axle stayed fixed. The [native S03 assembly](S03.limo) shows the K21 shoe. The same arm feet also fit the mechanical team's K22 one-piece tray. No changes to either PCB, enclosure, shared chassis files or electrical partition.

[Interactive comparison](review.html) · [Installed](stack.png) · [Module](module.png) · [Underside](under.png) · [Board removal](service.png) · [Battery removal](withdraw.png) · [Lights](lights.png) · [Left arm](Left.step) · [Right arm](Right.step)

## Placement decision

The old side position preserved port access but put the cutoff plug out beside the stack. The new rigid electronics and plug envelope is **102.3 × 108.5 × 128.7 mm** in X, Y, Z. It was 102.3 × 141 × 139.2. These dimensions exclude the frame, arms, flexible leads and shoe. With the six modeled external cable paths the width goes from 146.3 to 142.2 mm. Keep the side cable space clear. The wheel track is unchanged.

A flat shelf directly over the pack cannot pass through the 2 mm gap at the axle with the populated 16.6 mm board. Farther back an illustrative 56 × 86 mm board at X −97…−41, Y ±43, Z112.5 obstructs both vertical K22 strap-release areas. Even without charging extra shelf mass, moving the 35 g allowance back 142 mm adds 4,970 g·mm of rear moment. The rear alternative is a dimensional and balance comparison only.

| Estimated rear charging face below level | Under controller | Above pack |
|---|---:|---:|
| K21 sliding shoe | 3.71 mm | 18.78 mm |
| K22 integral carrier | 2.84 mm | 18.38 mm |

[Calculation and connector map](metrics.json) · [Analysis](assess.py). The estimates use solid centroids of the printed parts with slicer-derived masses. The 510 g pack center is assumed at the case center, the R09 estimate is 270.27 g and the card estimate is 35 g. S03 places these centers at X −54.5, +99.19 and +73 respectively. The K21 and K22 supports are alternatives. The calculation omits wiring, individual fasteners, drive masses and shell. It cannot establish actual contact travel, pitch or charge engagement. Weigh the assembled unit before locking the wall dock height.

## Build interface

World millimetres with Z up, X forward and +Y left. The shared M4 feet stay at X ±11, Y ±34 on Z34. The upper rails carry the hub at X53.812 and 103.812, Y ±38 on Z115.2. The [original hub and loom study](../stack-01/README.md) remains the source for all 147 internal solids. The Pro is shown and the original controller reference is hidden.

The [KiCad board](../power/rev-g/Power.kicad_pcb) and [unchanged STEP](../stack-01/G.step) map local top-view coordinates u, v and component height h into X = 101 − v, Y = u − 34, Z = 100.5 − h. The 9 mm left offset clears the light pipes. Board bounds are X45…101, Y−34…52 and Z86.105…102.701. The card is separate from the R09 carrier, with no added interposer.

| Item | Trial attachment |
|---|---|
| Feet | Four M4×16, washers below and nuts above, unchanged |
| R09 | Four M3×16 with nuts, shifted 8 mm |
| Rev G | Four **M3×14** from below at X49/97 and Y−30/48, holes Ø3.5 in the arms, upper nuts on Z109.5 |

Fit the M3 nuts to the ledges before closing up the hub. Support the robot, isolate and remove the power lead, disconnect and park the other harnesses and retain the loose nuts. Remove the four underside screws. The card lowers vertically between the arms. The gauge spans Z24…100.5 and includes the entire swept board with the plugs removed. The exploded view is illustrative. Driver access is checked with a 7.5 mm cylinder. The closest clearance from this tool to the card geometry is 0.38 mm. Use a slim key. Check real threads, sockets, retention and seat tolerances on a disconnected sample.

The K21 shoe still slides 170 mm rearward after releasing the fixings. K22 uses the integral floor and a pack-only withdrawal after releasing the bands. The bench gate and dock occupy the same space. Never use the gate view as a docking configuration. Park the USB-C lead for either removal. The simulated RUN wire approaches the wide C1 release box within **0.32 mm**. Move this lead clear before withdrawing the plug. Verify dressing, strain relief, actual boots and the outgoing servo leads before claiming independent service. Actual K22 electronics clearance to the six strap access boxes is at least 26.5 mm by bounds.

## Ports and wiring

| Rev G | Direction / provisional external chord | Connection |
|---|---|---|
| J2 | −Y, 138 mm | Battery C1 |
| J3 | +X, 268 mm | Pi power, then through its rear feed |
| J1 | Down, 161 mm | Pixracer POWER, including analog monitoring |
| J7 / J8 | Down, 165 / 148 mm | Controller PWM to servo paths |
| J10 | Down, 226 mm | Dedicated RUN and return |
| J4 | Down | External cutoff plug only |
| J5 / J6 | Down | Stock servo plug gauges only |
| J9 | Down | Hidden service fixture gauge |

The [route record](assembly.json) uses illustrative cylinders ending at boot or enclosure boundaries. Battery lead routing dropped from 208 to 138 mm. RUN grew from 92 to 226 mm. The Pi route grew by 11 mm. These are chord sums, not order lengths. Confirm bend radius, slack, real voltage drop, heat, cable retention, dirt protection, cutoff reach and both servo runs. The [electrical holds](../stack-audit/README.md#power-and-battery) remain. No power authorization or evidence of a negotiated supply is implied.

## Verification and handoff

- [Assembly](assembly.json) and [reopen record](captures.json) retain 1,579 native features, 13 views and eight private desktop captures. The 363 bodies include gauges and alternate controller geometry. [235 exact checks](clearance.json) found no overlap above 0.00001 mm³ in the changed interfaces. Contacts at zero are allowed. Internal hub and drive pairs and unchanged K21 interfaces retain their prior checks. The two earlier servo shaft proxy contacts remain a receiving check.
- The [K22 overlay](k22.json) used 26 exact comparisons against its carrier and two bands after saving the K21 model. [Independent mechanical verification](../../design/roller-k22/s03-mount.json) used both S03 STEP arms and 60 native operations. No discrepancies. The [optical screen](metrics.json) uses the R09 viewing angles, outer component bounds and arm triangle bounds. No candidate obstruction was found in the three sensor views or the four 6.4 mm downward light columns. The tightest light gap is 1.8 mm. Check images, shadows, flex and transparent windows physically.
- [Unsupported trials](slices.json) warned on both arms in all four poses. [Supported trials](supported.json) completed without slicer warnings. Start with the existing X2D PETG HF 0.2 mm profile, five walls, 15% gyroid and normal automatic supports in the named **inboard down** orientation on both parts. This orientation uses about 21.01 g left and 18.72 g right including support. The unsupported 35.23 g combined is used only as a finished-mass estimate. Inspect support removal, nut pockets, actual dimensions and cantilever stiffness before accepting these parts. No print job was kept or sent.
- Run `python -B check.py` with the project Python and installed Limo build for read-only acceptance. For revisions work in a fresh sibling of the retained S02 study. The sequence is `make.py`, `capture.py`, `slices.py` with and without `--supports`, then `assess.py` and `check.py`. Use isolated CAD sessions. The earlier exploratory routes in [trial.json](trial.json) crossed the FC lead. The final Pi lead goes above that crossing. Use clearance.json for S03.

**Hold for physical fit.** Preserve this folder and S02 until the mechanical and electronics teams retire their references. Roller electronics owns the S03 study under 16 MiB retained. No fabrication, order, printing or powered test is released.

