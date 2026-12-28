---
type: "Component Fit Evidence"
title: "E02 - Original Pixracer"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-12T00:51:34+00:00"
bom_id: "E02"
model: "Original Pixracer"
identity_status: "Original Pixracer family confirmed; exact owned revision, case, grommets and cable configuration unknown."
checked_date_local: "2026-10-11"
units: "mm unless explicitly specified"
sources:
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "px4-original-pixracer"
    resource: "https://docs.px4.io/main/en/flight_controller/pixracer"
    checked_date_local: "2026-10-09"
  -
    id: "pixracer-manufacturer-page"
    resource: "https://docs.mrobotics.io/discontinued/pixracer-r15.html"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/mro-pixracer-r15.html"
    archive_sha256: "d4222d65d9913f7ef467331eb7c8c4c65c5a4e9b30640d1a838fc5efd1d7fece"
  -
    id: "pixracer-manufacturer-page-body"
    resource: "https://docs.mrobotics.io/assets/pixracer-r15.html-4d03a40d.js"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/mro-pixracer-page-1.js"
    archive_sha256: "a7d1c7a80f337ce4f146188579a152cdacd3e12c352fbd21668d5a0f7603be44"
  -
    id: "pixracer-manufacturer-stl"
    resource: "https://docs.mrobotics.io/models/mRo_PixRacer.stl"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/mro-pixracer-r15-official.stl"
    archive_sha256: "cddba0fda4a4bf5170d06ee3761c14de8aad60f0db8d6ebc7d8c3a629820c803"
  -
    id: "jst-gh-drawing"
    resource: "https://www.jst-mfg.com/product/pdf/eng/eGH.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/jst-gh.pdf"
    archive_sha256: "b1dcb317b6b9a4fbbedd2dbf42c64c95306a252d23de8933b85fcf161240b722"
  -
    id: "pixracer-manufacturer-retention-review"
    resource: "https://docs.mrobotics.io/discontinued/pixracer-r15.html"
    checked_date_local: "2026-10-11"
    basis: "Live manufacturer specifications confirm R15 sensors are not internally dampened; family reference only."
  -
    id: "px4-pixracer-soft-mount-example"
    resource: "https://docs.px4.io/v1.14/en/frames_multicopter/qav_r_5_kiss_esc_racer"
    checked_date_local: "2026-10-11"
    basis: "PX4 documented original-Pixracer build uses compliant O-rings at mounting supports; application example, not a required grommet or torque specification for this rover."
  -
    id: "candidate-m25-nut"
    resource: "https://www.accu.co.uk/hexagon-nuts/7886-HPN-M2-5-A2"
    checked_date_local: "2026-10-11"
    basis: "Primary product technical specification; dimensional reference only, not selected or purchased."
  -
    id: "candidate-m25-cap-head"
    resource: "https://www.accu.co.uk/metric-cap-head-screws/3961-SSCF-M2-5-5-A4"
    checked_date_local: "2026-10-11"
    basis: "Primary product technical specification for a plain fully threaded M2.5x5 A4 socket cap; head reference only, length not selected."
published_nominal:
  outline_mm: [36, 36]
  mRo_R15_mounting_pattern_mm: [30, 30]
  PX4_original_mounting_pattern_mm: [30.5, 30.5]
  pattern_status: "Published references disagree; actual owned revision and hole pattern require receiving inspection."
  sources: ["pixracer-manufacturer-page", "pixracer-manufacturer-page-body", "px4-original-pixracer"]
  complete_board_height_mm: null
  pcb_thickness_mm: null
  hole_diameter_mm: null
  R15_internal_sensor_dampening: false
  dampening_source_id: "pixracer-manufacturer-retention-review"
manufacturer_geometry_asset:
  source_id: "pixracer-manufacturer-stl"
  archive: "../../design/interior-refit-2026-10-10/sources/mro-pixracer-r15-official.stl"
  sha256: "cddba0fda4a4bf5170d06ee3761c14de8aad60f0db8d6ebc7d8c3a629820c803"
  units_scale_component_bounds_qualified: false
  owned_revision_match: null
  scope: "Manufacturer reference asset; no native height or complete connector envelope has been qualified from it."
