---
type: "Component Fit Evidence"
title: "S01 - ACEIRMC TOF400C / ASIN B0DC6M6G7W"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex"
  at: "2026-10-12T03:41:58.050252+00:00"
bom_id: "S01"
model: "ACEIRMC TOF400C / ASIN B0DC6M6G7W"
identity_status: "Four owned modules; no headers installed. Exact board revision, depth and wiring unknown."
checked_date_local: "2026-10-11"
units: "mm unless explicitly specified"
sources:
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "tof-exact-seller"
    resource: "https://www.amazon.com/dp/B0DC6M6G7W"
    checked_date_local: "2026-10-07"
  -
    id: "tof-exact-dimension-image"
    resource: "https://m.media-amazon.com/images/I/61+9wj3bUTL._AC_SL1500_.jpg"
    checked_date_local: "2026-10-07"
  -
    id: "tof-supplier-reference"
    resource: "https://easyelecmodule.com/product/tof400c-tof-sensor/"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/tof400c-supplier.html"
    archive_sha256: "cdea4a1d12658c90917c2e70debbe85f761817d1f3cf186d967c3f2351678fbc"
  -
    id: "tof-supplier-interface-review"
    resource: "https://easyelecmodule.com/product/tof400c-tof-sensor/"
    checked_date_local: "2026-10-11"
    basis: "Module supplier reference; exact owned revision remains unverified."
  -
    id: "tof-supplier-pinout-image"
    resource: "https://easyelecmodule.com/wp-content/uploads/ToF-Sensor-pinout.png"
    checked_date_local: "2026-10-11"
    basis: "Visually inspected supplier pin-connection image; not a received-board photograph."
  -
    id: "optical-mux-5664-product"
    resource: "https://www.adafruit.com/product/5664"
    checked_date_local: "2026-10-11"
  -
    id: "optical-mux-5664-pinouts"
    resource: "https://learn.adafruit.com/adafruit-pca9546-4-channel-stemma-qt-multiplexer/pinouts"
    checked_date_local: "2026-10-11"
  -
    id: "optical-mux-5664-pcb"
    resource: "https://raw.githubusercontent.com/adafruit/Adafruit-PCA9546-PCB/main/PCA9546%20STEMMA%20QT.brd"
    checked_date_local: "2026-10-11"
    sha256: "e09a1099ee51120c0297e3e1a7923ae8fe1f78ac21fc67883ad08785556886fd"
  -
    id: "optical-mux-5664-step"
    resource: "https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/main/5664%20PCA9546%20Stemma%20QT/5664%20PCA9546%20Stemma%20QT.step"
    checked_date_local: "2026-10-11"
    sha256: "63d2d893c0fba3ac9da3e97f625e55dcfa8e120d9d3a2bac56185e5eadf25df4"
  -
    id: "optical-mux-5664-CAD-license"
    resource: "https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/main/LICENSE"
    checked_date_local: "2026-10-11"
published_nominal:
  seller_board_face_mm: [20, 12]
  seller_dimension_source: "tof-exact-dimension-image"
  cross_supplier_reference:
    product: "EasyElecModuleTOF400C"
    board_outline_mm: [20, 12]
    mount_pattern_mm: 16
    mount_hole_diameter_mm: 2
    header_pitch_mm: 2.54
    optical_hood_width_mm: 9.6
    source_id: "tof-supplier-reference"
    qualification: "Module supplier product, not verified ACEIRMC revision. Use only as nominal family reference; it does not establish owned module total depth."
  basis: "Cross-supplier nominal references do not establish the owned ACEIRMC board revision."
headers_installed: false
total_assembled_depth_mm: null
wired_envelope_mm: null
protocol_and_pinout: null
wire_attachment: null
published_electrical_family_reference:
  pad_labels: ["VIN", "GND", "SDA", "SCL", "RXD", "TXD"]
  XSHUT_exposure_documented: false
  supplier_input_voltage_V: [3, 5]
  supplier_maximum_current_mA: 400
  source_ids: ["tof-supplier-interface-review", "tof-supplier-pinout-image"]
  qualification: "Cross-supplier family reference only. Owned pad order, logic levels, pullups, current, onboard MCU and I2C register protocol are not established."
