---
type: "Component Fit Evidence"
title: "E01 - 3S battery - pack unselected"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex/gpt-6.1-sol"
  at: "2026-10-11T16:42:59+00:00"
bom_id: "E01"
model: "3S battery - pack unselected"
identity_status: "3S requirement confirmed; specific owned or replacement pack unselected."
checked_date_local: "2026-10-14"
units: "mm unless explicitly specified"
sources:
  -
    id: "battery-tattu-1300-75c"
    resource: "https://www.genstattu.com/tattu-1300mah-75c-3s1p-lipo-battery-pack-with-xt60-plug.html"
    checked_date_local: "2026-10-14"
    basis: "Primary catalog body and lead facts; candidate only."
  -
    id: "battery-gens-2200-adventure"
    resource: "https://www.genstattu.com/gens-ace-2200mah-3s-60c-11-1v-g-tech-adventure-lipo-battery-pack-with-xt60-plug-for-rc-crawler/"
    checked_date_local: "2026-10-14"
    basis: "Primary catalog body and lead facts; discharge-rating conflict recorded separately. Candidate only."
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "battery-tattu-850-45c"
    resource: "https://www.genstattu.com/tattu-850mah-11-1v-45c-3s1p-lipo-battery-pack-with-xt30-plug.html"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/tattu-850-45c.html"
    archive_sha256: "ec57a1608c1ce632f38b5313073ff93253aa0c934a48fbdea349aa4a577dd803"
  -
    id: "battery-tattu-850-75c"
    resource: "https://www.genstattu.com/tattu-850mah-11-1v-75c-3s1p-lipo-battery-pack-with-xt30-plug.html"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/tattu-850-75c.html"
    archive_sha256: "d1352b36244b291f96341a948bc72c1c8f9b8a23354231380e784107dce17e83"
required_series_cell_count: 3
selected_pack: null
candidate_products:
  -
    manufacturer_part: "TA-45C-850-3S1P-XT30"
    sku: "TAA8503S45XT3"
    nominal_LWH_mm: [60, 30, 22]
    manufacturer_plus_minus_tolerances_LWH_mm: [5, 2, 2]
    derived_catalog_max_LWH_mm: [65, 32, 24]
    nominal_mass_g: 76
    nominal_mass_tolerance_g: 20
    capacity_mAh: 850
    configuration: "3S1P,11.1V nominal"
    advertised_C_rating: 45
    main_connector: "XT30"
    balance_connector: "JST-XHR; cavity count not separately dimensioned on page"
    main_wire_AWG: 16
    main_lead_length_mm: 45
    balance_lead_length_mm: 45
    source_id: "battery-tattu-850-45c"
    chemistry: "LiPo, manufacturer product classification; candidate only"
  -
    manufacturer_part: "TA-75C-850-3S1P-XT30"
    sku: "TAA8503S75XT3"
    nominal_LWH_mm: [60, 30, 23]
    manufacturer_plus_minus_tolerances_LWH_mm: [5, 2, 2]
    derived_catalog_max_LWH_mm: [65, 32, 25]
    nominal_mass_g: 80
    nominal_mass_tolerance_g: 20
    capacity_mAh: 850
    configuration: "3S1P,11.1V nominal"
    advertised_C_rating: 75
    main_connector: "XT30"
    balance_connector: "JST-XHR-4P"
    main_wire_AWG: 16
    main_lead_length_mm: 45
    balance_lead_length_mm: 45
    source_id: "battery-tattu-850-75c"
    chemistry: "LiPo, manufacturer product classification; candidate only"
