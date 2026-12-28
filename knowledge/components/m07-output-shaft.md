---
type: "Component Fit Evidence"
title: "M07 - goBILDA 2100-0008-0150 output shafts - uncut"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-10T23:10:11.244417+00:00"
bom_id: "M07"
model: "goBILDA 2100-0008-0150 output shafts - uncut"
identity_status: "Exact 8 x 150 catalog shafts selected; received identity, dimensions and fits unconfirmed."
checked_date_local: "2026-10-10"
units: "mm unless explicitly specified"
sources:
  -
    id: "shaft-catalog"
    resource: "https://www.gobilda.com/8mm-shaft-stainless-steel-150mm-length/"
    checked_date_local: "2026-10-07"
  -
    id: "current-shaft-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-10"
published_nominal:
  diameter_mm: 8
  stock_length_mm: 150
  mass_each_g: 59
  material: "Stainless steel"
  source_id: "shaft-catalog"
cutting_permitted: false
current_native_pose:
  revision: "S25"
  independently_supported: true
  left_Y_interval_mm: [1, 151]
  right_Y_interval_mm: [-151, -1]
  shaft_span_mm: 302
  center_gap_mm: 2
  nominal_endplay_each_mm: 0.2
  conservative_center_gap_both_0p2_inward_mm: 1.6
  conservative_span_both_0p2_outward_mm: 302.4
  preferred_wheel_width_mm: 300
  accepted_nominal_shaft_span_mm: 302
  basis: "S25 nominal geometry with stock shafts used uncut; conservative endplay extremes are arithmetic bounds, not received fits."
  evidence: "../../design/interior-refit-2026-10-10/validation-summary.json"
missing: ["Received shaft identity, actual length/diameter/straightness and end finish.", "Actual bearing sliding fit, metal hub/collar clamp and stops.", "Measured axial endplay, central clearance and assembled width.", "Printed/tread fit and free rotation without preload."]
received_measurements: null
physical_fit_results: null
---

# M07 - goBILDA 2100-0008-0150 output shafts - uncut

The selected stock is an 8 mm diameter, 150 mm stainless-steel shaft, published mass 59 g each. Both output shafts remain independently supported and uncut; shortening is prohibited.[^shaft-catalog][^current-shaft-configuration]

Current nominal intervals are left Y1..151 and right Y-151..-1: a 302 mm shaft envelope and 2 mm central gap. Applying 0.2 mm inward movement to both gives a conservative 1.6 mm gap; 0.2 mm outward movement to both gives 302.4 mm overall. The accepted nominal shaft envelope is 302 mm against the preferred 300 mm wheel width.

Actual stock length/diameter, bearing and clamp fits, measured endplay, tread width and free rotation remain receiving gates. Nominal pose and arithmetic bounds do not release physical or whole-chassis fit.

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json)

[^shaft-catalog]: Source checked 2026-10-07: https://www.gobilda.com/8mm-shaft-stainless-steel-150mm-length/

[^current-shaft-configuration]: Source checked 2026-10-10: ../../parts-sources.json
