---
type: "Component Fit Evidence"
title: "E03 - Raspberry Pi Zero 2 W"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-12T00:51:34+00:00"
bom_id: "E03"
model: "Raspberry Pi Zero 2 W"
identity_status: "Zero 2 W with GPIO header required by user; exact header/socket, case and complete mated stack unmeasured."
checked_date_local: "2026-10-14"
units: "mm unless explicitly specified"
sources:
  -
    id: "gpio-mtlw-catalog"
    resource: "https://suddendocs.samtec.com/catalog_english/mtlw_th.pdf"
    checked_date_local: "2026-10-14"
    archive: "../../design/interior-refit-2026-10-10/sources/samtec-mtlw-catalog.pdf"
    archive_sha256: "1ae7fc97cce1e038aa092d20b1b4bdc13d5545194631d03e4970e390069fc955"
    basis: "Primary low-profile header dimensions; candidate only."
  -
    id: "gpio-mtlw-drawing"
    resource: "https://suddendocs.samtec.com/prints/mtlw-1xx-xx-xx-x-xxx-xx-xx-mkt1.pdf"
    checked_date_local: "2026-10-14"
    archive: "../../design/interior-refit-2026-10-10/sources/samtec-mtlw-drawing.pdf"
    archive_sha256: "9df6728a15f8beea433968aa08e13423311354d4bed5f5efa8dbea0c968f8290"
    basis: "Primary Samtec header drawing Rev V; candidate only."
  -
    id: "gpio-isdm-drawing"
    resource: "https://suddendocs.samtec.com/prints/isxm-xx-x-mkt.pdf"
    checked_date_local: "2026-10-14"
    archive: "../../design/interior-refit-2026-10-10/sources/samtec-isdm-drawing.pdf"
    archive_sha256: "a32824df3cceba9c5fb0d9209cd16465a41dde1bd146993ca507e3c6cd2fe5be"
    basis: "Primary Samtec ISDM housing drawing Rev A; candidate only."
  -
    id: "gpio-smsd-catalog"
    resource: "https://suddendocs.samtec.com/catalog_english/smsd.pdf"
    checked_date_local: "2026-10-14"
    archive: "../../design/interior-refit-2026-10-10/sources/samtec-smsd-catalog.pdf"
    archive_sha256: "93cc93fc3a994ae6763ea751cfe4fbf768ac0eb3f2969225fff71c0d214157fc"
    basis: "Primary recommended post insertion range; not a complete Pi mated-stack specification."
  -
    id: "gpio-isdm-catalog"
    resource: "https://suddendocs.samtec.com/catalog_english/isdm.pdf"
    checked_date_local: "2026-10-14"
    archive: "../../design/interior-refit-2026-10-10/sources/samtec-isdm-catalog.pdf"
    archive_sha256: "e9290de2146f868bb5989256c07c3072a7f1a859aa345a0171f3a44b688d7c66"
    basis: "Primary housing/contact/tooling catalog; inspect documented revision conflicts before selection."
  -
    id: "pi-gpio-header-2026-10-13"
    resource: "https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#gpio-and-the-40-pin-header"
    checked_date_local: "2026-10-13"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-gpio-pinout-2026-10-13.png"
    archive_sha256: "4cf35f3e8d37f79acfc8cb2d558ca7bfeec6c8474fc53e529aaa47032c94ca00"
    basis: "Official pitch and pin-function evidence; grouped socket is an engineering proposal, not a manufacturer installation specification."
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "pi-mechanical"
    resource: "https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-zero-2-w-mechanical.pdf"
    archive_sha256: "58a9cb559ec2747af2581b0e0a95890fabc3d2c627c8192b7b485f612345692d"
  -
    id: "pi-product-brief"
    resource: "https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-zero-2-w-product-brief.pdf"
    archive_sha256: "503f348880c00c543e99383ca8759a0b60c1b511cc3c27f216720866159a2bff"
  -
    id: "pi-manufacturer-height"
    resource: "https://www.farnell.com/datasheets/3677657.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/farnell-zero-product-literature.pdf"
    archive_sha256: "4ef6fd88f7de908aca1d63a829d4160bfd65b4a57f8b921f6984cb320ce5e458"
  -
    id: "pi-standard-configuration"
    resource: "https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/pi-zero2-official-product-claims.json"
    archive_sha256: "e907a4319e6226ffef2b6d6502c5eda24576a287fc8081d3bc46e07c6148bb57"
    archive_kind: "claim capture only; original HTML blocked"
  -
    id: "microb-slim-shell"
    resource: "https://www.adafruit.com/product/1826"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/adafruit-microb-1826.html"
    archive_sha256: "822894b42e688df92546d1c84138a010f740868396c1a4dfd67bc66f8fdb7ccc"
  -
    id: "pi-mounting-reference"
    resource: "https://magazine.raspberrypi.com/articles/build-a-low-cost-wheeled-robot-raspberry-pi"
    checked_date_local: "2026-10-09"
  -
    id: "original-zero-hole-drawing"
    resource: "https://datasheets.raspberrypi.com/rpizero/raspberry-pi-zero-mechanical-drawing.pdf"
    checked_date_local: "2026-10-11"
    basis: "Manufacturer original-Zero drawing RPI-ZERO-V1_2 dated 2015-09-23; related-family hole reference, not a Zero 2 W hole specification."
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
  -
    id: "pi-information-portal"
    resource: "https://pip.raspberrypi.com/categories/584"
    checked_date_local: "2026-10-11"
    basis: "Current official Zero 2 W document list. No STEP or DXF located in the inspected portal; absence here does not establish that no such asset exists elsewhere."
  -
    id: "microsd-basic-card-envelope"
    resource: "https://www.kingston.com/datasheets/SDCS3_en.pdf"
    checked_date_local: "2026-10-11"
    basis: "Manufacturer Canvas Select Plus microSD dimensions on page 1, footer copyright 2025 / MKD-07022025. Card body reference only; product and capacity unselected."