larger_body_candidates:
  -
    manufacturer_part: "TA-75C-1300-3S1P-XT60"
    sku: "TAA13003S75X6"
    capacity_mAh: 1300
    nominal_LWH_mm: [72, 36, 22]
    manufacturer_plus_minus_tolerances_LWH_mm: [5, 2, 2]
    derived_catalog_max_LWH_mm: [77, 38, 24]
    planning_world_XYZ_mm: [38, 77, 24]
    derived_catalog_max_body_volume_mL: 70.224
    nominal_mass_g: 122
    nominal_mass_tolerance_g: 20
    main_connector: "XT60"
    balance_connector: "JST-XHR; cavity count not separately specified"
    main_wire_AWG: 12
    main_lead_length_mm: 100
    balance_lead_length_mm: 45
    source_id: "battery-tattu-1300-75c"
  -
    manufacturer_part: "GA-A-60C-2200-3S1P-XT60-GT"
    sku: "GEA223S60X6GT"
    capacity_mAh: 2200
    nominal_LWH_mm: [107, 34, 23]
    manufacturer_plus_minus_tolerances_LWH_mm: [5, 2, 2]
    derived_catalog_max_LWH_mm: [112, 36, 25]
    planning_world_XYZ_mm: [36, 112, 25]
    derived_catalog_max_body_volume_mL: 100.8
    nominal_mass_g: 185
    nominal_mass_tolerance_g: 20
    main_connector: "XT60"
    balance_connector: "G-tech-4P"
    main_wire_AWG: 12
    main_lead_length_mm: 120
    balance_lead_length_mm: 65
    source_id: "battery-gens-2200-adventure"
    discharge_rating_conflict: "Title/part/specification table state 60C; description bullets state 50C. Not used to qualify current."
larger_candidate_definitions: "../../design/battery-body-candidates.json"
larger_candidate_clearance_allowance_added_mm: [0, 0, 0]
larger_candidate_scope: "Catalog maximum bodies only. Actual wrap/swelling, lead exits, mated plugs, bends, grip and restraint remain open; present 33x67mm cradle cavity is smaller than either larger body."
current_native_corridor_review: "../../design/battery-corridor-review.json"
current_native_corridor_scope: "Fresh S31 filled-prism no-penetration checks, including intentional cradle support contact. No actual pack, release force or complete service qualification. Original positive-clearance donor certificates below retain their source and interval limits."
candidate_status: "Manufacturer candidates only; no selection, purchase or owned-pack identity inferred."
current_native_reference:
  revision: "S29"
  native_checked_date_local: "2026-10-11"
  cradle_bom_id: "P11"
  cradle_body_id: 664
  candidate_body_id: 689
  candidate: "Combined conservative allocation covering unselected Tattu 45C and 75C catalog maximum bodies"
  world_XYZ_mm: [32, 65, 25]
  world_origin_mm: [-60, -32.5, 102]
  world_max_mm: [-28, 32.5, 127]
  axis_mapping: "catalog width -> world X; catalog length -> world Y; catalog height -> world Z"
  cradle_floor_X_mm: [-62, -26]
  mounting_axes_XY_mm: [[-62, -39], [-62, 39]]
  nominal_horizontal_cassette_gap_projection_mm: 11
  native_exact_cassette_gap_mm: 25.495097567963924
  native_exact_gap_query_status: "pass"
  native_closest_points_XYZ_mm: [[-28, -32.5, 127], [-17, -32.5, 150]]
  native_gap_scope: "Exact native Euclidean distance from allocation body689 to cassette505. The 11 mm value is the horizontal projection only; complete equipment, leads, straps and handling remain unqualified."
  native_rigid_service:
    certificate_resource: "../../design/interior-refit-2026-10-10/cradle-service-clearance.json"
    certified_Z_translation_mm: [0.13671875, 140]
    unresolved_initial_Z_translation_mm: [0, 0.13671875]
    stationary_occurrence_count: 68
    exact_native_query_count: 444
    cassette_and_boards_retained: true
    cassette_chassis_screws_to_release_for_scoped_path: 0
    scope: "Hatch removed; rigid cradle and unselected pack allocation only. Initial seat release, actual straps, leads, fasteners and hand access unqualified."
  native_pack_only_service:
    internal_certificate_resource: "../../design/interior-refit-2026-10-10/pack-service-validation.json"
    external_certificate_resource: "../../design/interior-refit-2026-10-10/cradle-service-clearance.json"
    native_checked_date_local: "2026-10-11"
    certified_Z_translation_mm: [0.15625, 140]
    unresolved_initial_Z_translation_mm: [0, 0.15625]
    internal_exact_native_sample_count: 44
    combined_stationary_occurrence_count: 69
    cradle_cassette_and_boards_retained: true
    cradle_chassis_screws_to_release_for_target: 0
    complete_pack_swap_demonstrated: false
    scope: "Independent pack-versus-stationary-cradle bounds intersected with conservative external-obstacle bounds. Initial seat, actual pack, straps, leads, connectors and hands remain unqualified."
  basis: "Body allocation only; actual leads, plugs, restraint and complete pack fit remain open."
  evidence: "../../design/interior-refit-2026-10-10/parts.json"
