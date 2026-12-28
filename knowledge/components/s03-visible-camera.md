---
type: "Component Fit Evidence"
title: "S03 - Visible camera - unselected"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex"
  at: "2026-10-12T03:41:58.050252+00:00"
bom_id: "S03"
model: "Visible camera - unselected"
identity_status: "No visible camera selected or owned; Raspberry Pi Camera Module 3 Standard is a candidate."
checked_date_local: "2026-10-11"
units: "mm unless explicitly specified"
sources:
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "camera-product"
    resource: "https://www.raspberrypi.com/products/camera-module-3/"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-camera3-official-product-claims.json"
    archive_sha256: "8e6365996ba62810e09538f932dbea9f998ef7131a8b569ebbba54d4264d98b7"
    archive_kind: "claim capture only; original HTML blocked"
  -
    id: "camera-standard-mechanical"
    resource: "https://datasheets.raspberrypi.com/camera/camera-module-3-standard-mechanical-drawing.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-camera-3-standard-mechanical.pdf"
    archive_sha256: "bde27f5ab38dd46aa05713bbb17c6e8acc4cb1d48ff9109df511256f6fbc66ac"
  -
    id: "camera-cable"
    resource: "https://www.raspberrypi.com/products/camera-cable/"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-camera-cable-official-product-claims.json"
    archive_sha256: "f576c1d46570f6a99e7601bd0d9ee7d4f1c87b5d1b2c34758aa83530fb2850bb"
    archive_kind: "claim capture only; original HTML blocked"
selected_camera: null
candidate_product: "Raspberry Pi Camera Module 3 Standard"
candidate_published_product_envelope_mm: [25, 24, 11.5]
candidate_mechanical_drawing:
  pcb_width_height_mm: [25, 23.862]
  overall_optical_axis_depth_mm: 11.3
  pcb_thickness_mm: 1.12
  rear_connector_projection_mm: 2.75
  rear_connector_vertical_extent_in_side_view_mm: 5.71
  origin: "Lower-left PCB outline in front view; x right, y up."
  mount_hole_centers_mm:
    -
      - 2
      - 2
    -
      - 23
      - 2
    -
      - 2
      - 14.5
    -
      - 23
      - 14.5
  mount_hole_diameter_mm: 2.2
  mount_pattern_mm: [21, 12.5]
  lens_center_XY_mm: [12.5, 14.4]
  front_lens_module_outline_mm: [10.8, 10.8]
  horizontal_vertical_FOV_deg: [66, 41]
  source_id: "camera-standard-mechanical"
  page: 1
dimensional_scope: "Official product rounds footprint to 25 x 24 and height to 11.5; drawing gives23.862 and11.3. Preserve both.11.5 is conservative nominal packaging, not a received tolerance."
candidate_cable:
  product: "Official Raspberry Pi Camera Cable"
  initial_length_mm: 200
  alternate_length_mm: 300
  pi_end: "22-pin0.5mm-pitch mini,11.5mm width"
  camera_end: "15-pin1mm-pitch standard"
  shielded: true
  source_id: "camera-cable"
  qualification: "Supplied Camera3 standard15-pin cable does not fit PiZero2W. Actual path length, minimum bend radius, contacts facing, service loop and routing still need native/physical fit."
  selected: false
native_retention_and_optical_fit_qualified: false
service_topology_proposal:
  connector_resource: "Pi CSI mini22, leaving the sole USB OTG port available for conditional thermal acquisition."
  disconnect: "Reach and open the Pi CSI latch before cassette or individual Pi movement; fixed camera retains alignment."
  ribbon_retention: "Separate broad support for ribbon and slack; do not feed CSI through a cable-tie slot or trap its latch below another part."
  actual_path_or_length_qualified: false
  evidence: "../../design/interior-refit-2026-10-10/harness-register.json"
missing: ["Explicit camera selection", "Exact cable length after service path validation", "Selected screws/support/contact planes", "Full interference, field-of-view and physical fit"]
received_measurements: null
physical_fit_results: null
---

# S03 - Visible camera - unselected

Visible camera selection is open. Camera Module 3 Standard is a published candidate, not a declared installed component.[^user-configuration]

The product page gives 25 x 24 x 11.5. The drawing gives PCB 25 x 23.862 and full optical-axis depth 11.3; neither is a received tolerance. Drawing hole centres are (2,2), (23,2), (2,14.5), (23,14.5), diameter 2.2, with a 21 x 12.5 mounting pattern. Lens centre is (12.5,14.4) from the front-view lower-left PCB corner. PCB thickness is 1.12, rear connector projection 2.75 and rear connector vertical extent 5.71. The 10.8 x 10.8 lens module and 66 x 41 degree FOV are candidate-only optical references.[^camera-product][^camera-standard-mechanical]

The proposed official shielded camera cable has a 22-pin 0.5 mm-pitch mini end for Pi Zero (11.5 mm width) and a 15-pin 1 mm-pitch standard camera end. 200 mm is the initial candidate and 300 mm an alternative; no length is selected. The supplied standard 15-pin Camera 3 cable does not fit the Zero connector. Route, contact orientation, bend/service loop, support and full optical fit remain open.[^camera-cable]

The service proposal leaves the camera fixed when the cassette or Pi is replaced. Open the reachable Pi CSI latch and detach the ribbon before moving either item. Give the ribbon broad support and reachable slack outside the carrier mounting/driver lanes; the ordinary tie slots do not establish FFC retention. This camera remains a proposal.

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Source checked 2026-10-09: ../../parts-sources.json

[^camera-product]: Source checked 2026-10-10: https://www.raspberrypi.com/products/camera-module-3/. [Claim capture](../../design/interior-refit-2026-10-10/sources/pi-camera3-official-product-claims.json), SHA256 `8e6365996ba62810e09538f932dbea9f998ef7131a8b569ebbba54d4264d98b7`.

[^camera-standard-mechanical]: Source checked 2026-10-10: https://datasheets.raspberrypi.com/camera/camera-module-3-standard-mechanical-drawing.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/pi-camera-3-standard-mechanical.pdf), SHA256 `bde27f5ab38dd46aa05713bbb17c6e8acc4cb1d48ff9109df511256f6fbc66ac`.

[^camera-cable]: Source checked 2026-10-10: https://www.raspberrypi.com/products/camera-cable/. [Claim capture](../../design/interior-refit-2026-10-10/sources/pi-camera-cable-official-product-claims.json), SHA256 `f576c1d46570f6a99e7601bd0d9ee7d4f1c87b5d1b2c34758aa83530fb2850bb`.
