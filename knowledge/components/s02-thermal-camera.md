---
type: "Component Fit Evidence"
title: "S02 - TOPDON TC002C Duo"
description: "Current published dimensions, native fit scope and unresolved receiving interfaces."
tags: ["roller-300", "bom", "fitment"]
status: "draft"
generated:
  by: "Codex"
  at: "2026-10-12T03:41:58.050252+00:00"
bom_id: "S02"
model: "TOPDON TC002C Duo"
identity_status: "Owned exact product; variant details, lens datum and mated-cable configuration unmeasured."
checked_date_local: "2026-10-11"
units: "mm unless explicitly specified"
sources:
  -
    id: "user-configuration"
    resource: "../../parts-sources.json"
    checked_date_local: "2026-10-09"
    basis: "User-confirmed configuration; not a measurement."
  -
    id: "thermal-sell-sheet"
    resource: "https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/topdon-tc002c-duo-sell-sheet.pdf"
    archive_sha256: "a34bdbc28ce64a989c2f15c42b9543b71b541d0df1a89cc556ac7416ca19112b"
  -
    id: "thermal-global-product"
    resource: "https://www.topdon.com/products/TC002C-Duo"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/topdon-global.html"
    archive_sha256: "545ec4bcc6dd27ca5ffa657c3cb0d087592dfabdc5e994a4892dd1a5a3ad3d1b"
  -
    id: "thermal-us-product"
    resource: "https://www.topdon.us/products/tc002c-duo"
    checked_date_local: "2026-10-10"
    archive: "../../design/interior-refit-2026-10-10/sources/topdon-us.html"
    archive_sha256: "6ee63f293cfac73728d365190a73db6e31b4adc21d37f0009c693ce46a25b980"
  -
    id: "thermal-user-manual-current"
    resource: "https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo_User_Manual.pdf"
    checked_date_local: "2026-10-11"
    basis: "English pages 4 and 7-10 rendered and visually inspected; drawings used for connector gender only."
published_nominal:
  product_dimensions_mm: [71, 42, 14]
  net_mass_g: 30
  source_id: "thermal-sell-sheet"
  page: 2
  dimension_axis_and_integrated_plug_inclusion: null
  FOV_global_sell_sheet_horizontal_vertical_deg: [50, 37.2]
  FOV_US_page_horizontal_vertical_deg: [56, 42]
  FOV_status: "Conflicting manufacturer references; exact owned variant remains unresolved."
  supplied_cables: "USB-C to USB-C extension and USB-C to Lightning cable; geometry and length not dimensioned."
lens_center_XYZ_mm: null
lens_protrusion_mm: null
integrated_USB_C_male_datum_mm: null
selected_mated_extension_or_adapter: null
complete_mated_envelope_mm: null
documented_hosts: ["iOS", "Android", "Windows"]
Pi_Linux_acquisition_qualified: false
USB_host_proposal:
  Pi_port: "Sole MicroB USB OTG/data port; GPIO UART carries Pixracer telemetry."
  chain: "Pi MicroB OTG male-to-USB-A female host cable, supplied thermal USB-A adapter and multifunction extension ending USB-C female at camera."
  source_id: "thermal-user-manual-current"
  manual_reference: "English p9 Figure 3.2.1, Windows TopView chain."
  Pi_Linux_USB2_or_radiometric_support_established: false
  mated_geometry_established: false
  actual_extension_variant_selected: false
  evidence: "../../design/interior-refit-2026-10-10/harness-register.json"
missing: ["Lens center and protrusion", "Integrated USB-C male geometry and datum", "Selected/mated extension or adapter envelope", "Owned variant FOV", "Full native/physical optical fit", "Functional Pi acquisition"]
received_measurements: null
physical_fit_results: null
---

# S02 - TOPDON TC002C Duo

The owned model is TC002C Duo. TOPDON labels its product dimensions as 71 x 42 x 14 and net mass as 30 g. The source does not assign those axes, locate the lens or establish whether the integrated USB-C male is included.[^user-configuration][^thermal-sell-sheet]

The sell sheet and global product page give 50 x 37.2 degrees field of view; the US page gives 56 x 42. Both are retained as conflicting manufacturer references. The supplied extension/Lightning cable names do not provide mated geometry or lead lengths.[^thermal-sell-sheet][^thermal-global-product][^thermal-us-product]

The current manual identifies the integrated USB-C male on page 4. Pages 7-8 show a mobile extension, and page 9 Figure 3.2.1 shows a USB-C female extension at the camera, a host USB-C male and a USB-A adapter for Windows TopView. Those pictures establish connector genders, not measured offsets or plug sizes.[^thermal-user-manual-current]

The harness proposal reserves the Pi's sole USB OTG/data interface for this camera, leaving Pixracer telemetry on GPIO UART. A MicroB OTG host lead can approach the documented USB-A extension chain, but actual cable construction, USB2 operation and Pi/Linux/radiometric acquisition remain unqualified. Lens centre/protrusion, integrated plug datum and complete mated fit still need actual hardware evidence.

[BOM and current configuration](../../parts-sources.json) | [Current native validation](../../design/interior-refit-2026-10-10/validation-summary.json) | [Authored interfaces](../../design/interior-refit-2026-10-10/parts.json) | [Harness register](../../design/interior-refit-2026-10-10/harness-register.json) | [Dated equipment sources](../../design/interior-refit-2026-10-10/equipment-interface-research.json)

[^user-configuration]: Source checked 2026-10-09: ../../parts-sources.json

[^thermal-sell-sheet]: Source checked 2026-10-10: https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo-Sell-Sheet.pdf. [Retained source](../../design/interior-refit-2026-10-10/sources/topdon-tc002c-duo-sell-sheet.pdf), SHA256 `a34bdbc28ce64a989c2f15c42b9543b71b541d0df1a89cc556ac7416ca19112b`.

[^thermal-global-product]: Source checked 2026-10-10: https://www.topdon.com/products/TC002C-Duo. [Retained source](../../design/interior-refit-2026-10-10/sources/topdon-global.html), SHA256 `545ec4bcc6dd27ca5ffa657c3cb0d087592dfabdc5e994a4892dd1a5a3ad3d1b`.

[^thermal-us-product]: Source checked 2026-10-10: https://www.topdon.us/products/tc002c-duo. [Retained source](../../design/interior-refit-2026-10-10/sources/topdon-us.html), SHA256 `6ee63f293cfac73728d365190a73db6e31b4adc21d37f0009c693ce46a25b980`.

[^thermal-user-manual-current]: Primary manual, English pages 4 and 7-10 visually inspected 2026-10-11: https://web-file.topdon.com/topdon-web/information_download/TC002C-Duo_User_Manual.pdf
