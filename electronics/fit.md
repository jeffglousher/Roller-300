# P08 fit and service review

[Open S31 assembly, view 39](../design/assembly-guide-2026-10-12/open-reference.png) · [Retained S29 packing view 36](../design/interior-refit-2026-10-10/15-connected-packing.png) · [Exact pair results](clearance.json)

## Review 02 • Sense and front board

The existing native views above show the original allocations. The green Pi area is the proposed location of carrier A. No mechanical file has been revised. The [new receipt](carrier-fit.json) records 27 isolated Limo CAD pairs on the same S31 hood and P08 transfer as the earlier study.

| Test, dimensions in mm | Result | Decision |
|---|---:|---|
| A, 30 across X × 65 along Y × 1.6, seated Z158.5 | 0 gap, 0 volume overlap with P08 | Expected support contact. Holes at X −3.5 and 19.5 crossed with Y −53.5 and 4.5. Preserve nut seats. |
| A underside, central tails 3 deep | 2.55 to P08 | Applies only within the logged rectangle. Require insulation and trimmed leads. |
| Seeed Sense reference STEP to hood / P08 | 24.85 / 7.74 | Quarter turn about +Z and translation (6,−32,160.1). No headers, antenna cable, extra standoff or camera relocation added. |
| Sense reference to drive plug gauge / side mate | 7.11 / 10.55 | Egress and flex untested. Keep USB, boot, reset and antenna accessible. |
| Module / high camera / drive plug gauges to hood | 12.11 / **2.41** / 8.07 | Alternate full blocks. The 34 high camera envelope starts at board top. Any rise from headers or angle must be included. Actual lens field, aperture and ribbon remain open. |
| Front allowance / inset B envelope to A lift | 0 / **2.00** | Use the inset X25…46, Y−13…13, Z171…176 as a component target. Original front boundary touches lift. |
| Inward plug / side mate to A lift | **490 mm³ overlap** / **3.00 gap** | Reject inward exit. Trial side mate X26…40, Y−23…−13, Z170…177. Drive plug gauge also touches the rejected mate. |
| Inset B / side mate to hood | 5.82 / 8.80 | Check all five signal plugs, regulator feed, attachment, cable radius and withdrawal when selected. |