topology_proposal:
  host: "Pi GPIO2/GPIO3 I2C"
  distributor: "Adafruit PCA9546 STEMMA QT #5664, four isolated channels"
  manufacturer_product_envelope_mm: [25.3, 20.3, 4.8]
  manufacturer_PCB_outline_mm: [25.4, 20.32]
  rounded_planning_allocation_mm: [26, 21, 5]
  one_sensor_per_channel: true
  individually_replaceable_sensor_branches: true
  XSHUT_required_by_proposal: false
  sensor_power: "External selected regulated rail from E04; mux V+ conductors NC if separately supplied. Its 500 mA regulator is not a qualified four-sensor supply."
  selected_or_owned: false
  native_geometry_inspected: true
  native_inspection_scope: "Saved S29 HOLD planning allocation at[-47,-61.5,132]..[-26,-35.5,137], with explicit physical71/HOLD5 scope and exact-pair/conservative-transfer proofs. Full actual cradle lift against this allocation clears0.5mm. Distributor/port/tool rigid scopes are separately recorded; manufacturerSTEP containment, actual fixed mount and flexible handling remain unqualified."
  native_evidence: "../../design/interior-refit-2026-10-10/mux-service-validation.json"
  actual_mount_authored: false
  mated_equipment_qualified: false
  electrical_compatibility_qualified: false
  evidence: "../../design/interior-refit-2026-10-10/harness-register.json"
retention_status: "Front support reference only; depth-specific retention and optical hood/wired envelope unqualified."
missing: ["Exact board/hood variant", "Total component depth including rear electronics", "Selected wire attachment / connector configuration", "Wire exit, connector/bend/service loop", "Optical aperture/hood and full installed fit", "Actual protocol/pinout for the owned module and selected acquisition topology."]
received_measurements: null
physical_fit_results: null
---

# S01 - ACEIRMC TOF400C / ASIN B0DC6M6G7W

Four seller-listed TOF400C modules are owned, with no headers installed. The seller dimension image gives a 20 x 12 board face. No physical dimensions or wired fits have been reported.[^user-configuration][^tof-exact-seller][^tof-exact-dimension-image]

The EasyElecModule family reference gives the same 20 x 12 face, 16 mm mounting span, 2 mm holes, 2.54 mm pad pitch and 9.6 mm optical-hood width. It is not proof of the owned ACEIRMC revision.[^tof-supplier-reference]

The supplier connection image shows VIN, GND, SDA, SCL, RXD and TXD. It does not expose XSHUT. The page mentions both UART and I2C, gives 3-5 V input and lists 400 mA maximum. These are family references; actual pad order, logic, pullups, module firmware and current still require identification. A raw VL53L1X driver or shared-bus XSHUT scheme cannot be assumed from the chip name.[^tof-supplier-interface-review][^tof-supplier-pinout-image]

The current harness proposal puts one sensor on each of four PCA9546 channels, with separately replaceable branches. The Adafruit #5664 reference is 25.3 x 20.3 x 4.8 with five SH connectors. Its 500 mA regulator has not been accepted as a four-sensor supply; separately distributed sensor power and common grounds remain part of the E04 design. This distributor is a proposal, with no purchase or native installation claim.[^optical-mux-5664-product][^optical-mux-5664-pinouts]

The manufacturer's PCB file gives a 25.4 x 20.32 outline and mixed mounting holes: two plated 2.5 mm holes on the left and two plain 2.032 mm holes on the right, with an asymmetric upper Y pattern. A rounded 26 x 21 x 5 reservation accommodates this catalog/CAD discrepancy. The current proposal rotates it -90 degrees to a 21 x 26 x 5 chassis allocation, placing the four SH sensor ports along chassis +/-X. The adopted planning position is X[-47,-26], Y[-61.5,-35.5], Z[132,137]. It leaves 0.5 mm rigid clearance to the complete actual cradle lift. The separate distributor/plug/tool proofs declare current exact pairs and conservative transfers; the narrow handling corridors do not establish comfortable finger extraction. Those results cover rigid reservations and the current carrier, not complete real plugs or hand handling. Published hole and footprint coordinates are in the dated equipment register.[^optical-mux-5664-pcb][^optical-mux-5664-step]