current_native_reference:
  revision: "S29"
  canonical_sha256: "6d5f23d2cdf6bca129a64fd365f4c606f9b20ed3f1b906123fca6e27ebf2c0fc"
  native_feature_count: 2688
  native_feature_error_count: 0
  named_view_count: 37
  native_checked_date_local: "2026-10-11"
  body_id: 541
  world_X_bounds_mm: [-14, 22]
  world_Y_bounds_mm: [19, 55]
  board_datum_z_mm: 158
  native_reference_material_Z_bounds_mm: [158, 158.2]
  material_scope: "Native thin reference sheet only; not actual PCB thickness, component height or a received contact stack."
  mounting: "Radial slots accommodate the 30/30.5 nominal pattern discrepancy; actual hole/grommet fit remains open."
  evidence: "../../design/interior-refit-2026-10-10/parts.json"
board_retention_design:
  mounting_count: 4
  service_target: "Four screws accessed from above; nuts retained in the existing cassette, with only the target board and its own leads removed. Keep adaptable 30/30.5 mm slots and no added subplate."
  selected_hardware: null
  individual_installed_board_removal_qualified: false
  authored_mount_center_XY_mm: [4, 37]
  nominal_30mm_hole_centers_XY_mm: [[-11, 22], [-11, 52], [19, 22], [19, 52]]
  nominal_30p5mm_hole_centers_XY_mm: [[-11.25, 21.75], [-11.25, 52.25], [19.25, 21.75], [19.25, 52.25]]
  refitting_nut_alignment: "Center each retained nut through its reachable window at the received board hole before starting the screw by hand. Do not use screw torque to drag an unaligned nut. Smaller nuts can float beyond the 30 mm endpoint; automatic blind pickup is unqualified."
  coordinates_basis: "Computed from current authored 36 mm XY sheet and published family patterns; not a received measurement or a complete populated board model."
  candidate_nut:
    reference_part: "Accu HPN-M2.5-A2, DIN934"
    across_flats_max_mm: 5
    across_flats_tolerance_mm: [-0.18, 0]
    height_max_mm: 2
    height_tolerance_mm: [-0.25, 0]
    pitch_mm: 0.45
    source_id: "candidate-m25-nut"
  candidate_cap_head:
    reference_part: "Accu SSCF-M2.5-5-A4, DIN912/ISO4762"
    head_diameter_max_mm: 4.5
    head_diameter_tolerance_mm: [-0.18, 0]
    head_height_max_mm: 2.5
    head_height_tolerance_mm: [-0.14, 0]
    hex_key_mm: 2
    pitch_mm: 0.45
    selected_screw_length_mm: null
    source_id: "candidate-m25-cap-head"
  head_and_driver_planning:
    nominal_PCB_edge_margin_30p5_pattern_mm: 0.5
    nominal_PCB_edge_margin_30_pattern_mm: 0.75
    head_margin_basis: "(36 mm board width minus published pattern)/2 minus 2.25 mm candidate head radius. Outline only; corner, component, copper, washer and grommet geometry are unqualified."
    hex_key_across_corner_mm: 2.3094010768
    straight_driver_reservation_diameter_mm: 3
    driver_basis: "D3 conservatively bounds the published 2 mm hex key section; no handle, grip, insertion path or actual head-seat elevation is represented."
    installed_head_seat_and_driver_qualified: false
  capture_trial:
    location: "Authored inside the existing posts, with lateral loading, accessible nut-centering/release windows and floor-supported keeper arms."
    authored_revision: "S29"
    pocket_across_flats_mm: 5.3
    pocket_height_mm: 2.3
    screw_clearance_diameter_mm: 3
    keeper_local_X_bounds_mm: [2.05, 2.85]
    keeper_arm_thickness_mm: 0.6
    keeper_arm_Z_bounds_mm: [150, 155.7]
    underside_arm_air_gap_mm: 0
    pocket_Z_bounds_mm: [153.4, 155.7]
    dimensions_basis: "Authored fit allowances above candidate DIN934 hardware, not manufacturer mounting instructions or qualified PETG fits."
    native_evidence: "../../design/interior-refit-2026-10-10/board-retention-validation.json"
    canonical_geometry_equivalence: "../../design/interior-refit-2026-10-10/cassette-geometry-equivalence.json"
    evidence_scope: "32 nominal nut fits and 16 D2.5 shaft-channel checks pass across both boards. Sampled minimum-nut poses found no unloaded escape; sampling does not prove all possible escape paths or physical captivity."
    positive_captivity_after_screw_removal_qualified: false
    physical_post_wall_keeper_insertion_and_release_qualified: false
    slicer_and_print_gate: "Floor-supported arms remove the inaccessible underside release gap. Short remaining roof overhangs, 0.6 mm PETG arms and lateral loading/release must pass the 0.4 mm nozzle receiving-fit print."
  isolation_stack: "Actual board holes, grommets/shoulder sleeves and compression stops unselected. R15 has no internal sensor dampening; retain four mount positions until an appropriate compliant or rigid receiving-fit stack is defined. Captive screws and locating features must not unintentionally bypass a chosen compliant mount."
  two_diagonal_screw_option: "Not selected. Plain rigid pegs may defeat isolation and cannot accommodate both nominal patterns simultaneously without clearance; unfastened corners also require vertical retention under connector handling."
  screw_length_basis: "Determine from actual head bearing plane to nut top, nut thickness, protrusion and full PCB/grommet/washer stack. Nut position inside post changes the required length; the 8 mm floor/post total is not a screw-length specification."
