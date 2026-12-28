---
type: "Component Fit Evidence"
title: "E04 - Serviceable power and protection module"
description: "Current power-module requirements and a dimensioned logic-regulator candidate."
tags: ["roller-300", "bom", "fitment", "power"]
status: "draft"
bom_id: "E04"
checked_date_local: "2026-10-13"
units: "mm unless specified"
owned: null
ownership_basis: "User reports assorted drone/RC regulators on 2026-10-13; complete E04 assembly ownership is unconfirmed."
available_regulator_inventory:
  available: true
  source_kind: "user_statement"
  source_date_local: "2026-10-13"
  source_statement: "For right now I know that I've got some random drone and RC vehicle regulators."
  count: null
  identified_units: null
  ratings_and_wired_dimensions: null
  selected_for_Roller_300: false
component_selection_milestone: "design/component-selection-milestone.json"
selected_hardware: null
sources:
  - id: "pi-power-current"
    resource: "https://www.raspberrypi.com/documentation/computers/raspberry-pi.html#power-supply"
    checked_date_local: "2026-10-13"
    basis: "Current manufacturer table lists Zero 2 W at 2A recommended supply capacity and nominal 5.1V; peripherals add load."
  - id: "pololu-2851"
    resource: "https://www.pololu.com/product/2851"
    checked_date_local: "2026-10-13"
    basis: "Manufacturer product and specification records; unselected nominal-fit candidate only."
  - id: "pololu-2851-drawing"
    resource: "https://www.pololu.com/file/0J1436/d24v50f5-step-down-voltage-regulator-dimensions.pdf"
    checked_date_local: "2026-10-13"
    basis: "Manufacturer drawing dated 2018-01-02; complete wired mount still open."
architecture_proposal:
  battery: "3S, exact pack unselected"
  logic_rail: "Separate regulated Pi/Pixracer supply, with load and voltage budgets checked at the actual board inputs."
  actuator_rail: "Independent regulated servo branch; voltage and current sizing await verified requirements."
  location_requirement: "Accessible through the single hood, independently retained and removable with P08 and battery cradle installed."
  chassis_fastener_target: 2
  critical_interfaces: ["Battery disconnect", "Protection", "Logic regulation", "Actuator regulation", "Reachable branch disconnects", "Strain relief"]
logic_regulator_candidate:
  manufacturer: "Pololu"
  model: "D24V50F5"
  manufacturer_item: 2851
  selected: false
  purchased: false
  nominal_unheaded_envelope_mm: [17.8, 20.3, 8.8]
  mounting_holes: 2
  nominal_mounting_hole_diameter_mm: 2.18
  nominal_output_V: 5
  published_output_accuracy_percent: 4
  typical_maximum_continuous_output_A: 5
  continuous_current_basis: "Typical and thermally limited; not a guaranteed enclosed-system capacity."
  input_range_V: [6, 38]
  voltage_gate: "Compare this 5V +/-4% output with the Pi's nominal 5.1V recommendation and actual cable/load drop. It is not an accepted power design."
  envelope_excludes: ["Optional headers", "Soldered wire exits", "Connectors", "Insulation", "Thermal clearance", "Mount hardware"]
  source_ids: ["pololu-2851", "pololu-2851-drawing"]
servo_current_budget_A: null
selected_servo_regulator: null
complete_power_module_envelope_mm: null
native_mount_authored: false
electrical_design_released: false
physical_measurements: null
received_measurements: null
physical_fit_results: null
powered_test: false
---

# E04 - Serviceable power and protection module

Assorted drone/RC regulators are available from existing inventory. Their models, ratings, condition, dimensions and leads remain unidentified; none is selected or qualified for Roller-300. Ownership of a complete power/protection assembly is unconfirmed. Identify the available units before sourcing an alternative, following the [component-selection milestone](../../design/component-selection-milestone.json).

Keep the power module independent of the control cassette, with accessible input and output connections and a two-fastener chassis target. Install and inspect its fixed-side loom before the cassette goes in.

The compact Pololu board is a candidate for dimensional work. Its published current is thermally limited; its bare dimensions do not establish wired fit, cooling or voltage at the Pi. Final logic and servo supplies need complete load, protection and voltage budgets before purchase or powered testing.