The proposed mount uses two reachable M2.5 screws and two nominal 1.8 mm locating pins, subject to native STEP-hole registration, support/component clearance and printed fit. The proposed service order releases those two screws and raises the distributor on verified sensor-branch loops before unplugging its four labeled branches in the hatch. Comfortable in-place finger extraction beside the cassette is unqualified. No distributor mount or actual flexible cable route is authored; only the HOLD packing reference is saved.

The unused upstream SH receptacle stays unplugged. Proposed top-side soldered leads use JP1 pad 2 for ground, pad 4 for SDA and pad 3 for SCL, with separate selected logic power on pad 1 and reset pad 5 unused. The accessible above-cassette I2C disconnect remains distinct from the three-circuit UART disconnect. Actual solder height, strain relief, power disconnect and service loops remain receiving gates.[^optical-mux-5664-pcb]

The CAD asset repository uses MIT terms; preserve its full notice with a retained STEP.[^optical-mux-5664-CAD-license]

Total depth including rear electronics and the hood, optical centre/aperture, solder/connector attachment, wire exit, bends and service loop remain unknown. Keep rear retention open and adjustable until the actual wired stack is inspected.

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Source checked 2026-10-09: ../../parts-sources.json

[^tof-exact-seller]: Source checked 2026-10-07: https://www.amazon.com/dp/B0DC6M6G7W

[^tof-exact-dimension-image]: Source checked 2026-10-07: https://m.media-amazon.com/images/I/61+9wj3bUTL._AC_SL1500_.jpg

[^tof-supplier-reference]: Source checked 2026-10-10: https://easyelecmodule.com/product/tof400c-tof-sensor/. [Retained source](../../design/interior-refit-2026-10-10/sources/tof400c-supplier.html), SHA256 `cdea4a1d12658c90917c2e70debbe85f761817d1f3cf186d967c3f2351678fbc`.

[^tof-supplier-interface-review]: Source checked 2026-10-11: https://easyelecmodule.com/product/tof400c-tof-sensor/

[^tof-supplier-pinout-image]: Source visually inspected 2026-10-11: https://easyelecmodule.com/wp-content/uploads/ToF-Sensor-pinout.png

[^optical-mux-5664-product]: Manufacturer source checked 2026-10-11: https://www.adafruit.com/product/5664

[^optical-mux-5664-pinouts]: Manufacturer source checked 2026-10-11: https://learn.adafruit.com/adafruit-pca9546-4-channel-stemma-qt-multiplexer/pinouts

[^optical-mux-5664-pcb]: Manufacturer EagleCAD board source checked 2026-10-11: https://raw.githubusercontent.com/adafruit/Adafruit-PCA9546-PCB/main/PCA9546%20STEMMA%20QT.brd. SHA256 `e09a1099ee51120c0297e3e1a7923ae8fe1f78ac21fc67883ad08785556886fd`.

[^optical-mux-5664-step]: Manufacturer STEP source natively imported and inspected 2026-10-11: https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/main/5664%20PCA9546%20Stemma%20QT/5664%20PCA9546%20Stemma%20QT.step. SHA256 `63d2d893c0fba3ac9da3e97f625e55dcfa8e120d9d3a2bac56185e5eadf25df4`. See [native reference evidence](../../design/interior-refit-2026-10-10/mux-service-validation.json).

[^optical-mux-5664-CAD-license]: CAD_Parts repository license checked 2026-10-11: https://raw.githubusercontent.com/adafruit/Adafruit_CAD_Parts/main/LICENSE. MIT; copyright 2016 Adafruit Industries.
