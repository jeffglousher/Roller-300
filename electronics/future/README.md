# Roller 300 Future

**Parked for reconsideration · 2 January 2027.** [Current](../current/README.md) is the one-off home build. Reopen this work when actual driving exposes a limitation or a second vehicle needs a repeatable assembly. Neither PCB is required to complete Current.

## Where to resume

The Git branch `archive/roller-300-future` preserves the electronics at the K39 mechanical checkpoint `9ab556d`. Start with the [carrier KiCad project](../installed-s05/hub-r10/Hub.kicad_pro), [power KiCad project](../power/rev-g/Power.kicad_pro), [editable S05 assembly](../stack-05/S05.limo) and [installed view](../installed-s05/Installed.limo). The [coded pattern](../wheel-sensing/coded/README.md) is the last single-reader proposal. The two-reader R11 study is historical. The K23 wheel geometry and the S05 housing have not been validated together on the K39 fit fixture.

Retain the original verification files alongside the CAD. In particular, use the [R10 comparison](../installed-s05/hub-r10/comparison.json), [Rev G audit](../power/rev-g/audit.json) and [wheel replay](../wheel-sensing/coded/verification.json) when checking a recovered copy. The independent Pixracer bench session and uncommitted mechanical edits are outside the archive.

The files in `wheel-sensing/coded/review/before/` preserve the earlier decoder review byte for byte. Its README uses paths relative to the original `coded/` folder. Use the [current wheel index](../wheel-sensing/coded/README.md) to open those assets. Some historical control references point to sibling repositories.

## Keep the engineering work

| Candidate | What to reuse | What to recheck if revived |
|---|---|---|
| [R10 carrier and S05 assembly](../installed-s05/README.md) | Pi Zero 2 W, Pixracer interface, thermal USB, floor CSI, depth, lighting and two wheel inputs. | The S05 views show R09. Check R10 plugs and clearances with the chosen chassis. Test camera capture, optics and supply margins. Regenerate the stencil and assembly package for R10. |
| [E04 Rev G](../power/rev-g/README.md) | Separate controller, compute and protected servo feeds with current and voltage monitoring. | Revisit source choice first. The proposed 14 V / 5 A PPS contract is unproven. Resolve [input protection, Pi voltage and drive faults](../power/review-f/README.md#release-conditions) using actual currents. This board does not accept arbitrary lithium packs. |
| [Battery and dock study](../docking/side/README.md) | Rear charging access, retention and mass placement. | Recheck need, physical pack, balance, contact alignment and behavior when charging interrupts output. No pack, dock or connector is locked in. |
| [Printed wheel sensing](../wheel-sensing/coded/review/README.md) | One optical reader per wheel and an internal coded pattern. | Bench-test contrast, timing and ambiguous reversals before relying on the estimate. Rev G's offline guard expects qualified wheel data. |

## Decide from the first robot

- If the ESP-01 link serves driving and telemetry well, keep it simple. Consider Pi Wi-Fi when imaging or processing warrants the added power. Reserve a separate telemetry radio only for a demonstrated need.
- Use measured idle, starting and peak loads, actual plug space and the number of manual connections to decide whether a carrier, a power board or both earn their cost.
- Keep Robot Studio and controller-owned drive behavior. Recheck the original and Pro separately against the actual firmware. Revisit the Pi, audio, display, lighting and extra sensors individually.
- If a custom assembly is justified, retain [standard connectors](../design-methodology.md), full factory soldering and home-printed mounts. Requote after revising the parts list. Historical estimates and minimum order quantities are outside Current.

The [earlier integrated plan](../README.md) remains a reference. There is no order, fabrication release or commitment to build a second unit.
