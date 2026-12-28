# Organic wheel, assembled weight and AMS comparison — 18 October 2026

The full two-drive organic-wheel candidate is estimated at **2.38 kg assembled**, with a **2.05–2.77 kg planning range**. Use **3 kg gross vehicle mass** as the current engineering input. This includes a conditional compact 3S battery, both drives, electronics, fasteners, wiring, seals and allowances for unfinished mounts. It is not a measured weight, payload rating or strength rating.

The [parts-based estimate and load calculations](assembled-mass-and-loads.json) distinguish installed plastic from supports and purge. The [purchased inventory](purchased-mass-estimate.json) classifies all 53 BOM rows and overlays the shaftless hardware changes. Old output shafts, hubs, collars and output 608 bearings are excluded; retained input hardware and four proposed 6805 bearings are included. Purchase packs, receiving coupons, the retired front panel and the one-drive fixture are excluded.

Estimated installed masses are 756 g for both seven-piece wheel modules, 483 g frame, 210 g hood, 135 g retained input-drive prints, 45 g cassette/guards/cradle, 35 g unfinished printed-mount allowance and 715 g purchased equipment/retention. Frame and hood are unsliced engineering estimates from closed native-export meshes; their assumed shell/infill fractions are explicit. Battery, regulators, complete harnesses and some hardware remain unselected or unweighed. These planning ranges are not guaranteed bounds.

## Organic prototype and adversarial fit review

The selected standalone [NIW4 light R2 native CAD](native/NIW4-organic-light-R2-prototype.limo) adds six smoothly branching ribs behind the existing spokes. New ribs occupy Y132–144 mm, with flared roots and two rim branches. Their 12 mm axial depth improves the local geometric section over the earlier 6 mm spokes, while retaining the thin 2 mm TPU skin, belt interface, two-bearing spacing and outer wheel envelope. This additive prototype is intended for further testing; no FEA, impact, fatigue or layer-bond qualification was performed.

The separately sliced rotor weighs **230.21 g installed**, versus 172.33 g for the donor: **57.88 g added per wheel**. Each complete seven-part printed module is 378.24 g before bearings and metal hardware. The rejected 22 mm deep prototype added considerably more solid volume and was not selected.

Review caught new ribs refilling the bearing-cap screw and nut cavities. It also found two inherited snap-distorted nut pockets. R2 locally rebuilds those regions and cuts true AF6.05 cells and three D3.4 screw bores, preserving the central bearing shoulder. The [native proof](native-organic-light-R2-prototype.json) records nine focused component/frame checks, seven fresh void witnesses, zero replay errors and a single closed manifold exported rotor. Added material has a conservative 26.7 mm axial bound to the retained chassis roster after the 0.2 mm numeric allowance. Earlier full-chassis donor findings remain scoped donor evidence; this is not a fresh whole-chassis load or fit qualification.

The spindle, two 6 × 9 mm support legs, feet, ties, rim, keys and retainers remain inherited. Deeper rotor ribs alone do not qualify the complete load path for rough child handling. [Rejected-prototype errata](prototype-hardware-fit-erratum.json) and failed-export evidence are retained. Older CAD and proofs are unchanged. The canonical S31 chassis remains the fallback; R2 is not substituted into it.

## Loads to design and test against

For a 3 kg vehicle, equal static wheel loading is only 14.7 N per wheel. Rough handling dominates that load. Proposed engineering targets are:

- **200 N repeated radial load on one wheel**, initially 10,000 controlled cycles. This is about 6.8 times the entire vehicle weight, with no equal-wheel-sharing credit.
- **500 N brief radial proof load on one wheel**, held for 10 seconds, representing substantial child pressing or brief stepping. This is an unproved target, not permission to ride or jump on the toy.
- **150 N side load at the contact patch**. At 123 mm radius this creates 18.45 N·m overturning moment, plus direct axial load.
- **7 N·m drive-torque screen**, rounded above the published 6 V ideal geared stall estimate. Forced manual rotation and impact can exceed this; no torque limiter is qualified.