GPIO_component_candidate_record: "../../design/pi-gpio-candidates.json"
GPIO_candidate_selected: false
GPIO_candidate_header: "Samtec MTLW-120-07-L-D-230"
GPIO_candidate_header_body_LWH_mm: [50.80, 5.03, 1.52]
GPIO_candidate_header_post_tolerance_interval_mm: [5.715, 5.969]
GPIO_candidate_socket: "Samtec ISDM-05-K plus six CC83L-2426-L contacts"
GPIO_candidate_keyed_socket_LWH_mm: [13.97, 6.35, 12.45]
GPIO_candidate_recommended_post_insertion_mm: [5.33, 6.86]
GPIO_candidate_exact_mated_height_above_PCB_top_mm: null
GPIO_candidate_conditional_flush_seated_stack_mm: 13.97
GPIO_candidate_stack_basis: "Planning sum of 1.52mm insulator and 12.45mm axial housing; actual PCB-top plane, seating gap, wires and handling remain unverified."
GPIO_candidate_wire_AWG: [24, 26]
GPIO_candidate_populated_physical_pins: [3, 5, 6, 8, 9, 10]
GPIO_candidate_unpopulated_physical_pins: [1, 2, 4, 7]
GPIO_candidate_orientation_requirement: "External housing key does not polarize an unshrouded header alone; matching positive guide must reject reversal and row/column offset before contact engagement."
GPIO_pin_center_registration_XYZ_mm: null
published_nominal:
  pcb_outline_mm: [65, 30]
  mounting_pattern_mm: [58, 23]
  local_hole_centers_mm:
    -
      - 3.5
      - 3.5
    -
      - 61.5
      - 3.5
    -
      - 3.5
      - 26.5
    -
      - 61.5
      - 26.5
  hole_diameter: "Not dimensioned on the inspected Zero 2 W XY drawing; M2.5 is a design choice supported by the official Zero-family assembly reference."
  overall_bare_board_envelope_mm: [65, 30, 5.2]
  height_basis: "Raspberry Pi-authored 2021 product literature hosted by Farnell, page 3: maximum bare-board z-height 5.2. Manufacturer nominal, not a received measurement."
  height_source: "pi-manufacturer-height"
  xy_source: "pi-mechanical"
  height_datum_unknowns: ["PCB thickness", "component height above PCB", "components below PCB", "mounted support/contact plane", "received dimensional tolerance"]