retention_candidate:
  bom_id: "H29"
  quantity: 2
  textile_width_mm: 10
  minimum_length_mm: 180
  selected: false
  closure_and_restraint_qualified: false
fixed_power_loom_keeper:
  native_body_id: 32
  outer_min_XYZ_mm: [-66, 43, 94.8]
  outer_max_XYZ_mm: [-58, 57, 99]
  slot_center_XY_mm: [-62, 49]
  through_Z_slot_XY_mm: [3.5, 8]
  scope: "Minimal fixed-frame restraint point; connector housing, disconnect location, tie fit and actual cable path remain unselected/unqualified."
missing: ["Explicit selected/owned pack identity", "Actual body including wrap/swelling/tolerance", "Dimensioned lead exit and strain-relief position", "Mated XT30/balance plug and lead bends", "Complete cassette handling path", "Future load/current/endurance compatibility"]
received_measurements: null
physical_fit_results: null
---

# E01 - 3S battery - pack unselected

The user confirmed a 3S requirement. Exact owned-pack identity, chemistry, capacity and connectors are not established by that requirement.[^user-configuration]

The unselected 45C Tattu candidate is nominally 60 x 30 x 22 with L/W/H tolerances +/-5/2/2, giving a derived maximum 65 x 32 x 24. The 75C candidate is nominally 60 x 30 x 23 with the same tolerances, giving 65 x 32 x 25. Both specify 850 mAh, 3S1P, 11.1 V nominal, XT30 main connection, 16 AWG main wire and 45 mm main/balance leads. Lead length does not locate the body exit or qualify a mated connector.[^battery-tattu-850-45c][^battery-tattu-850-75c]

Two larger 3S body candidates were checked on 2026-10-14. The 1300 mAh Tattu is nominally 72 x 36 x 22 with catalog tolerances +/-5/2/2, giving maximum LWH77 x 38 x 24 and world XYZ38 x 77 x 24, or 70.224 mL. It lists XT60/JST-XHR, 12 AWG and 100/45 mm main/balance leads. The 2200 mAh Gens ace Adventure is nominally 107 x 34 x 23 with the same tolerances, giving maximum LWH112 x 36 x 25 and world XYZ36 x 112 x 25, or 100.8 mL. It lists XT60/G-tech-4P and 120/65 mm leads. Its description's 50C rating conflicts with the title/table's 60C; no current adequacy is inferred.[^battery-tattu-1300-75c][^battery-gens-2200-adventure]

Both exceed the current cradle's 33 x 67 mm rail cavity. The [candidate register](../../design/battery-body-candidates.json) separates source facts from planning bounds. Neither capacity is selected; required runtime, load, complete connectors and restraint remain open. These larger body volumes alone do not establish usable assembly space.