The initial 24 mm square reservation missed the reference part’s 24.36 mm long span. A conservative 27 × 24 replacement includes the −X tip overhang of about 0.65 mm. The Seeed [manufacturer model](https://files.seeedstudio.com/wiki/SeeedStudio-XIAO-ESP32S3/res/seeed-studio-xiao-esp32s3-sense-3d_model.zip) was read from the existing local copy. Its imported display bounds identify the trial pose. Exact pair results apply to that import. This is not a measured unit, camera clip or RF qualification.

**Service test.** The hood-off lift is the swept filled A board outline for 80 mm upward travel, rounded up to 82 mm total thickness. It excludes the overhang, upper parts, screws, tool and cable sweeps. Against fixed B the critical face is +X. The full P08, guard, battery and front-board removal still require separate sweeps. Keep the rear pack path clear per the [front positioning trial](../design/positioning-allowance-review.json). Discard the rear distributor location for this design. After lockout and discharge, free both servo plugs, J2, J3, J8, POWER and any fitted safety leads before P08 screws. Leave J1/J4/J5 on the cassette. For A alone unplug those internal links too. B stays fixed. Release its supply and head leads for B service. Check for backfeed before any partial connection. No wiring on the hood.

**Replay.** Run `py -B electronics/carrier_fit.py` from the root for the 23 geometric checks without the external model. Append `--module "D:/XIAO-R4-da77e442/common/3dmodels/XIAO_ESP32S3_Sense.step"` or point at a byte-identical copy for the four additional pairs. The isolated helper prints its data and exits. No existing session, camera, source document or reference STEP is changed.

## Review 01 • retained Pi alternative

**Keep the current cassette. Screen the Pi power plug before using it.** The two images are existing native Limo CAD captures. Green indicates the Pi allocation and purple the Pixracer allocation. Colored packing boxes show reserved space. The later drive trial is absent from these views.

### Earlier isolated native check

The installed Limo CAD helper imported the [S31 hood](../design/interior-refit-2026-10-10/native/single-hood.step) and the [P08 body 505 donor](../first-prints/interior-fit-gate-2026-10-12/native-source/S29-body-505.step) without moving either. The [S31 validation](../design/interior-refit-2026-10-10/validation-summary.json) binds the existing S29 cassette layout through the fixture and single-hood transfers. Native neutral-coordinate checks, source digests and body IDs are in the [receipt](clearance.json). This is a subset of the vehicle in a new headless session. No existing CAD document was attached or saved.

Use +X forward, +Y left, +Z up, origin on floor below axle, axle Z123. All dimensions in mm. Board supports are Z references, not PCB tops. Gauges over the **full nominal board outlines** reserve 25 mm above each support as a design experiment. A separate filled GPIO exit gauge occupies X −15…0, Y −57…−35, Z 175…188.5. The gauge tests roof space only. Its overlap with the Pi planning volume is intentional.

| Native pair | Minimum gap (mm) | Interpretation |
|---|---:|---|
| Hood / bare P08 | 15.97 | Retained cassette, static |
| Hood / Pi and Pixracer 25 mm gauges | 11.28 / 12.09 | No board overhang, wiring or accessory modeled beyond gauge |
| Hood / proposed GPIO exit | 8.80 | Verify actual socket, bend and reach |
| P08 / USB data and power reservations | 2.06 / **0.10** | Power shell is the tightest of these nominal pairs |
| Data / power reservations | 2.60 | Side-by-side spacing only |
| Pi gauge / C_I2C4 reservation | 1.25 | Grip, latch and withdrawal unproven |
| GPIO exit / C_I2C4 reservation | 7.00 | No cable or tie head |
| P08 / proposed distributor block | 13.01 | Omits mount, power and leads |

**Power-shell experiment.** Keep the port center at Y −3. Each filled shell extends to X49 at Z155…162. Change only the bulk housing start and width. The neck, USB metal tip, socket overhang, strain relief, cable and printed tolerances remain unknown.

| Bulk housing starts at X | Width | P08 result |
|---:|---:|---|
| 22.75 | 10 | **Reject**, 0.60 mm³ overlap |
| 23 | 10 | 0.10 mm at X22.9 |
| 24 | 10 | 0.10 mm at Y2.1 |
| 23 | 8 | 0.10 mm |
| 24 | 8 | **1.10 mm**, also 3.60 mm to USB data gauge |

Only changing both dimensions yielded a full millimeter in these trials. Seek a molded profile that stays inside the last bulky volume, or check the exact profile directly. The 8 mm width is a target, not a sourced part. Prove every narrower section and metal tip independently. Do not file P08 or order a plug from these bounds. A full-size installed plug could invalidate this result.

Of 26 independent native pairs, 25 separated and the deliberately larger alternative intersected. The tests cover no continuous insertion, closure, retention, flex, sealing or handling. Reproduce from the checkout root with `py -B electronics/clearance.py`. It prints JSON using the existing project helper and exits without a model save. Compare by labels because IDs and timestamps are session-specific.

### Installation and removal for Pi fallback

1. **Fixed first.** Leave the single structural hood clear of wiring. After safe isolation, remove the two rear top and two front screws for access. Keep E04, optics and B01 (−62,49) fixed, outside guard and drive travel. P11 at the rear reserves X −60…−28, Y −32.5…32.5, Z102…127. Qualify both 10 mm straps, their releases and connected pack including main and balance leads through removal. Keep B01 reachable. The 25.495 mm pack-body to cassette separation does not include cables.
2. **Bench-build P08.** Preload eight retained nuts. Four top screws per board, two P08 chassis screws at X−48, Y±75. Pi outline X−7…23, Y−57…8 at Z158.5, 58 × 23 holes. Fit microSD first. Pixracer X−14…22, Y19…55 at Z158, arrow proposed +X. Check 30 vs 30.5 mounting pitch, insulation, grommets, stack, case, antenna, card, switch and reset access. No extra plate.
3. **Terminate and key.** [Header study](../design/pi-gpio-candidates.json) suggests checking the existing posts against Samtec ISDM-05-K and CC83L-2426-L contacts. MTLW-120-07-L-D-230 is a reference, no header swap assumed. Its 1.52 mm insulator plus 12.45 mm socket gives a conditional 13.97 mm stack above the actual board top. Within 25 mm that leaves 11.03 mm **minus PCB thickness, seating gap, guide and tolerance** for other height. Measure holes, tails, key, wire rise, bends and driver access. Keying needs a matching guide to prevent reversal or shift on the exposed header.
4. **Route with slack.** A01 (−11.5,−40) for optical split, A02 (−11.5,−15) for UART, A03 (−26,−68) for rear USB restraint, A04/A05 (7.5,60)/(17,60) for POWER and control. These are anchor candidates. Keep retention on each side clear of mating seams and each latch reachable before moving its module. C_I2C4 near (−12,−44,166) still needs a mount and grip test. Reject (−12,−68) over the right P09 screw axis. R_UART3 is superseded by C_GPIO10.
5. **Service independently.** Shut down the Pi, isolate J0, external sources and stored energy. Whole-cassette removal disconnects all fitted L02/L03, both L05 control legs, L06, C_I2C4, L08, temporary L09 and extras before the two chassis screws. Retain internal L04. Check the parked plugs throughout lift. Remove the Pi alone for card replacement, releasing grouped GPIO, power, data and CSI first. Remove the Pixracer alone by releasing POWER, TELEM2, both controls and all fitted accessories. Leave the other board installed. Disconnect and park **both Pi USB plugs** before a right input-drive lift.
6. **Verify the populated vehicle.** Keep the +X36 then +Z100 guard path clear. For the optional distributor disconnect C_I2C4 and logic supply first, lift only on proven four service loops and unplug each head in the opening. Verify closing and opening with the actual cable bundle, strain relief, seals, fasteners and external cutoff access. Repeat all affected checks if the inline cartridge or another drive moves into the chassis. Neither S31 nor DS12 currently releases powered motion.
