---
type: "Component Fit Evidence"
title: "M05 - goBILDA 1310-0016-0008 Hyper Hub"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-10T23:10:11.244417+00:00"
bom_id: "M05"
model: "goBILDA 1310-0016-0008 Hyper Hub"
identity_status: "Exact catalog model selected; received identity and mechanical fits unconfirmed."
checked_date_local: "2026-10-10"
units: "mm unless explicitly specified"
sources:
  -
    id: "hub-catalog"
    resource: "https://www.gobilda.com/1310-series-hyper-hub-8mm-bore/"
    checked_date_local: "2026-10-07"
  -
    id: "hub-drawing"
    resource: "https://www.gobilda.com/content/spec_sheets/1310-0016-0008_spec-sheet.pdf"
    checked_date_local: "2026-10-07"
    archive: "../../design/vendor/hyper-hub/hyper-hub-drawing.pdf"
    archive_sha256: "1452e6124aae3a77677630526f48af87b72095e6a5b2bfbc3a62eb15d17d109c"
  -
    id: "hub-manufacturer-step"
    resource: "https://www.gobilda.com/content/step_files/1310-0016-0008.zip"
    checked_date_local: "2026-10-07"
    archive: "../../design/vendor/hyper-hub/hyper-hub-step.zip"
    archive_sha256: "e108575f85391378e99e80ec9f98aa5e8a7c34754ca156919aa0550d229e82eb"
published_nominal:
  bore_mm: 8
  mass_g: 24
  source_id: "hub-catalog"
manufacturer_geometry_inspection:
  checked_date_local: "2026-10-07"
  basis: "Exact manufacturer STEP imported and inspected in an isolated installed Limo CAD document."
  source_id: "hub-manufacturer-step"
  archive_zip_sha256: "e108575f85391378e99e80ec9f98aa5e8a7c34754ca156919aa0550d229e82eb"
  STEP_sha256: "2712955697b7dd7fbefbe4080661d270a63f43170155f4306e714139e9f964a9"
  native_tessellation_bbox_min_xyz_mm: [-11.996489524841309, -11.996489524841309, -20.0]
  native_tessellation_bbox_max_xyz_mm: [11.996489524841309, 11.996489524841309, 2.0]
  native_tessellation_extents_xyz_mm: [23.992979049682617, 23.992979049682617, 22.0]
  scope: "Approximate source-model tessellation bounds; source axial direction Z. Not a received measurement or installed/mated fit."
current_native_reference:
  revision: "S25"
  conservative_diameter_mm: 30.6
  body_length_mm: 20
  pilot_length_mm: 2
  bearing_shim_length_mm: 0.5
  conservative_axial_stack_mm: 22.5
  bolt_pattern_square_mm: 16
  threads: "4 x M4 x 0.7, nominal 8 mm depth"
  scope: "Conservative authored reference; clamp screw, driver and received stack not qualified."
  evidence: "../../parameters.json"
missing: ["Received bore/clamp fit and clamp-screw envelope.", "Actual wheel screw engagement and tool corridor.", "Pilot and rear inner-race abutment; shaft endplay and free rotation without bearing preload."]
received_measurements: null
physical_fit_results: null
---

# M05 - goBILDA 1310-0016-0008 Hyper Hub

The selected catalog hub has an 8 mm bore and published mass 24 g.[^hub-catalog]

The exact manufacturer STEP was inspected natively on 2026-10-07. Its tessellated source-axis bounds are X/Y +/-11.996489524841309 and Z -20..2, giving extents 23.992979049682617 x 23.992979049682617 x 22.0. The source ZIP and STEP hashes are retained above. These are approximate manufacturer geometry bounds, not measurements of received hardware.[^hub-manufacturer-step]

The S25 wheel-hub reference remains a conservative diameter 30.6 with 20 mm body, 2 mm pilot and 0.5 mm bearing shim (22.5 mm stack). Confirm received clamp clearance, pilot/inner-race abutment, screw engagement, actual endplay and free rotation before assembly-fit release.[^hub-drawing]

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json)

[^hub-catalog]: Source checked 2026-10-07: https://www.gobilda.com/1310-series-hyper-hub-8mm-bore/

[^hub-drawing]: Source checked 2026-10-07: https://www.gobilda.com/content/spec_sheets/1310-0016-0008_spec-sheet.pdf. [Retained source](../../design/vendor/hyper-hub/hyper-hub-drawing.pdf), SHA256 `1452e6124aae3a77677630526f48af87b72095e6a5b2bfbc3a62eb15d17d109c`.

[^hub-manufacturer-step]: Source checked 2026-10-07: https://www.gobilda.com/content/step_files/1310-0016-0008.zip. [Retained source](../../design/vendor/hyper-hub/hyper-hub-step.zip), SHA256 `e108575f85391378e99e80ec9f98aa5e8a7c34754ca156919aa0550d229e82eb`.