The [fresh S31 corridor review](../../design/battery-corridor-review.json) proves no penetration for the current allocation's full Z+0..140 mm lift with the installed cradle and cassette retained, allowing its initial floor contact. The larger candidates are checked without the old cradle, so a new holder is mandatory. The 1300 body clears a centered lift; the centered 2200 body collides with the cassette return. Shifting it 1.5 mm toward negative Y clears the rigid lift with only 0.5 mm end separation. Both larger lifts collide with the old rear distributor proposal; a higher front body proposal clears the modeled assembly and its own removal corridor. Actual leads, restraint and handling remain open, and B01 lies under the long pack's footprint. These findings do not adopt a larger battery, change canonical S31 or qualify physical service.

The S29 rear cradle uses a conservative 32 x 65 x 25 world-XYZ body allocation, covering both unselected catalog maxima with height along Z. Its bounds are [-60,-32.5,102]..[-28,32.5,127]; the cradle floor spans X-62..-26 and attachments remain at X-62/Y+/-39. The exact native Euclidean separation between allocation 689 and cassette 505 is 25.50 mm, with closest points [-28,-32.5,127] and [-17,-32.5,150]. The 11 mm separation from allocation X-28 to cassette rear rail X-17 is its horizontal projection. These dimensions allocate space and do not select a pack or qualify complete equipment, leads, straps or handling.

Four 4 x 12 mm slots are centered at Y+/-27 for two candidate 10 mm textile straps at least 180 mm long. A centered strap has 0.5 mm nominal end margin on the 65 mm allocation; slot play permits 0.5 mm overhang. Actual sliding restraint remains open. The straps remain a proposal; closure, restraint, lead exit and the full pack service envelope require selection and receiving checks. A minimal fixed-frame keeper at X-62/Y49 provides a separate power-loom restraint point. Its connector housing, actual disconnect location and cable route remain unselected. Frequent pack swap targets hatch, reachable lead disconnects and straps only with cassette and cradle installed. The native rigid cradle/pack lift is certified over Z+0.13671875..140 mm against all 68 retained occurrences with the hatch removed and cassette/boards installed: 444 exact queries, 256 terminal intervals. That scoped path requires no P08 screw release. Initial seat release Z+0..0.13671875 mm, actual pack, strap, lead, fastener and hand access remain unqualified. No physical pack fit is recorded.

The independent pack-only check adds 44 exact native samples against the stationary cradle. Intersecting its positive translation bounds with the external-obstacle certificate covers Z+0.15625..140 mm against all 69 retained stationary occurrences, with hatch removal only. The initial 0..0.15625 mm seat, actual pack, straps, leads, connectors and hands remain open. This is rigid allocation evidence; no complete physical pack swap is recorded.

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Source checked 2026-10-09: ../../parts-sources.json

[^battery-tattu-850-45c]: Source checked 2026-10-10: https://www.genstattu.com/tattu-850mah-11-1v-45c-3s1p-lipo-battery-pack-with-xt30-plug.html. [Retained source](../../design/interior-refit-2026-10-10/sources/tattu-850-45c.html), SHA256 `ec57a1608c1ce632f38b5313073ff93253aa0c934a48fbdea349aa4a577dd803`.

[^battery-tattu-850-75c]: Source checked 2026-10-10: https://www.genstattu.com/tattu-850mah-11-1v-75c-3s1p-lipo-battery-pack-with-xt30-plug.html. [Retained source](../../design/interior-refit-2026-10-10/sources/tattu-850-75c.html), SHA256 `d1352b36244b291f96341a948bc72c1c8f9b8a23354231380e784107dce17e83`.

[^battery-tattu-1300-75c]: Primary source checked 2026-10-14: https://www.genstattu.com/tattu-1300mah-75c-3s1p-lipo-battery-pack-with-xt60-plug.html.

[^battery-gens-2200-adventure]: Primary source checked 2026-10-14: https://www.genstattu.com/gens-ace-2200mah-3s-60c-11-1v-g-tech-adventure-lipo-battery-pack-with-xt60-plug-for-rc-crawler/.