GH_connector_candidates:
  selected: false
  port_assignment_and_pinouts: null
  pitch_mm: 1.25
  housing_candidates:
    -
      part: "GHR-04V-S"
      circuits: 4
      unmated_housing_extents_mm: [6.25, 4.15, 5.7]
    -
      part: "GHR-06V-S"
      circuits: 6
      unmated_housing_extents_mm: [8.75, 4.15, 5.7]
  contact:
    part: "SSHL-002T-P0.2"
    supported_AWG: [30, 26]
    insulation_OD_mm: [0.76, 1.0]
    note: "These are wire/contact compatibility values, not cable-bundle bend limits."
  mated_reference:
    side_entry_extents_in_catalog_side_view_mm: [7.15, 4.35]
    top_entry_height_mm: 7.3
    qualification: "Catalog reference dimensions. Side-entry7.15 is the combined connector assembly extent, not automatically protrusion beyond the board edge; do not subtract it from a chassis gap without port datum."
  source_id: "jst-gh-drawing"
installed_case_or_grommets: null
connected_ports: null
complete_mated_envelope_mm: null
missing: ["Actual revision and installation", "Grommet retention / board-hole fit", "Complete assembled component height", "Mated GH/servo/microUSB plugs and cable exit", "Native model scale/content and full installed fit"]
received_measurements: null
physical_fit_results: null
---

# E02 - Original Pixracer

The selected family is the original Pixracer. mRo R15 is a published family reference, not an identification of the owned revision.[^user-configuration][^pixracer-manufacturer-page]

The published board outline is 36 x 36. PX4 specifies a 30.5 x 30.5 mounting pattern; the mRo R15 page specifies 30 x 30. Current radial-slot mounting preserves that uncertainty. The manufacturer STL is retained with its hash, but its scale, populated height and match to the owned board remain unqualified.[^px4-original-pixracer][^pixracer-manufacturer-page-body][^pixracer-manufacturer-stl]

JST GH 4- and 6-circuit housings are unselected harness candidates. The catalogue side-entry 7.15 x 4.35 assembly extent and top-entry 7.3 height are connector references, not protrusion beyond the board edge or wire-bend envelopes. A04/A05 anchors face the positive-X Pixracer region; they do not select a port or pinout.[^jst-gh-drawing]

Identify the actual revision, hole/grommet stack, case, connected ports, populated height and mated plugs before claiming installed fit or choosing the final fastener and harness stack.