current_native_reference:
  revision: "S29"
  canonical_sha256: "6d5f23d2cdf6bca129a64fd365f4c606f9b20ed3f1b906123fca6e27ebf2c0fc"
  native_feature_count: 2688
  native_feature_error_count: 0
  named_view_count: 37
  native_checked_date_local: "2026-10-11"
  body_id: 540
  board_datum_z_mm: 158.5
  native_reference_material_Z_bounds_mm: [158.5, 158.7]
  material_scope: "Native thin reference sheet only; not actual PCB thickness, component height or a received contact stack."
  world_mapping: "X = 23 - localY; Y = -57 + localX"
  local_origin: "Official XY drawing lower-left; local x along 65 mm length, local y along 30 mm width."
  world_X_bounds_mm: [-7, 23]
  world_Y_bounds_mm: [-57, 8]
  projected_port_center_XY_mm:
    mini_HDMI: [23, -44.6]
    USB_data: [23, -15.6]
    USB_power: [23, -3]
  other_edges:
    CSI: "+Y"
    GPIO: "-X"
    microSD: "-Y"
  post_height_mm: 5.5
  carrier_floor_thickness_mm: 3
  floor_plus_post_stack_mm: 8.5
  conservative_symmetric_height_allocation_z_mm: [153.3, 163.7]
  height_scope: "The +/-5.2 allocation about the board datum is conservative. It is not a manufacturer PCB thickness or component/support-plane split."
  port_scope: "Plan centerlines only; connector bodies, mated plugs and cable bends remain unqualified."
  evidence: "../../design/interior-refit-2026-10-10/parts.json"
design_default: "Pi Zero 2 W with GPIO header, user-confirmed for installation design on 2026-10-13. Exact header/socket and case/heatsink remain unspecified; no received measurement is inferred."
GPIO_header_requirement:
  confirmed_date_local: "2026-10-13"
  required: true
  rows: 2
  positions_per_row: 20
  nominal_pitch_mm: 2.54
  exact_header_part: null
  exact_mated_socket_part: null
  complete_mated_envelope_mm: null
  user_source: "../../parts-sources.json"
  published_source: "https://www.raspberrypi.com/documentation/computers/zero.html"
fastener_status: "M2.5 is the design choice supported by an official Zero-family assembly reference. Hole diameter and final screw length remain receiving/stack gates; 8.5 mm precedes PCB, nut and required engagement."
related_family_hole_reference:
  model: "Original Raspberry Pi Zero RPI-ZERO-V1_2"
  holes: 4
  diameter_mm: 2.75
  tolerance_mm: 0.05
  nominal_thread: "M2.5"
  source_id: "original-zero-hole-drawing"
  applicable_to_owned_Zero2W_verified: false
board_retention_design:
  mounting_count: 4
  service_target: "Four screws accessed from above; retained nuts remain in the existing cassette while only this board and its own leads are removed. No added subplate or chassis screws."
  selected_hardware: null
  individual_installed_board_removal_qualified: false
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
    head_nominal_PCB_edge_margin_mm: 1.25
    head_margin_basis: "3.5 mm official hole setback minus 2.25 mm candidate head radius; outline only, not a component, copper or washer clearance."
    hex_key_across_corner_mm: 2.3094010768
    straight_driver_reservation_diameter_mm: 3
    driver_basis: "D3 conservatively bounds the published 2 mm hex key section; no handle, grip, insertion path or actual head-seat elevation is represented."
    installed_head_seat_and_driver_qualified: false
  capture_trial:
    location: "Authored inside the existing posts, with lateral loading, accessible nut-centering/release windows and floor-supported keeper arms."
    authored_revision: "S29"
    pocket_across_flats_mm: 5.4
    pocket_height_mm: 2.3
    screw_clearance_diameter_mm: 2.9
    keeper_local_X_bounds_mm: [1.75, 2.55]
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
  screw_length_basis: "L >= board/head bearing-plane to nut top distance + actual nut thickness + required protrusion. Include actual PCB thickness, insulating washer and any grommet. Nut inside post changes this distance; no length is selected from the 8.5 mm support height alone."
  two_diagonal_screw_option: "Not selected. Two plain locating pegs do not retain the unfastened corners against lifting about the screw diagonal; complete plug handling and vertical restraint would need a separate demonstration."
