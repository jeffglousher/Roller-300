# Roller 300 Current

**One home prototype · 2 January 2027 · Target $0 in new parts**

The first goal is [one short forward roll and an automatic stop](roll-stop.md) under supervision. Learn how the body swings before attempting active balance or steering. Use the parts, leads and printing material already here. If a part is absent, keep working on what can be tested without it. Record a real shortage before considering a purchase.

## Start with the original Pixracer

The original FMUv4 already runs PX4 1.18.0 Rover. Its fitted ESP-01 has carried live telemetry into the Windows Robot Studio cockpit. Use this pair first, subject to the current bench session releasing it. This leaves the Pro and Pi available and avoids another radio, companion power feed, telemetry cable and custom PCB.

| Path | What works today | What remains |
|---|---|---|
| Pixracer → ESP-01 → Robot Studio | MAVLink 2 on the controller UART and paired Scope reads over Wi-Fi. Limited board inspection is available. | Preserve the known working observation setup. Its grants do not allow driving. |
| Robot Studio → Pixracer | No Roller motion path verified. | First replay forward, turn, stop, delayed and lost inputs offline. Keep any future drive permission separate from observation and firmware maintenance. |
| Pixracer → left and right wheels | Two continuous-rotation PWM servos are the design target. | Pixracer owns mixing, limits, command expiry, neutral and arming. Verify PX4 output assignments, polarity and neutral per servo before connecting loads. |

The separate Pixracer work in the shared Windows checkout records radio status, permissions and controller roles in `electronics/pixracer-usb/wifi/README.md`, `wifi/adapter.md` and `runtime/README.md` under that bench directory. Those live files are outside the Future archive. The Pro has also shown live telemetry over USB. The Spider shadow module and earlier ArduPilot settings do not implement Roller drive.

## Check the parts on the bench

| Item | Inventory and next check |
|---|---|
| Controller and radio | One original Pixracer with ESP-01 and microSD. Keep the paired firmware and existing boot setup intact. |
| Two INJORA INJS035-360 servos | [Stock](../inventory.csv) confirms at least one. Count the second and match both labels, leads and screws. One servo still allows fit checks on one side. |
| Wheel hardware | Follow the [K39 unpowered fit list](../../design/roller-k39/README.md). Check four 6907 bearings, two matching bare wheels, both sets of hubs, inserts and fasteners. K39 is a fit fixture. A secured chassis with controller and battery restraints must be checked separately for motion. |
| Battery and charger | Owner is checking existing lithium packs. Record label, chemistry, cell count, maximum charged voltage, discharge rating, protection, plug, polarity, dimensions, mass, condition and matching charger. The historic 3S entry is a placeholder. |
| Regulators and leads | [Assorted RC regulators are on hand](../../design/component-selection-milestone.json). Identify each model, input range, continuous and peak outputs, duration and connectors. Look for a compatible Pixracer POWER lead, servo distribution, protection and physical drive cutoff. No regulator or harness has been qualified. |

## Before powering the wheels

Use the [Pixracer's separate controller supply](https://docs.px4.io/main/en/flight_controller/pixracer) and a separately protected, physically disconnectable servo feed. Allow for ESP-01 transmit peaks. The two PWM commands need a common signal reference. Keep servo current out of the controller supply and USB. Do not connect an unidentified pack directly to the controller or servos.

[INJORA specifies 4.8–6.0 V](https://www.injora.com/products/injora-injs035-360-35kg-waterproof-digital-servo-360-steering-winch-wheel-for-rc) and gives stall torque without a stall current rating. The earlier 3 A per wheel is a planning allowance only. Check both startup and simultaneous jams against the actual regulator, wiring, cutoff and overload protection. A missing reader provides no proof of a stopped wheel.

Keep unknown or [damaged batteries](https://www.usfa.fema.gov/prevention/home-fires/prevent-fires/batteries/) out of service. Verify pack compatibility, low-voltage protection and the matching charging method before use. If safe power or isolation is missing, stay with offline commands, existing observation evidence and unpowered fit.

## First drive acceptance

1. **Offline first.** Check left and right targets with outputs disabled. Releasing the control, stale commands, a disconnect or a controller restart must inhibit drive. A reconnect or continuing telemetry must never resume motion. Require a fresh deliberate enable.
2. **Restrained checks after power and mechanical review.** Verify neutral at startup, direction, independent wheel response, physical cutoff, stop on link loss and no reset under load. Record peak current and controller voltage. Stop if there is creeping, unexpected motion, overheating or a reset.
3. **Short floor trial after those checks pass.** Record stopping distance, body swing, steering bias, traction and link behavior. Only then consider turning in both directions. Use those results to decide which [Future](../future/README.md) features would actually help.

No hardware change, power-up, printing, purchase or installation follows from this plan.
