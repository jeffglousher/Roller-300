# S30 first-article fixture

Canonical S30 has 2,690 features, zero replay errors and all 37 saved views. Only fixture373 changes: two 2.5 x 2.5 mm cap reliefs at X75..77.5, Y60.5..63 and87.5..90, extending Z113.5..134. Main chassis32, shaft/bearing datums and interior layout are unchanged.

[Fresh clearance checks](fixture-clearance-validation.json) cover both caps through X-2..+1 with twelve exact samples and positive continuous bounds. [Strict source transfer](../../design/interior-refit-2026-10-10/fixture-source-transfer-validation.json) preserves the provenance of retained native service checks.

Use the [selected four-part print](../one-drive-fit-current-2026-10-12/README.md) after the receiving/carrier gates pass, following the [print sequence](../README.md). [Native STEP](native/fixture-373.step) and [fine STL](native/fixture-373.stl) bind the actual S30 fixture.

Fresh installed-CAD views: [fixture detail](S30-fixture-detail.png), [drive stack](S30-drivetrain-stack.png), [one-drive overview](S30-one-drive-overview.png), and [all native fit definitions](S30-native-fit-definitions.png). The last image is the original ten-definition saved layout; the selected remaining plate contains four pieces. Transient framing preserves every saved view definition and actual assembly pose. [Capture receipts](native-captures.json) record source and image hashes.

No physical print, received fit or powered test has occurred. The full populated electronics/harness/tread design remains conditional on selected components and actual fit results.