At the outer tread edge, 500 N radial load produces approximately −45 N inner / 545 N outer bearing reactions. Combining the adverse 150 N side load raises the conservative outer radial reaction to approximately 817 N, plus the unresolved axial-bearing load path. Bearings, printed journal, support legs, fasteners and frame must be checked together.

A drop cannot be represented by an arbitrary “3× weight” factor. A 3 kg robot falling 0.30 m carries 8.83 J. If one wheel stops it over an assumed 5 mm stroke, average contact force is about **1.79 kN**, with a linear-ramp peak around **3.59 kN**. Actual stopping stroke and load sharing are unknown; 2 mm tread thickness does not establish either. The JSON includes 2/5/10 mm sensitivity cases. The 500 N proof target does not demonstrate drop survival.

Physical development should use fixtures/weights and an isolated battery, beginning with receiving fits and progressing to a complete unpowered loaded module. Record permanent set, cracks, rim runout, free rotation and fastener retention, then test progressively higher drop energies. Toy use-and-abuse procedures are age-specific; age and compliance remain outside this structural qualification. [CPSC age/use-and-abuse guidance](https://www.cpsc.gov/s3fs-public/Age-Determination-Guidelines-Relating-Consumer-Product-to-Characteristics-Skills-Play-Behavior-Intersts-to-Children-January-2020.pdf?VersionId=4nM3QIubBtIsckhdaIY81wgmmrTYlV_i).

## Printing PETG and TPU together

For the corrected R2 **core and sleeve only**, matched local slices give:

- Separate plates: **335.23 g filament, $8.76, approximately 8 h 42 min**.
- Same-position MAIN AMS experiment: **384.88 g, $10.57, approximately 12 h 14 min**, with **176 material changes**.

Co-printing adds **49.65 g consumption and $1.80 per wheel**. Its **90.41 g removable/process material** consists of approximately 62.59 g derived chute purge, 16.15 g prime tower, 11.33 g supports and 0.34 g brim. The separate jobs use about 39.44 g supports/brim. Purge/tower mass is 78.74 g; the net 49.65 g increase is smaller because co-printing changes support use and object toolpaths. These are distinct quantities. No startup waste was physically weighed.

The [source-bound comparison](slicing/manufacturing-comparison.json) retains settings, G-code, geometry checks and accounting. Prices are $22.99/kg PETG HF and $38.99/kg TPU for AMS. The scenario declares 280 mm³ purge in each material direction; this is not calibrated proof of dissimilar-material purity. Purge into objects and supports is disabled. Earlier malformed configuration estimates were withdrawn and retained as rejected diagnostics.

**Recommend separate printing for the first article.** Co-printing remains HOLD because:

- [X2D TPU guidance](https://wiki.bambulab.com/en/x2d/manual/tpu-printing-guide) specifies MAIN routing. The 244/246 mm assembly exceeds the [235.5 mm dual-extruder width](https://blog.bambulab.com/two-extruders-one-purpose-what-is-x2d-direct-drive-extrusion-and-auxiliary-extrusion/).
- Exact profiles request PETG HF bed 70°C versus TPU for AMS 35°C; combined G-code uses 70°C. A shared bed/adhesion recipe is unqualified.
- Installed Bambu Studio warns the corner prime tower is too close to other geometry. CLI acceptance does not clear this [GUI finding](gui-manufacturing-review.json).
- AMS accessories were unsynced in the saved profile. Times use generic load/unload settings, so they are illustrative profile estimates.
- The current sleeve is a keyed loose fit with a separate retaining ring. Co-printing it does not establish a bonded or functionally qualified print-in-place tire. PETG/TPU purity, support separation and physical clearances still need coupons.

No physical print, powered test, purchase or printer submission occurred. New source/evidence is owned by Roller-300 under a 64 MiB aggregate cap; rejected outputs were losslessly archived with hash/readback checks. Retain referenced evidence until qualification settles and no active consumer needs it. The new visual uses actual slicer previews of native-export meshes; native CAD viewport capture was unavailable without disturbing an unrelated busy document.