header_connector_proposal:
  status: "Engineering proposal; exact part, positive orientation guide and complete mated fit unselected"
  pitch_mm: 2.54
  rows: 2
  positions_per_row: 5
  covers_physical_pins: [1, 10]
  wired_physical_pins: [3, 5, 6, 8, 9, 10]
  unused_physical_pins: [1, 2, 4, 7]
  signal_source: "pi-gpio-header-2026-10-13"
  Pi_power: "Separate regulated USB power input; no GPIO power wire in this proposal"
  UART_ownership: "Internal to P08; retained for whole-cassette service"
  I2C_boundary: "Separate reachable fixed-side disconnect permits cassette service with UART retained"
  native_and_physical_fit_qualified: false
installed_header: null
installed_case: null
installed_heatsink: null
selected_cables: null
complete_mated_envelope_mm: null
micro_USB_candidate:
  product: "Adafruit 1826 MicroB slim DIY shell"
  unmated_complete_extents_mm: [26, 10, 7]
  selected: false
  mated_protrusion_mm: null
  source_id: "microb-slim-shell"
microSD_service_planning:
  card_body_width_length_thickness_mm: [11, 15, 1]
  card_source_id: "microsd-basic-card-envelope"
  selected_card: null
  published_socket_registration: null
  actual_slot_height_and_latch: null
  actual_insertion_and_release_travel_mm: null
  initial_installation: "Fit the card to Pi before fastening Pi to its four retained-nut mounts."
  replacement_contract: "Isolate power; remove hatch; disconnect only Pi leads; release its four top screws and lift only Pi. Replace the card on the removed Pi with Pixracer, P08 and drive guards retained."
  in_place_card_removal_courtyard_adopted: false
  rejected_expanded_planning_box_min_mm: [0, -87, 155.5]
  rejected_expanded_planning_box_max_mm: [16, -57, 163.7]
  rejected_planning_overlap_body_id: 575
  rejected_planning_overlap_volume_mm3: 2796.64
  rejection_evidence: "../../design/interior-refit-2026-10-10/mux-service-validation.json"
  rejection_scope: "An enlarged outward card-and-handling reservation intersects the drive guard. It has no actual slot registration and does not prove an installed card collision. No in-place removal clearance is claimed."
  native_and_physical_card_removal_qualified: false
missing: ["Owned accessory stack", "Full connector body / microSD / CSI geometry", "Selected plugs, cable exit/bend and mated protrusion", "Received hole diameter and actual fastener stack", "Full native and physical fit"]
received_measurements: null
physical_fit_results: null
---

# E03 - Raspberry Pi Zero 2 W

The selected computer is Raspberry Pi Zero 2 W. The official drawing gives a 65 x 30 outline, 58 x 23 mounting pattern and hole centres 3.5 mm from the adjacent edges. The inspected drawing does not dimension hole diameter. M2.5 remains a design choice, not a received hole measurement.[^user-configuration][^pi-mechanical][^pi-mounting-reference]

Raspberry Pi-authored product literature hosted by Farnell gives 5.2 mm maximum bare-board z-height on page 3. Its PCB/support-plane split is unspecified. The user confirmed a GPIO header for installation design on 2026-10-13. The 5.2 mm bare-board figure excludes that header and its mating socket/wire exit; the complete stack remains unknown.[^pi-manufacturer-height][^pi-standard-configuration]