The saved S29 Pixracer reference is centered at (4,37), with four top-access screws on the existing cassette. The 30 mm holes lie at X[-11,19]/Y[22,52]; the 30.5 mm holes lie at X[-11.25,19.25]/Y[21.75,52.25]. AF5.3 x 2.3 mm lateral nut cells and D3 diagonal channels retain both nominal patterns. Candidate M2.5 nuts are at most AF5 x 2 mm; reference socket caps have a maximum D4.5 x 2.5 mm head and 2 mm key. Native fits, channels and sampled retention pass on geometry proven equivalent to the saved model. On refitting, center each retained nut through its reachable window before hand-starting its screw. Actual PETG force, full board/grommet/head stacks and connected service remain unqualified.[^candidate-m25-nut][^candidate-m25-cap-head]

R15's manufacturer lists no internal sensor dampening. PX4's documented original-Pixracer build illustrates compliant O-ring supports and careful compression. This supports retaining the ability to fit a deliberate mounting stack; it does not specify the user's grommets or a rover torque. Two screws with two rigid pegs are not selected because the pegs may bypass compliant mounting, overconstrain the disputed pattern and leave corners free to lift during connector handling. Actual PCB thickness and hole diameter remain unknown.[^pixracer-manufacturer-retention-review][^px4-pixracer-soft-mount-example]

The D4.5 candidate head leaves only 0.5 mm nominal PCB-outline margin at the 30.5 mm pattern, or 0.75 mm at 30 mm. These numbers do not qualify corner, component, copper, washer or grommet clearances. A D3 straight-bit reservation bounds the 2 mm hex key's 2.309 mm corner span; the actual head-seat elevation and complete handling path remain open.[^pixracer-manufacturer-page][^px4-original-pixracer][^candidate-m25-cap-head]

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Board retention evidence](../../design/interior-refit-2026-10-10/board-retention-validation.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Source checked 2026-10-09: ../../parts-sources.json

[^px4-original-pixracer]: Source checked 2026-10-09: https://docs.px4.io/main/en/flight_controller/pixracer

[^pixracer-manufacturer-page]: Source checked 2026-10-10: https://docs.mrobotics.io/discontinued/pixracer-r15.html. [Retained source](../../design/interior-refit-2026-10-10/sources/mro-pixracer-r15.html), SHA256 `d4222d65d9913f7ef467331eb7c8c4c65c5a4e9b30640d1a838fc5efd1d7fece`.

[^pixracer-manufacturer-page-body]: Source checked 2026-10-10: https://docs.mrobotics.io/assets/pixracer-r15.html-4d03a40d.js. [Retained source](../../design/interior-refit-2026-10-10/sources/mro-pixracer-page-1.js), SHA256 `a7d1c7a80f337ce4f146188579a152cdacd3e12c352fbd21668d5a0f7603be44`.

[^pixracer-manufacturer-stl]: Source checked 2026-10-10: https://docs.mrobotics.io/models/mRo_PixRacer.stl. [Retained source](../../design/interior-refit-2026-10-10/sources/mro-pixracer-r15-official.stl), SHA256 `cddba0fda4a4bf5170d06ee3761c14de8aad60f0db8d6ebc7d8c3a629820c803`.

[^jst-gh-drawing]: Source checked 2026-10-10: https://www.jst-mfg.com/product/pdf/eng/eGH.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/jst-gh.pdf), SHA256 `b1dcb317b6b9a4fbbedd2dbf42c64c95306a252d23de8933b85fcf161240b722`.

[^pixracer-manufacturer-retention-review]: Source checked 2026-10-11: https://docs.mrobotics.io/discontinued/pixracer-r15.html. R15 family reference; owned revision unidentified.

[^px4-pixracer-soft-mount-example]: Source checked 2026-10-11: https://docs.px4.io/v1.14/en/frames_multicopter/qav_r_5_kiss_esc_racer. Documented application example, not a selected grommet or torque specification.

[^candidate-m25-nut]: Source checked 2026-10-11: https://www.accu.co.uk/hexagon-nuts/7886-HPN-M2-5-A2. Published candidate dimensions only; no selection or purchase.

[^candidate-m25-cap-head]: Source checked 2026-10-11: https://www.accu.co.uk/metric-cap-head-screws/3961-SSCF-M2-5-5-A4. Published candidate head dimensions; 5 mm reference length is not selected for this stack.
