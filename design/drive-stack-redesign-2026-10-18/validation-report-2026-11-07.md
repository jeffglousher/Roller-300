# DS4 resume validation - 7 November 2026 local

Status: **INCOMPLETE / unpowered one-drive assembly release HOLD**. DS4 remains a separate candidate; S31 remains canonical. No physical print, purchase, printer submission or powered test occurred. No geometry revision has been accepted.

## Fresh runtime and native findings

Installed Limo-CAD SHA256 is `95eed7b23fe6651b687168d1f3d592763020e74d3a9efb0ed657f374956f65f2`. All 64 runtime payload hashes match the manifest; source is clean `3ce8cb3f5731f12fa3679510c146250f86ef9a18`. Historical runtime bindings are preserved unchanged.

[Fresh replay and controls](native-runtime-2026-11-07.json) establish that DS4 replays with 2,045 features, zero feature errors and all 27 serialized named views preserved. This does not establish assembly fit. The replayed housing's identity-copy Common unexpectedly returns literal empty topology; a new filled-box identity Common returns the expected six faces and twelve edges.

[Source/copy isolation](native-control-isolation-2026-11-07.json) records matching source/copy display bounds and 4,808 triangles each. The interference query reports source137/copy491 overlap of approximately 113,249.085 mm3, while a subsequent identity-copy Common is empty. The diagnostic query used unsupported body_ids/clearance_mm fields and therefore returned a broad pair set; only the explicitly matched137/491 row is relevant. It is not a clearance certificate. This API selection mistake is preserved rather than concealed.

[Retained STEP isolation](native-step-control-2026-11-07.json) imports the frozen housing STEP into a fresh native document. Its identity-copy Common succeeds with 191 faces and 511 edges. This distinguishes the imported representation from the replayed history representation. The cause remains unestablished; do not label it a general kernel defect or treat absence of feature errors as a valid positive control.

[Current-runtime native export/roundtrip](native-roundtrip-control-2026-11-07.json) passes the imported identity Common (191 faces/511 edges), and both current-minus-retained and retained-minus-current differences are empty. The new [housing STEP](native/DS4-bearing-housing-runtime-2026-11-07.step) is a usable targeted export, not a complete new design release. No passing source-body clearance is inferred from the imported control.

[Both-side imported pose scout](native-imported-poses-2026-11-07.json) now gives valid positive controls for both housing (191faces/511edges) and frame (770faces/2077edges), plus empty remote negative controls on both sides. Both seated housing/frame Commons are empty. On both sides, lifting0.5 mm gives10faces/24edges of nonempty Common. Axial slides of34.571 mm outward or inward while lifted also give nonempty Common. These candidate lift/slide approaches are rejected. Nonempty topology is an unresolved clearance finding; no overlap-volume or continuous-motion claim is made. This is housing-only evidence, so adding caps, bearings and engaged hardware cannot establish those same blocked poses as clear. No frame cut is justified by a loose-nut route.

## Recovery verifier fixes

The frozen historical verifier and failed reports are unchanged. The recovery verifier now rejects every unaccounted appended sketch, datum, extrusion, body feature and history row, including duplicate or inactive history entries. Its expected suffix includes actual mask construction receipts and the import/mirror/Boolean ledger.

Both the 2 MiB report cap and 64 MiB study cap preserve the last valid report and produce an independent terminal receipt of at most8 KiB in `work/native-recovery-terminal/`, with the prior report hash and failed-save reason. That directory belongs to this recovery; retain receipts until the associated run is settled and no report references them. Startup saves use the same failure path; report-budget errors do not retry the oversized record.

Sixteen focused tests and sixteen pure self-tests pass. A narrow independent review found the initial save outside the handler; it was moved inside and the integrated save/diagnostic path is tested. [Validation details](../../work/resume-2026-11-07/validation.json). Broad CI was not repeated for these isolated guard changes. Native geometry and physical acceptance are separate.

The handoff-only `native-DS4-chassis-complete.json` remains untouched in place because no complete verifier run was launched. Before a future run, rename it non-overwriting to its declared handoff archive. The historical exact native command remains runtime-incompatible by design; no old hash was rewritten to bypass it. A reviewed fresh-runtime provenance input and trustworthy source controls are required before adapting that command.

## Assembly and width decision

[Candidate parts and assembly register](assembly-candidate-2026-11-07.json) reconciles the DS4 output parts and one-drive quantities with the retained S31 input interfaces. It records proposed front bearing/cap preassembly with engaged screws retaining the lower nuts, then populated housing installation and full reverse service on both sides. Every stage remains unqualified. Check specifically that retaining the nuts does not trap the rotating hub or prevent inner-stack closure. Do not cut the frame to accommodate off-stage loose-nut loading.

The historical hardware screen retains726 passing relationships and two front lower nut-route/frame findings. The original chassis screen remains incomplete at909/1095 nominal pairs and643/644 travel checks, with six nominal flags and twelve unqualified travel rows. Belt-reference overlaps and zero-distance carrier contacts remain explicit findings. No old process-local body IDs have been spliced into a new certificate.

The historical299.8 mm mirrored envelope includes the stated locating allowance but leaves only0.2 mm total to300 mm. Print variation, bearing/internal play, tread/ring variation, axial freedom and runout have no measured budget. Width is unresolved. Accept only a maximum assembled width <=300 mm throughout rotation with all those terms bounded. A smaller nominal native revision may be necessary; no arbitrary zero allowances or unverified dimensional cuts are adopted.

## Next physical gates and structural limits

Retain the approved finished48 mm/8 mm REX shafts, metal horns, real bearings and fasteners. The provisional24T/48T,3M,9 mm,210 mm belt has not been rejected. No supplier price refresh or purchase decision is implied.

Receiving coupons come first: actual shaft/horn/clip, screw and nut fits, bearing seats/journal, seal clearance, spacer length, endplay and free rotation without unintended preload. Next is the PETG carrier roof/bearing trial on the0.4 mm Bambu X2D. Larger fixture/wheel work follows only after the receiving gates and native assembly blockers are resolved. Do not silently substitute DS4 for existing selected print packages.

Printed rotating-hub alternating bending, housing legs/frame feet, aperture loads, PETG creep/layer direction, rough handling, tie preload and torque-key durability remain structural risks. Fatigue, quietness, tread wear and child-use qualification require separate receiving/test evidence. They are not established by these native or software checks.

## Preservation and remaining blockers

The existing checkout at `C:/Users/jeffg/dev/Roller-300` remains on main at4eac747. T3's separately created worktree was unused. Historical handoff manifest bindings still match except the two deliberately edited recovery source/test files and the study README updated to link this report (one test binding is duplicated in the84-entry manifest). [Preservation receipt](../../work/resume-2026-11-07/preservation.json). Canonical S31, DS4, historical exports/reports and the frozen verifier were preserved. Foreign CAD processes and the shared runtime were untouched; owned helpers close at the end of each probe.

Completion still requires trustworthy native source/import equivalence and controls, full chassis/module/hardware verification, both-side populated housing installation and reverse service, belt/fastener access, a justified width allowance, and an accepted separate native revision with usable exports. This report does not meet the design definition of done.