The [dated GPIO candidate record](../../design/pi-gpio-candidates.json) proposes a Samtec MTLW-120-07-L-D-230 header, ISDM-05-K socket housing and six CC83L-2426-L contacts. The keyed housing envelope is 13.97 x 6.35 x 12.45 along row, transverse and mating axes. Its recommended post insertion range contains the candidate header's tolerance range. A conditional flush-seat sum is 13.97 mm above actual PCB top; the real seating gap and PCB-top registration are unknown, so this is not an installed-height measurement.[^gpio-mtlw][^gpio-isdm][^gpio-smsd]

Populate only physical pins3/5/6/8/9/10; leave1/2/4/7 without contacts or wires. This preserves separate USB power. A standard all-ten-conductor IDC assembly does not satisfy that proposal without a defined selective build. The external housing key alone does not polarize the bare header: a matching guide must prevent reversal and row/column offset before engagement. Exact GPIO registration, guide, solder tails, wire bends and withdrawal/grip clearances remain open; no candidate is selected or natively qualified.

Official drawings do not dimension the GPIO offsets. Pin1's inner-row square pad is at the microSD end; odd pins occupy the larger-world-X row, even pins lie 2.54 mm toward negative X, and columns advance positive Y. The candidate record retains a symbolic map without inventing centers. Record the first-column center from the microSD-side straight edge, the odd-row center from the USB-side straight edge, and actual PCB-top height above the support datum before authoring the guide. Z158.5 is not a verified PCB-top or socket-seating plane.

The S29 datum is Z158.5 on 5.5 mm posts above a 3 mm carrier floor. Official connector centreline projections face the +X anchors: mini-HDMI (23,-44.6), USB data (23,-15.6) and USB power (23,-3). The symmetric Z153.3..163.7 allocation bounds the published height conservatively; it does not assert an actual mounted board stack. Final M2.5 screw length needs the PCB, nut and engagement dimensions.

The Adafruit 1826 shell is an unselected 26 x 10 x 7 unmated candidate. Neither those extents nor the projected board datums establish mated protrusion, strain relief, OTG wiring or removal clearance. MicroSD and CSI access, selected cables and complete installed fit remain open.[^microb-slim-shell][^pi-product-brief]

The official original-Zero drawing specifies four M2.5 mounting holes drilled to 2.75 +/- 0.05 mm. That supports a related-family fit assumption; it does not add a missing diameter or PCB-thickness specification to the Zero 2 W drawing.[^original-zero-hole-drawing]

The S29 service design uses four top-access screws on the existing cassette and AF5.4 x 2.3 mm lateral nut cells with D2.9 channels. Candidate DIN934 nuts are at most AF5 x 2 mm; reference socket caps have a maximum D4.5 x 2.5 mm head and 2 mm hex key. Native nut fits, shaft channels and sampled retention pass on geometry proven equivalent to the saved model. Physical captivity, insertion/release force and the complete PCB/washer/head stack remain unqualified. Screw length remains unselected; no extra plate or board fastener set was added.[^candidate-m25-nut][^candidate-m25-cap-head]

Install the microSD card before fastening Pi. For card replacement, isolate power, remove the hatch, disconnect the Pi's own leads and remove its four top screws, then handle the card on the removed board. Keep Pixracer, P08 and the drive guards installed. Nominal board lifting does not qualify real plugs, fingers or the received card/socket stack.

A D4.5 candidate head leaves 1.25 mm nominal clearance to the Pi PCB outline at its 3.5 mm hole setback. This does not establish component, copper or washer seating. A D3 straight-bit reservation bounds the 2 mm hex key's 2.309 mm corner span; its handle, grip and actual start elevation remain unqualified.[^pi-mechanical][^candidate-m25-cap-head]

The inspected official product portal provides PDF mechanical, schematic and test-pad documents; no official STEP or DXF was located there. The XY drawing does not dimension the microSD socket's mouth elevation, engagement or removal stroke. Kingston publishes an 11 x 15 x 1 mm basic card body, used only as a planning reference. An enlarged -Y card-and-handling reservation intersected the drive guard, so in-place card removal is not adopted. This does not establish an installed-card collision: actual slot registration and card projection remain receiving gates. Card service uses individual Pi removal as described above.[^pi-information-portal][^pi-mechanical][^microsd-basic-card-envelope]

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Board retention evidence](../../design/interior-refit-2026-10-10/board-retention-validation.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Model confirmed 2026-10-09; GPIO-header design requirement confirmed 2026-10-13: ../../parts-sources.json

[^pi-mechanical]: Source checked 2026-10-10: https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/pi-zero-2-w-mechanical.pdf), SHA256 `58a9cb559ec2747af2581b0e0a95890fabc3d2c627c8192b7b485f612345692d`.

[^pi-product-brief]: Source checked 2026-10-10: https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/pi-zero-2-w-product-brief.pdf), SHA256 `503f348880c00c543e99383ca8759a0b60c1b511cc3c27f216720866159a2bff`.

[^pi-manufacturer-height]: Source checked 2026-10-10: https://www.farnell.com/datasheets/3677657.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/farnell-zero-product-literature.pdf), SHA256 `4ef6fd88f7de908aca1d63a829d4160bfd65b4a57f8b921f6984cb320ce5e458`.

[^pi-standard-configuration]: Source checked 2026-10-10: https://www.raspberrypi.com/products/raspberry-pi-zero-2-w/. [Claim capture](../../design/interior-refit-2026-10-10/sources/pi-zero2-official-product-claims.json), SHA256 `e907a4319e6226ffef2b6d6502c5eda24576a287fc8081d3bc46e07c6148bb57`.

[^microb-slim-shell]: Source checked 2026-10-10: https://www.adafruit.com/product/1826. [Retained source](../../design/interior-refit-2026-10-10/sources/adafruit-microb-1826.html), SHA256 `822894b42e688df92546d1c84138a010f740868396c1a4dfd67bc66f8fdb7ccc`.

[^pi-mounting-reference]: Source checked 2026-10-09: https://magazine.raspberrypi.com/articles/build-a-low-cost-wheeled-robot-raspberry-pi

[^original-zero-hole-drawing]: Source checked 2026-10-11: https://datasheets.raspberrypi.com/rpizero/raspberry-pi-zero-mechanical-drawing.pdf. Original-Zero drawing, not a received Zero 2 W measurement.

[^candidate-m25-nut]: Source checked 2026-10-11: https://www.accu.co.uk/hexagon-nuts/7886-HPN-M2-5-A2. Published candidate dimensions only; no selection or purchase.

[^candidate-m25-cap-head]: Source checked 2026-10-11: https://www.accu.co.uk/metric-cap-head-screws/3961-SSCF-M2-5-5-A4. Published candidate head dimensions; 5 mm reference length is not selected for this stack.

[^pi-information-portal]: Source checked 2026-10-11: https://pip.raspberrypi.com/categories/584. Inspected official document list; no STEP or DXF located there.

[^microsd-basic-card-envelope]: Source checked 2026-10-11: https://www.kingston.com/datasheets/SDCS3_en.pdf, page 1. Published basic card dimensions; the card model/capacity, socket and installed removal path remain unselected or unqualified.

[^gpio-mtlw]: Primary Samtec sources checked 2026-10-14: https://suddendocs.samtec.com/catalog_english/mtlw_th.pdf and https://suddendocs.samtec.com/prints/mtlw-1xx-xx-xx-x-xxx-xx-xx-mkt1.pdf. Retained catalog and Rev V drawing are bound above.

[^gpio-isdm]: Primary Samtec sources checked 2026-10-14: https://suddendocs.samtec.com/prints/isxm-xx-x-mkt.pdf and https://suddendocs.samtec.com/catalog_english/isdm.pdf. Candidate housing/contact dimensions; revision conflicts remain recorded.

[^gpio-smsd]: Primary Samtec insertion-range source checked 2026-10-14: https://suddendocs.samtec.com/catalog_english/smsd.pdf. The conditional stack is an engineering sum, not a manufacturer Pi assembly specification.
